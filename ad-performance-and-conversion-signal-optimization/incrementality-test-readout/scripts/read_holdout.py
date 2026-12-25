#!/usr/bin/env python3
"""Read a finished user holdout or platform lift test from group totals. Standard library only."""
import argparse, json, math
from statistics import NormalDist


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test-users", type=int, required=True)
    ap.add_argument("--test-conversions", type=int, required=True)
    ap.add_argument("--control-users", type=int, required=True)
    ap.add_argument("--control-conversions", type=int, required=True)
    ap.add_argument("--planned-test-share", type=float, help="planned share of users in the test group, such as 0.8")
    ap.add_argument("--spend", type=float)
    ap.add_argument("--value-per-conversion", type=float)
    ap.add_argument("--break-even-roas", type=float, help="1 divided by the margin after returns and order costs")
    ap.add_argument("--confidence", type=float, default=0.90)
    a = ap.parse_args()
    n1, x1, n0, x0 = a.test_users, a.test_conversions, a.control_users, a.control_conversions
    if min(n1, n0) < 1 or not 0 <= x1 <= n1 or not 0 <= x0 <= n0 or not 0.5 <= a.confidence < 1:
        ap.error("users must be above 0, conversions between 0 and users, confidence between 0.5 and 1")
    p1, p0 = x1 / n1, x0 / n0
    z = NormalDist().inv_cdf(1 - (1 - a.confidence) / 2)
    se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    d = p1 - p0
    lo, hi = d - z * se, d + z * se
    warnings = []
    if min(x1, x0) < 30:
        warnings.append("Fewer than 30 conversions in one group. The range is only rough")
    if a.planned_test_share:
        if not 0 < a.planned_test_share < 1:
            ap.error("--planned-test-share must be between 0 and 1")
        q, n = a.planned_test_share, n1 + n0
        if abs(n1 - n * q) / math.sqrt(n * q * (1 - q)) > 3.3:
            warnings.append("The group sizes do not fit the planned split. Something removed users from one group; do not trust the result before this is explained")
    out = {"rate_test_pct": round(100 * p1, 3), "rate_control_pct": round(100 * p0, 3), "lift_pct": round(100 * d / p0, 1) if p0 else None,
           "extra_conversions": round(d * n1, 1), "extra_conversions_range": [round(lo * n1, 1), round(hi * n1, 1)], "confidence": a.confidence,
           "result": "clear increase" if lo > 0 else "clear decrease" if hi < 0 else "not clear"}
    if a.spend:
        out["cost_per_extra_conversion"] = round(a.spend / (d * n1), 2) if d > 0 else None
        if a.value_per_conversion:
            r = [round(v * n1 * a.value_per_conversion / a.spend, 2) for v in (d, lo, hi)]
            out["iroas"], out["iroas_range"] = r[0], r[1:]
            if a.break_even_roas:
                b = a.break_even_roas
                out["against_break_even"] = "above" if r[1] > b else "below" if r[2] < b else "not decided"
    warnings.append("Users who saw no ad in the test group must stay in the count. Removing them breaks the comparison")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
