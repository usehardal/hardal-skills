#!/usr/bin/env python3
"""Check a list of conversion actions for goals that compete, repeat, or mislead bidding. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict

KINDS = [("purchase", r"purchase|order|sale|transaction|kauf|bestell|achat|compra|acquisto|aankoop"), ("won deal", r"\bwon\b|closed|contract|converted lead"), ("qualified lead", r"qualified|\bsql\b|\bmql\b|opportunit"),
         ("lead", r"lead|form\b|sign[ -]?up|register|quote|demo|kontakt|contact|call|phone|book|appointment|trial"), ("small step", r"newsletter|view|visit|scroll|time on|engag|click|add[ _]?to[ _]?cart|cart|checkout|download|video|session|page|direction")]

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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="filled copy of assets/conversion-actions.csv, or an export with the same columns")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    header, rows = read_table(a.file, a.delimiter)
    need(header, ["platform", "name", "category", "role", "source", "count", "value_type", "conversions", "value", "used_by_campaigns"], a.file)
    conv, val = numbers(rows, "conversions", a.decimal), numbers(rows, "value", a.decimal)
    items, problems = [], []
    add = lambda level, names, text: problems.append({"level": level, "actions": names, "problem": text})
    for r, c, v in zip(rows, conv, val):
        x = {k: clean(r[k]) for k in ("platform", "name", "category", "role", "source", "count", "value_type", "used_by_campaigns")}
        if not x["name"]:
            continue
        x.update(c=c or 0.0, v=v or 0.0)
        role = x["role"].lower()
        x["bid"] = role in ("primary", "yes", "goal")
        if role not in ("primary", "yes", "goal", "secondary", "no", "observe"):
            add("check", [x["name"]], "role is not filled. Use primary or secondary")
        text = (x["category"] + " " + x["name"]).lower().replace("_", " ")
        x["kind"] = next((k for k, p in KINDS if re.search(p, x["category"].lower().replace("_", " "))), None) or next((k for k, p in KINDS if re.search(p, text)), "other")
        if x["kind"] == "lead" and "newsletter" in text:
            x["kind"] = "small step"
        items.append(x)
    if not items:
        raise ValueError("no conversion actions in the file")
    by = defaultdict(list)
    for x in items:
        by[x["platform"].lower()].append(x)
    summary = {}
    for p, xs in by.items():
        prim = [x for x in xs if x["bid"]]
        total = sum(x["c"] for x in prim)
        mix = defaultdict(float)
        for x in prim:
            mix[x["kind"]] += x["c"]
        summary[xs[0]["platform"]] = {"actions": len(xs), "used_for_bidding": len(prim), "bidding_conversions": round(total, 1), "bidding_mix_pct": {k: pct(v, total) for k, v in sorted(mix.items(), key=lambda y: -y[1])}}
        if not prim:
            add("fix", [], f"{xs[0]['platform']}: no action is used for bidding")
            continue
        kinds = defaultdict(list)
        for x in prim:
            kinds[x["kind"]].append(x)
        for k in ("purchase", "won deal", "lead", "qualified lead"):
            same = kinds.get(k, [])
            live = [x for x in same if x["c"] > 0]
            if len(live) > 1:
                src = {x["source"].lower() for x in live}
                close = max(x["c"] for x in live) <= 1.5 * min(x["c"] for x in live)
                add("fix" if k == "purchase" and (len(src) > 1 or close) else "check", [x["name"] for x in live], f"{len(live)} {k} actions are used for bidding" + (" from different sources" if len(src) > 1 else "") + ". The same result may count more than once")
        if total and "purchase" in kinds and mix.get("small step", 0) + mix.get("lead", 0) > 0.2 * total:
            add("fix", [x["name"] for x in prim if x["kind"] in ("small step", "lead")], "small steps and leads are a large part of bidding next to purchases. The system may buy cheap steps instead of sales")
        elif total and mix.get("small step", 0) == total:
            add("check", [x["name"] for x in prim], "bidding uses only small steps. Fine for low volume, if they lead to sales")
        for x in prim:
            if not x["c"]:
                add("check", [x["name"]], "used for bidding, but no conversions in the period. Broken, old, or unused")
            if x["kind"] == "purchase" and x["count"].lower() == "one":
                add("check", [x["name"]], "purchases are counted once per click. Repeat orders are not seen")
            if x["kind"] in ("lead", "qualified lead") and x["count"].lower() == "every":
                add("check", [x["name"]], "leads are counted every time. A form sent twice counts as two")
            if x["kind"] in ("purchase", "won deal") and x["c"] and (x["value_type"].lower() in ("fixed", "none", "same") or not x["v"]):
                add("fix" if not x["v"] else "check", [x["name"]], "no real sales value. Value bidding cannot tell small and large orders apart")
        used = [x["v"] / x["c"] for x in prim if x["kind"] == "purchase" and x["c"] and x["v"]]
        if len(used) > 1 and max(used) > 1.3 * min(used):
            add("check", [x["name"] for x in prim if x["kind"] == "purchase"], "average value differs by more than 30% between purchase actions. VAT, shipping, or currency may differ")
        for x in xs:
            if not x["bid"] and x["used_by_campaigns"] and x["used_by_campaigns"].lower() not in ("0", "no"):
                add("check", [x["name"]], "marked secondary, but listed in campaigns. In a custom goal it can still be used for bidding")
    problems.sort(key=lambda p: p["level"] != "fix")
    print(json.dumps({"platforms": summary, "problems": problems, "warnings": ["Kinds are guessed from category and name. Correct the category where the guess is wrong",
                      "Two purchase actions can be right, for example for two shops. Check whether one order reaches both"]}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
