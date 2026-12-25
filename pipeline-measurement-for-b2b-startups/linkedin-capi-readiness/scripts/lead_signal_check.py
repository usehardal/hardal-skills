#!/usr/bin/env python3
"""Check which lead or trial stage is frequent, fast, and matchable enough to send to an ad platform, and how much of it already arrives. Prints totals only. Standard library only."""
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

NOT = {"no", "false", "0", "n", "not set", "(not set)", "nein", "non", "nej", "nee", "não", "nao", "hayır", "hayir", "falsch", "faux", "falso"}


def reached(v):
    """A stage counts as reached if the cell holds a date, a yes, or a number above 0."""
    v = clean(v)
    return bool(v) and v.lower() not in NOT


def wilson(k, n, z=1.645):
    """90% range for a share, usable for small groups."""
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    m, h = (p + z * z / 2 / n) / d, z * ((p * (1 - p) + z * z / 4 / n) / n) ** 0.5 / d
    return [round(100 * max(0, m - h), 1), round(100 * min(1, m + h), 1)]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="one row per lead or sign-up from this platform's ads, with a date per stage")
    ap.add_argument("--created", required=True, help="date of the lead or sign-up")
    ap.add_argument("--stages", required=True, help="date columns in order, such as 'Qualified date,Opportunity date,Won date'")
    ap.add_argument("--ids", default="", help="match columns, such as 'Email,li_fat_id,gclid'. Yes and no work too")
    ap.add_argument("--max-days", type=float, required=True, help="oldest event the platform accepts, counted from the event")
    ap.add_argument("--delay-days", type=float, default=1, help="days between the event and your upload")
    ap.add_argument("--click-days", type=float, help="longest time after the click that the platform still counts")
    ap.add_argument("--min-per-month", type=float, help="volume the platform asks for or that you aim for")
    ap.add_argument("--mature-days", type=int, default=90)
    ap.add_argument("--lead-id", help="ID column, needed for --sent")
    ap.add_argument("--sent", help="CSV with events the platform received: ID and stage")
    ap.add_argument("--sent-id")
    ap.add_argument("--sent-stage")
    ap.add_argument("--stage-names", default="", help="names in the sent file in the same order as --stages")
    ap.add_argument("--date-format")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    stages, ids, names = ([x.strip() for x in s.split(",") if x.strip()] for s in (a.stages, a.ids, a.stage_names))
    if a.sent and not (a.lead_id and a.sent_id and a.sent_stage and len(names) == len(stages)):
        ap.error("--sent needs --lead-id, --sent-id, --sent-stage, and one --stage-names entry per stage")
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.created, *stages, *ids, a.lead_id], a.file)
    start = [parse_time(r[a.created], a.date_format) for r in rows]
    if sum(s is None for s in start) > 0.1 * len(rows):
        raise ValueError("many dates could not be read. Set --date-format")
    data = [(r, s) for r, s in zip(rows, start) if s]
    first, last = min(s for _, s in data), max(s for _, s in data)
    warnings, unread = [], 0
    sent = None
    if a.sent:
        h, sr = read_table(a.sent, a.delimiter)
        need(h, [a.sent_id, a.sent_stage], a.sent)
        sent = {(clean(r[a.sent_id]).lower(), clean(r[a.sent_stage]).lower()) for r in sr}
    old = [(r, s) for r, s in data if (last - s).days >= a.mature_days]
    if not old:
        raise ValueError(f"no lead is at least {a.mature_days} days old. Use a longer export or a smaller --mature-days")
    months = max(1.0, ((max(s for _, s in old) - first).days + 1) / 30.4)
    # Only leads with enough time behind them are used. Their number per month shows normal volume.
    def line(name, n, days, part, i):
        o = {"stage": name, "count": n, "per_month": round(n / months, 1), "pct_of_leads": pct(n, len(old))}
        if days:
            d = sorted(days)
            o["median_days_after_lead"], o["slowest_10_pct_above_days"] = round(statistics.median(d), 1), round(d[min(len(d) - 1, int(.9 * len(d)))], 1)
            if a.click_days:
                o["within_click_days_pct"] = pct(sum(x + a.delay_days <= a.click_days for x in d), len(d))
        if ids:
            fill = {c: pct(sum(reached(r[c]) for r in part), len(part)) for c in ids}
            o["id_filled_pct"], o["any_id_pct"] = fill, pct(sum(any(reached(r[c]) for c in ids) for r in part), len(part))
        if a.min_per_month:
            o["enough_volume"] = o["per_month"] >= a.min_per_month
        if sent is not None and i is not None:
            want = {(clean(r[a.lead_id]).lower(), names[i].lower()) for r in part if clean(r[a.lead_id])}
            o["already_sent_pct"] = pct(len(want & sent), len(want))
        return o
    out = [line("(lead)", len(old), None, [r for r, _ in old], None)]
    before = 0
    for i, c in enumerate(stages):
        part, days = [], []
        for r, s in old:
            t = parse_time(r[c], a.date_format)
            if t is None:
                unread += bool(clean(r[c]))
                continue
            part.append(r)
            d = (t - s).total_seconds() / 86400
            before += d < -1
            days.append(max(0.0, d))
        out.append(line(c, len(part), days, part, i) if part else {"stage": c, "count": 0})
    if a.delay_days > a.max_days:
        warnings.append("Uploads run too late: events are older than the platform accepts")
    if unread:
        warnings.append(f"{unread} stage values are not readable dates. Set --date-format")
    if before:
        warnings.append(f"{before} stage dates lie before the lead date. Records were probably imported or merged")
    fit = [o["stage"] for o in out[1:] if o["count"] and o.get("enough_volume", True) and o.get("any_id_pct", 100) >= 50 and o.get("within_click_days_pct", 100) >= 80]
    if a.min_per_month and not any(o.get("enough_volume") for o in out[1:]):
        warnings.append("No stage reaches the wanted volume. Use an earlier stage, join campaigns, or send for reporting only")
    warnings.append("A filled ID is not a match. The platform's own match rate decides")
    print(json.dumps({"leads_used": len(old), "months": round(months, 1), "stages": out, "deepest_usable_stage": fit[-1] if fit else None, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
