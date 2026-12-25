#!/usr/bin/env python3
"""Check whether product IDs in tracking events exist in the product catalog, and find the rule that would fix them. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter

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


def shape(v):
    if v.startswith("gid://"):
        return "Shopify gid"
    if re.fullmatch(r"shopify_[A-Za-z]{2}_\d+_\d+", v):
        return "shopify_COUNTRY_product_variant"
    if re.fullmatch(r"\d{10,}", v):
        return "long number (product or variant ID)"
    if re.fullmatch(r"\d+\.0|\d(\.\d+)?[eE]\+\d+", v):
        return "number damaged by a spreadsheet"
    return "SKU or other text"


def split_ids(v):
    v = clean(v)
    if v.startswith("["):
        try:
            return [str(x).strip() for x in json.loads(v)]
        except ValueError:
            pass
    return [x.strip().strip("\"'") for x in re.split(r"[,;|]", v.strip("[]")) if x.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("events", help="product IDs from events, one or several per row")
    ap.add_argument("catalog", help="product feed or catalog export")
    ap.add_argument("--event-ids", required=True)
    ap.add_argument("--event-count", help="column with the number of events, if rows are totals")
    ap.add_argument("--event-name")
    ap.add_argument("--catalog-id", default="id")
    ap.add_argument("--catalog-group", default="item_group_id", help="product group column, if the feed has one")
    ap.add_argument("--shopify", help="Shopify product list that links the IDs")
    ap.add_argument("--product-id", default="Product ID")
    ap.add_argument("--variant-id", default="Variant ID")
    ap.add_argument("--sku", default="Variant SKU")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    eh, ev = read_table(a.events, a.delimiter)
    ch, cat = read_table(a.catalog, a.delimiter)
    need(eh, [a.event_ids, a.event_count, a.event_name], a.events)
    need(ch, [a.catalog_id], a.catalog)
    warnings, used, names, empty = [], Counter(), {}, 0
    for r in ev:
        n = 1
        if a.event_count:
            t = clean(r[a.event_count])
            if t and not t.isdigit():
                raise ValueError(f"count '{t}' is not a whole number. Remove thousands separators")
            n = int(t or 0)
        ids = split_ids(r[a.event_ids])
        empty += n if not ids else 0
        for i in ids:
            used[i] += n
            if a.event_name:
                names.setdefault(clean(r[a.event_name]) or "(empty)", Counter())[i] += n
    total = sum(used.values())
    if not total:
        raise ValueError("no product IDs in the events")
    feed = {clean(r[a.catalog_id]) for r in cat} - {""}
    groups = {clean(r[a.catalog_group]) for r in cat} - {""} if a.catalog_group in ch else set()
    def rate(c, ids):
        return pct(sum(n for i, n in c.items() if i in ids), sum(c.values()))
    number = {i: re.sub(r"\.0$", "", i.rsplit("/", 1)[-1]) for i in used}
    maps = {"remove gid:// or .0 and keep the number": {i: {number[i]} for i in used}, "ignore upper and lower case": None}
    low = {f.lower() for f in feed}
    maps["ignore upper and lower case"] = {i: {next((f for f in (i,) if i.lower() in low), "")} for i in used}
    tail, middle = {}, {}
    for f in feed:
        m = re.fullmatch(r"shopify_[A-Za-z]{2}_(\d+)_(\d+)", f)
        if m:
            middle.setdefault(m[1], set()).add(f)
            tail.setdefault(m[2], set()).add(f)
    if tail:
        maps["event sends the variant ID; build shopify_COUNTRY_product_variant"] = {i: tail.get(number[i], set()) for i in used}
        maps["event sends the product ID; send the variant in the feed format"] = {i: middle.get(number[i], set()) for i in used}
    maps["event uses the feed format; send only the variant ID"] = {i: {i.rsplit("_", 1)[-1]} if i.lower().startswith("shopify_") else set() for i in used}
    if a.shopify:
        sh, rows = read_table(a.shopify, a.delimiter)
        cols = {k: c for k, c in (("product ID", a.product_id), ("variant ID", a.variant_id), ("SKU", a.sku)) if c in sh}
        if len(cols) < 2:
            raise ValueError(f"{a.shopify}: at least two of product ID, variant ID, and SKU are needed. Columns in the file: {sh}")
        for x, cx in cols.items():
            for y, cy in cols.items():
                if x != y:
                    link = {}
                    for r in rows:
                        if clean(r[cx]) and clean(r[cy]):
                            link.setdefault(clean(r[cx]), set()).add(clean(r[cy]))
                    to = {i: link.get(number[i], set()) | link.get(i, set()) for i in used}
                    maps[f"event sends the {x}; send the {y}"] = to
                    if tail and y == "variant ID":
                        maps[f"event sends the {x}; build shopify_COUNTRY_product_variant from it"] = {i: set().union(*(tail.get(v, set()) for v in to[i])) for i in used}
    direct = rate(used, feed)
    tests = []
    for rule, m in maps.items():
        ok = sum(n for i, n in used.items() if (i.lower() in low if rule.startswith("ignore") else any(x in feed for x in m[i])))
        share = pct(ok, total)
        if share > direct + 1:
            many = rule.startswith("event") and any(len(m[i] & feed) > 1 for i in used)
            tests.append({"rule": rule, "match_pct_after": share, "note": "one event ID fits several variants, so the exact variant is lost" if many else ""})
    tests.sort(key=lambda t: -t["match_pct_after"])
    out = {"product_ids_in_events": total, "events_without_product_id": empty, "match_with_catalog_id_pct": direct,
           "match_with_product_group_pct": rate(used, groups) if groups else "no group column in the feed",
           "formats_in_events": dict(_shapes(used)), "formats_in_catalog": dict(_shapes(Counter(feed))),
           "by_event": {k: {"ids": sum(c.values()), "match_pct": rate(c, feed)} for k, c in names.items()},
           "possible_rules": tests[:4], "most_used_ids_without_match": [{"id": i, "events": n} for i, n in used.most_common() if i not in feed][:10]}
    if groups and out["match_with_product_group_pct"] > direct + 10:
        warnings.append("Events carry the product group ID. For Meta this works with content_type product_group; with content_type product it does not match")
    if any(shape(i).startswith("number damaged") for i in used) or any(shape(i).startswith("number damaged") for i in feed):
        warnings.append("A spreadsheet changed long numbers. Export again and do not open the file in Excel before the check")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


def _shapes(c):
    s = Counter()
    for i, n in c.items():
        s[shape(i)] += n
    return s


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
