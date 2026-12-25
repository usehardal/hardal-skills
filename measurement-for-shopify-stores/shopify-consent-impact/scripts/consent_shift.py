#!/usr/bin/env python3
"""Split a fall in tracked revenue into real business change and measurement change around a banner change. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from datetime import datetime, timezone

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
    ap.add_argument("file", help="one row per day (and country, if used) with shop revenue and tracked revenue")
    ap.add_argument("--date", default="date")
    ap.add_argument("--shop", required=True, help="real revenue or orders from Shopify")
    ap.add_argument("--tracked", required=True, help="the same measure in GA4 or an ad platform")
    ap.add_argument("--change", required=True, help="day of the banner change, YYYY-MM-DD")
    ap.add_argument("--accepted", help="visitors who accepted")
    ap.add_argument("--shown", help="visitors who saw the banner")
    ap.add_argument("--by", help="column to split by, such as country")
    ap.add_argument("--days", type=int, default=28, help="days compared before and after")
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if bool(a.accepted) != bool(a.shown):
        ap.error("--accepted and --shown belong together")
    if a.days < 7:
        ap.error("--days must be at least 7")
    change = parse_time(a.change, None)
    if change is None:
        ap.error("--change must look like 2026-11-01")
    header, rows = read_table(a.file, a.delimiter)
    cols = {k: v for k, v in (("shop", a.shop), ("tracked", a.tracked), ("yes", a.accepted), ("shown", a.shown)) if v}
    need(header, [a.date, a.by, *cols.values()], a.file)
    num = {k: numbers(rows, c, a.decimal) for k, c in cols.items()}
    data, warnings = [], []
    for i, r in enumerate(rows):
        t = parse_time(r[a.date], a.date_format)
        if t:
            data.append({"d": (t.date() - change.date()).days, "g": clean(r[a.by]) if a.by else "", **{k: v[i] or 0.0 for k, v in num.items()}})
    if not data:
        raise ValueError("no readable dates. Set --date-format")
    def one(part):
        # The day of the change is mixed and stays out.
        b, c = [x for x in part if -a.days <= x["d"] < 0], [x for x in part if 0 < x["d"] <= a.days]
        nb, nc = len({x["d"] for x in b}), len({x["d"] for x in c})
        if nb < 7 or nc < 7:
            return None
        s = lambda p, k, n: sum(x[k] for x in p) / n
        S0, S1, T0, T1 = s(b, "shop", nb), s(c, "shop", nc), s(b, "tracked", nb), s(c, "tracked", nc)
        if not S0 or not S1:
            return None
        r0, r1 = T0 / S0, T1 / S1
        out = {"days_before": nb, "days_after": nc, "shop_per_day": [round(S0, 2), round(S1, 2)], "shop_change_pct": pct(S1 - S0, S0),
               "tracked_per_day": [round(T0, 2), round(T1, 2)], "tracked_change_pct": pct(T1 - T0, T0), "tracked_share_pct": [round(100 * r0, 1), round(100 * r1, 1)],
               "change_per_day": {"total": round(T1 - T0, 2), "from_real_sales": round((S1 - S0) * (r0 + r1) / 2, 2), "from_measurement": round((r1 - r0) * (S0 + S1) / 2, 2)}}
        if a.shown:
            y0, y1 = sum(x["yes"] for x in b) / (sum(x["shown"] for x in b) or 1), sum(x["yes"] for x in c) / (sum(x["shown"] for x in c) or 1)
            out["accept_rate_pct"] = [round(100 * y0, 1), round(100 * y1, 1)]
            if y0 and r0:
                out["tracked_share_moved_like_accept_rate"] = abs(r1 / r0 - y1 / y0) < 0.1
        daily = {}
        for x in b:
            e = daily.setdefault(x["d"], [0.0, 0.0])
            e[0] += x["shop"]
            e[1] += x["tracked"]
        shares = [t / s for s, t in daily.values() if s]
        if len(shares) > 2:
            noise = 2 * statistics.stdev(shares) * (1 / nb + 1 / nc) ** .5
            out["share_change_larger_than_daily_noise"] = abs(r1 - r0) > noise
        return out
    whole = one(data)
    if whole is None:
        raise ValueError("at least 7 days with sales are needed before and after the change")
    if whole["days_before"] % 7 or whole["days_after"] % 7:
        warnings.append("The periods are not full weeks. Weekdays may distort the result")
    if whole["tracked_share_pct"][0] > 100:
        warnings.append("More was tracked than sold before the change. There were duplicates or different definitions, so part of the fall may be a correction")
    out = {"all": whole}
    if a.by:
        out["by"] = {g: one([x for x in data if x["g"] == g]) for g in sorted({x["g"] for x in data})}
    warnings.append("Real sales can change because of season or campaigns. Tags, apps, or themes changed on the same day look the same as a banner effect")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
