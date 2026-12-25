#!/usr/bin/env python3
"""Compare the paid rate of users who did and did not take each early product action. Standard library only."""
import argparse, csv, io, json, re, sys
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
    ap.add_argument("file", help="one row per sign-up, or better per account")
    ap.add_argument("--paid", required=True, help="column that is filled or yes for paying users")
    ap.add_argument("--actions", required=True, help="columns with the count or yes/no of each action inside the early window, separated by commas")
    ap.add_argument("--signup", help="sign-up date")
    ap.add_argument("--mature-days", type=int, default=0, help="leave out sign-ups younger than this, such as trial length plus two weeks")
    ap.add_argument("--by", help="column to check whether the pattern holds in each group, such as plan or source")
    ap.add_argument("--min-users", type=int, default=30, help="smallest group with and without the action")
    ap.add_argument("--date-format")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    acts = [x.strip() for x in a.actions.split(",") if x.strip()]
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.paid, *acts, a.signup, a.by], a.file)
    if a.paid in acts:
        ap.error("the paid column cannot be an action")
    warnings = []
    if a.mature_days:
        if not a.signup:
            ap.error("--mature-days needs --signup")
        when = [parse_time(r[a.signup], a.date_format) for r in rows]
        if sum(w is None for w in when) > 0.1 * len(rows):
            raise ValueError("many dates could not be read. Set --date-format")
        newest = max(w for w in when if w)
        kept = [r for r, w in zip(rows, when) if w and (newest - w).days >= a.mature_days]
        warnings.append(f"{len(rows) - len(kept)} young sign-ups were left out")
        rows = kept
    else:
        warnings.append("Young sign-ups are included and look like non-payers. Set --signup and --mature-days")
    if not rows:
        raise ValueError("no sign-up is old enough")
    paid = [reached(r[a.paid]) for r in rows]
    if not 0 < sum(paid) < len(rows):
        raise ValueError(f"'{a.paid}' is the same for everyone")
    if sum(paid) < 50:
        warnings.append(f"Only {sum(paid)} paying users. Treat the order of actions as a first idea")
    def amount(v):
        try:
            return float(clean(v).replace(",", "."))
        except ValueError:
            return None
    def test(idx, rule):
        w, wo = [i for i in idx if rule(i)], [i for i in idx if not rule(i)]
        kw, ko = sum(paid[i] for i in w), sum(paid[i] for i in wo)
        return len(w), len(wo), kw, ko
    everyone, res = range(len(rows)), []
    for c in acts:
        # A count can be tested at several levels. The simplest one that is close to the best is kept.
        nums = [amount(rows[i][c]) for i in everyone]
        levels = [None]
        if sum(n is not None for n in nums) > 0.5 * len(rows) and len({n for n in nums if n}) > 2:
            levels = [1, 2, 3, 5, 10]
        found = []
        for lv in levels:
            rule = (lambda i, c=c: reached(rows[i][c])) if lv is None else (lambda i, n=nums, lv=lv: (n[i] or 0) >= lv)
            n1, n0, k1, k0 = test(everyone, rule)
            if min(n1, n0) >= a.min_users:
                phi = (k1 * (n0 - k0) - k0 * (n1 - k1)) / max(1e-9, ((n1) * n0 * (k1 + k0) * (n1 + n0 - k1 - k0)) ** 0.5)
                found.append((phi, lv, n1, n0, k1, k0, rule))
        if not found:
            res.append({"action": c, "result": "too few users with or without it"})
            continue
        top = max(f[0] for f in found)
        phi, lv, n1, n0, k1, k0, rule = next(f for f in found if f[0] >= top - 0.02)
        r1, r0 = wilson(k1, n1), wilson(k0, n0)
        o = {"action": c, "at_least": lv, "users_doing_it_pct": pct(n1, n1 + n0), "paid_pct_with": pct(k1, n1), "range_90_with": r1, "paid_pct_without": pct(k0, n0), "range_90_without": r0,
             "times_higher": round(k1 / n1 / (k0 / n0), 2) if k0 else None, "payers_covered_pct": pct(k1, k1 + k0), "strength": round(phi, 3), "result": "clear" if r1[0] > r0[1] or r1[1] < r0[0] else "not clear"}
        if k1 + k0 and k1 / (k1 + k0) > 0.97 and pct(k0, n0) < 1:
            o["check"] = "Nearly every payer did it. It may be part of paying, or happen after it"
        if a.by:
            o["by"] = {}
            for g in sorted({clean(r[a.by]) or "(empty)" for r in rows}):
                x1, x0, y1, y0 = test([i for i in everyone if (clean(rows[i][a.by]) or "(empty)") == g], rule)
                if min(x1, x0) >= a.min_users // 2:
                    o["by"][g] = {"paid_pct_with": pct(y1, x1), "paid_pct_without": pct(y0, x0)}
            if o["by"] and any(v["paid_pct_with"] <= v["paid_pct_without"] for v in o["by"].values()) and phi > 0:
                o["check"] = "The pattern disappears in at least one group"
        res.append(o)
    res.sort(key=lambda o: -o.get("strength", -9))
    if len(acts) > 10:
        warnings.append("Many actions were tested. One or two can look clear by chance")
    warnings.append("Keen users do more of everything. A higher paid rate does not prove that the action causes payment")
    print(json.dumps({"users": len(rows), "paid": sum(paid), "paid_pct": pct(sum(paid), len(rows)), "actions": res, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
