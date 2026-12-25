#!/usr/bin/env python3
"""Sort Shopify orders by how well their traffic source is known. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
from urllib.parse import parse_qs, urlsplit

PAYMENT = ("paypal.", "klarna.", "stripe.", "mollie.", "adyen.", "shop.app", "shopifycs.", "shopify.com", "pay.google", "sofort.", "ideal.", "bancontact.", "girogate.", "cardinalcommerce.",
           "arcot.", "3dsecure", "3ds", "scalapay.", "twint.", "vipps.", "mobilepay.", "swish.", "amazonpay", "payments.amazon", "satispay.", "bizum", "przelewy24.", "payu.", "worldpay.", "checkout.com", "riverty.")
CLICK = ("gclid", "gbraid", "wbraid", "fbclid", "ttclid", "msclkid", "epik", "scclid")
EMPTY_SOURCE = {"direct", "(direct)", "(none)", "unknown", "unattributed", "not set", "(not set)", "an unknown source"}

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
    ap.add_argument("orders", help="orders with referrer, landing page, or UTM columns")
    ap.add_argument("--order-id", default="Name")
    ap.add_argument("--value", default="Total")
    ap.add_argument("--utm-source")
    ap.add_argument("--referrer", help="referring site or address")
    ap.add_argument("--landing", help="landing page with parameters")
    ap.add_argument("--source-name", help="ready-made source label, if there is no referrer")
    ap.add_argument("--channel", default="Source", help="sales channel column: web, pos, shopify_draft_order, subscription_contract")
    ap.add_argument("--own-domains", default="", help="shop domains, separated by commas")
    ap.add_argument("--by", default="", help="columns to split by, such as 'Payment Method,Device'")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if not any((a.utm_source, a.referrer, a.landing, a.source_name)):
        ap.error("give at least one of --utm-source, --referrer, --landing, --source-name")
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    orders, _, skipped = read_orders(a.orders, a.delimiter, a.order_id, [a.value, a.utm_source, a.referrer, a.landing, a.source_name, *by])
    rows = list(orders.values())
    vals = [v or 0.0 for v in numbers(rows, a.value, a.decimal)]
    own = [x.strip().lower() for x in a.own_domains.split(",") if x.strip()]
    get = lambda r, c: clean(r[c]) if c else ""
    def host(u):
        u = u.lower()
        return (urlsplit(u if "//" in u else "//" + u).hostname or u) if u else ""
    def kind(r):
        ch = clean(r.get(a.channel)).lower()
        if ch and ch not in ("web", "online store", "online_store"):
            return "not a website order"
        q = parse_qs(urlsplit(get(r, a.landing)).query)
        if get(r, a.utm_source) or q.get("utm_source"):
            return "campaign known"
        if any(k in q for k in CLICK):
            return "ad click without campaign name"
        h = host(get(r, a.referrer))
        if h and any(h == d or h.endswith("." + d) for d in own):
            return "own domain as source"
        if h and any(p in h for p in PAYMENT):
            return "payment page as source"
        if h and h not in EMPTY_SOURCE:
            return "referring site known"
        s = get(r, a.source_name).lower()
        if s and s not in EMPTY_SOURCE:
            return "referring site known"
        return "direct" if s in ("direct", "(direct)") or h == "direct" else "no source recorded"
    n, money, split, sites = Counter(), Counter(), {c: defaultdict(Counter) for c in by}, Counter()
    for r, v in zip(rows, vals):
        k = kind(r)
        n[k] += 1
        money[k] += v
        if k == "payment page as source":
            sites[host(get(r, a.referrer))] += 1
        if k != "not a website order":
            for c in by:
                split[c][clean(r[c]) or "(empty)"][k] += 1
    web = sum(n.values()) - n["not a website order"]
    if not web:
        raise ValueError("no website orders. Check --channel")
    gap = ("direct", "no source recorded", "payment page as source", "own domain as source", "ad click without campaign name")
    wm = sum(money.values()) - money["not a website order"]
    warnings = [f"{skipped} cancelled, voided, or unpaid orders were left out"] if skipped else []
    if n["not a website order"]:
        warnings.append("Point of sale, draft, and subscription orders have no website visit. They are not a tracking gap")
    if not a.landing:
        warnings.append("Without landing pages, ad clicks that lost their campaign name cannot be found")
    warnings.append("Direct is not always an error. People type addresses, use bookmarks, or refuse tracking")
    print(json.dumps({
        "website_orders": web, "not_website_orders": n["not a website order"],
        "groups": {k: {"orders": c, "orders_pct": pct(c, web), "revenue": round(money[k], 2), "revenue_pct": pct(money[k], wm)} for k, c in n.most_common() if k != "not a website order"},
        "without_usable_source_pct": pct(sum(n[k] for k in gap), web), "repairable_pct": pct(sum(n[k] for k in gap[2:]), web), "payment_pages": dict(sites.most_common(10)),
        "by": {c: [{"group": g, "website_orders": sum(x.values()), "without_usable_source_pct": pct(sum(x[k] for k in gap), sum(x.values()))}
                   for g, x in sorted(d.items(), key=lambda y: -sum(y[1].values()))[:15]] for c, d in split.items()},
        "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
