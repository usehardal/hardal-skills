#!/usr/bin/env python3
"""Find out how many leads, sign-ups, or bookings have no usable source, and which entry route loses it. Prints totals only. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

EMPTYISH = re.compile(r"^(unknown|other|others|\(?not set\)?|unassigned|n/?a|none|\(none\)|undefined|null|test)$", re.I)
OFFLINE = re.compile(r"offline|import|integration|\bapi\b|crm.?ui|\bcrm\b|manual|zapier|internal", re.I)
DIRECT = re.compile(r"^\(?direct( traffic)?\)?( / \(none\))?$", re.I)
TOOLS = re.compile(r"calendly|cal\.com|hubspot|typeform|tally|chili ?piper|stripe|auth0|clerk|accounts\.google|login\.microsoft|paypal|intercom", re.I)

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
    ap.add_argument("file", help="one row per lead, sign-up, or booking")
    ap.add_argument("--source", required=True, help="source columns in order of trust, separated by commas, such as 'utm_source,Original source'")
    ap.add_argument("--by", default="", help="columns that show how the record was made, such as 'Record source,Form,Owner'")
    ap.add_argument("--created", help="creation date, to see when the gap began")
    ap.add_argument("--value", help="deal value column")
    ap.add_argument("--own-domains", default="", help="own website and app domains, separated by commas")
    ap.add_argument("--min-rows", type=int, default=30)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    src, by = ([x.strip() for x in s.split(",") if x.strip()] for s in (a.source, a.by))
    own = [x.strip().lower() for x in a.own_domains.split(",") if x.strip()]
    header, rows = read_table(a.file, a.delimiter)
    need(header, [*src, *by, a.created, a.value], a.file)
    money = numbers(rows, a.value, a.decimal) if a.value else [0.0] * len(rows)
    def kind(v):
        v = clean(v)
        if not v or EMPTYISH.match(v):
            return "empty or unknown"
        if DIRECT.match(v):
            return "direct"
        if any(re.search(r"(^|[./@\s])" + re.escape(d) + r"($|[/\s:])", v.lower()) for d in own):
            return "own domain"
        if TOOLS.search(v):
            return "booking, form, login, or payment tool"
        if OFFLINE.search(v):
            return "import or integration"
        return "known"
    order = ["known", "booking, form, login, or payment tool", "own domain", "import or integration", "direct", "empty or unknown"]
    count, worth, split, months, names, conflict = Counter(), Counter(), {c: defaultdict(Counter) for c in by}, defaultdict(Counter), defaultdict(Counter), 0
    nodate = 0
    for r, v in zip(rows, money):
        ks = [kind(r[c]) for c in src]
        k = min(ks, key=order.index)
        conflict += ks[0] != "known" and k == "known"
        count[k] += 1
        worth[k] += v or 0.0
        if k not in ("known", "empty or unknown"):
            names[k][next(clean(r[c]) for c, x in zip(src, ks) if x == k)[:60]] += 1
        for c in by:
            split[c][clean(r[c]) or "(empty)"][k == "known"] += 1
        if a.created:
            d = parse_time(r[a.created], a.date_format)
            if d:
                months[d.strftime("%Y-%m")][k == "known"] += 1
            else:
                nodate += 1
    n = len(rows)
    lost = n - count["known"]
    share = lambda c: pct(c[False], c[False] + c[True])
    out = {"records": n, "no_usable_source": lost, "no_usable_source_pct": pct(lost, n), "kinds": [{"kind": k, "records": count[k], "pct": pct(count[k], n), **({"value": round(worth[k], 2)} if a.value else {}), **({"examples": [x for x, _ in names[k].most_common(5)]} if names[k] else {})} for k in order if count[k]],
           "by": {c: [{"group": g, "records": x[True] + x[False], "no_source_pct": share(x), "part_of_gap_pct": pct(x[False], lost), "small": x[True] + x[False] < a.min_rows} for g, x in sorted(d.items(), key=lambda y: -y[1][False])[:15]] for c, d in split.items()}}
    warnings = []
    if months:
        out["by_month"] = [{"month": m, "records": x[True] + x[False], "no_source_pct": share(x)} for m, x in sorted(months.items())]
        for p, q in zip(out["by_month"], out["by_month"][1:]):
            if min(p["records"], q["records"]) >= a.min_rows and q["no_source_pct"] - p["no_source_pct"] >= 15:
                warnings.append(f"The gap grew from {p['no_source_pct']}% to {q['no_source_pct']}% in {q['month']}. Look for a form, site, or tool change")
    if nodate > 0.05 * n and a.created:
        warnings.append(f"{nodate} dates could not be read. Set --date-format")
    if conflict and len(src) > 1:
        warnings.append(f"{conflict} records have no source in '{src[0]}', but one in a later column. The data exists and is only not used")
    if count["direct"]:
        warnings.append("Direct can be real: typed addresses, saved links, and apps that hide the source. Do not promise to resolve all of it")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
