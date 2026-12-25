#!/usr/bin/env python3
"""Show which share of real Shopify orders each tracking tool recorded, and where the missing ones cluster. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict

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
    ap.add_argument("orders", help="Shopify orders export")
    ap.add_argument("--tool", action="append", required=True, metavar="NAME=FILE:COLUMN", help="recorded order IDs, such as GA4=ga4.csv:Transaction ID. Repeat for more tools")
    ap.add_argument("--order-id", default="Name", help="use Id if the tools store the internal ID")
    ap.add_argument("--value", default="Total")
    ap.add_argument("--by", default="", help="order columns to split by, such as 'Payment Method,Source'")
    ap.add_argument("--exclude", action="append", default=[], metavar="COLUMN=VALUE|VALUE", help="orders a website tool cannot see, such as Source=pos|shopify_draft_order")
    ap.add_argument("--min-orders", type=int, default=30)
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    rules = []
    for x in a.exclude:
        c, sep, v = x.partition("=")
        if not sep:
            ap.error("--exclude needs COLUMN=VALUE")
        rules.append((c.strip(), {y.strip().lower() for y in v.split("|")}))
    orders, _, skipped = read_orders(a.orders, a.delimiter, a.order_id, [a.value, *by, *(c for c, _ in rules)])
    warnings = [f"{skipped} cancelled, voided, or unpaid orders were left out"] if skipped else []
    value = dict(zip(orders, (v or 0.0 for v in numbers(list(orders.values()), a.value, a.decimal))))
    outside = {k for k, r in orders.items() if any(clean(r[c]).lower() in v for c, v in rules)}
    web = [k for k in orders if k not in outside]
    if not web:
        raise ValueError("no orders left after --exclude")
    out, seen_by = {}, {}
    for t in a.tool:
        name, s1, rest = t.partition("=")
        path, s2, col = rest.rpartition(":")
        if not s1 or not s2:
            ap.error("--tool needs NAME=FILE:COLUMN")
        h, rows = read_table(path, a.delimiter)
        need(h, [col], path)
        ids = [order_key(r[col]) for r in rows]
        filled = [i for i in ids if i and i != "(not set)"]
        got = set(filled)
        seen_by[name] = got
        hit = [k for k in web if k in got]
        if len(hit) < 0.1 * min(len(web), len(got) or 1):
            warnings.append(f"{name}: almost no ID matches. The tool probably stores another ID. Try --order-id Id")
        o = out[name] = {"orders_seen": len(hit), "orders_seen_pct": pct(len(hit), len(web)), "value_seen_pct": pct(sum(value[k] for k in hit), sum(value[k] for k in web)),
                         "value_missing": round(sum(value[k] for k in web if k not in got), 2), "ids_not_in_shop": len(got - set(orders)),
                         "repeated_ids": len(filled) - len(got), "rows_without_id": len(ids) - len(filled), "by": {}}
        for c in by:
            g = defaultdict(lambda: [0, 0])
            for k in web:
                n = clean(orders[k][c]) or "(empty)"
                g[n][0] += 1
                g[n][1] += k in got
            o["by"][c] = [{"group": n, "orders": x, "seen_pct": pct(y, x), "missing": x - y, "small": x < a.min_orders}
                          for n, (x, y) in sorted(g.items(), key=lambda z: z[1][1] - z[1][0])[:15]]
    result = {"orders": len(orders), "outside_website": len(outside), "website_orders": len(web), "website_value": round(sum(value[k] for k in web), 2), "tools": out}
    if len(seen_by) > 1:
        result["seen_by_no_tool"] = sum(not any(k in s for s in seen_by.values()) for k in web)
        result["seen_by_every_tool"] = sum(all(k in s for s in seen_by.values()) for k in web)
    if any(o["orders_seen_pct"] == 100 for o in out.values()):
        warnings.append("100% coverage is unusual for a browser tool in Europe. Check whether consent is respected or a server sends the orders")
    result["warnings"] = warnings
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
