#!/usr/bin/env python3
"""Test a SKAdNetwork or AdAttributionKit revenue schema on real first-window revenue. Standard library only."""
import argparse, bisect, csv, io, json, re, statistics, sys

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


def evaluate(edges, values):
    """Buckets are [edge, next edge). The last one has no upper end."""
    groups = [[] for _ in edges]
    for v in values:
        groups[max(0, bisect.bisect_right(edges, v) - 1)].append(v)
    mean = statistics.fmean(values)
    whole = sum((v - mean) ** 2 for v in values)
    inside = sum(sum((v - statistics.fmean(g)) ** 2 for v in g) for g in groups if g)
    return groups, (100 * (1 - inside / whole) if whole else 100.0)


def suggest(values, n):
    """Try several splits, from equal payer groups to equal revenue and beyond. Keep the one that separates payers best.
    Every bucket needs at least 1% of payers, so that single big spenders do not get a bucket of their own."""
    v, best = sorted(values), None
    least = max(3, len(v) / 100)
    for power in (0, .25, .5, .75, 1, 1.25, 1.5):
        total, run, edges = sum(x ** power for x in v), 0.0, [v[0]]
        for x in v:
            if run >= total * len(edges) / n and x > edges[-1] and len(edges) < n:
                edges.append(x)
            run += x ** power
        groups, fit = evaluate(edges, v)
        if min(len(g) for g in groups) >= least and (best is None or fit > best[1]):
            best = (edges, fit)
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("users", help="one row per new iOS user with revenue inside the window; payers only is fine")
    ap.add_argument("--revenue", required=True)
    ap.add_argument("--edges", help='lower ends of the revenue buckets, such as "0.01,1,5,10,20,50"')
    ap.add_argument("--schema", help="CSV with the current schema instead of --edges")
    ap.add_argument("--from-column", default="min")
    ap.add_argument("--to-column", default="max")
    ap.add_argument("--buckets", type=int, help="buckets for the suggestion; default: same number as now")
    ap.add_argument("--installs", type=int, help="new users in the period, if the file has payers only")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if bool(a.edges) == bool(a.schema):
        ap.error("give either --edges or --schema")
    warnings = []
    if a.edges:
        try:
            edges = [float(x) for x in a.edges.split(",")]
        except ValueError:
            ap.error("--edges must be numbers with a point as decimal sign")
        tops = edges[1:] + [None]
    else:
        h, rows = read_table(a.schema, a.delimiter)
        need(h, [a.from_column, a.to_column], a.schema)
        pairs = list(zip(numbers(rows, a.from_column, a.decimal), numbers(rows, a.to_column, a.decimal)))
        pairs = [(lo, hi) for lo, hi in pairs if lo is not None and not (lo == 0 and (hi or 0) == 0 and hi is not None)]
        if not pairs:
            raise ValueError("the schema has no revenue ranges")
        pairs.sort(key=lambda x: x[0])
        edges, tops = [p[0] for p in pairs], [p[1] for p in pairs]
        for (lo, hi), (nxt, _) in zip(pairs, pairs[1:]):
            if hi is not None and hi > nxt + 1e-9:
                warnings.append(f"Ranges overlap at {nxt:g}")
            elif hi is not None and nxt - hi > 0.011:
                warnings.append(f"Gap between {hi:g} and {nxt:g}: revenue there has no bucket")
    if any(b <= x for x, b in zip(edges, edges[1:])):
        raise ValueError("bucket edges must rise")
    if len(edges) > 63:
        warnings.append("More than 63 revenue buckets do not fit in the fine value (0 to 63, with 0 usually meaning no purchase)")
    if a.buckets is not None and not 2 <= a.buckets <= 63:
        ap.error("--buckets must be between 2 and 63")
    h, rows = read_table(a.users, a.delimiter)
    need(h, [a.revenue], a.users)
    allv = numbers(rows, a.revenue, a.decimal)
    pay = [v for v in allv if v and v > 0]
    if len(pay) < 20:
        raise ValueError(f"only {len(pay)} payers. At least 20 are needed, better 500")
    installs = a.installs or len(allv)
    if len(pay) < 500:
        warnings.append("Fewer than 500 payers: the suggestion follows a few single users. Treat it as a rough guide")
    below = sum(v < edges[0] for v in pay)
    if below:
        warnings.append(f"{below} payers are below the first bucket")
    groups, fit = evaluate(edges, pay)
    total, table, est = sum(pay), [], 0.0
    for i, g in enumerate(groups):
        mid = (edges[i] + tops[i]) / 2 if tops[i] is not None else edges[i]
        est += mid * len(g)
        table.append({"bucket": i + 1, "from": edges[i], "to": tops[i], "payers": len(g), "payers_pct": pct(len(g), len(pay)), "revenue_pct": pct(sum(g), total),
                      "real_average": round(statistics.fmean(g), 2) if g else None, "middle_of_range": round(mid, 2)})
    empty = sum(not g for g in groups)
    if empty:
        warnings.append(f"{empty} buckets are never used")
    big = max(table, key=lambda x: x["payers"])
    if big["payers_pct"] > 40 and len(edges) > 2:
        warnings.append(f"Bucket {big['bucket']} holds {big['payers_pct']}% of payers. Split it if they spend different amounts")
    if table[-1]["revenue_pct"] > 25:
        warnings.append(f"The top bucket holds {table[-1]['revenue_pct']}% of revenue. The best users all look the same")
    found = suggest(pay, a.buckets or len(edges))
    if found is None:
        advice = "Too few payers for this many buckets. Use fewer buckets"
    else:
        advice = {"lower_ends": [round(x, 2) for x in found[0]], "difference_between_payers_kept_pct": round(found[1], 1)}
        if found[1] < fit + 2:
            warnings.append("The suggestion is not clearly better than the current buckets. Keep them, or add buckets with --buckets")
    print(json.dumps({
        "users": installs, "payers": len(pay), "payer_rate_pct": round(100 * len(pay) / installs, 2), "revenue_in_window": round(total, 2),
        "current": {"buckets": len(edges), "difference_between_payers_kept_pct": round(fit, 1), "revenue_if_middle_values_are_used": round(est, 2),
                    "error_pct": pct(est - total, total), "table": table},
        "suggested": advice,
        "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
