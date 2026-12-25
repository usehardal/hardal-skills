#!/usr/bin/env python3
"""Compare how often the app SDK and the backend saw the same events. Standard library only."""
import argparse, csv, io, json, sys
from collections import Counter, defaultdict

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


def load(path, eventc, countc, by, names, a):
    header, rows = read_table(path, a.delimiter)
    need(header, [eventc, countc, *by], path)
    out = Counter()
    for r in rows:
        e = clean(r[eventc])
        n = 1
        if countc:
            t = clean(r[countc]).replace(" ", "")
            if not t:
                continue
            if not t.isdigit():
                raise ValueError(f"{path}: count '{t}' is not a whole number. Remove thousands separators")
            n = int(t)
        out[(names.get(e.lower(), e), *(clean(r[c]).lower() or "(empty)" for c in by))] += n
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("sdk", help="events from the app SDK: one row per event, or counts")
    ap.add_argument("backend", help="the same facts in the backend")
    ap.add_argument("--sdk-event", required=True)
    ap.add_argument("--backend-event", required=True)
    ap.add_argument("--sdk-count")
    ap.add_argument("--backend-count")
    ap.add_argument("--map", default="", help='backend name to SDK name: "order_paid=purchase,user_created=sign_up"')
    ap.add_argument("--by", default="", help="columns with the same name in both files, such as 'platform,app_version'")
    ap.add_argument("--min-count", type=int, default=100)
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    names = {}
    for part in filter(None, (x.strip() for x in a.map.split(","))):
        k, sep, v = part.partition("=")
        if not sep:
            ap.error("--map needs backend=sdk pairs")
        names[k.strip().lower()] = v.strip()
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    s = load(a.sdk, a.sdk_event, a.sdk_count, by, {}, a)
    b = load(a.backend, a.backend_event, a.backend_count, by, names, a)
    def roll(c, pick):
        out = Counter()
        for k, n in c.items():
            out[pick(k)] += n
        return out
    se, be = roll(s, lambda k: k[0]), roll(b, lambda k: k[0])
    def verdict(x, y):
        if y < a.min_count:
            return "too few to judge"
        r = x / y
        return "agree" if 0.97 <= r <= 1.03 else "SDK misses events" if r < 1 else "SDK counts too many"
    events = []
    for e in sorted(set(se) & set(be), key=lambda e: -be[e]):
        row = {"event": e, "sdk": se[e], "backend": be[e], "sdk_pct_of_backend": pct(se[e], be[e]), "result": verdict(se[e], be[e]), "by": {}}
        for i, c in enumerate(by, 1):
            x, y = roll({k: n for k, n in s.items() if k[0] == e}, lambda k: k[i]), roll({k: n for k, n in b.items() if k[0] == e}, lambda k: k[i])
            groups = [{"group": g, "sdk": x[g], "backend": y[g], "sdk_pct_of_backend": pct(x[g], y[g])} for g in set(x) | set(y) if max(x[g], y[g]) >= a.min_count]
            row["by"][c] = sorted(groups, key=lambda g: -abs((g["sdk_pct_of_backend"] if g["sdk_pct_of_backend"] is not None else 999) - 100))[:10]
        events.append(row)
    print(json.dumps({"in_both": events, "only_in_sdk": sorted(set(se) - set(be)), "only_in_backend": sorted(set(be) - set(se)),
                      "warnings": ["Equal totals can hide errors that cancel out. For purchases, compare transaction IDs too",
                                   "Use the same days and time zone on both sides, and leave out test users"]}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
