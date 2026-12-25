#!/usr/bin/env python3
"""Count which server events were accepted, rejected, retried, late, or never sent. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("log", help="one row per send attempt")
    ap.add_argument("--platform", required=True)
    ap.add_argument("--id", required=True, help="event or order ID that stays the same on retries")
    ap.add_argument("--status", required=True, help="HTTP code or a word such as success")
    ap.add_argument("--event", help="event name column")
    ap.add_argument("--error", help="error text or code. A 200 with an error counts as rejected")
    ap.add_argument("--sent-at")
    ap.add_argument("--event-time")
    ap.add_argument("--late-hours", type=float, default=24)
    ap.add_argument("--expected", help="CSV with all events that should have been sent")
    ap.add_argument("--expected-id")
    ap.add_argument("--date-format")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if bool(a.expected) != bool(a.expected_id):
        ap.error("--expected and --expected-id belong together")
    if bool(a.sent_at) != bool(a.event_time):
        ap.error("--sent-at and --event-time belong together")
    header, rows = read_table(a.log, a.delimiter)
    need(header, [a.platform, a.id, a.status, a.event, a.error, a.sent_at, a.event_time], a.log)
    g, noid, bad, warnings = defaultdict(list), Counter(), 0, []
    for r in rows:
        p, i = clean(r[a.platform]) or "(empty)", clean(r[a.id])
        if not i:
            noid[p] += 1
            continue
        s = clean(r[a.status]).lower()
        err = clean(r[a.error]) if a.error else ""
        if err in ("0", "[]", "{}"):
            err = ""
        ok = (bool(re.fullmatch(r"2\d\d(\.0)?", s)) or s in ("success", "ok", "accepted", "delivered", "sent")) and not err
        t0, t1 = (parse_time(r[a.event_time], a.date_format), parse_time(r[a.sent_at], a.date_format)) if a.sent_at else (None, None)
        bad += bool(a.sent_at and (t0 is None or t1 is None))
        g[p, clean(r[a.event]) if a.event else "", i].append({"ok": ok, "why": err or s or "(empty)", "lag": (t1 - t0).total_seconds() / 3600 if t0 and t1 else None, "t": t1})
    if not g:
        raise ValueError("no row has an ID")
    expected = None
    if a.expected:
        h, er = read_table(a.expected, a.delimiter)
        need(h, [a.expected_id], a.expected)
        expected = {clean(r[a.expected_id]) for r in er} - {""}
    out = {}
    for (p, e, i), tries in g.items():
        o = out.setdefault(p, {"events": 0, "attempts": 0, "accepted": 0, "accepted_after_retry": 0, "rejected": 0, "accepted_more_than_once": 0, "lags": [], "reasons": Counter(), "ev": defaultdict(lambda: [0, 0]), "ids": set()})
        tries.sort(key=lambda x: (x["t"] is None, x["t"] or datetime.min))
        good = [x for x in tries if x["ok"]]
        o["events"] += 1
        o["attempts"] += len(tries)
        o["ids"].add(i)
        o["ev"][e][0] += 1
        o["ev"][e][1] += bool(good)
        if good:
            o["accepted"] += 1
            o["accepted_after_retry"] += not tries[0]["ok"]
            o["accepted_more_than_once"] += len(good) > 1
            if good[0]["lag"] is not None:
                o["lags"].append(good[0]["lag"])
        else:
            o["rejected"] += 1
            # Long numbers and addresses are cut out, because error texts can repeat customer data.
            o["reasons"][re.sub(r"\S+@\S+|\d{5,}|[0-9a-f]{16,}", "...", tries[-1]["why"])[:120]] += 1
    res = {}
    for p, o in out.items():
        l = sorted(o["lags"])
        q = lambda x: round(l[min(len(l) - 1, int(x * len(l)))], 2) if l else None
        res[p] = {"events": o["events"], "attempts": o["attempts"], "accepted": o["accepted"], "accepted_pct": pct(o["accepted"], o["events"]), "accepted_after_retry": o["accepted_after_retry"], "rejected": o["rejected"],
                  "accepted_more_than_once": o["accepted_more_than_once"], "rows_without_id": noid[p], "reject_reasons": dict(o["reasons"].most_common(10))}
        if a.sent_at:
            res[p]["delay_hours"] = {"median": q(.5), "slowest_5_pct_above": q(.95), "late": sum(x > a.late_hours for x in l), "late_pct": pct(sum(x > a.late_hours for x in l), len(l)), "sent_before_it_happened": sum(x < -0.02 for x in l)}
        if a.event:
            res[p]["by_event"] = [{"event": e or "(empty)", "events": x, "accepted_pct": pct(y, x)} for e, (x, y) in sorted(o["ev"].items(), key=lambda z: z[1][1] / z[1][0])[:15]]
        if expected is not None:
            res[p]["expected"] = len(expected)
            res[p]["never_sent"] = len(expected - o["ids"])
            res[p]["accepted_pct_of_expected"] = pct(len({i for (pp, _, i), t in g.items() if pp == p and any(x["ok"] for x in t)} & expected), len(expected))
    if expected is None:
        warnings.append("Without a list of expected events, events that were never sent stay invisible")
    if bad:
        warnings.append(f"{bad} rows have no readable times. Set --date-format")
    if any(noid.values()):
        warnings.append("Rows without an ID were left out. Retries cannot be told from new events there")
    warnings.append("Accepted means the platform took the request. It does not mean the event was matched, attributed, or counted")
    print(json.dumps({"platforms": res, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
