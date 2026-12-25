#!/usr/bin/env python3
"""Compare subscription events in the billing system with those that reached another tool. Prints totals only. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

STAGES = ["trial_start", "first_payment", "trial_converted", "renewal", "billing_issue", "recovered", "cancel", "expired", "refund", "product_change"]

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


def mapping(text, name, several=False):
    """Give each event name its stages. Only the receiving side may use one name for several stages."""
    out = defaultdict(list)
    for part in filter(None, (x.strip() for x in text.split(","))):
        stage, sep, names = part.partition("=")
        if not sep or stage.strip() not in STAGES:
            raise ValueError(f"{name}: use stage=name|name with stages {STAGES}, not '{part}'")
        for n in names.split("|"):
            stages = out[n.strip().lower()]
            if stage.strip() not in stages:
                stages.append(stage.strip())
            if len(stages) > 1 and not several:
                raise ValueError(f"{name}: '{n.strip()}' stands for {stages}. Give each billing event one stage, for example with a type column that separates them")
    return dict(out)


def load(path, idc, typec, timec, valc, names, a):
    header, rows = read_table(path, a.delimiter)
    need(header, [idc, typec, timec, valc], path)
    vals = numbers(rows, valc, a.decimal) if valc else [None] * len(rows)
    events, unknown, bad = [], Counter(), 0
    for r, v in zip(rows, vals):
        stages = names.get(clean(r[typec]).lower())
        if not stages:
            unknown[clean(r[typec]) or "(empty)"] += 1
            continue
        t, i = parse_time(r[timec], a.date_format), clean(r[idc])
        if t is None or not i:
            bad += 1
            continue
        events.append((i, stages, t, v))
    if not events:
        raise ValueError(f"{path}: no usable events. Check the mapping and --date-format. Types found: {dict(unknown.most_common(15))}")
    return events, unknown, bad


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("truth", help="events from the store, RevenueCat, or own billing system")
    ap.add_argument("received", nargs="?", help="events that arrived in the MMP, ad platform, or analytics tool")
    ap.add_argument("--truth-map", required=True, help='"trial_start=TRIAL,renewal=DID_RENEW|RENEWAL,refund=REFUND"')
    ap.add_argument("--received-map", default="")
    for side in ("truth", "received"):
        ap.add_argument(f"--{side}-id", help="subscription or user ID, the same kind on both sides")
        ap.add_argument(f"--{side}-type")
        ap.add_argument(f"--{side}-time")
        ap.add_argument(f"--{side}-value")
    ap.add_argument("--max-delay-days", type=float, default=3)
    ap.add_argument("--received-shift-hours", type=float, default=0, help="hours to add to the received times, if that file uses another time zone")
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if not (a.truth_id and a.truth_type and a.truth_time):
        ap.error("--truth-id, --truth-type, and --truth-time are required")
    if a.received and not (a.received_id and a.received_type and a.received_time and a.received_map):
        ap.error("the second file needs --received-id, --received-type, --received-time, and --received-map")
    truth, unknown, bad = load(a.truth, a.truth_id, a.truth_type, a.truth_time, a.truth_value, mapping(a.truth_map, "--truth-map"), a)
    truth = [(i, s[0], t, v) for i, s, t, v in truth]
    warnings = []
    if bad:
        warnings.append(f"billing file: {bad} rows without an ID or readable time were left out")
    subs = defaultdict(list)
    for i, s, t, v in truth:
        subs[i].append((t, s))
    n = Counter(s for _, s, _, _ in truth)
    trials = {i for i, s, _, _ in truth if s == "trial_start"}
    paid = {i for i, s, _, _ in truth if s in ("first_payment", "trial_converted", "renewal")}
    out = {"subscriptions": len(subs), "events_in_billing": {s: n[s] for s in STAGES if n[s]}, "types_not_mapped": dict(unknown.most_common(15))}
    if trials:
        out["trials_that_paid_pct"] = pct(len(trials & paid), len(trials))
        warnings.append("Trials that started recently may still convert, so the trial rate is a lower limit")
    no_start = sum(1 for v in subs.values() if not {"trial_start", "first_payment", "trial_converted"} & {s for _, s in v})
    if no_start:
        warnings.append(f"{no_start} subscriptions have no start event in the file. They may have started earlier")
    absent = [s for s in ("renewal", "refund", "billing_issue", "cancel", "expired") if not n[s]]
    if absent:
        warnings.append(f"The billing file has no {', '.join(absent)}. Check the mapping and the export before calling this a gap")

    if a.received:
        got, unk2, bad2 = load(a.received, a.received_id, a.received_type, a.received_time, a.received_value, mapping(a.received_map, "--received-map", True), a)
        got = [(i, s, t + timedelta(hours=a.received_shift_hours), v) for i, s, t, v in got]
        several = {n: s for n, s in mapping(a.received_map, "--received-map", True).items() if len(s) > 1}
        if several:
            warnings.append(f"One received name covers several stages: {several}. The tool cannot tell these stages apart. Rows without a partner are listed under the first stage")
        if bad2:
            warnings.append(f"received file: {bad2} rows without an ID or readable time were left out")
        pool = defaultdict(list)
        for i, s, t, v in got:
            pool[i].append((t, v, s))
        for v in pool.values():
            v.sort(key=lambda x: x[0])
        ids_t, ids_r = set(subs), {i for i, *_ in got}
        if len(ids_t & ids_r) < 0.2 * min(len(ids_t), len(ids_r)):
            warnings.append("Fewer than 20% of IDs match. The two files probably use different IDs")
        # The same whole or quarter hour between most pairs is a time zone, not a delay.
        gaps = []
        for i, s, t, _ in truth:
            near = [(g - t).total_seconds() / 3600 for g, _, names in pool.get(i, []) if s in names and abs(g - t) <= timedelta(hours=14.5)]
            if near:
                gaps.append(min(near, key=abs))
        if len(gaps) >= 5:
            shift, times = Counter(round(4 * g) / 4 for g in gaps if abs(g - round(4 * g) / 4) <= 0.05).most_common(1)[0] if any(abs(g - round(4 * g) / 4) <= 0.05 for g in gaps) else (0, 0)
            if shift and times >= 0.4 * len(gaps):
                warnings.append(f"{pct(times, len(gaps))}% of received times differ from billing by {shift:+g} hours. The files probably use different time zones, so coverage and delay are wrong. Run again with --received-shift-hours {-shift + a.received_shift_hours:g}")
        lim, table = timedelta(days=a.max_delay_days), {}
        res = defaultdict(lambda: {"n": 0, "found": 0, "delay": [], "miss_value": 0.0, "no_value": 0})
        for i, s, t, v in sorted(truth, key=lambda x: x[2]):
            r = res[s]
            r["n"] += 1
            # One hour of tolerance for clocks that differ.
            k = next((k for k, (g, _, names) in enumerate(pool[i]) if s in names and t - timedelta(hours=1) <= g <= t + lim), None)
            if k is None:
                r["miss_value"] += v or 0
            else:
                g, gv, _ = pool[i].pop(k)
                r["found"] += 1
                r["delay"].append((g - t).total_seconds() / 3600)
                r["no_value"] += bool(v and a.received_value and not gv)
        for s in STAGES:
            r, left = res.get(s), sum(names[0] == s for v in pool.values() for *_, names in v)
            if not r and not left:
                continue
            r = r or {"n": 0, "found": 0, "delay": [], "miss_value": 0.0, "no_value": 0}
            table[s] = {"billing": r["n"], "received": r["found"], "coverage_pct": pct(r["found"], r["n"]), "not_in_billing_or_too_late": left,
                        "median_delay_hours": round(statistics.median(r["delay"]), 1) if r["delay"] else None}
            if a.truth_value:
                table[s]["value_not_received"] = round(r["miss_value"], 2)
            if a.received_value:
                table[s]["arrived_without_value"] = r["no_value"]
        out["coverage"] = table
        out["types_not_mapped_in_received"] = dict(unk2.most_common(15))
        end = max(t for *_, t, _ in truth)
        if any(end - t < lim for *_, t, _ in truth):
            warnings.append(f"Events from the last {a.max_delay_days:g} days may still arrive. Use an export that ends later on the receiving side")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
