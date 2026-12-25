#!/usr/bin/env python3
"""Work out conversion value factors and ROAS targets from an order export. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict
from datetime import datetime, timedelta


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


def number(text, decimal):
    s = re.sub(r"[^\d.,-]", "", text or "")
    if not s:
        return None
    if re.search(r",\d{1,2}$" if decimal == "." else r"\.\d{1,2}$", s):
        raise ValueError(f"'{text}' does not fit --decimal '{decimal}'. Use --decimal '{',' if decimal == '.' else '.'}'")
    s = s.replace(".", "").replace(",", ".") if decimal == "," else s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def check_thousands(values, decimal):
    """Stop when every separator looks like a thousands mark, because 12.345 would be read as 12."""
    mark = "." if decimal == "." else ","
    seen = [v.strip() for v in values if v and mark in v]
    if seen and all(re.search(re.escape(mark) + r"\d{3}\D*$", v) for v in seen):
        raise ValueError(f"values such as '{seen[0]}' look like thousands, not decimals. Use --decimal '{',' if decimal == '.' else '.'}'")


def parse_date(text, fmt):
    try:
        t = (text or "").strip()
        d = datetime.strptime(t, fmt) if fmt else datetime.fromisoformat(re.sub(r" ?([+-]\d\d):?(\d\d)$", r"\1:\2", re.sub(r" ?(UTC|Z)$", "+00:00", t)))
        return d.replace(tzinfo=None)
    except ValueError:
        return None


def shrink(rate, n, overall, k):
    """Pull small groups towards the overall figure. A group of k orders counts half."""
    return (n * rate + k * overall) / (n + k)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--value", required=True, help="order value without VAT")
    ap.add_argument("--cost", help="product cost column")
    ap.add_argument("--margin-rate", type=float, help="margin before returns and extra costs, if there is no cost column (0.45)")
    ap.add_argument("--refund", help="refunded amount column, without VAT")
    ap.add_argument("--returned-goods-lost", action="store_true", help="returned goods cannot be sold again")
    ap.add_argument("--extra-cost-rate", type=float, default=0, help="shipping, payment, packaging as a share of value (0.08)")
    ap.add_argument("--segments", default="", help="columns to compare, separated by commas")
    ap.add_argument("--customer")
    ap.add_argument("--date")
    ap.add_argument("--date-format")
    ap.add_argument("--horizon", type=int, default=180, help="days counted as lifetime value")
    ap.add_argument("--current-roas", type=float, help="current target or result on revenue; 4.0 means 400%%")
    ap.add_argument("--min-orders", type=int, default=50)
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if bool(a.cost) == (a.margin_rate is not None):
        ap.error("give either --cost or --margin-rate")
    if a.margin_rate is not None and not 0 < a.margin_rate < 1:
        ap.error("--margin-rate must be between 0 and 1, for example 0.45")
    if not 0 <= a.extra_cost_rate < 1:
        ap.error("--extra-cost-rate must be between 0 and 1, for example 0.08")
    if bool(a.customer) != bool(a.date):
        ap.error("lifetime value needs both --customer and --date")
    if a.min_orders < 1 or a.horizon < 1:
        ap.error("--min-orders and --horizon must be above 0")

    header, rows = read_table(a.file, a.delimiter)
    segs = [s.strip() for s in a.segments.split(",") if s.strip()]
    missing = [c for c in [a.value, a.cost, a.refund, a.customer, a.date, *segs] if c and c not in header]
    if missing:
        raise ValueError(f"columns not found: {missing}. Columns in the file: {header}")

    for c in (a.value, a.cost, a.refund):
        if c:
            check_thousands([r[c] for r in rows], a.decimal)
    warnings, orders = [], []
    skipped = no_cost = over = 0
    for r in rows:
        v = number(r[a.value], a.decimal)
        if v is None or v <= 0:
            skipped += 1
            continue
        refund = max(0.0, abs(number(r[a.refund], a.decimal) or 0)) if a.refund else 0.0
        if refund > v:
            over += 1
            refund = v
        if a.cost:
            c = number(r[a.cost], a.decimal)
            if c is None:
                no_cost += 1
                continue
        else:
            c = v * (1 - a.margin_rate)
        if not a.returned_goods_lost:
            c *= 1 - refund / v
        orders.append({"v": v, "refund": refund, "profit": v - refund - c - v * a.extra_cost_rate, "row": r})
    if skipped:
        warnings.append(f"{skipped} rows without a positive value were left out")
    if no_cost:
        warnings.append(f"{no_cost} orders without a cost were left out. If they belong to certain products, results are skewed")
    if over:
        warnings.append(f"{over} refunds are larger than the order value. Check whether refunds include VAT")
    if not orders:
        raise ValueError("no usable orders")

    n, revenue = len(orders), sum(o["v"] for o in orders)
    profit = sum(o["profit"] for o in orders)
    factor = profit / revenue
    out = {"orders": n, "net_revenue_before_refunds": round(revenue, 2), "average_order": round(revenue / n, 2),
           "refund_share_pct": round(100 * sum(o["refund"] for o in orders) / revenue, 1),
           "profit_before_ads": round(profit, 2), "average_factor": round(factor, 3)}
    if factor > 0:
        t = {"break_even_roas_on_revenue": round(1 / factor, 2), "break_even_roas_on_profit_value": 1.0}
        if a.current_roas:
            t["current_roas_on_revenue"] = a.current_roas
            t["same_efficiency_on_profit_value"] = round(a.current_roas * factor, 2)
            if a.current_roas * factor < 1:
                warnings.append("The current ROAS is below break-even on the first order")
        out["targets"] = t
    else:
        warnings.append("Orders lose money before ad spend. Fix price, cost, or returns before changing bids")

    out["segments"] = {}
    for s in segs:
        groups = defaultdict(list)
        for o in orders:
            groups[(o["row"][s] or "").strip() or "(empty)"].append(o)
        table, off = [], 0.0
        for name, g in groups.items():
            gv = sum(o["v"] for o in g)
            raw = sum(o["profit"] for o in g) / gv
            adj = shrink(raw, len(g), factor, a.min_orders)
            if factor > 0 and abs(adj / factor - 1) >= 0.2:
                off += gv
            table.append({"group": name, "orders": len(g), "average_order": round(gv / len(g), 2),
                          "refund_share_pct": round(100 * sum(o["refund"] for o in g) / gv, 1),
                          "measured_factor": round(raw, 3), "suggested_factor": round(adj, 3), "small": len(g) < a.min_orders})
            if adj <= 0:
                warnings.append(f"{s} '{name}' loses money. Do not send a negative value; exclude it or fix the price")
        table.sort(key=lambda x: -x["orders"])
        out["segments"][s] = {"revenue_share_off_by_20_pct": round(100 * off / revenue, 1) if factor > 0 else None,
                              "groups": table[:25], "groups_not_shown": max(0, len(table) - 25)}
        if len(table) > 25:
            warnings.append(f"'{s}' has {len(table)} groups. Combine them; too many groups give unstable factors")

    if a.customer:
        people, bad = defaultdict(list), 0
        for o in orders:
            d, c = parse_date(o["row"][a.date], a.date_format), (o["row"][a.customer] or "").strip()
            if d is None or not c:
                bad += 1
                continue
            people[c].append((d, o))
        if bad:
            warnings.append(f"{bad} orders without a readable date or customer are not in the lifetime value")
        if not people:
            raise ValueError("no order has a readable date and customer. Set --date-format")
        last = max(d for v in people.values() for d, _ in v)
        first_all = min(d for v in people.values() for d, _ in v)
        done = []
        for v in people.values():
            v.sort(key=lambda x: x[0])
            start = v[0][0]
            if start + timedelta(days=a.horizon) <= last:
                total = sum(o["profit"] for d, o in v if d <= start + timedelta(days=a.horizon))
                done.append((v[0][1], total))
        if not done:
            warnings.append(f"No customer has {a.horizon} days of history. Use a longer export or a shorter --horizon")
        else:
            fp = sum(o["profit"] for o, _ in done)
            fv = sum(o["v"] for o, _ in done)
            tp = sum(t for _, t in done)
            ltv_factor = tp / fv
            ltv = {"horizon_days": a.horizon, "customers": len(done), "first_order_profit": round(fp / len(done), 2),
                   "profit_in_horizon": round(tp / len(done), 2), "factor_on_first_order_value": round(ltv_factor, 3),
                   "multiple_of_first_order_profit": round(tp / fp, 2) if fp > 0 else None, "by_first_order": {}}
            for s in segs:
                g = defaultdict(list)
                for o, t in done:
                    g[(o["row"][s] or "").strip() or "(empty)"].append((o, t))
                ltv["by_first_order"][s] = [
                    {"group": k, "customers": len(x),
                     "suggested_factor": round(shrink(sum(t for _, t in x) / sum(o["v"] for o, _ in x), len(x), ltv_factor, a.min_orders), 3)}
                    for k, x in sorted(g.items(), key=lambda y: -len(y[1]))[:25]]
            out["lifetime_value"] = ltv
            warnings.append(f"The first order in the file counts as the customer's first. Customers from before {first_all.date()} may "
                            "look new. Filter to customers who really started in this period if you can")
    if n < 200:
        warnings.append("Fewer than 200 orders: treat the factors as a rough guide")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
