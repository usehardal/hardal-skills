#!/usr/bin/env python3
"""Measure how many leads reach each stage, how fast, and what they are worth. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from collections import Counter
from datetime import datetime, timedelta


def parse_date(text, fmt):
    text = (text or "").strip()
    if text.lower() in {"", "-", "null", "none", "n/a"}:
        return None
    try:
        d = datetime.strptime(text, fmt) if fmt else datetime.fromisoformat(re.sub(r" ?([+-]\d\d):?(\d\d)$", r"\1:\2", re.sub(r" ?(UTC|Z)$", "+00:00", text)))
    except ValueError:
        return "bad"
    return d.replace(tzinfo=None)


def numbers(rows, column, decimal):
    """Read a money column. Stops when the values do not fit the decimal sign, instead of misreading them."""
    texts = [(r[column] or "").strip() for r in rows]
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


def percentile(values, p):
    v = sorted(values)
    if v and p == .5:
        return round(statistics.median(v), 1)
    return round(v[min(len(v) - 1, int(p * len(v)))], 1) if v else None


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def read_table(path, delimiter):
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
    delimiter = delimiter or max(",;\t", key=first.count)
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
    return reader.fieldnames or [], list(reader)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--lead-date", required=True)
    ap.add_argument("--stages", required=True, help='in funnel order: "MQL=MQL date,SQL=SQL date,Won=Won date"')
    ap.add_argument("--value", help="deal value column; counted only for the last stage")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--date-format", help="for example %%d.%%m.%%Y")
    ap.add_argument("--delimiter", help="found automatically if left out")
    ap.add_argument("--as-of", help="export date, YYYY-MM-DD; default is the latest date in the file")
    ap.add_argument("--mature-days", type=int, default=90, help="leads younger than this are left out")
    a = ap.parse_args()

    stages = []
    for part in a.stages.split(","):
        k, sep, col = part.partition("=")
        if not sep or not k.strip() or not col.strip():
            sys.exit(f"Error: write --stages as Name=Column, got '{part}'")
        stages.append((k.strip(), col.strip()))
    try:
        header, rows = read_table(a.file, a.delimiter)
        as_of = datetime.fromisoformat(a.as_of) if a.as_of else None
    except (OSError, UnicodeDecodeError, csv.Error, ValueError) as e:
        sys.exit(f"Error: {e}")
    missing = [c for c in [a.lead_date, a.value, *[c for _, c in stages]] if c and c not in header]
    if missing:
        sys.exit(f"Error: columns not found: {missing}. Columns in the file: {header}")

    warnings, leads, bad, early, no_value = [], [], 0, 0, 0
    last = stages[-1][0]
    if a.value:
        try:
            amounts = numbers(rows, a.value, a.decimal)
        except ValueError as e:
            sys.exit(f"Error: {e}")
    for n, r in enumerate(rows):
        created = parse_date(r[a.lead_date], a.date_format)
        if created is None or created == "bad":
            bad += 1
            continue
        reached = {}
        for name, col in stages:
            d = parse_date(r[col], a.date_format)
            if d == "bad":
                bad += 1
            elif d is not None:
                if d.date() < created.date():
                    early += 1
                reached[name] = d
        value = None
        if a.value and last in reached:
            value = amounts[n]
            no_value += value is None
        leads.append((created, reached, value))
    if not leads:
        sys.exit("Error: no readable lead dates. Set --date-format")
    if bad:
        warnings.append(f"{bad} dates could not be read")
    if early:
        warnings.append(f"{early} stage dates are before the lead date; their delay is counted as 0")
    if no_value:
        warnings.append(f"{no_value} leads at '{last}' have no value and count as 0")

    as_of = as_of or max(max([c, *s.values()]) for c, s, _ in leads)
    mature = [x for x in leads if x[0] <= as_of - timedelta(days=a.mature_days)]
    if not mature:
        sys.exit(f"Error: no leads older than {a.mature_days} days. Use a longer export or a smaller --mature-days")
    first, end = min(x[0] for x in mature), max(x[0] for x in mature)
    months = max(((end - first).days + 1) / 30.44, 1)
    n = len(mature)
    won = sum(last in s for _, s, _ in mature)
    result = [{"stage": "Lead", "leads": n, "per_month": round(n / months, 1), "rate_pct": 100.0,
               "rate_to_last_stage_pct": pct(won, n)}]
    if a.value:
        result[0]["expected_value"] = round(sum(v or 0 for *_, v in mature) / n, 2)
    for i, (name, _) in enumerate(stages):
        here = [x for x in mature if name in x[1]]
        k = len(here)
        days = [max(0, (s[name] - c).total_seconds() / 86400) for c, s, _ in here]
        fast = sum(d <= 28 for d in days)
        row = {"stage": name, "leads": k, "per_month": round(k / months, 1), "rate_pct": pct(k, n),
               "median_days": percentile(days, .5), "p90_days": percentile(days, .9),
               "reached_within_28_days_pct_of_leads": pct(fast, n),
               "meta_1_to_40_pct_test": 1 <= 100 * fast / n <= 40,
               "rate_to_last_stage_pct": pct(sum(last in s for _, s, _ in here), k)}
        if a.value and k:
            row["expected_value"] = round(sum(v or 0 for *_, v in here) / k, 2)
        result.append(row)
        skipped = sum(name not in s and any(later in s for later, _ in stages[i + 1:]) for _, s, _ in mature)
        if skipped:
            warnings.append(f"{skipped} leads reached a later stage without a '{name}' date, so its rate is too low")
    values = [v for *_, v in mature if v]
    if len(values) >= 10 and len(set(values)) == 1:
        warnings.append("Every deal has the same value. Check that it is not a default")
    for name, _ in stages:
        lags = [(s[name].date() - c.date()).days for c, s, _ in mature if name in s]
        if len(lags) >= 10 and len(set(lags)) == 1 and lags[0] > 0:
            warnings.append(f"Every lead reached '{name}' after exactly {lags[0]} days. Dates may be filled in automatically")
    day, most = Counter(c.date() for c, *_ in leads).most_common(1)[0]
    if len(leads) >= 100 and most >= 10 and most > 5 * len(leads) / len({c.date() for c, *_ in leads}):
        warnings.append(f"{most} leads were created on {day}. This may be an import, not real lead dates")
    months_seen = sorted({c.year * 12 + c.month for c, *_ in leads})
    if months_seen[-1] - months_seen[0] + 1 > len(months_seen):
        warnings.append("Some months have no leads. The export may be incomplete")
    if won < 30:
        warnings.append(f"Only {won} leads reached '{last}'. Values and close rates are unstable")
    if n / months < 200:
        warnings.append("Fewer than 200 leads per month: below Meta's published guide for Conversion Leads")
    print(json.dumps({"as_of": as_of.date().isoformat(), "leads_in_file": len(leads), "mature_leads": n,
                      "lead_period": [first.date().isoformat(), end.date().isoformat()],
                      "stages": result, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
