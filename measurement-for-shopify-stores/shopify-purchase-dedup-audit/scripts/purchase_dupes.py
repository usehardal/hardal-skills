#!/usr/bin/env python3
"""Find Shopify orders that reached an ad or analytics platform more than once. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("events", help="purchase events, one row per event sent")
    ap.add_argument("--order-id", required=True, help="order ID column in the event file")
    ap.add_argument("--sender", required=True, help="column with the pixel, app, or server that sent the event")
    ap.add_argument("--event-id", help="event ID column used to remove duplicates")
    ap.add_argument("--platform", help="column with the receiving platform, such as Meta or GA4")
    ap.add_argument("--time")
    ap.add_argument("--value")
    ap.add_argument("--window-hours", type=float, default=48, help="time in which the platform joins equal event IDs")
    ap.add_argument("--same-order-id-is-enough", default="", help="platforms that remove repeats by order ID, such as 'GA4,Google Ads'")
    ap.add_argument("--orders", help="Shopify orders export, to find events without an order")
    ap.add_argument("--orders-id", default="Name")
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    header, rows = read_table(a.events, a.delimiter)
    need(header, [a.order_id, a.sender, a.event_id, a.platform, a.time, a.value], a.events)
    vals = numbers(rows, a.value, a.decimal) if a.value else [None] * len(rows)
    by_order = {x.strip().lower() for x in a.same_order_id_is_enough.split(",") if x.strip()}
    warnings, groups, noid, bad = [], defaultdict(list), Counter(), 0
    for r, v in zip(rows, vals):
        p, k = (clean(r[a.platform]) or "(empty)") if a.platform else "all", order_key(r[a.order_id])
        if not k:
            noid[p] += 1
            continue
        t = parse_time(r[a.time], a.date_format) if a.time else None
        bad += bool(a.time and t is None)
        groups[p, k].append({"s": clean(r[a.sender]) or "(empty)", "e": clean(r[a.event_id]) if a.event_id else "", "t": t, "v": v or 0.0})
    if not groups:
        raise ValueError("no event has an order ID")
    known = set(read_orders(a.orders, a.delimiter, a.orders_id, [])[0]) if a.orders else None
    out, pairs = {}, defaultdict(Counter)
    for (p, k), ev in groups.items():
        o = out.setdefault(p, {"orders": 0, "events": 0, "sent_once": 0, "repeated_but_joined": 0, "counted_more_than_once": 0, "extra_events": 0,
                               "extra_value": 0.0, "different_values_for_one_order": 0, "events_without_shop_order": 0})
        ev.sort(key=lambda x: (x["t"] is None, x["t"] or datetime.min))
        o["orders"] += 1
        o["events"] += len(ev)
        o["events_without_shop_order"] += len(ev) if known is not None and k not in known else 0
        o["different_values_for_one_order"] += len({round(x["v"], 2) for x in ev}) > 1 if a.value else 0
        if len(ev) == 1:
            o["sent_once"] += 1
            continue
        kept = []
        for x in ev:
            if p.lower() in by_order and kept:
                continue
            twin = any(x["e"] and x["e"] == y["e"] and (not x["t"] or not y["t"] or abs((x["t"] - y["t"]).total_seconds()) <= a.window_hours * 3600) for y in kept)
            if not twin:
                if kept:
                    o["extra_events"] += 1
                    o["extra_value"] += x["v"]
                    pairs[p][" + ".join(sorted([kept[0]["s"], x["s"]]))] += 1
                kept.append(x)
        o["repeated_but_joined" if len(kept) == 1 else "counted_more_than_once"] += 1
    for p, o in out.items():
        o["counted_too_high_by_pct"] = pct(o["extra_events"], o["orders"])
        o["extra_value"] = round(o["extra_value"], 2) if a.value else None
        o["events_without_order_id"] = noid[p]
        o["sender_pairs"] = dict(pairs[p].most_common(10))
        if known is None:
            del o["events_without_shop_order"]
    if known is not None and all(o["events_without_shop_order"] > 0.8 * o["events"] for o in out.values()):
        warnings.append("Almost no event matches a shop order. The events probably use the internal order ID and not the order name. Try --orders-id Id")
    if not a.event_id:
        warnings.append("No event ID column: every repeat counts as double, although the platform may join some of them")
    if bad:
        warnings.append(f"{bad} times could not be read. Set --date-format")
    if any(noid.values()):
        warnings.append("Events without an order ID cannot be checked. That is a fault in itself")
    warnings.append("This shows what was sent. Compare with the number the platform reports before calling revenue too high")
    print(json.dumps({"platforms": out, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
