#!/usr/bin/env python3
"""Show how refunds change revenue and ROAS by campaign, product group, or country. Standard library only."""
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


def read_orders(path, delimiter, idc, needed, refund):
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
    def unpaid(r):
        # A cancelled order that was paid stays in: its refund is what this report measures.
        status = clean(r.get("Financial Status")).lower()
        return status in ("voided", "pending", "expired") or bool(clean(r.get("Cancelled at")) and not status and not re.search("[1-9]", clean(r.get(refund))))
    skip = [k for k, r in first.items() if unpaid(r)]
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
    ap.add_argument("orders", help="Shopify orders export, with a campaign column if ROAS is needed")
    ap.add_argument("--order-id", default="Name")
    ap.add_argument("--value", default="Total")
    ap.add_argument("--refund", default="Refunded Amount")
    ap.add_argument("--by", default="", help="columns to split by; the first one is joined with the spend file")
    ap.add_argument("--spend", help="CSV with spend per campaign")
    ap.add_argument("--spend-name", default="Campaign")
    ap.add_argument("--spend-value", default="Spend")
    ap.add_argument("--date", default="Created at")
    ap.add_argument("--mature-days", type=int, default=30, help="orders younger than this may still be returned")
    ap.add_argument("--min-orders", type=int, default=30)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    if a.spend and not by:
        ap.error("--spend needs --by with the campaign column first")
    orders, _, skipped = read_orders(a.orders, a.delimiter, a.order_id, [a.value, a.refund, *by], a.refund)
    rows = list(orders.values())
    val = [v or 0.0 for v in numbers(rows, a.value, a.decimal)]
    ref = [abs(v or 0.0) for v in numbers(rows, a.refund, a.decimal)]
    warnings = [f"{skipped} orders without a payment were left out (voided, expired, or pending). Pending includes open cash on delivery and bank transfers"] if skipped else []
    gone = sum(bool(clean(r.get("Cancelled at"))) for r in rows)
    if gone:
        warnings.append(f"{gone} cancelled orders were paid first. They are counted, together with their refund")
    over = sum(r > v + 0.01 for v, r in zip(val, ref))
    if over:
        warnings.append(f"{over} refunds are larger than the order value. Some shops overwrite Total after an edit; check these orders")
    dates = [parse_time(r[a.date], a.date_format) for r in rows] if a.date in rows[0] else []
    known = [d for d in dates if d]
    if len(known) < 0.9 * len(dates):
        warnings.append(f"{len(dates) - len(known)} dates in '{a.date}' could not be read, so young orders were not checked fully. Set --date-format")
    young = None
    if known:
        last = max(known)
        flag = [d is not None and (last - d).days < a.mature_days for d in dates]
        young = pct(sum(flag), len(rows))
        old = [(v, r) for v, r, f in zip(val, ref, flag) if not f]
        if old:
            m = pct(sum(r for _, r in old), sum(v for v, _ in old))
        if young > 20:
            warnings.append(f"{young}% of orders are younger than {a.mature_days} days. More refunds will come, so the rate is too low")
    total, back = sum(val), sum(ref)
    out = {"orders": len(rows), "revenue": round(total, 2), "refunded": round(back, 2), "refund_rate_pct": pct(back, total),
           "orders_with_refund_pct": pct(sum(r > 0 for r in ref), len(rows)), "fully_refunded_orders": sum(r >= v - 0.01 and r > 0 for v, r in zip(val, ref)),
           "older_orders_refund_rate_pct": m if known and old else None, "by": {}}
    spend = read_spend(a.spend, a.delimiter, a.spend_name, a.spend_value, a.decimal) if a.spend else {}
    for n, c in enumerate(by):
        g = defaultdict(lambda: [0, 0.0, 0.0])
        for r, v, b in zip(rows, val, ref):
            x = g[clean(r[c]) or "(empty)"]
            x[0] += 1
            x[1] += v
            x[2] += b
        table = []
        for name, (k, v, b) in sorted(g.items(), key=lambda x: -x[1][1]):
            row = {"group": name, "orders": k, "revenue": round(v, 2), "refund_rate_pct": pct(b, v), "kept": round(v - b, 2), "small": k < a.min_orders}
            if n == 0 and name.lower() in spend:
                s = spend[name.lower()]
                row.update(spend=round(s, 2), roas_before=ratio(v, s), roas_after=ratio(v - b, s))
            table.append(row)
        with_roas = [t for t in table if t.get("roas_before") is not None]
        if len(with_roas) > 1:
            before = sorted(with_roas, key=lambda t: -t["roas_before"])
            after = sorted(with_roas, key=lambda t: -t["roas_after"])
            for t in with_roas:
                t["rank_before"], t["rank_after"] = before.index(t) + 1, after.index(t) + 1
        out["by"][c] = table[:30]
        if n == 0 and spend:
            lost = sorted(set(spend) - {x.lower() for x in g})
            if lost:
                warnings.append(f"{len(lost)} campaigns have spend but no orders: {lost[:5]}. Check spelling")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
