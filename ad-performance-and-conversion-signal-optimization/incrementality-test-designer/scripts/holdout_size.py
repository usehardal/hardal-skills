#!/usr/bin/env python3
"""Users needed for a random holdout test. Standard library only."""
import argparse, json, math
from statistics import NormalDist


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--conversion-rate", type=float, required=True, help="rate without the ads, for example 0.03")
    ap.add_argument("--lift", type=float, required=True, help="smallest relative lift worth finding, for example 0.10")
    ap.add_argument("--holdout-share", type=float, default=0.5, help="share of users who see no ads")
    ap.add_argument("--confidence", type=float, default=0.90)
    ap.add_argument("--power", type=float, default=0.80)
    ap.add_argument("--reached-share", type=float, default=1.0, help="share of the test group that really sees the ads")
    a = ap.parse_args()
    if not 0 < a.conversion_rate < 1 or a.lift <= 0 or not 0 < a.holdout_share < 1:
        ap.error("rate and holdout share must be between 0 and 1, lift above 0")
    if not 0 < a.reached_share <= 1 or not 0.5 <= a.confidence < 1 or not 0.5 <= a.power < 1:
        ap.error("reached share must be up to 1; confidence and power between 0.5 and 1")
    p0 = a.conversion_rate
    p1 = p0 * (1 + a.lift * a.reached_share)
    if p1 >= 1:
        ap.error("the rate with ads would be 100% or more")
    z = NormalDist().inv_cdf(1 - (1 - a.confidence) / 2) + NormalDist().inv_cdf(a.power)
    h = a.holdout_share
    total = math.ceil(z * z * (p1 * (1 - p1) / (1 - h) + p0 * (1 - p0) / h) / (p1 - p0) ** 2)
    hold = math.ceil(total * h)
    print(json.dumps({"users_total": total, "users_holdout": hold, "users_test": total - hold,
                      "conversions_expected_in_holdout": round(hold * p0),
                      "sales_given_up_if_the_lift_is_real": round(hold * (p1 - p0)),
                      "assumes": "one outcome per user, random split, two-sided test"}, indent=2))


if __name__ == "__main__":
    main()
