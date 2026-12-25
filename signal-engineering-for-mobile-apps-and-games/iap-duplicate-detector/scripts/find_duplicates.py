#!/usr/bin/env python3
"""Find purchases that were counted twice in an MMP or analytics event export. Prints totals, never user IDs. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="raw events, one row per event")
    ap.add_argument("--time", required=True)
    ap.add_argument("--value", required=True)
    ap.add_argument("--user", required=True, help="device or user ID column")
    ap.add_argument("--id", help="transaction ID column")
    ap.add_argument("--event", help="event name column")
    ap.add_argument("--source", help="column that says SDK or server")
    ap.add_argument("--product")
    ap.add_argument("--by", default="", help="columns to split by, such as 'Platform,App Version'")
    ap.add_argument("--window", type=int, default=600, help="seconds in which two equal purchases are suspicious")
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if a.window < 1:
        ap.error("--window must be above 0")
    header, rows = read_table(a.file, a.delimiter)
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    need(header, [a.time, a.value, a.user, a.id, a.event, a.source, a.product, *by], a.file)
    warnings, items, bad = [], [], 0
    for r, v in zip(rows, numbers(rows, a.value, a.decimal)):
        t = parse_time(r[a.time], a.date_format)
        if v is None or v <= 0:
            continue
        if t is None:
            bad += 1
            continue
        g = lambda c: clean(r[c]) if c else ""
        items.append({"t": t, "v": v, "u": g(a.user), "id": g(a.id), "e": g(a.event), "s": g(a.source), "p": g(a.product), "r": r, "dup": None})
    if bad:
        warnings.append(f"{bad} purchases without a readable time were left out. Set --date-format if this is many")
    if not items:
        raise ValueError("no purchases with a positive value and a readable time")
    items.sort(key=lambda x: x["t"])

    pairs, names, reused = Counter(), Counter(), 0
    def mark(x, first, kind):
        x["dup"] = kind
        if a.source:
            pairs[" + ".join(sorted([first["s"] or "(empty)", x["s"] or "(empty)"]))] += 1
        if a.event:
            names[" + ".join(sorted([first["e"], x["e"]]))] += 1
    groups = defaultdict(list)
    for x in items:
        if x["id"]:
            groups[x["id"]].append(x)
    for g in groups.values():
        first = g[0]
        for x in g[1:]:
            if x["t"] - first["t"] <= timedelta(days=1):
                mark(x, first, "certain")
            else:
                reused += 1
                first = x
    if reused:
        warnings.append(f"{reused} purchases reuse an ID more than a day later. This looks like renewals sent with the original transaction ID, not duplicates. "
                        "Send each renewal with its own ID, or a duplicate filter may delete real revenue")
    near = defaultdict(list)
    for x in items:
        if x["dup"] or not x["u"]:
            continue
        key = (x["u"], x["v"], x["p"])
        prev = near[key][-1] if near[key] else None
        # Two different transaction IDs from one sender are two real purchases.
        if prev and (x["t"] - prev["t"]).total_seconds() <= a.window and not (x["id"] and prev["id"] and (not a.source or x["s"] == prev["s"])):
            mark(x, prev, "probable" if a.source and x["s"] != prev["s"] else "possible")
        else:
            near[key].append(x)
    total = sum(x["v"] for x in items)
    res = {k: {"events": sum(x["dup"] == k for x in items), "revenue": round(sum(x["v"] for x in items if x["dup"] == k), 2)} for k in ("certain", "probable", "possible")}
    sure = res["certain"]["revenue"] + res["probable"]["revenue"]
    out = {"purchases": len(items), "reported_revenue": round(total, 2), "duplicates": res,
           "revenue_too_high_by": round(sure, 2), "inflation_pct": pct(sure, total - sure),
           "without_transaction_id": sum(not x["id"] for x in items) if a.id else "no ID column given",
           "sender_pairs": dict(pairs.most_common(10)), "event_name_pairs": dict(names.most_common(10)), "by": {}}
    for c in by:
        g = defaultdict(lambda: [0, 0])
        for x in items:
            n = clean(x["r"][c]) or "(empty)"
            g[n][0] += 1
            g[n][1] += x["dup"] in ("certain", "probable")
        out["by"][c] = [{"group": n, "purchases": t, "duplicates": d, "pct": pct(d, t)} for n, (t, d) in sorted(g.items(), key=lambda y: -y[1][1])[:15]]
    if a.id and any(not x["id"] for x in items):
        warnings.append("Purchases without a transaction ID can only be compared by user, amount, and time")
    if not a.id:
        warnings.append("Without a transaction ID nothing is certain. Players do buy the same pack twice in a row")
    warnings.append("'possible' is not included in the total. Check samples by hand")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
