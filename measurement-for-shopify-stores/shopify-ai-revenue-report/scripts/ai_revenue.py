#!/usr/bin/env python3
"""Report orders and products that came from AI assistants. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
from urllib.parse import parse_qs, urlsplit

HOSTS = {
    "ChatGPT": ("chatgpt.com", "openai.com", "com.openai.chatgpt"), "Perplexity": ("perplexity.ai", "ai.perplexity.app.android"), "Gemini": ("gemini.google.com", "bard.google.com", "com.google.android.apps.bard"),
    "Copilot": ("copilot.microsoft.com", "copilot.com", "com.microsoft.copilot"), "Claude": ("claude.ai", "claude.com", "com.anthropic.claude"), "Mistral": ("mistral.ai",),
    "DeepSeek": ("deepseek.com",), "Grok": ("grok.com", "x.ai", "ai.x.grok"), "Meta AI": ("meta.ai",), "You.com": ("you.com",),
}
# Plain names, as in utm_source=chatgpt. Whole value only, because words such as Gemini are also product names.
NAMES = {"ChatGPT": r"chat ?gpt|openai", "Perplexity": r"perplexity", "Gemini": r"(google )?gemini", "Copilot": r"(microsoft |bing )?copilot", "Claude": r"claude", "Mistral": r"mistral", "DeepSeek": r"deepseek", "Grok": r"grok", "Meta AI": r"meta ?ai"}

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


def assistant(value, landing=False):
    """Name the assistant behind a referrer, source, or landing page. Page paths are ignored: /products/gemini-necklace is not Gemini."""
    v = clean(value).split(" / ")[0].strip().lower()
    if not v:
        return None
    if landing or v[0] in "/?" or "://" in v:
        try:
            u = urlsplit(v)
            host, tag = u.hostname, parse_qs(u.query).get("utm_source")
        except ValueError:
            return None
        return (assistant(tag[0]) if tag else None) or (None if landing or not host else by_host(host))
    if re.fullmatch(r"[\w-]+(\.[\w-]+)+(/.*)?", v):
        return by_host(v.split("/")[0])
    plain = re.sub(r"[\s_-]+", " ", v)
    return next((n for n, p in NAMES.items() if re.fullmatch(p + r"( ai| app| referral| organic)?", plain)), None)


def by_host(host):
    return next((n for n, hosts in HOSTS.items() if any(host == h or host.endswith("." + h) for h in hosts)), None)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="Shopify orders with a source, or a GA4 report by source (and item)")
    ap.add_argument("--source", required=True, help="columns with referrer, UTM source, landing page, or channel, separated by commas")
    ap.add_argument("--value", required=True, help="revenue of the row; for order files the order total")
    ap.add_argument("--order-id", help="order column. Without it every row is a total")
    ap.add_argument("--product", help="product column, such as 'Lineitem name' or 'Item name'")
    ap.add_argument("--quantity", help="such as 'Lineitem quantity'")
    ap.add_argument("--price", help="product price per piece, such as 'Lineitem price'")
    ap.add_argument("--sessions", help="sessions column in a traffic report")
    ap.add_argument("--orders", help="purchases column in a traffic report")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if a.order_id and (a.sessions or a.orders):
        ap.error("--sessions and --orders are for traffic reports without --order-id")
    src = [x.strip() for x in a.source.split(",") if x.strip()]
    header, rows = read_table(a.file, a.delimiter)
    need(header, [*src, a.value, a.order_id, a.product, a.quantity, a.price, a.sessions, a.orders], a.file)
    def who(r):
        return next((n for n in (assistant(r[c], bool(re.search(r"land|entry|page", c, re.I))) for c in src) if n), None)
    col = lambda c, d: [d if v is None else v for v in numbers(rows, c, a.decimal)] if c else [d] * len(rows)
    val, qty, price, ses, buys = col(a.value, 0.0), col(a.quantity, 1.0), col(a.price, 0.0), col(a.sessions, 0.0), col(a.orders, 0.0)
    g, prod, everyone, skip = defaultdict(lambda: Counter()), defaultdict(lambda: [0.0, 0.0]), Counter(), 0
    all_prod, warnings = Counter(), []
    label, dead = {}, set()
    for i, r in enumerate(rows):
        if a.order_id:
            k = order_key(r[a.order_id])
            if not k:
                skip += 1
                continue
            if k not in label:
                label[k] = who(r)
                if clean(r.get("Cancelled at")) or clean(r.get("Financial Status")).lower() in ("voided", "pending", "expired"):
                    dead.add(k)
                else:
                    for x in (everyone, *( [g[label[k]]] if label[k] else [])):
                        x["orders"] += 1
                        x["revenue"] += val[i]
            if k in dead:
                continue
            name = label[k]
        else:
            if clean(r[src[0]]).lower() in ("total", "grand total"):
                continue
            name = who(r)
            for x in (everyone, *([g[name]] if name else [])):
                x["orders"] += buys[i]
                x["revenue"] += val[i]
                x["sessions"] += ses[i]
        if a.product and clean(r[a.product]):
            p = clean(r[a.product])
            amount = qty[i] * price[i] if a.price else (val[i] if not a.order_id else 0.0)
            all_prod[p] += qty[i]
            if name:
                prod[p][0] += qty[i]
                prod[p][1] += amount
    ai = Counter()
    for x in g.values():
        ai.update(x)
    def line(x):
        d = {"orders": x["orders"], "revenue": round(x["revenue"], 2), "revenue_pct_of_shop": pct(x["revenue"], everyone["revenue"]), "average_order": round(x["revenue"] / x["orders"], 2) if x["orders"] else None}
        if a.sessions:
            d.update(sessions=x["sessions"], purchase_rate_pct=round(100 * x["orders"] / x["sessions"], 2) if x["sessions"] else None)
        return d
    if a.order_id and len(dead):
        warnings.append(f"{len(dead)} cancelled, voided, or unpaid orders were left out")
    if ai["orders"] < 30:
        warnings.append("Fewer than 30 orders from AI assistants. Name them, but do not compare rates or draw trends")
    if a.product and a.order_id and not a.price:
        warnings.append("No price column: product revenue is not shown")
    warnings.append("This is a lower limit. Many visits from AI apps arrive without a referrer and count as direct, and AI answers inside Google Search look like normal search")
    ai_units, units = sum(v[0] for v in prod.values()), sum(all_prod.values())
    print(json.dumps({"shop": line(everyone), "ai_total": line(ai), "by_assistant": {n: line(x) for n, x in sorted(g.items(), key=lambda y: -y[1]["revenue"])},
                      "products": [{"product": p, "units_from_ai": u, "revenue_from_ai": round(m, 2) if a.price or not a.order_id else None, "share_in_ai_pct": pct(u, ai_units), "share_in_shop_pct": pct(all_prod[p], units)}
                                   for p, (u, m) in sorted(prod.items(), key=lambda y: (-y[1][1], -y[1][0]))[:20]], "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
