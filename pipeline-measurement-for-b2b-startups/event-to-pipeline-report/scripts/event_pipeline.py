#!/usr/bin/env python3
"""Show what happened with the companies that joined a webinar, meetup, or trade fair. Never prints people. Standard library only."""
import argparse, csv, io, json, re, sys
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

FREE = {"gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "live.com", "yahoo.com", "icloud.com", "me.com", "proton.me", "protonmail.com", "gmx.de", "gmx.net", "web.de", "t-online.de", "orange.fr", "free.fr", "laposte.net", "libero.it", "aol.com"}


def account(v):
    """Turn a company name, website, or work email into one comparable key. Private mail addresses give no account."""
    v = clean(v).lower()
    if "@" in v:
        v = v.rsplit("@", 1)[1]
        return "" if v in FREE else v
    v = re.sub(r"^https?://", "", v).split("/")[0]
    return re.sub(r"^www\.", "", v) if "." in v else re.sub(r"\s+", " ", v)


NO = ("", "no", "false", "0", "n", "nein", "non", "nej", "nee", "não", "nao", "hayır", "hayir", "falsch", "faux", "falso")
YES = ("yes", "true", "y", "x", "ja", "j", "oui", "si", "sí", "sì", "sim", "evet", "attended", "checked in", "checked-in", "checked_in", "present", "joined", "teilgenommen")
# "Approved" and "going" mean registered, not present.
ABSENT = ("absent", "no show", "no-show", "noshow", "no_show", "did not attend", "not attended", "registered", "approved", "going", "not going", "invited", "pending", "pending approval", "waitlist", "waitlisted", "declined", "cancelled", "canceled")


def attended(v):
    """True or False for a clear value, None for an unknown one. A check-in time or minutes above 0 count as attended."""
    v = clean(v).lower()
    if v in NO or v in ABSENT:
        return False
    if v in YES or re.match(r"\d{1,4}[-./]\d{1,2}[-./]\d{1,4}(?!\d)", v):
        return True
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)( ?min(utes)?)?", v)
    return float(m.group(1).replace(",", ".")) > 0 if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("people", help="one row per registration, with event, date, and company, website, or work email")
    ap.add_argument("deals", help="one row per deal, with company, creation date, value, and stage")
    ap.add_argument("--event", required=True)
    ap.add_argument("--event-date", required=True)
    ap.add_argument("--account", required=True)
    ap.add_argument("--attended", help="yes/no column. Without it every registration counts as attended")
    ap.add_argument("--deal-id")
    ap.add_argument("--deal-account", required=True)
    ap.add_argument("--deal-date", required=True)
    ap.add_argument("--deal-value", required=True)
    ap.add_argument("--deal-won", help="column that is filled or yes for won deals")
    ap.add_argument("--deal-closed", help="closing date, to see whether an open deal was still open at the event")
    ap.add_argument("--window-days", type=int, default=90)
    ap.add_argument("--costs", help="CSV with cost per event")
    ap.add_argument("--cost-name", default="Event")
    ap.add_argument("--cost-value", default="Cost")
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    ph, pr = read_table(a.people, a.delimiter)
    need(ph, [a.event, a.event_date, a.account, a.attended], a.people)
    dh, dr = read_table(a.deals, a.delimiter)
    need(dh, [a.deal_id, a.deal_account, a.deal_date, a.deal_value, a.deal_won, a.deal_closed], a.deals)
    deals, unread = defaultdict(list), 0
    for n, (r, v) in enumerate(zip(dr, numbers(dr, a.deal_value, a.decimal))):
        k, d = account(r[a.deal_account]), parse_time(r[a.deal_date], a.date_format)
        if not k or d is None:
            unread += 1
            continue
        won = a.deal_won and clean(r[a.deal_won]).lower() not in NO
        deals[k].append({"id": clean(r[a.deal_id]) if a.deal_id else str(n), "d": d.date(), "v": v or 0.0, "won": bool(won), "end": (parse_time(r[a.deal_closed], a.date_format) if a.deal_closed else None)})
    ev, private, bad, odd = {}, 0, 0, defaultdict(int)
    for r in pr:
        name, d, k = clean(r[a.event]), parse_time(r[a.event_date], a.date_format), account(r[a.account])
        if not name or d is None:
            bad += 1
            continue
        e = ev.setdefault((name, d.date()), {"reg": 0, "att": 0, "acc": set(), "missed": set()})
        came = attended(r[a.attended]) if a.attended else True
        if came is None:
            odd[clean(r[a.attended])] += 1
            came = False
        e["reg"] += 1
        e["att"] += came
        if k:
            e["acc" if came else "missed"].add(k)
        else:
            private += 1
    if not ev:
        raise ValueError("no usable registrations. Check the event column and --date-format")
    cost = {}
    if a.costs:
        h, cr = read_table(a.costs, a.delimiter)
        need(h, [a.cost_name, a.cost_value], a.costs)
        for r, v in zip(cr, numbers(cr, a.cost_value, a.decimal)):
            cost[clean(r[a.cost_name]).lower()] = cost.get(clean(r[a.cost_name]).lower(), 0.0) + (v or 0.0)
    out, users, latest = [], defaultdict(set), max((x["d"] for v in deals.values() for x in v), default=None)
    names = [n for n, _ in ev]
    for (name, day), e in sorted(ev.items(), key=lambda x: x[0][1]):
        new, open_, rate = [], [], lambda s: sum(any(day <= x["d"] <= day + timedelta(days=a.window_days) for x in deals.get(k, [])) for k in s)
        for k in e["acc"]:
            for x in deals.get(k, []):
                if day <= x["d"] <= day + timedelta(days=a.window_days):
                    new.append(x)
                    users[x["id"]].add((name, day))
                elif x["d"] < day and (not a.deal_closed or not x["end"] or x["end"].date() >= day):
                    open_.append(x)
        o = {"event": name, "date": str(day), "registered": e["reg"], "attended": e["att"], "companies": len(e["acc"]), "deals_created_after": {"count": len(new), "value": round(sum(x["v"] for x in new), 2), "won": sum(x["won"] for x in new), "won_value": round(sum(x["v"] for x in new if x["won"]), 2)},
             "deals_already_open": {"count": len(open_), "value": round(sum(x["v"] for x in open_), 2), "won": sum(x["won"] for x in open_)}, "companies_with_new_deal_pct": pct(rate(e["acc"]), len(e["acc"]))}
        gone = e["missed"] - e["acc"]
        if a.attended and gone:
            o["registered_but_absent"] = {"companies": len(gone), "with_new_deal_pct": pct(rate(gone), len(gone))}
        c = cost.get(name.lower())
        if c and names.count(name) == 1:
            o["cost"] = round(c, 2)
            o["cost_per_new_deal"] = round(c / len(new), 2) if new else None
            o["new_pipeline_per_cost"] = round(o["deals_created_after"]["value"] / c, 2)
        if latest and latest < day + timedelta(days=a.window_days):
            o["still_running"] = True
        out.append(o)
    shared = sum(len(v) > 1 for v in users.values())
    warnings = []
    if odd:
        # Rare values stay hidden, because a wrong column can hold names or emails.
        shown = [k for k, v in sorted(odd.items(), key=lambda x: -x[1]) if v > 1 and "@" not in k][:5]
        warnings.append(f"{sum(odd.values())} rows have an unknown value in '{a.attended}' and count as absent{': ' + str(shown) if shown else ''}. Use yes, no, or the check-in time")
    if a.attended and not any(e["att"] for e in ev.values()):
        warnings.append(f"Nobody counts as attended. Check the column '{a.attended}' before reading any result")
    if shared:
        warnings.append(f"{shared} deals follow more than one event and appear under each. Do not add the events together")
    if private:
        warnings.append(f"{private} registrations have no company or a private mail address. They cannot be matched")
    if bad or unread:
        warnings.append(f"Left out: {bad} registrations and {unread} deals without a readable date or company")
    if any(names.count(n) > 1 for n in names) and cost:
        warnings.append("Some events took place on several dates under one name. Their costs were not used. Give each date its own name")
    if not a.deal_closed:
        warnings.append("Without a closing date, old closed deals can count as open at the event. Set --deal-closed")
    if any(o.get("still_running") for o in out):
        warnings.append("Events marked still_running have not had the full window yet")
    warnings.append("A deal after an event is not proof that the event created it. Invited contacts are often already in talks")
    print(json.dumps({"window_days": a.window_days, "events": out, "different_new_deals_in_total": len(users), "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
