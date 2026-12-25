#!/usr/bin/env python3
"""Measure the net tracking gap from the user's own counts."""
import argparse, json


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--backend-orders", type=int, required=True, help="web orders in the backend")
    p.add_argument("--tracked-orders", type=int, required=True, help="unique tracked purchases, same period")
    p.add_argument("--aov", type=float, help="average order value")
    p.add_argument("--currency", default="")
    p.add_argument("--consent-rate", type=float, help="0 to 1, share of visitors who accept")
    a = p.parse_args()
    if a.backend_orders <= 0 or a.tracked_orders < 0:
        p.error("backend orders must be above 0 and tracked orders cannot be negative")
    if a.consent_rate is not None and not 0 <= a.consent_rate <= 1:
        p.error("consent rate must be between 0 and 1")
    gap = a.backend_orders - a.tracked_orders
    out = {"net_untracked_orders": gap, "net_gap_percent": round(100 * gap / a.backend_orders, 1),
           "formula": f"({a.backend_orders} - {a.tracked_orders}) / {a.backend_orders}",
           "reading": "over-counting: look for duplicates" if gap < 0 else "net gap: duplicates may hide more loss"}
    if a.aov is not None:
        out["order_value_not_visible"] = {"amount": round(gap * a.aov, 2), "currency": a.currency,
                                          "note": "Revenue missing from reports. The sales happened, so this is not lost income."}
    if a.consent_rate is not None:
        out["visits_without_consent_percent"] = round(100 * (1 - a.consent_rate), 1)
        out["consent_note"] = "Exposure only. This is not the share of conversions lost."
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
