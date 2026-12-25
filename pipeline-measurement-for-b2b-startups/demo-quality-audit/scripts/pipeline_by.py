#!/usr/bin/env python3
"""Follow leads from each source or campaign to pipeline and revenue. Prints totals only. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict
from datetime import datetime, timezone

AI = [("ChatGPT", r"chatgpt|openai"), ("Perplexity", r"perplexity"), ("Gemini", r"gemini|bard\.google"), ("Copilot", r"copilot"), ("Claude", r"claude|anthropic"), ("Other AI", r"deepseek|\bgrok\b|mistral|meta\.ai|\byou\.com|\bai[- _]?(assistants?|referrals?)\b")]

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
    ap.add_argument("file", help="one row per lead")
    ap.add_argument("--group", required=True, help="source or campaign column. With --ai: one or more columns, separated by commas")
    ap.add_argument("--stages", required=True, help="columns in order, such as 'Qualified date,Opportunity date,Won date'. A date or yes means reached")
    ap.add_argument("--amount", help="deal value column")
    ap.add_argument("--deal-id", help="deal ID, so that a deal with several leads is counted once")
    ap.add_argument("--created", help="lead creation date")
    ap.add_argument("--mature-days", type=int, default=0, help="leave out leads younger than this, because they had no time to move")
    ap.add_argument("--spend", help="CSV with spend per group")
    ap.add_argument("--spend-name", default="Campaign")
    ap.add_argument("--spend-value", default="Spend")
    ap.add_argument("--ai", action="store_true", help="group into AI assistants and everything else")
    ap.add_argument("--min-leads", type=int, default=30)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    stages = [s.strip() for s in a.stages.split(",") if s.strip()]
    cols = [c.strip() for c in a.group.split(",") if c.strip()] if a.ai else [a.group]
    if a.mature_days and not a.created:
        ap.error("--mature-days needs --created")
    header, rows = read_table(a.file, a.delimiter)
    need(header, [*cols, *stages, a.amount, a.deal_id, a.created], a.file)
    money = numbers(rows, a.amount, a.decimal) if a.amount else [None] * len(rows)
    warnings, young = [], 0
    if a.mature_days:
        when = [parse_time(r[a.created], a.date_format) for r in rows]
        if sum(w is None for w in when) > 0.1 * len(rows):
            raise ValueError("many dates could not be read. Set --date-format")
        newest = max(w for w in when if w)
        keep = [i for i, w in enumerate(when) if w and (newest - w).days >= a.mature_days]
        young = len(rows) - len(keep)
        rows, money = [rows[i] for i in keep], [money[i] for i in keep]
        if not rows:
            raise ValueError("no lead is old enough. Use a smaller --mature-days")
    def name(r):
        if a.ai:
            text = " ".join(clean(r[c]) for c in cols).lower()
            return next((n for n, p in AI if re.search(p, text)), "Not AI" if text.strip() else "Unknown")
        return clean(r[cols[0]]) or "Unknown"
    blank = lambda: {"leads": 0, "n": [0] * len(stages), "pipe": 0.0, "won": 0.0}
    g, total, deals, repeat, jump = defaultdict(blank), blank(), set(), 0, 0
    hits = [[reached(r[s]) for s in stages] for r in rows]
    depth = [max((i for i, x in enumerate(h) if x), default=-1) for h in hits]
    # A deal is as far as the furthest of its leads, whatever the order of the rows.
    furthest, worth = {}, {}
    if a.deal_id:
        for r, v, n in zip(rows, money, depth):
            d = clean(r[a.deal_id])
            furthest[d] = max(n, furthest.get(d, -1))
            worth[d] = worth.get(d) or v
    for r, v, hit, last in zip(rows, money, hits, depth):
        jump += last > 0 and not all(hit[:last])
        d = clean(r[a.deal_id]) if a.deal_id else ""
        first = not d or d not in deals
        if d:
            repeat += not first
            deals.add(d)
        for t in (g[name(r)], total):
            t["leads"] += 1
            for i in range(last + 1):
                t["n"][i] += 1
            v, stage = (worth[d], furthest[d]) if d else (v, last)
            if v and first and stage >= 0:
                t["pipe"] += v
                t["won"] += v if stage == len(stages) - 1 else 0
    spend = {}
    if a.spend:
        h, sr = read_table(a.spend, a.delimiter)
        need(h, [a.spend_name, a.spend_value], a.spend)
        for r, v in zip(sr, numbers(sr, a.spend_value, a.decimal)):
            k = clean(r[a.spend_name]).lower()
            spend[k] = spend.get(k, 0.0) + (v or 0.0)
        lost = sorted(set(spend) - {k.lower() for k in g} - {""})
        if lost:
            warnings.append(f"Spend without any lead under the same name: {lost[:10]}. Names differ, or the spend brought no lead")
    def line(k, t):
        o = {"group": k, "leads": t["leads"], "stages": {s: {"count": n, "pct_of_leads": pct(n, t["leads"]), "range_90": wilson(n, t["leads"])} for s, n in zip(stages, t["n"])}, "small": t["leads"] < a.min_leads}
        if a.amount:
            o["value_of_leads_with_a_stage"], o["won_value"] = round(t["pipe"], 2), round(t["won"], 2)
        s = spend.get(k.lower()) if k != "All" else sum(spend.values()) if spend else None
        if s:
            o["spend"], o["cost_per_lead"] = round(s, 2), round(s / t["leads"], 2)
            o["cost_per_stage"] = {x: round(s / n, 2) if n else None for x, n in zip(stages, t["n"])}
            if a.amount:
                o["won_value_per_spend"] = round(t["won"] / s, 2)
        return o
    unknown = g["Unknown"]["leads"] if "Unknown" in g else 0
    if unknown > 0.2 * total["leads"]:
        warnings.append(f"{pct(unknown, total['leads'])}% of leads have no source. Do not rank sources before this is lower")
    if jump:
        warnings.append(f"{jump} leads reached a later stage without an earlier one. Earlier stages were counted as reached")
    if repeat:
        warnings.append(f"{repeat} leads share a deal with an earlier row. The deal value is counted once, in the group of the first row, at the furthest stage any of its leads reached")
    if a.amount and not a.deal_id:
        warnings.append("No --deal-id: if two leads belong to one deal, its value is counted twice")
    if young:
        warnings.append(f"{young} leads younger than {a.mature_days} days were left out. Leave their spend out too")
    elif not a.mature_days:
        warnings.append("Young leads are included. Set --created and --mature-days, or recent campaigns look worse than they are")
    if total["n"][-1] < 30:
        warnings.append(f"Only {total['n'][-1]} leads reached '{stages[-1]}'. Compare sources on an earlier stage")
    print(json.dumps({"all": line("All", total), "groups": [line(k, t) for k, t in sorted(g.items(), key=lambda x: (-x[1]["won"], -x[1]["pipe"], -x[1]["leads"]))[:30]], "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
