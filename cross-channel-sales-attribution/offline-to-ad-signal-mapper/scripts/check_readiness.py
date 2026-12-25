#!/usr/bin/env python3
"""Check whether offline sales can be matched to ads in time. Prints counts only, never customer data. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from datetime import datetime

GOOGLE_CLICK = {"gclid", "gbraid", "wbraid"}
CONTACT = {"email", "phone"}
EMPTY = {"", "-", "null", "none", "n/a", "nan", "undefined"}


def filled(v):
    return (v or "").strip().lower() not in EMPTY


def parse_date(text, fmt):
    text = (text or "").strip()
    if not filled(text):
        return None
    try:
        d = datetime.strptime(text, fmt) if fmt else datetime.fromisoformat(re.sub(r" ?([+-]\d\d):?(\d\d)$", r"\1:\2", re.sub(r" ?(UTC|Z)$", "+00:00", text)))
    except ValueError:
        return "bad"
    return d.replace(tzinfo=None)


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def percentile(values, p):
    v = sorted(values)
    if v and p == .5:
        return round(statistics.median(v), 1)
    return round(v[min(len(v) - 1, int(p * len(v)))], 1) if v else None


def read_table(path, delimiter):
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
    delimiter = delimiter or max(",;\t", key=first.count)
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
    return reader.fieldnames or [], list(reader)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--sale-date", required=True)
    ap.add_argument("--first-date", help="first contact or click date")
    ap.add_argument("--ids", required=True, help='"gclid=GCLID,email=Email"')
    ap.add_argument("--sale-id")
    ap.add_argument("--segment", help="non-personal column, such as source or store")
    ap.add_argument("--date-format", help="for example %%d.%%m.%%Y")
    ap.add_argument("--delimiter", help="found automatically if left out")
    ap.add_argument("--upload-delay", type=float, default=1, help="planned days between sale and upload")
    a = ap.parse_args()

    ids = {}
    for part in a.ids.split(","):
        k, sep, col = part.partition("=")
        if not sep or not k.strip() or not col.strip():
            sys.exit(f"Error: write --ids as name=Column, got '{part}'")
        ids[k.strip().lower()] = col.strip()
    try:
        header, rows = read_table(a.file, a.delimiter)
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        sys.exit(f"Error: {e}")
    missing = [c for c in [a.sale_date, a.first_date, a.sale_id, a.segment, *ids.values()] if c and c not in header]
    if missing:
        sys.exit(f"Error: columns not found: {missing}. Columns in the file: {header}")

    warnings, sales, bad, no_date = [], [], 0, 0
    for r in rows:
        d = parse_date(r[a.sale_date], a.date_format)
        if d == "bad":
            bad += 1
        elif d is None:
            no_date += 1
        else:
            sales.append((r, d))
    if bad:
        warnings.append(f"{bad} sale dates could not be read. Set --date-format")
    if no_date:
        warnings.append(f"{no_date} rows without a sale date were left out (not sold yet?)")
    n = len(sales)
    if not n:
        sys.exit("Error: no rows with a readable sale date")

    has = lambda r, keys: any(filled(r[ids[k]]) for k in keys if k in ids)
    any_id = [x for x in sales if has(x[0], ids)]
    out = {"sales": n, "period": [min(d for _, d in sales).date().isoformat(), max(d for _, d in sales).date().isoformat()],
           "with_any_identifier_pct": pct(len(any_id), n),
           "coverage_pct": {k: pct(sum(filled(r[c]) for r, _ in sales), n) for k, c in ids.items()}}

    if a.first_date:
        lags, unreadable, negative = [], 0, 0
        for r, d in sales:
            f = parse_date(r[a.first_date], a.date_format)
            if f is None or f == "bad":
                unreadable += 1
                continue
            lag = (d - f).total_seconds() / 86400
            if lag < 0:
                negative += 1
            else:
                lags.append((r, lag))
        if unreadable:
            warnings.append(f"{unreadable} sales have no readable first date and are not in the delay figures")
        if negative:
            warnings.append(f"{negative} sales are dated before the first contact and were left out of the delay figures")
        days = [x for _, x in lags]
        out["days_first_contact_to_sale"] = {"sales": len(days), "median": percentile(days, .5), "p90": percentile(days, .9)}
        click = sum(1 for r, x in lags if has(r, GOOGLE_CLICK) and x + a.upload_delay <= 90)
        contact = sum(1 for r, x in lags if has(r, CONTACT) and x + a.upload_delay <= 63)
        out["google_ready_pct_of_dated_sales"] = {"click_id_within_90_days": pct(click, len(lags)),
                                                  "email_or_phone_within_63_days": pct(contact, len(lags))}
        warnings.append("First contact date is used as the click date. If the click came earlier, Google readiness is lower")

    out["sale_to_upload"] = {"planned_days": a.upload_delay, "meta_7_day_limit_ok": a.upload_delay <= 7,
                             "linkedin_90_day_limit_ok": a.upload_delay <= 90}
    if a.sale_id:
        values = [r[a.sale_id].strip() for r, _ in sales if filled(r[a.sale_id])]
        out["sale_id"] = {"missing": n - len(values), "repeated": len(values) - len(set(values))}
    if a.segment:
        groups = {}
        for r, _ in sales:
            g = groups.setdefault((r[a.segment] or "").strip() or "(empty)", [0, 0])
            g[0] += 1
            g[1] += has(r, ids)
        top = sorted(groups.items(), key=lambda x: -x[1][0])[:15]
        out["by_segment"] = [{"segment": k, "sales": v[0], "with_identifier_pct": pct(v[1], v[0])} for k, v in top]
    if n < 50:
        warnings.append("Fewer than 50 sales: treat the percentages as a rough guide")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
