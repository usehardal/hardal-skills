#!/usr/bin/env python3
"""Find products that lose shoppers between view, cart, and purchase. Standard library only."""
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="one row per product with views, add to carts, and purchases")
    ap.add_argument("--product", default="Item name")
    ap.add_argument("--views", default="Items viewed")
    ap.add_argument("--carts", default="Items added to cart")
    ap.add_argument("--purchases", default="Items purchased")
    ap.add_argument("--revenue", default="Item revenue")
    ap.add_argument("--group", help="column to compare within, such as Item category")
    ap.add_argument("--returned", help="returned units")
    ap.add_argument("--min-views", type=int, default=200)
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.product, a.views, a.carts, a.purchases, a.revenue, a.group, a.returned], a.file)
    cols = {"v": a.views, "c": a.carts, "p": a.purchases, "r": a.revenue, "b": a.returned}
    num = {k: numbers(rows, c, a.decimal) if c else [0.0] * len(rows) for k, c in cols.items()}
    items = defaultdict(lambda: {"v": 0.0, "c": 0.0, "p": 0.0, "r": 0.0, "b": 0.0})
    for i, r in enumerate(rows):
        n = clean(r[a.product])
        if not n or n.lower() in ("total", "grand total", "(not set)"):
            continue
        x = items[(clean(r[a.group]) or "(empty)") if a.group else "all", n]
        for k in x:
            x[k] += num[k][i] or 0.0
    if not items:
        raise ValueError("no products in the file")
    peers = defaultdict(lambda: {"v": 0.0, "c": 0.0, "p": 0.0, "r": 0.0, "n": 0})
    for (g, _), x in items.items():
        for k in "vcpr":
            peers[g][k] += x[k]
        peers[g]["n"] += 1
    whole = {k: sum(x[k] for x in items.values()) for k in "vcprb"}
    if not whole["v"] or not whole["c"]:
        raise ValueError("views or add to carts are all 0")
    warnings, table, odd, few = [], [], [], 0
    for (g, n), x in items.items():
        if x["c"] > x["v"] or x["p"] > x["c"] * 1.2:
            odd.append(n)
        if x["v"] < a.min_views:
            few += 1
            continue
        q = peers[g] if peers[g]["n"] >= 5 and peers[g]["c"] else whole
        ec, ep = q["c"] / q["v"], q["p"] / q["c"]
        # Small numbers are pulled towards similar products, so chance does not lead the list.
        cr, pr = (x["c"] + ec * 100) / (x["v"] + 100), (x["p"] + ep * 20) / (x["c"] + 20)
        price = x["r"] / x["p"] if x["p"] else q["r"] / q["p"] if q["p"] else 0
        a1, a2 = max(0.0, (ec - cr) * x["v"] * pr) * price, max(0.0, (ep - pr) * x["c"]) * price
        kind = "views but few carts" if cr < 0.7 * ec and a1 >= a2 else "carts but few purchases" if pr < 0.7 * ep else "few carts and purchases" if cr < 0.7 * ec else "strong, little seen" if cr * pr > 1.5 * ec * ep and x["v"] < q["v"] / max(1, q.get("n", len(items))) else "normal"
        row = {"product": n, "group": g if a.group else None, "views": x["v"], "cart_rate_pct": pct(x["c"], x["v"]), "purchase_per_cart_pct": pct(x["p"], x["c"]), "similar_products_pct": [round(100 * ec, 1), round(100 * ep, 1)],
               "revenue": round(x["r"], 2), "possible_extra_revenue": round(a1 + a2, 2), "result": kind}
        if a.returned:
            row["return_rate_pct"] = pct(x["b"], x["p"])
        table.append(row)
    if few:
        warnings.append(f"{few} products have fewer than {a.min_views} views and were left out")
    if odd:
        warnings.append(f"{len(odd)} products have more carts than views or more purchases than carts, such as {odd[:3]}. Events are missing (buy-now buttons, other shops) or IDs differ")
    if whole["p"] and whole["r"] == 0:
        warnings.append("Revenue is 0. Check the column")
    warnings.append("'possible_extra_revenue' assumes the product could reach the level of similar ones. Use it for order, not as a forecast")
    pick = lambda k, key: sorted((t for t in table if t["result"] == k), key=key)[:10]
    lose = lambda t: -t["possible_extra_revenue"]
    print(json.dumps({"products": len(items), "judged": len(table), "shop": {"cart_rate_pct": pct(whole["c"], whole["v"]), "purchase_per_cart_pct": pct(whole["p"], whole["c"])},
                      "views_but_few_carts": pick("views but few carts", lose), "carts_but_few_purchases": pick("carts but few purchases", lose), "few_carts_and_purchases": pick("few carts and purchases", lose),
                      "strong_but_little_seen": pick("strong, little seen", lambda t: -(t["cart_rate_pct"] or 0) * (t["purchase_per_cart_pct"] or 0)), "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
