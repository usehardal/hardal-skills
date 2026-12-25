#!/usr/bin/env python3
"""Connect pages people read before they became leads with pipeline and revenue. Prints totals only. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict
from datetime import datetime, timezone
from urllib.parse import urlsplit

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


def page(v):
    p = urlsplit(clean(v)).path if "://" in v else clean(v).split("?")[0].split("#")[0]
    return (p.rstrip("/") or "/").lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("views", help="one row per page view: visitor or contact ID, page, time")
    ap.add_argument("leads", help="one row per lead with the same ID, lead date, and stages")
    ap.add_argument("--visitor", required=True)
    ap.add_argument("--page", required=True)
    ap.add_argument("--time", required=True)
    ap.add_argument("--lead-id", required=True, help="the ID that also appears in the views file")
    ap.add_argument("--lead-date", required=True)
    ap.add_argument("--qualified", help="date or yes column for qualified leads or opportunities")
    ap.add_argument("--won")
    ap.add_argument("--amount")
    ap.add_argument("--content", default="/blog,/docs,/guides,/resources,/customers", help="path beginnings that count as content")
    ap.add_argument("--lookback-days", type=int, default=90)
    ap.add_argument("--min-leads", type=int, default=10)
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    vh, vr = read_table(a.views, a.delimiter)
    need(vh, [a.visitor, a.page, a.time], a.views)
    lh, lr = read_table(a.leads, a.delimiter)
    need(lh, [a.lead_id, a.lead_date, a.qualified, a.won, a.amount], a.leads)
    prefix = tuple(x.strip().lower().rstrip("/") for x in a.content.split(",") if x.strip())
    is_content = lambda p: any(p == x or p.startswith(x + "/") for x in prefix)
    seen, bad = defaultdict(list), 0
    for r in vr:
        t, v = parse_time(r[a.time], a.date_format), clean(r[a.visitor]).lower()
        if t is None:
            bad += 1
        elif v:
            seen[v].append((t, page(r[a.page])))
    readers = defaultdict(set)
    for v, x in seen.items():
        for _, p in x:
            if is_content(p):
                readers[p].add(v)
    if not readers:
        raise ValueError(f"no page starts with {prefix}. Set --content")
    money = numbers(lr, a.amount, a.decimal) if a.amount else [0.0] * len(lr)
    P = defaultdict(lambda: {"first": 0, "any": 0, "q": 0, "w": 0, "value": 0.0, "shared": 0.0})
    n = linked = with_content = nodate = q_all = q_with = 0
    for r, v in zip(lr, money):
        d = parse_time(r[a.lead_date], a.date_format)
        if d is None:
            nodate += 1
            continue
        n += 1
        end = d.replace(hour=23, minute=59, second=59) if d.time() == datetime.min.time() else d
        path = sorted(x for x in seen.get(clean(r[a.lead_id]).lower(), []) if x[0] <= end and (end - x[0]).days <= a.lookback_days)
        if not path:
            continue
        linked += 1
        q, w = (bool(c) and reached(r[c]) for c in (a.qualified, a.won))
        q = q or w
        q_all += q
        pages = {p for _, p in path if is_content(p)}
        if is_content(path[0][1]):
            P[path[0][1]]["first"] += 1
        with_content += bool(pages)
        q_with += q and bool(pages)
        for p in pages:
            o = P[p]
            o["any"] += 1
            o["q"] += q
            o["w"] += w
            if w:
                o["value"] += v or 0.0
                o["shared"] += (v or 0.0) / len(pages)
    if not linked:
        raise ValueError("no lead has earlier page views. The two files probably use different IDs")
    res = [{"page": p, "readers": len(readers[p]), "leads_started_here": o["first"], "leads_who_read_it": o["any"], "readers_who_became_leads_pct": pct(o["any"], len(readers[p])), "qualified": o["q"], "qualified_pct_of_leads": pct(o["q"], o["any"]), "won": o["w"], **({"won_value_touched": round(o["value"], 2), "won_value_shared": round(o["shared"], 2)} if a.amount else {}), "small": o["any"] < a.min_leads}
           for p, o in P.items() if o["any"]]
    res.sort(key=lambda o: (-o.get("won_value_shared", 0), -o["qualified"], -o["leads_who_read_it"]))
    quiet = sorted(((len(v), p) for p, v in readers.items() if p not in P), reverse=True)[:10]
    warnings = []
    if linked < 0.6 * n:
        warnings.append(f"Only {pct(linked, n)}% of leads have earlier page views. Results describe this part only")
    if nodate or bad:
        warnings.append(f"Left out: {nodate} leads and {bad} page views without a readable date")
    warnings += ["won_value_touched counts a deal under every page it touched. Do not add it up. won_value_shared can be added up", "People close to buying read more. Reading before a deal is not proof of influence"]
    print(json.dumps({"leads": n, "leads_with_page_views": linked, "leads_with_content": with_content, "leads_with_content_pct": pct(with_content, linked), "qualified_pct_with_content": pct(q_with, with_content), "qualified_pct_without_content": pct(q_all - q_with, linked - with_content),
                      "pages": res[:30], "read_but_never_before_a_lead": [{"page": p, "readers": c} for c, p in quiet], "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
