#!/usr/bin/env python3
"""Find orders whose value was tracked in the wrong currency. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from collections import Counter, defaultdict

EMPTY = {"", "-", "null", "none", "n/a", "nan", "undefined"}


def read_table(path, delimiter=None):
    """Read a CSV in UTF-8, UTF-16, or Western European Windows encoding. Finds the separator if none is given."""
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = raw.decode("utf-16")
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252", errors="replace")
    first = text.split("\n", 1)[0]
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter or max(",;\t", key=first.count))
    rows = list(reader)
    if not rows:
        raise ValueError(f"{path} has no rows")
    return reader.fieldnames or [], rows


def need(header, columns, name):
    missing = [c for c in columns if c and c not in header]
    if missing:
        raise ValueError(f"{name}: columns not found: {missing}. Columns in the file: {header}")


def clean(v):
    v = (v or "").strip()
    return "" if v.lower() in EMPTY else v


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def numbers(rows, column, decimal):
    """Read a money column. Stops when the values do not fit the decimal sign, instead of misreading them."""
    texts = [clean(r[column]) for r in rows]
    mark, other = (".", ",") if decimal == "." else (",", ".")
    seen = [t for t in texts if mark in t]
    if seen and all(re.search(re.escape(mark) + r"\d{3}\D*$", t) for t in seen):
        raise ValueError(f"{column}: values such as '{seen[0]}' look like thousands. Use --decimal '{other}'")
    out = []
    for t in texts:
        s = re.sub(r"[^\d.,-]", "", t)
        if re.search(re.escape(other) + r"\d{1,2}$", s):
            raise ValueError(f"{column}: '{t}' does not fit --decimal '{decimal}'. Use --decimal '{other}'")
        try:
            out.append(float(s.replace(other, "").replace(mark, ".")) if s else None)
        except ValueError:
            out.append(None)
    return out


def order_key(v):
    """Make #1001, 1001, 1001.0, and gid://shopify/Order/1001 the same."""
    v = clean(v).rsplit("/", 1)[-1].lstrip("#").strip()
    return re.sub(r"\.0$", "", v).lower()


def read_orders(path, delimiter, idc, needed):
    """One row per order. Shopify exports repeat the order for each product and leave the order fields empty there."""
    header, rows = read_table(path, delimiter)
    need(header, [idc, *needed], path)
    first = {}
    for r in rows:
        k = order_key(r[idc])
        if k and k not in first:
            first[k] = r
    if not first:
        raise ValueError(f"{path}: no order IDs in column '{idc}'")
    skip = [k for k, r in first.items() if clean(r.get("Cancelled at")) or clean(r.get("Financial Status")).lower() in ("voided", "pending", "expired")]
    for k in skip:
        del first[k]
    return first, len(rows), len(skip)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("orders", help="orders with the amount in shop currency and in the customer's currency")
    ap.add_argument("tracked", help="tracked purchases with order ID, value, and currency if known")
    ap.add_argument("--order-id", default="Name")
    ap.add_argument("--shop-value", default="Total")
    ap.add_argument("--customer-value", required=True)
    ap.add_argument("--customer-currency", required=True)
    ap.add_argument("--shop-currency", required=True, help="such as EUR")
    ap.add_argument("--tracked-id", required=True)
    ap.add_argument("--tracked-value", required=True)
    ap.add_argument("--tracked-currency", help="currency column sent with the event")
    ap.add_argument("--tolerance", type=float, default=0.02)
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    home = a.shop_currency.upper()
    orders, _, skipped = read_orders(a.orders, a.delimiter, a.order_id, [a.shop_value, a.customer_value, a.customer_currency])
    rows = list(orders.values())
    so = dict(zip(orders, zip(numbers(rows, a.shop_value, a.decimal), numbers(rows, a.customer_value, a.decimal), (clean(r[a.customer_currency]).upper() for r in rows))))
    th, tr = read_table(a.tracked, a.delimiter)
    need(th, [a.tracked_id, a.tracked_value, a.tracked_currency], a.tracked)
    warnings, seen, res, g = [], set(), Counter(), defaultdict(lambda: {"orders": 0, "shop": 0.0, "tracked": 0.0, "results": Counter(), "ratios": []})
    if skipped:
        warnings.append(f"{skipped} cancelled, voided, or unpaid orders were left out")
    near = lambda x, y: abs(x - y) <= a.tolerance * abs(y)
    for r, v in zip(tr, numbers(tr, a.tracked_value, a.decimal)):
        k = order_key(r[a.tracked_id])
        if k in seen or k not in so or v is None:
            continue
        s, c, cur = so[k]
        if not s or not c or not cur:
            continue
        seen.add(k)
        tc = clean(r[a.tracked_currency]).upper() if a.tracked_currency else None
        if cur == home:
            what = "right" if near(v, s) and tc in (None, home) else "wrong currency code" if near(v, s) else "other value"
        elif near(s, c):
            what = "cannot tell (rate close to 1)"
        elif near(v, s):
            what = "right (shop currency)" if tc == home else "shop amount, currency not checked" if tc is None else "wrong currency code"
        elif near(v, c):
            what = "right (customer currency)" if tc == cur else "customer amount, currency not checked" if tc is None else "customer amount labelled as another currency"
        else:
            what = "other value"
        res[what] += 1
        x = g[cur]
        x["orders"] += 1
        x["shop"] += s
        x["tracked"] += v
        x["results"][what] += 1
        x["ratios"].append(v / s)
    if not seen:
        raise ValueError("no tracked purchase matches an order. Try --order-id Id")
    table = []
    for cur, x in sorted(g.items(), key=lambda y: -y[1]["shop"]):
        # Only wrong labels change totals: a right customer amount is converted by the tool.
        table.append({"currency": cur, "orders": x["orders"], "revenue_in_shop_currency": round(x["shop"], 2), "tracked_number_as_sent": round(x["tracked"], 2),
                      "tracked_to_shop_ratio": round(statistics.median(x["ratios"]), 3), "results": dict(x["results"].most_common())})
    wrong = res["customer amount labelled as another currency"] + res["wrong currency code"]
    if a.tracked_currency is None:
        warnings.append("No currency column in the tracked file. Read the currency in the event itself before deciding")
    if res["other value"] > 0.1 * len(seen):
        warnings.append("Many values fit neither amount. Look for VAT, shipping, or discounts treated differently")
    print(json.dumps({"orders_compared": len(seen), "tracked_without_order": len({order_key(r[a.tracked_id]) for r in tr} - set(so)), "wrong_currency_orders": wrong, "wrong_currency_pct": pct(wrong, len(seen)),
                      "results": dict(res.most_common()), "by_customer_currency": table, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
