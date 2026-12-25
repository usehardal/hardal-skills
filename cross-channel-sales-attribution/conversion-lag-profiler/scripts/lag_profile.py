#!/usr/bin/env python3
"""Show how long each channel takes from first contact or click to conversion. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from collections import defaultdict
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
    ap.add_argument("file", help="one row per conversion, or one per lead with an empty conversion date if it has not converted")
    ap.add_argument("--start", required=True, help="column with the click or first contact")
    ap.add_argument("--end", required=True, help="column with the conversion")
    ap.add_argument("--channel", required=True)
    ap.add_argument("--value")
    ap.add_argument("--windows", default="1,7,28,30,90", help="attribution windows in days")
    ap.add_argument("--observe-days", type=int, default=90, help="only starts at least this old count for the curve")
    ap.add_argument("--now", help="date of the export, YYYY-MM-DD; default: latest date in the file")
    ap.add_argument("--min-conversions", type=int, default=30)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    try:
        win = sorted({int(x) for x in a.windows.split(",")})
    except ValueError:
        ap.error("--windows must be whole numbers")
    if not win or win[0] < 1 or a.observe_days < 1:
        ap.error("windows and --observe-days must be above 0")
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.start, a.end, a.channel, a.value], a.file)
    val = numbers(rows, a.value, a.decimal) if a.value else [None] * len(rows)
    items, bad, back = [], 0, 0
    for r, v in zip(rows, val):
        s, e = parse_time(r[a.start], a.date_format), parse_time(r[a.end], a.date_format)
        if s is None or (e is None and clean(r[a.end])):
            bad += 1
        elif e and e < s and not (e.date() == s.date()):
            back += 1
        else:
            items.append((clean(r[a.channel]) or "(empty)", s, max(0.0, (e - s).total_seconds() / 86400) if e else None, v or 0.0, e))
    if not items:
        raise ValueError("no readable dates. Set --date-format")
    now = parse_time(a.now, None) if a.now else max(max(s, e or s) for _, s, _, _, e in items)
    if now is None:
        ap.error("--now must look like 2026-11-30")
    warnings = []
    if bad:
        warnings.append(f"{bad} rows without readable dates were left out")
    if back:
        warnings.append(f"{back} conversions happened before the first contact and were left out. The start date is probably overwritten or imported")
    old = [x for x in items if (now - x[1]).days >= a.observe_days]
    def line(part):
        # Conversions after the observation time are cut for everyone, so that old and new starts are compared fairly.
        d = sorted((x[2], x[3]) for x in part if x[2] is not None and x[2] <= a.observe_days)
        if not d:
            return {"starts": len(part), "conversions": 0}
        days, money = [x for x, _ in d], sum(v for _, v in d)
        q = lambda p: round(days[min(len(days) - 1, int(p * len(days)))], 1)
        w = [x for x in win if x <= a.observe_days]
        out = {"starts": len(part), "conversions": len(d), "median_days": round(statistics.median(days), 1), "90_pct_within_days": q(.9), "inside_window_pct": {f"{x} days": pct(sum(y <= x for y in days), len(days)) for x in w}, "small": len(d) < a.min_conversions}
        if money:
            out["value_inside_window_pct"] = {f"{x} days": pct(sum(v for y, v in d if y <= x), money) for x in w}
        return out
    if not old:
        raise ValueError(f"no start is at least {a.observe_days} days old. Use a longer export or a smaller --observe-days")
    ch = defaultdict(list)
    for x in old:
        ch[x[0]].append(x)
    out = {"observed_starts": len(old), "too_young_starts": len(items) - len(old), "observe_days": a.observe_days, "all": line(old),
           "channels": {c: line(p) for c, p in sorted(ch.items(), key=lambda y: -len(y[1]))[:20]}}
    curve = sorted(x[2] for x in old if x[2] is not None and x[2] <= a.observe_days)
    if curve:
        out["results_complete_after"] = {f"{d} days": pct(sum(y <= d for y in curve), len(curve)) for d in (1, 3, 7, 14, 21, 30, 45, 60) if d <= a.observe_days}
    longer = sum(1 for x in old if x[2] is not None and x[2] > a.observe_days)
    if longer:
        warnings.append(f"{longer} conversions took longer than {a.observe_days} days and are not in the curve. Set a larger --observe-days if the export is long enough")
    if all(x[2] is not None for x in items):
        warnings.append("The file has only converted people, so it shows speed but not the conversion rate")
    if curve and sum(y < 0.01 for y in curve) > 0.5 * len(curve):
        warnings.append("More than half convert at the same moment as the first contact. The start date may be the conversion itself")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
