#!/usr/bin/env python3
"""Split regions for a geo test and estimate the smallest effect it can detect. Standard library only."""
import argparse, csv, io, json, math, random, re, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from statistics import NormalDist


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


def number(text, decimal):
    s = re.sub(r"[^\d.,-]", "", text or "")
    if not s:
        return 0.0
    if re.search(r",\d{1,2}$" if decimal == "." else r"\.\d{1,2}$", s):
        raise ValueError(f"'{text}' does not fit --decimal '{decimal}'. Use --decimal '{',' if decimal == '.' else '.'}'")
    return float(s.replace(".", "").replace(",", ".") if decimal == "," else s.replace(",", ""))


def check_thousands(values, decimal):
    """Stop when every separator looks like a thousands mark, because 12.345 would be read as 12."""
    mark = "." if decimal == "." else ","
    seen = [v.strip() for v in values if v and mark in v]
    if seen and all(re.search(re.escape(mark) + r"\d{3}\D*$", v) for v in seen):
        raise ValueError(f"values such as '{seen[0]}' look like thousands, not decimals. Use --decimal '{',' if decimal == '.' else '.'}'")


def draw(blocks, rng):
    test = {rng.choice(b) for b in blocks}
    return test, {r for b in blocks for r in b} - test


def placebo(weekly, test, control, pre, length):
    """Effects measured on past weeks where nothing happened, as log ratios."""
    weeks = len(next(iter(weekly.values())))
    t = [sum(weekly[r][w] for r in test) for w in range(weeks)]
    c = [sum(weekly[r][w] for r in control) for w in range(weeks)]
    out = []
    for s in range(pre, weeks - length + 1):
        a, b, d, e = sum(t[s:s + length]), sum(t[s - pre:s]), sum(c[s:s + length]), sum(c[s - pre:s])
        if min(a, b, d, e) > 0:
            out.append(math.log(a / b) - math.log(d / e))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--date", required=True)
    ap.add_argument("--region", required=True)
    ap.add_argument("--metric", required=True, help="revenue, orders, or new customers per region")
    ap.add_argument("--block-size", type=int, default=2, help="one region in each block goes into the test group")
    ap.add_argument("--expected-iroas", type=float, help="metric units per unit of extra spend, for example 3")
    ap.add_argument("--exclude", default="", help="regions to leave out, separated by commas")
    ap.add_argument("--pre-weeks", type=int, default=8)
    ap.add_argument("--max-weeks", type=int, default=8)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if a.block_size < 2 or a.pre_weeks < 2 or a.max_weeks < 2 or (a.expected_iroas is not None and a.expected_iroas <= 0):
        ap.error("block size, pre weeks, and max weeks must be at least 2; expected iROAS above 0")

    header, rows = read_table(a.file, a.delimiter)
    missing = [c for c in (a.date, a.region, a.metric) if c not in header]
    if missing:
        raise ValueError(f"columns not found: {missing}. Columns in the file: {header}")
    check_thousands([r[a.metric] for r in rows], a.decimal)
    skip = {x.strip().lower() for x in a.exclude.split(",") if x.strip()}
    data, days, seen, bad, found = defaultdict(float), defaultdict(set), Counter(), 0, set()
    for r in rows:
        text = (r[a.date] or "").strip()
        try:
            d = (datetime.strptime(text, a.date_format) if a.date_format else datetime.fromisoformat(re.sub(r" ?([+-]\d\d):?(\d\d)$", r"\1:\2", re.sub(r" ?(UTC|Z)$", "+00:00", text)))).date()
        except ValueError:
            bad += 1
            continue
        region = (r[a.region] or "").strip()
        if not region:
            bad += 1
            continue
        if region.lower() in skip:
            found.add(region.lower())
            continue
        monday = d - timedelta(days=d.weekday())
        data[region, monday] += number(r[a.metric], a.decimal)
        days[monday].add(d)
        seen[region] += 1
    if not data:
        raise ValueError("no readable rows. Set --date-format")
    warnings = []
    if bad:
        warnings.append(f"{bad} rows without a readable date or region were left out")
    if skip - found:
        warnings.append(f"Regions to exclude were not found: {sorted(skip - found)}")

    first, last = min(days), max(days)
    usual = Counter(len(v) for v in days.values()).most_common(1)[0][0]
    if len(days[first]) < usual:
        first += timedelta(days=7)
    if len(days[last]) < usual:
        last -= timedelta(days=7)
    weeks = []
    while first <= last:
        weeks.append(first)
        first += timedelta(days=7)
    gaps = [w for w in weeks if w not in days]
    if gaps:
        warnings.append(f"{len(gaps)} weeks have no data at all and count as zero")
    if len(weeks) < a.pre_weeks + 2 + 5:
        raise ValueError(f"only {len(weeks)} full weeks. At least {a.pre_weeks + 7} are needed, better 52")
    weekly = {r: [data.get((r, w), 0.0) for w in weeks] for r in seen}
    sparse = [r for r, v in weekly.items() if sum(x > 0 for x in v) < 0.9 * len(weeks)]
    if sparse:
        warnings.append(f"{len(sparse)} regions have no sales in more than 10% of weeks. They were left out: {sorted(sparse)[:10]}")
        weekly = {r: v for r, v in weekly.items() if r not in sparse}
    order = sorted(weekly, key=lambda r: (-sum(weekly[r]), r))
    extra = len(order) % a.block_size
    unused = order[len(order) - extra:] if extra else []
    order = order[:len(order) - extra] if extra else order
    blocks = [order[i:i + a.block_size] for i in range(0, len(order), a.block_size)]
    if len(blocks) < 3:
        raise ValueError(f"only {len(weekly)} usable regions. At least {3 * a.block_size} are needed for this block size")
    if len(blocks) < 4 or len(order) < 8:
        warnings.append("Very few regions. The result will depend on single regions")
    total = sum(sum(weekly[r]) for r in order)
    if sum(weekly[order[0]]) > 0.25 * total:
        warnings.append(f"'{order[0]}' has more than 25% of sales. Consider leaving it out of the split")

    rng = random.Random(a.seed)
    test, control = draw(blocks, rng)
    others = [draw(blocks, rng) for _ in range(200)]
    z = NormalDist().inv_cdf(0.95) + NormalDist().inv_cdf(0.80)
    recent = min(8, len(weeks))
    base = sum(sum(weekly[r][-recent:]) for r in test) / recent
    table = []
    for length in range(2, a.max_weeks + 1):
        windows = len(weeks) - a.pre_weeks - length + 1
        if windows < 5:
            break
        effects = [x for t, c in others for x in placebo(weekly, t, c, a.pre_weeks, length)]
        if len(effects) < 2:
            continue
        # Placebo effects are centred on zero by design, because test and control are drawn at random.
        sd = math.sqrt(statistics.fmean(x * x for x in effects))
        mde = math.exp(z * sd) - 1
        row = {"weeks": length, "smallest_detectable_effect_pct": round(100 * mde, 1),
               "extra_sales_needed": round(mde * base * length, 2)}
        if a.expected_iroas:
            row["extra_spend_needed"] = round(mde * base * length / a.expected_iroas, 2)
            row["extra_spend_needed_per_week"] = round(mde * base / a.expected_iroas, 2)
        table.append(row)
    if len(weeks) < 26:
        warnings.append("Less than half a year of history. Season effects are not visible")
    if not a.expected_iroas:
        warnings.append("No --expected-iroas given, so the budget was not calculated")
    warnings.append("For a pause test, 'extra_sales_needed' is the sales drop that must happen to be noticed")
    share = lambda g: round(100 * sum(sum(weekly[r]) for r in g) / total, 1)
    print(json.dumps({"full_weeks": len(weeks), "regions_used": len(order), "regions_left_over": unused,
                      "test_regions": sorted(test), "control_regions": sorted(control),
                      "test_share_of_sales_pct": share(test), "test_sales_per_week": round(base, 2),
                      "durations": table, "assumes": "90% confidence, 80% power, random split within blocks of similar size",
                      "seed": a.seed, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
