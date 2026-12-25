#!/usr/bin/env python3
"""Split campaign revenue into new and returning customers. Reads customer IDs only to compare them and never prints them. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict
from datetime import datetime, timezone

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


def parse_time(text, fmt):
    text = clean(text)
    if not text:
        return None
    try:
        if fmt:
            d = datetime.strptime(text, fmt)
        elif re.fullmatch(r"\d{10}|\d{13}", text):
            d = datetime.fromtimestamp(int(text[:10]), timezone.utc)
        else:
            d = datetime.fromisoformat(re.sub(r" ?([+-]\d\d):?(\d\d)$", r"\1:\2", re.sub(r" ?(UTC|Z)$", "+00:00", text)))
    except ValueError:
        return None
    return d.astimezone(timezone.utc).replace(tzinfo=None) if d.tzinfo else d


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


def read_spend(path, delimiter, name, cost, decimal):
    header, rows = read_table(path, delimiter)
    need(header, [name, cost], path)
    out = {}
    for r, v in zip(rows, numbers(rows, cost, decimal)):
        k = clean(r[name]).lower()
        if k:
            out[k] = out.get(k, 0.0) + (v or 0.0)
    return out


def ratio(a, b):
    return round(a / b, 2) if b else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("orders", help="all orders as far back as possible, with a campaign column")
    ap.add_argument("--order-id", default="Name")
    ap.add_argument("--value", default="Total")
    ap.add_argument("--refund", help="refund column, to use kept revenue")
    ap.add_argument("--date", default="Created at")
    ap.add_argument("--campaign", required=True)
    ap.add_argument("--customer", default="Email", help="customer ID or email column")
    ap.add_argument("--order-index", help="column with the customer's order number, where 1 is the first order. Replaces --customer")
    ap.add_argument("--start", required=True, help="first day of the period to report, YYYY-MM-DD. Earlier orders are used as history")
    ap.add_argument("--end", help="last day of the period, YYYY-MM-DD")
    ap.add_argument("--spend")
    ap.add_argument("--spend-name", default="Campaign")
    ap.add_argument("--spend-value", default="Spend")
    ap.add_argument("--min-orders", type=int, default=30)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    who = a.order_index or a.customer
    start, end = parse_time(a.start, None), parse_time(a.end, None) if a.end else None
    if start is None or (a.end and end is None):
        ap.error("--start and --end must look like 2026-11-01")
    orders, _, skipped = read_orders(a.orders, a.delimiter, a.order_id, [a.value, a.refund, a.date, a.campaign, who])
    rows = list(orders.values())
    warnings = [f"{skipped} cancelled, voided, or unpaid orders were left out"] if skipped else []
    val = [v or 0.0 for v in numbers(rows, a.value, a.decimal)]
    if a.refund:
        val = [max(0.0, v - abs(r or 0.0)) for v, r in zip(val, numbers(rows, a.refund, a.decimal))]
    items, bad = [], 0
    for r, v in zip(rows, val):
        t = parse_time(r[a.date], a.date_format)
        if t is None:
            bad += 1
            continue
        items.append((t, r, v))
    if not items:
        raise ValueError("no readable dates. Set --date-format")
    if bad:
        warnings.append(f"{bad} orders without a readable date were left out")
    items.sort(key=lambda x: x[0])
    seen, g, unknown = set(), defaultdict(lambda: {"new": [0, 0.0], "returning": [0, 0.0], "unknown": [0, 0.0]}), 0
    for t, r, v in items:
        raw = clean(r[who]).lower()
        if a.order_index:
            m = re.fullmatch(r"(\d+)(\.0)?", raw)
            kind = "unknown" if not m or int(m[1]) < 1 else "new" if int(m[1]) == 1 else "returning"
        else:
            kind = "unknown" if not raw else "returning" if raw in seen else "new"
            seen.add(raw)
        if t < start or (end and t.date() > end.date()):
            continue
        x = g[clean(r[a.campaign]) or "(no campaign)"][kind]
        x[0] += 1
        x[1] += v
    if not g:
        raise ValueError("no orders in the period")
    history = (start - items[0][0]).days
    if not a.order_index and history < 365:
        warnings.append(f"Only {max(history, 0)} days of history before the period. Older customers look new, so new customer numbers are too high. Use 12 months or the order number")
    spend = read_spend(a.spend, a.delimiter, a.spend_name, a.spend_value, a.decimal) if a.spend else {}
    table, sums = [], {"new": [0, 0.0], "returning": [0, 0.0], "unknown": [0, 0.0]}
    for name, x in g.items():
        k, v = sum(i[0] for i in x.values()), sum(i[1] for i in x.values())
        for s in sums:
            sums[s][0] += x[s][0]
            sums[s][1] += x[s][1]
        row = {"campaign": name, "orders": k, "revenue": round(v, 2), "new_customers": x["new"][0], "new_customer_revenue": round(x["new"][1], 2),
               "new_revenue_pct": pct(x["new"][1], v), "unknown_orders": x["unknown"][0], "small": k < a.min_orders}
        if name.lower() in spend:
            s = spend[name.lower()]
            row.update(spend=round(s, 2), roas=ratio(v, s), new_customer_roas=ratio(x["new"][1], s), cost_per_new_customer=ratio(s, x["new"][0]))
        table.append(row)
    table.sort(key=lambda r: -r["revenue"])
    lost = sorted(set(spend) - {n.lower() for n in g})
    if lost:
        warnings.append(f"{len(lost)} campaigns have spend but no orders: {lost[:5]}. Check spelling")
    if sums["unknown"][0]:
        warnings.append(f"{sums['unknown'][0]} orders have no customer information (often point of sale or guest orders)")
    v = sum(x[1] for x in sums.values())
    out = {"period": {"start": a.start, "end": a.end}, "total": {k: {"orders": x[0], "revenue": round(x[1], 2), "revenue_pct": pct(x[1], v)} for k, x in sums.items()}, "campaigns": table[:40]}
    if spend:
        s = sum(spend.values())
        out["whole_shop"] = {"spend": round(s, 2), "revenue_per_spend": ratio(v, s), "new_revenue_per_spend": ratio(sums["new"][1], s), "spend_per_new_customer": ratio(s, sums["new"][0])}
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
