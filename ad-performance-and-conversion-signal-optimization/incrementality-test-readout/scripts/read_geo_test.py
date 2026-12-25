#!/usr/bin/env python3
"""Read a finished geo test: extra sales, range, and incremental ROAS. Standard library only."""
import argparse, csv, io, json, math, random, re, statistics, sys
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
    ap.add_argument("file", help="sales per day or week and region, from before the test until after it")
    ap.add_argument("--date", required=True)
    ap.add_argument("--region", required=True)
    ap.add_argument("--metric", required=True)
    ap.add_argument("--test-regions", required=True, help="separated by commas")
    ap.add_argument("--control-regions", help="default: all other regions")
    ap.add_argument("--start", required=True, help="first day of the test")
    ap.add_argument("--end", required=True, help="last day of the test")
    ap.add_argument("--cooldown-days", type=int, default=0, help="days after the end that still count as effect")
    ap.add_argument("--extra-spend", type=float, help="extra spend in the test regions; negative for a pause test")
    ap.add_argument("--break-even-roas", type=float)
    ap.add_argument("--pre-weeks", type=int, default=8)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    start, end = parse_time(a.start, None), parse_time(a.end, None)
    if not start or not end or end < start or a.cooldown_days < 0 or a.pre_weeks < 2:
        ap.error("--start and --end must look like 2026-10-05, with the end after the start")
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.date, a.region, a.metric], a.file)
    data, days, bad = defaultdict(float), set(), 0
    for r, v in zip(rows, numbers(rows, a.metric, a.decimal)):
        t, g = parse_time(r[a.date], a.date_format), clean(r[a.region]).lower()
        if t is None or not g:
            bad += 1
            continue
        days.add(t.date())
        data[g, t.date()] += v or 0.0
    if not data:
        raise ValueError("no readable rows. Set --date-format")
    regions = {g for g, _ in data}
    names = lambda s: {x.strip().lower() for x in s.split(",") if x.strip()}
    test = names(a.test_regions)
    control = names(a.control_regions) if a.control_regions else regions - test
    if (test | control) - regions:
        raise ValueError(f"regions not in the file: {sorted((test | control) - regions)}")
    if test & control or not test or not control:
        raise ValueError("test and control regions must be filled and different")
    # Periods are counted in steps of the data: days, or weeks if the file is weekly.
    order = sorted(days)
    step = min((y - x).days for x, y in zip(order, order[1:])) if len(order) > 1 else 1
    last = end.date() + timedelta(days=a.cooldown_days)
    inside = [d for d in order if start.date() <= d <= last]
    before = [d for d in order if d < start.date()]
    pre = a.pre_weeks * 7 // step
    if len(inside) < 1 or len(before) < pre:
        raise ValueError(f"the file needs data from the test and at least {a.pre_weeks} weeks before it")
    warnings = [f"{bad} rows without a readable date or region were left out"] if bad else []
    n = len(inside)
    if inside[-1] < last - timedelta(days=step):
        warnings.append("The data ends before the planned end")
    def table(g):
        return {d: sum(data.get((r, d), 0.0) for r in g) for d in order}
    T, C = table(test), table(control)
    def effect(T, C, i):
        w, p = order[i:i + n], order[i - pre:i]
        s = [sum(x[d] for d in q) for x, q in ((T, w), (T, p), (C, w), (C, p))]
        return math.log(s[0] / s[1]) - math.log(s[2] / s[3]) if min(s) > 0 else None
    at = order.index(inside[0])
    e = effect(T, C, at)
    if e is None:
        raise ValueError("test or control has no sales in one of the periods")
    gap = max(1, 7 // step)
    # Placebo 1: the same regions in earlier periods where nothing happened.
    old = [x for x in (effect(T, C, i) for i in range(pre, at - n + 1, gap)) if x is not None]
    # Placebo 2: control regions split at random during the test itself.
    rng, pool, mixed = random.Random(1), sorted(control), []
    if len(pool) >= 6:
        k = max(1, round(len(pool) * len(test) / len(test | control)))
        for _ in range(300):
            f = set(rng.sample(pool, k))
            x = effect(table(f), table(set(pool) - f), at)
            if x is not None:
                mixed.append(x)
    sd = [math.sqrt(statistics.fmean(x * x for x in p)) for p in (old, mixed) if len(p) >= 5]
    if not sd:
        raise ValueError("too little history and too few control regions to judge chance. Add earlier weeks")
    noise = max(sd)
    if len(old) < 5:
        warnings.append("Too few earlier periods. The range comes from the control regions only")
    warn_mean = statistics.fmean(old) if len(old) >= 5 else 0
    if abs(warn_mean) > noise * 0.7 and len(old) >= 5:
        warnings.append("Test and control already moved apart before the test. The result may show an old trend")
    actual = sum(T[d] for d in inside)
    lo, hi = e - 1.645 * noise, e + 1.645 * noise
    extra = lambda x: actual - actual / math.exp(x)
    out = {"test_regions": len(test), "control_regions": len(control), "periods": {"length": n, "step_days": step, "before": pre}, "sales_in_test_regions": round(actual, 2),
           "lift_pct": round(100 * (math.exp(e) - 1), 1), "lift_range_pct": [round(100 * (math.exp(x) - 1), 1) for x in (lo, hi)], "extra_sales": round(extra(e), 2), "extra_sales_range": [round(extra(lo), 2), round(extra(hi), 2)],
           "confidence": "about 90%", "result": "clear increase" if lo > 0 else "clear decrease" if hi < 0 else "not clear", "noise_checks": {"earlier_periods": len(old), "control_splits": len(mixed)}}
    if a.extra_spend:
        r = sorted((extra(x) / a.extra_spend for x in (lo, hi)))
        out["iroas"], out["iroas_range"] = round(extra(e) / a.extra_spend, 2), [round(x, 2) for x in r]
        if a.break_even_roas:
            out["against_break_even"] = "above" if r[0] > a.break_even_roas else "below" if r[1] < a.break_even_roas else "not decided"
    if len(control) < 4:
        warnings.append("Very few control regions. One local event can explain the result")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
