#!/usr/bin/env python3
"""Explain the difference between store or backend revenue and MMP revenue, one transaction at a time. Standard library only."""
import argparse, csv, io, json, re, statistics, sys
from collections import defaultdict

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


def load(path, idc, valc, curc, a):
    header, rows = read_table(path, a.delimiter)
    need(header, [idc, valc, curc], path)
    if curc:
        cur = {clean(r[curc]).upper() for r in rows} - {""}
        if len(cur) > 1:
            raise ValueError(f"{path}: several currencies {sorted(cur)}. Convert to one currency, or compare one at a time")
    return header, rows, numbers(rows, valc, a.decimal)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("backend", help="paid transactions from the store, billing tool, or own backend")
    ap.add_argument("mmp", help="raw revenue events from the MMP for the same days")
    ap.add_argument("--backend-id", required=True)
    ap.add_argument("--backend-value", required=True)
    ap.add_argument("--mmp-id", required=True)
    ap.add_argument("--mmp-value", required=True)
    ap.add_argument("--backend-currency")
    ap.add_argument("--mmp-currency")
    ap.add_argument("--by", default="", help="backend columns to split by, such as 'Platform,Type,Country'")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    bh, brows, bval = load(a.backend, a.backend_id, a.backend_value, a.backend_currency, a)
    _, mrows, mval = load(a.mmp, a.mmp_id, a.mmp_value, a.mmp_currency, a)
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    need(bh, by, a.backend)

    warnings = []
    def split(rows, values, idc, name):
        sales, refunds, no_id, empty = defaultdict(list), 0.0, 0.0, 0
        for i, (r, v) in enumerate(zip(rows, values)):
            key = clean(r[idc])
            if v is None or v == 0:
                empty += 1
            elif v < 0:
                refunds += v
            elif not key:
                no_id += v
            else:
                sales[key].append((v, i))
        if empty:
            warnings.append(f"{name}: {empty} rows without a value or with value 0 were left out (trials, test events, or lost values)")
        return sales, refunds, no_id
    bs, bref, bno = split(brows, bval, a.backend_id, "backend")
    ms, mref, mno = split(mrows, mval, a.mmp_id, "MMP")
    btotal = sum(v or 0 for v in bval)
    mtotal = sum(v or 0 for v in mval)
    if not bs or not ms:
        raise ValueError("one file has no positive transactions with an ID")

    both = set(bs) & set(ms)
    missing = {k: sum(v for v, _ in bs[k]) for k in bs if k not in both}
    extra = sum(v for k in ms if k not in both for v, _ in ms[k])
    dup = diff = 0.0
    dup_n, mixed, ratios = 0, 0, []
    for k, rows in ms.items():
        # One MMP row belongs to each backend row of the ID, the one with the closest value. Every other row is a possible duplicate.
        left, kept = [v for v, _ in rows], 0.0
        for b in ([v for v, _ in bs[k]] if k in both else left[:1]):
            if left:
                kept += left.pop(min(range(len(left)), key=lambda n: abs(left[n] - b)))
        dup += sum(left)
        dup_n += len(left)
        mixed += bool(left) and len({v for v, _ in rows}) > 1
        if k not in both:
            extra -= sum(left)
        else:
            b = sum(v for v, _ in bs[k])
            diff += kept - b
            ratios.append(kept / b)
    if any(len(v) > 1 for v in bs.values()):
        warnings.append("backend: some transaction IDs appear more than once. Check for repeated rows before trusting the total")
    if len(both) < 0.2 * min(len(bs), len(ms)):
        warnings.append("Fewer than 20% of IDs match. The files probably use different IDs, such as original transaction ID or purchase token on one side")
    out = {"backend_revenue": round(btotal, 2), "mmp_revenue": round(mtotal, 2), "gap": round(mtotal - btotal, 2), "gap_pct_of_backend": pct(mtotal - btotal, btotal),
           "bridge_backend_to_mmp": {
               "sales_missing_in_mmp": round(-sum(missing.values()), 2), "backend_sales_without_id": round(-bno, 2),
               "sales_only_in_mmp": round(extra, 2), "mmp_sales_without_id": round(mno, 2), "duplicates_in_mmp": round(dup, 2),
               "different_value_for_same_sale": round(diff, 2), "refunds_treated_differently": round(mref - bref, 2)},
           "transactions": {"backend": len(bs), "mmp": len(ms), "matched": len(both), "missing_in_mmp": len(missing), "missing_pct": pct(len(missing), len(bs)),
                            "only_in_mmp": len(ms) - len(both), "duplicate_rows": dup_n},
           "refund_total": {"backend": round(bref, 2), "mmp": round(mref, 2)}}
    if ratios:
        med = statistics.median(ratios)
        near = sum(abs(r - med) <= 0.01 for r in ratios) / len(ratios)
        out["value_ratio_mmp_to_backend"] = {"median": round(med, 3), "share_of_sales_near_median_pct": round(100 * near, 1)}
        if abs(med - 1) > 0.02 and near > 0.6 and med > 1 and dup_n > 0.05 * len(both):
            warnings.append(f"MMP values are about {med:.0%} of the backend value, and {dup_n} rows repeat an ID. Remove the repeats first, then check gross and net")
        elif abs(med - 1) > 0.02 and near > 0.6:
            warnings.append(f"Most MMP values are about {med:.0%} of the backend value. This is a rule (store fee, VAT, net or gross), not lost events")
    if mixed:
        warnings.append(f"{mixed} IDs arrive several times in the MMP with different values. Often the SDK sends gross and the server sends net for the same sale")
    if dup_n > 0.05 * len(bs) and len(missing) > 0.05 * len(bs):
        warnings.append(f"{len(missing)} sales are missing and {dup_n} MMP rows repeat an ID. They hide each other in the total. If the MMP sends the original transaction ID for renewals, the repeats are renewals and not duplicates: compare dates and types before removing anything")
    out["missing_by"] = {}
    for c in by:
        g = defaultdict(lambda: [0.0, 0.0])
        for k, rows in bs.items():
            name = clean(brows[rows[0][1]][c]) or "(empty)"
            g[name][0] += sum(v for v, _ in rows)
            g[name][1] += missing.get(k, 0)
        top = sorted(g.items(), key=lambda x: -x[1][1])[:15]
        out["missing_by"][c] = [{"group": n, "backend_sales": round(t, 2), "missing": round(m, 2), "missing_pct": pct(m, t)} for n, (t, m) in top]
    if mref == 0 and bref < 0:
        warnings.append("The MMP file has no refunds. Check whether the MMP can take negative values, or keep refunds in your own reports")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
