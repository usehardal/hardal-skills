#!/usr/bin/env python3
"""Show which columns of a first-party table are full, fresh, and different enough to be an ad signal. Prints no personal data. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from statistics import NormalDist, variance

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


EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
PRIVATE = re.compile(r"name|mail|phone|telefon|tel|address|street|birth|dob|\bip\b|gender|health|relig", re.I)
UUID = re.compile(r"^[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$")


def by_chance(groups):
    """True if the largest gap between two group averages is within chance (99% level, corrected for the number of pairs)."""
    pairs = len(groups) * (len(groups) - 1) / 2
    limit = NormalDist().inv_cdf(1 - 0.01 / 2 / pairs)
    s = [(sum(x) / len(x), variance(x) / len(x)) for x in groups]
    (hi, vh), (lo, vl) = max(s), min(s)
    return hi - lo <= limit * (vh + vl) ** 0.5


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="one row per user, player, or customer")
    ap.add_argument("--id", help="ID column that other systems also use")
    ap.add_argument("--outcome", help="later value per user, such as revenue in 90 days")
    ap.add_argument("--now", help="date of the export, YYYY-MM-DD")
    ap.add_argument("--min-group", type=int, default=50)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.id, a.outcome], a.file)
    now = parse_time(a.now, None) if a.now else datetime.now()
    if now is None:
        ap.error("--now must look like 2026-11-30")
    n, warnings, columns = len(rows), [], []
    outcome = numbers(rows, a.outcome, a.decimal) if a.outcome else None
    mean = None
    if outcome:
        known = [v for v in outcome if v is not None]
        mean = sum(known) / len(known) if known else None
        if len(known) < 0.95 * n:
            warnings.append(f"{pct(n - len(known), n)}% of rows have no '{a.outcome}' and were left out of the comparison. If empty means no revenue, write 0 and run again: the result can turn around")
    for c in header:
        if not c or c == a.outcome:
            continue
        v = [clean(r[c]) for r in rows]
        full = [x for x in v if x]
        info = {"column": c, "filled_pct": pct(len(full), n)}
        columns.append(info)
        if not full:
            info["verdict"] = "empty"
            continue
        count = Counter(full)
        sample = full[:500]
        dates = [parse_time(x, a.date_format) for x in sample] if sum(x.isdigit() for x in sample) < len(sample) / 2 else []
        is_date = dates and sum(d is not None for d in dates) > 0.9 * len(dates)
        private = bool(PRIVATE.search(c)) or sum(bool(EMAIL.match(x)) for x in sample) > 0.3 * len(sample)
        numeric = sum(bool(re.fullmatch(r"-?[\d.,]+", x)) for x in sample) > 0.9 * len(sample)
        info["different_values"] = len(count)
        if c == a.id:
            info["verdict"] = "ID" if len(count) == len(full) else "ID, but some values repeat"
            continue
        if private:
            info["verdict"] = "personal data: only for matching, with permission"
            continue
        if is_date:
            last = max(d for d in (parse_time(x, a.date_format) for x in full) if d)
            info.update(kind="date", newest_is_days_old=(now - last).days)
        info["most_common_value_pct"] = pct(count.most_common(1)[0][1], len(full))
        if len(count) == 1 or info["most_common_value_pct"] >= 95:
            info["verdict"] = "hardly varies"
        elif info["filled_pct"] < 50:
            info["verdict"] = "mostly empty"
        elif is_date:
            info["verdict"] = "date: use for timing"
        elif not numeric and len(count) > 0.5 * len(full) and len(count) > 50:
            info["verdict"] = "looks like an ID or free text"
        else:
            info["verdict"] = "candidate"
        if mean and info["verdict"] == "candidate":
            g = defaultdict(list)
            if numeric and len(count) > 20:
                try:
                    nums = numbers(rows, c, a.decimal)
                except ValueError:
                    nums = None
                    info["note"] = "numbers do not fit --decimal"
                if nums:
                    order = sorted(x for x in nums if x is not None)
                    cut = [order[int(len(order) * q)] for q in (.25, .5, .75)]
                    for x, o in zip(nums, outcome):
                        if x is not None and o is not None:
                            g["quarter " + str(1 + sum(x >= k for k in cut))].append(o)
            elif len(count) <= 20:
                for x, o in zip(v, outcome):
                    if x and o is not None:
                        g[x].append(o)
            big = {k: sum(x) / len(x) for k, x in g.items() if len(x) >= a.min_group}
            if len(big) > 1:
                hi, lo = max(big, key=big.get), min(big, key=big.get)
                info["average_outcome"] = {"highest": [hi, round(big[hi], 2)], "lowest": [lo, round(big[lo], 2)], "all": round(mean, 2)}
                large = big[hi] - big[lo] >= 0.5 * abs(mean)
                info["verdict"] = "weak: outcome hardly differs" if not large else "unclear: the difference can be chance" if by_chance([x for k, x in g.items() if k in big]) else "strong candidate"
    if a.id:
        warnings.append("A full ID column does not prove that other systems use the same ID. Test the match with a second file")
    if a.outcome:
        warnings.append("A difference here is a link, not a cause. Columns filled after the outcome, such as total spend, look strong but come too late")
    if n < 1000:
        warnings.append("Fewer than 1,000 rows: differences can be chance")
    print(json.dumps({"rows": n, "columns": columns, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
