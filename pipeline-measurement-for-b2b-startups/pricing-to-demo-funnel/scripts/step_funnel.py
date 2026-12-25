#!/usr/bin/env python3
"""Build an ordered funnel from event rows and show where visitors stop. Prints totals only. Standard library only."""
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
    ap.add_argument("file", help="one row per event: visitor or session ID, event, time")
    ap.add_argument("--visitor", required=True)
    ap.add_argument("--event", required=True, help="column with the event name or page path")
    ap.add_argument("--time", required=True)
    ap.add_argument("--steps", required=True, help="steps in order. '|' joins names, '*' at the end matches a beginning: '/pricing*,demo_click,form_start,form_submit|booking'")
    ap.add_argument("--window-days", type=float, default=30)
    ap.add_argument("--by", help="column to split by, such as device. The value of the first step counts")
    ap.add_argument("--min-visitors", type=int, default=50)
    ap.add_argument("--date-format")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    steps = [[n.strip().lower() for n in s.split("|") if n.strip()] for s in a.steps.split(",") if s.strip()]
    if len(steps) < 2:
        ap.error("--steps needs at least two steps")
    title = [" or ".join(s) for s in steps]
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.visitor, a.event, a.time, a.by], a.file)
    def is_step(e, s):
        return any(e.startswith(n[:-1]) if n.endswith("*") else e == n for n in s)
    people, bad, noid, seen = defaultdict(list), 0, 0, [0] * len(steps)
    for no, r in enumerate(rows):
        e = clean(r[a.event]).lower()
        hit = [i for i, s in enumerate(steps) if is_step(e, s)]
        if not hit:
            continue
        v, t = clean(r[a.visitor]), parse_time(r[a.time], a.date_format)
        if not v:
            noid += 1
        elif t is None:
            bad += 1
        else:
            for i in hit:
                seen[i] += 1
            people[v].append((t, no, hit, clean(r[a.by]) or "(empty)" if a.by else ""))
    miss = [title[i] for i, n in enumerate(seen) if not n]
    if miss:
        raise ValueError(f"no events for: {miss}. Check the names, or the step is not tracked")
    reach, group, gaps, skipped, no_start = [0] * len(steps), defaultdict(lambda: [0] * len(steps)), [[] for _ in steps], 0, 0
    lim = timedelta(days=a.window_days)
    for ev in people.values():
        ev.sort(key=lambda x: (x[0], x[1]))
        starts = [(t, g) for t, _, h, g in ev if 0 in h]
        if not starts:
            no_start += any(len(steps) - 1 in h for _, _, h, _ in ev)
            continue
        best = [starts[0]]
        # Every start is tried, so an early visit without a result does not hide a later one.
        for t0, g in starts:
            chain, now, used = [(t0, g)], t0, {next(n for t, n, h, _ in ev if t == t0 and 0 in h)}
            for i in range(1, len(steps)):
                nxt = next(((t, n) for t, n, h, _ in ev if i in h and t >= now and n not in used and t - t0 <= lim), None)
                if not nxt:
                    break
                now = nxt[0]
                used.add(nxt[1])
                chain.append((now, g))
            if len(chain) > len(best):
                best = chain
        for i in range(len(best)):
            reach[i] += 1
            group[best[0][1]][i] += 1
            if i:
                gaps[i].append((best[i][0] - best[i - 1][0]).total_seconds() / 60)
        if len(best) < len(steps) and any(len(steps) - 1 in h and best[0][0] <= t <= best[0][0] + lim for t, _, h, _ in ev):
            skipped += 1
    if not reach[0]:
        raise ValueError("no visitor has the first step")
    def table(n):
        return [{"step": s, "visitors": x, "pct_of_start": pct(x, n[0]), "pct_of_step_before": pct(x, n[i - 1]) if i else None, "range_90": wilson(x, n[i - 1]) if i and n[i - 1] else None, "lost": n[i - 1] - x if i else 0,
                 **({"median_minutes": round(statistics.median(gaps[i]), 1)} if i and n is reach and gaps[i] else {})} for i, (s, x) in enumerate(zip(title, n))]
    out = {"funnel": table(reach)}
    k = max(range(1, len(steps)), key=lambda i: reach[i - 1] - reach[i])
    out["largest_loss"] = {"from": title[k - 1], "to": title[k], "visitors": reach[k - 1] - reach[k]}
    warnings = []
    if a.by:
        out["by"] = {g: table(n) for g, n in sorted(group.items(), key=lambda x: -x[1][0]) if n[0] >= a.min_visitors}
        rest = sum(n[0] < a.min_visitors for n in group.values())
        if rest:
            warnings.append(f"{rest} small groups are not shown")
    if skipped:
        warnings.append(f"{skipped} visitors finished without all steps in order. A step is optional, not tracked, or a person used another way")
    if no_start:
        warnings.append(f"{no_start} visitors finished without the first step. They are not in the funnel")
    if any(x > 1.02 * y for x, y in zip(seen[1:], seen)):
        warnings.append("A later step has more events than an earlier one. The earlier step is probably not tracked everywhere")
    if noid or bad:
        warnings.append(f"Left out: {noid} events without visitor ID, {bad} without a readable time")
    warnings.append("A person who changes device or refuses cookies looks like a new visitor, so real losses are smaller")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
