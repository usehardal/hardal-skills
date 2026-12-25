#!/usr/bin/env python3
"""Compare blended, last-click, and platform-reported results for two periods. Standard library only."""
import argparse, json, sys


def ratio(a, b, digits=2):
    return round(a / b, digits) if a is not None and b else None


def change(before, after):
    if before is None or after is None or not before:
        return None
    return round(100 * (after - before) / abs(before), 1)


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def validate(p, i):
    where = p.get("name") or f"period {i + 1}"
    for k in ("name", "days", "revenue", "spend"):
        if k not in p:
            raise ValueError(f"{where}: '{k}' is missing")
    for k in ("days", "revenue", "orders", "new_customers", "new_customer_revenue", "gross_margin"):
        if p.get(k) is not None and (not is_number(p[k]) or p[k] < 0):
            raise ValueError(f"{where}: '{k}' must be a positive number")
    if not p["days"]:
        raise ValueError(f"{where}: 'days' must be above 0")
    if p.get("gross_margin") is not None and not 0 < p["gross_margin"] <= 1:
        raise ValueError(f"{where}: 'gross_margin' must be between 0 and 1, for example 0.55")
    for k in ("spend", "platform_revenue", "last_click_revenue"):
        d = p.get(k)
        if d is not None and (not isinstance(d, dict) or not all(is_number(v) for v in d.values())):
            raise ValueError(f"{where}: '{k}' must be a list of channels with numbers")


def summarise(p):
    spend = sum(p["spend"].values())
    claimed, last = p.get("platform_revenue") or {}, p.get("last_click_revenue") or {}
    new, margin = p.get("new_customers"), p.get("gross_margin")
    return {
        "revenue": p["revenue"], "revenue_per_day": round(p["revenue"] / p["days"], 2),
        "spend": spend, "spend_per_day": round(spend / p["days"], 2),
        "orders": p.get("orders"), "average_order": ratio(p["revenue"], p.get("orders")),
        "new_customers": new,
        "new_customers_per_day": round(new / p["days"], 2) if new is not None else None,
        "mer": ratio(p["revenue"], spend), "ncac": ratio(spend, new),
        "new_customer_mer": ratio(p.get("new_customer_revenue"), spend),
        "break_even_mer": ratio(1, margin),
        "claimed_share_of_revenue_pct": ratio(100 * sum(claimed.values()), p["revenue"], 1) if claimed else None,
        "channels": {c: {"spend": s, "platform_roas": ratio(claimed.get(c), s), "last_click_roas": ratio(last.get(c), s)}
                     for c, s in p["spend"].items()},
    }


def exact(p, k):
    """Unrounded value, so percentage changes are not distorted by rounding."""
    spend = sum(p["spend"].values())
    pairs = {"average_order": (p["revenue"], p.get("orders")), "mer": (p["revenue"], spend),
             "ncac": (spend, p.get("new_customers")), "new_customer_mer": (p.get("new_customer_revenue"), spend)}
    a, b = pairs[k]
    return a / b if a is not None and b else None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config")
    a = ap.parse_args()
    try:
        with open(a.config, encoding="utf-8-sig") as f:
            cfg = json.load(f)
        periods = cfg.get("periods") if isinstance(cfg, dict) else None
        if not isinstance(periods, list) or len(periods) != 2:
            raise ValueError("give exactly two periods, the earlier one first")
        for i, p in enumerate(periods):
            validate(p, i)
    except (OSError, ValueError) as e:
        sys.exit(f"Error: {e}")

    p0, p1 = periods
    b, c = summarise(p0), summarise(p1)
    warnings = []
    if p0["days"] != p1["days"]:
        warnings.append("Periods differ in length. Changes in revenue, spend, orders, and customers use daily averages")
    for p in periods:
        for k in ("platform_revenue", "last_click_revenue"):
            extra = set(p.get(k) or {}) - set(p["spend"])
            if extra:
                warnings.append(f"{p['name']}: {k} has channels without spend: {sorted(extra)}")
    if set(p0["spend"]) != set(p1["spend"]):
        warnings.append("The channels differ between the periods. Check that no spend is missing")

    out_change = {"revenue_pct": change(b["revenue_per_day"], c["revenue_per_day"]),
                  "spend_pct": change(b["spend_per_day"], c["spend_per_day"]),
                  "new_customers_pct": change(b["new_customers_per_day"], c["new_customers_per_day"])}
    if p0.get("orders") is not None and p1.get("orders") is not None:
        out_change["orders_pct"] = change(p0["orders"] / p0["days"], p1["orders"] / p1["days"])
    for k in ("average_order", "mer", "ncac", "new_customer_mer"):
        out_change[k + "_pct"] = change(exact(p0, k), exact(p1, k))

    # Both differences are per day, so the ratio does not depend on the period length.
    d_spend, d_rev = c["spend_per_day"] - b["spend_per_day"], c["revenue_per_day"] - b["revenue_per_day"]
    move = out_change["spend_pct"]
    extra = {"extra_spend_per_day": round(d_spend, 2), "extra_revenue_per_day": round(d_rev, 2)}
    if move is None or abs(move) < 10:
        extra["revenue_per_extra_spend"] = None
        warnings.append("Spend changed by less than 10%, so the return on extra spend cannot be judged")
    else:
        extra["revenue_per_extra_spend"] = round(d_rev / d_spend, 2)
        if d_spend < 0:
            extra["note"] = "Spend fell: this is revenue lost (or, if negative, gained) per unit of spend removed"
        if b["new_customers_per_day"] is not None and c["new_customers_per_day"] is not None:
            d_new = c["new_customers_per_day"] - b["new_customers_per_day"]
            extra["extra_new_customers_per_day"] = round(d_new, 2)
            if d_spend > 0 and d_new > 0:
                extra["cost_per_extra_new_customer"] = round(d_spend / d_new, 2)
    for p, s in ((p0, b), (p1, c)):
        if (s["claimed_share_of_revenue_pct"] or 0) > 100:
            warnings.append(f"{p['name']}: platforms claim more than all revenue, so they count some orders together")
        if s["new_customers"] is not None and s["new_customers"] < 100:
            warnings.append(f"{p['name']}: fewer than 100 new customers, so nCAC moves a lot by chance")
    print(json.dumps({"currency": cfg.get("currency"), "before": {"name": p0["name"], **b}, "after": {"name": p1["name"], **c},
                      "change": out_change, "extra_spend": extra, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
