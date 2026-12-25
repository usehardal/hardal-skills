#!/usr/bin/env python3
"""Compare value models on past customers: which early value would have pointed to the real later value? Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from collections import defaultdict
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


def ranks(v):
    order, out, i = sorted(range(len(v)), key=v.__getitem__), [0.0] * len(v), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def corr(x, y):
    mx, my = statistics.fmean(x), statistics.fmean(y)
    a, b = sum((i - mx) ** 2 for i in x), sum((j - my) ** 2 for j in y)
    return sum((i - mx) * (j - my) for i, j in zip(x, y)) / (a * b) ** .5 if a and b else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="one row per past customer, order, or lead")
    ap.add_argument("--models", required=True, help="columns with the value each model would have sent, such as 'revenue,margin,predicted'")
    ap.add_argument("--actual", required=True, help="column with the real later value, such as profit after 180 days")
    ap.add_argument("--campaign", help="campaign or channel column")
    ap.add_argument("--date", help="date column. The older half sets the scale, the newer half is the test")
    ap.add_argument("--spend", help="CSV with spend per campaign for the same people")
    ap.add_argument("--spend-name", default="Campaign")
    ap.add_argument("--spend-value", default="Spend")
    ap.add_argument("--min-rows", type=int, default=30, help="smallest campaign that is compared")
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    models = [m.strip() for m in a.models.split(",") if m.strip()]
    if a.spend and not a.campaign:
        ap.error("--spend needs --campaign")
    header, rows = read_table(a.file, a.delimiter)
    need(header, [*models, a.actual, a.campaign, a.date], a.file)
    if a.actual in models:
        raise ValueError("the actual value cannot be a model too")
    col, act = {m: numbers(rows, m, a.decimal) for m in models}, numbers(rows, a.actual, a.decimal)
    keep = [i for i in range(len(rows)) if act[i] is not None and all(col[m][i] is not None for m in models)]
    warnings = [f"{len(rows) - len(keep)} rows with a missing value were left out"] if len(keep) < len(rows) else []
    split = "no date column: scale and test use the same rows, which flatters every model"
    train = test = keep
    if a.date:
        when = {i: parse_time(rows[i][a.date], a.date_format) for i in keep}
        dated = sorted((i for i in keep if when[i]), key=lambda i: when[i])
        if len(dated) < 0.9 * len(keep):
            raise ValueError("many dates could not be read. Set --date-format")
        half = len(dated) // 2
        train, test = dated[:half], dated[half:]
        split = f"scale from {len(train)} older rows, test on {len(test)} newer rows"
    if len(test) < 100:
        warnings.append("Fewer than 100 rows in the test. Differences between models can be chance")
    if len(test) < 20:
        raise ValueError("too few rows to compare")
    y = [act[i] for i in test]
    total = sum(y)
    if total <= 0:
        raise ValueError("the actual value adds up to 0 or less")
    top = max(1, len(test) // 5)
    best = sum(sorted(y, reverse=True)[:top])
    groups = defaultdict(list)
    if a.campaign:
        for i in test:
            groups[clean(rows[i][a.campaign]) or "(empty)"].append(i)
        groups = {g: v for g, v in groups.items() if len(v) >= a.min_rows}
    spend = {}
    if a.spend:
        h, sr = read_table(a.spend, a.delimiter)
        need(h, [a.spend_name, a.spend_value], a.spend)
        for r, v in zip(sr, numbers(sr, a.spend_value, a.decimal)):
            spend[clean(r[a.spend_name]).lower()] = spend.get(clean(r[a.spend_name]).lower(), 0.0) + (v or 0.0)
        warnings.append("Spend must belong to the same people as the test rows (the newer half if a date is used)")
    def score(g, f):
        s = spend.get(g.lower())
        v = sum(f(i) for i in groups[g])
        return v / s if s else v / len(groups[g])
    usable = [g for g in groups if not spend or spend.get(g.lower())]
    real = {g: score(g, lambda i: act[i]) for g in usable}
    out = {}
    for m in models:
        x = [col[m][i] for i in test]
        base = sum(col[m][i] for i in train)
        factor = sum(act[i] for i in train) / base if base else None
        order = sorted(range(len(test)), key=lambda k: -x[k])
        # Equal values share the credit, so the order of rows in the file does not matter.
        edge = x[order[top - 1]]
        above, ties = [k for k in range(len(x)) if x[k] > edge], [k for k in range(len(x)) if x[k] == edge]
        caught = sum(y[k] for k in above) + sum(y[k] for k in ties) * (top - len(above)) / len(ties)
        rc = corr(ranks(x), ranks(y))
        o = out[m] = {"scale_to_actual": round(factor, 3) if factor is not None else None, "rank_agreement": round(rc, 3) if rc is not None else None, "actual_value_in_models_top_20_pct": pct(caught, total),
                      "best_possible_top_20_pct": pct(best, total), "total_error_after_scaling_pct": pct(sum(x) * factor - total, total) if factor is not None else None, "different_values": len(set(x)), "zero_or_negative_pct": pct(sum(v <= 0 for v in x), len(x))}
        if len(set(x)) < 2:
            warnings.append(f"{m}: always the same value, so it says nothing about value")
        if len(usable) > 1:
            mine = {g: score(g, lambda i: col[m][i]) for g in usable}
            if max(mine.values()) - min(mine.values()) < 1e-9:
                o["campaigns"] = "all equal under this model"
                continue
            r1, r2 = sorted(usable, key=lambda g: -mine[g]), sorted(usable, key=lambda g: -real[g])
            o["campaigns"] = [{"campaign": g, "rank_by_model": r1.index(g) + 1, "rank_by_actual": r2.index(g) + 1} for g in r2[:20]]
            o["campaign_places_wrong"] = sum(abs(r1.index(g) - r2.index(g)) for g in usable)
    flat = [m for m in models if out[m]["rank_agreement"] is not None]
    order = sorted(flat, key=lambda m: -out[m]["actual_value_in_models_top_20_pct"])
    if len(order) > 1 and out[order[0]]["actual_value_in_models_top_20_pct"] - out[order[1]]["actual_value_in_models_top_20_pct"] < 2:
        warnings.append("The two best models are almost equal. Take the simpler one")
    warnings.append("A backtest shows which value describes past customers best. It cannot show how bidding would have changed who came")
    print(json.dumps({"rows_tested": len(test), "method": split, "order_by_top_20_pct": order, "models": out, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
