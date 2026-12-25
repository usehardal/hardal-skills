#!/usr/bin/env python3
"""Split missing conversions into consent choices and technical faults. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict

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


YES = {"yes", "true", "1", "granted", "accepted", "accept", "all", "opt-in", "y"}
NO = {"no", "false", "0", "denied", "rejected", "reject", "refused", "necessary", "opt-out", "n"}


def key(v):
    return re.sub(r"\.0$", "", clean(v).rsplit("/", 1)[-1].lstrip("#")).lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="mode", required=True)
    o = sub.add_parser("orders", help="exact split: orders with the consent choice, and the tracked order IDs")
    o.add_argument("orders")
    o.add_argument("tracked")
    o.add_argument("--order-id", required=True)
    o.add_argument("--consent", required=True, help="column with the choice stored at the order")
    o.add_argument("--tracked-id", required=True)
    o.add_argument("--by", default="", help="columns to split by, such as 'country,browser'")
    o.add_argument("--delimiter")
    t = sub.add_parser("totals", help="estimate from totals only")
    t.add_argument("--orders", type=int, required=True)
    t.add_argument("--tracked", type=int, required=True)
    t.add_argument("--accept-rate", type=float, required=True, help="share of visitors who accepted, such as 0.62")
    t.add_argument("--buyer-ratio-low", type=float, default=0.7, help="how likely refusers are to buy compared with people who accept: low case")
    t.add_argument("--buyer-ratio-high", type=float, default=1.1)
    a = ap.parse_args()
    if a.mode == "totals":
        if not 0 < a.accept_rate <= 1 or not 0 <= a.tracked <= a.orders or not 0 <= a.buyer_ratio_low <= a.buyer_ratio_high or not a.orders:
            ap.error("accept rate must be between 0 and 1, tracked not above orders, and the low ratio not above the high one")
        missing, cases = a.orders - a.tracked, []
        for r in (a.buyer_ratio_low, a.buyer_ratio_high):
            refused = a.orders * (1 - a.accept_rate) * r / ((1 - a.accept_rate) * r + a.accept_rate)
            cases.append(round(min(refused, missing)))
        lo, hi = min(cases), max(cases)
        print(json.dumps({"missing": missing, "missing_pct": pct(missing, a.orders), "from_consent_about": [lo, hi], "from_consent_pct_of_missing": [pct(lo, missing), pct(hi, missing)],
                          "technical_about": [missing - hi, missing - lo], "warnings": ["This is a range built on an assumption about how often refusers buy. Store the choice with each order to measure it",
                          "Some tools receive events without consent in a limited form, or model them. Then the consent part is smaller"]}, indent=2))
        return
    header, rows = read_table(a.orders, a.delimiter)
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    need(header, [a.order_id, a.consent, *by], a.orders)
    th, tr = read_table(a.tracked, a.delimiter)
    need(th, [a.tracked_id], a.tracked)
    got = {key(r[a.tracked_id]) for r in tr} - {""}
    seen, n, odd = set(), Counter(), Counter()
    split = {c: defaultdict(Counter) for c in by}
    for r in rows:
        k = key(r[a.order_id])
        if not k or k in seen:
            continue
        seen.add(k)
        v = clean(r[a.consent]).lower()
        s = "yes" if v in YES else "no" if v in NO else "unknown"
        if s == "unknown" and v:
            odd[v[:40]] += 1
        w = (s, k in got)
        n[w] += 1
        for c in by:
            split[c][clean(r[c]) or "(empty)"][w] += 1
    if not seen & got:
        raise ValueError("no tracked ID matches an order. The files probably use different IDs")
    total, missing = len(seen), sum(v for (_, t), v in n.items() if not t)
    yes = n["yes", True] + n["yes", False]
    warnings = []
    if n["no", True]:
        warnings.append(f"{n['no', True]} orders were tracked although the choice was no. Either the consent check does not work, or limited events without consent are sent on purpose. Show this to the privacy owner")
    if n["unknown", True] + n["unknown", False] > 0.1 * total:
        warnings.append("More than 10% of orders have no readable choice. The split is uncertain")
    if odd:
        warnings.append(f"Unknown consent values: {dict(odd.most_common(8))}")
    if yes and n["yes", False] / yes < 0.02:
        warnings.append("Nearly all orders with consent are tracked. There is little to repair")
    out = {"orders": total, "tracked": total - missing, "missing": missing, "missing_pct": pct(missing, total),
           "missing_because_refused": {"orders": n["no", False], "pct_of_missing": pct(n["no", False], missing)}, "missing_although_accepted": {"orders": n["yes", False], "pct_of_missing": pct(n["yes", False], missing), "pct_of_accepted_orders": pct(n["yes", False], yes)},
           "missing_choice_unknown": {"orders": n["unknown", False], "pct_of_missing": pct(n["unknown", False], missing)}, "tracked_although_refused": n["no", True],
           "accepted_pct_of_orders": pct(yes, total), "best_possible_coverage_pct": pct(total - missing + n["yes", False], total),
           "by": {c: [{"group": g, "orders": sum(x.values()), "accepted_pct": pct(x["yes", True] + x["yes", False], sum(x.values())), "technical_loss_pct_of_accepted": pct(x["yes", False], x["yes", True] + x["yes", False])}
                      for g, x in sorted(d.items(), key=lambda y: -y[1]["yes", False])[:15]] for c, d in split.items()}, "warnings": warnings}
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
