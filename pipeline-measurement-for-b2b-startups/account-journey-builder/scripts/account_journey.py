#!/usr/bin/env python3
"""Join touches of several people into one journey per account. Never prints emails or people. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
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

FREE = {"gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "live.com", "yahoo.com", "icloud.com", "me.com", "proton.me", "protonmail.com", "gmx.de", "gmx.net", "web.de", "t-online.de", "orange.fr", "free.fr", "laposte.net", "libero.it", "aol.com"}


def account(v):
    """Turn a company name, website, or work email into one comparable key. Private mail addresses give no account."""
    v = clean(v).lower()
    if "@" in v:
        v = v.rsplit("@", 1)[1]
        return "" if v in FREE else v
    v = re.sub(r"^https?://", "", v).split("/")[0]
    return re.sub(r"^www\.", "", v) if "." in v else re.sub(r"\s+", " ", v)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("touches", help="one row per touch: company, website, or work email; time; channel")
    ap.add_argument("deals", help="one row per deal: company, website, or contact email; date the deal was created")
    ap.add_argument("--account", required=True, help="column in the touches file")
    ap.add_argument("--person", help="contact ID or email, only used to count people")
    ap.add_argument("--time", required=True)
    ap.add_argument("--channel", required=True)
    ap.add_argument("--deal-account", required=True)
    ap.add_argument("--deal-date", required=True)
    ap.add_argument("--deal-won", help="column that is filled or yes for won deals")
    ap.add_argument("--lookback-days", type=int, default=180)
    ap.add_argument("--show", type=int, default=10, help="number of journeys to print")
    ap.add_argument("--date-format")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    th, tr = read_table(a.touches, a.delimiter)
    need(th, [a.account, a.person, a.time, a.channel], a.touches)
    dh, dr = read_table(a.deals, a.delimiter)
    need(dh, [a.deal_account, a.deal_date, a.deal_won], a.deals)
    by, private, bad = defaultdict(list), 0, 0
    for r in tr:
        k, t = account(r[a.account]), parse_time(r[a.time], a.date_format)
        if not k:
            private += bool(clean(r[a.account]))
        elif t is None:
            bad += 1
        else:
            by[k].append((t, clean(r[a.channel]) or "(empty)", clean(r[a.person]).lower() if a.person else ""))
    if not by:
        raise ValueError("no usable touches. Check the account column and --date-format")
    out, none, nodate, noacct = [], 0, 0, 0
    first, last, any_, people, gaps = Counter(), Counter(), Counter(), [], []
    for r in dr:
        k, d = account(r[a.deal_account]), parse_time(r[a.deal_date], a.date_format)
        if not k:
            noacct += 1
            continue
        if d is None:
            nodate += 1
            continue
        # A date without a time means the whole day.
        end = d.replace(hour=23, minute=59, second=59) if d.time() == datetime.min.time() else d
        before = sorted(x for x in by.get(k, []) if x[0] <= end and (end - x[0]).days <= a.lookback_days)
        if not before:
            none += 1
            continue
        first[before[0][1]] += 1
        last[before[-1][1]] += 1
        for c in {x[1] for x in before}:
            any_[c] += 1
        n = len({x[2] for x in before if x[2]})
        people.append(n)
        gaps.append((end - before[0][0]).days)
        path = [c for i, (_, c, _) in enumerate(before) if not i or before[i - 1][1] != c]
        won = clean(r[a.deal_won]).lower() if a.deal_won else ""
        out.append({"account": k, "deal_created": str(d.date()), "won": won not in ("", "no", "false", "0", "n", "nein", "non", "nej", "nee", "não", "nao", "hayır", "hayir", "falsch", "faux", "falso") if a.deal_won else None, "touches": len(before), "people": n if a.person else None, "days_from_first_touch": gaps[-1], "path": path if len(path) <= 12 else path[:6] + ["..."] + path[-5:]})
    if not out:
        raise ValueError("no deal has an earlier touch. The two files probably name companies differently. Use the website domain in both")
    total = len(out) + none
    warnings = []
    if private:
        warnings.append(f"{private} touches come from private mail addresses and belong to no account")
    if bad or nodate or noacct:
        warnings.append(f"Left out: {bad} touches and {nodate} deals without a readable date, {noacct} deals without a company")
    if none > 0.3 * total:
        warnings.append("More than 30% of deals have no recorded touch. Read channel shares with care")
    if a.person and people and sum(p <= 1 for p in people) > 0.8 * len(people):
        warnings.append("Most journeys show one person. Other people in the buying group may simply not be tracked")
    warnings.append("A touch before a deal shows contact, not cause. A channel seen in many journeys may only be common")
    share = lambda c: [{"channel": x, "deals": n, "pct": pct(n, len(out))} for x, n in c.most_common(12)]
    out.sort(key=lambda x: (-x["touches"], x["account"]))
    print(json.dumps({"deals": total, "deals_with_touches": len(out), "without_touches_pct": pct(none, total), "median_touches": statistics.median(x["touches"] for x in out), "median_people": statistics.median(people) if a.person else None,
                      "median_days_from_first_touch": statistics.median(gaps), "first_touch": share(first), "last_touch": share(last), "any_touch": share(any_), "journeys": out[:a.show], "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
