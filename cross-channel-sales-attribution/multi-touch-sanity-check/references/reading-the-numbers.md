# Reading the numbers

## Definitions used here

| Metric | Formula | Watch out |
|---|---|---|
| MER | Net revenue / total ad spend | Includes repeat and organic sales. A strong customer base makes it look good. |
| nCAC | Total ad spend / new customers | Some teams add agency and discount costs. Say which costs are in. |
| New customer MER | New customer revenue / total ad spend | Stricter than MER. Needs a reliable "first order" flag. |
| Extra revenue per extra spend | Change in revenue / change in spend | Season, price, and stock also move it. Not proof of cause. |
| Platform ROAS | Platform-claimed revenue / its spend | Several platforms can claim one order. |
| Claimed share | All claimed revenue / net revenue | Above 100% proves overlap. Below 100% proves nothing. |
| Break-even MER | 1 / gross margin | Covers product cost and ads only, not other costs. |

## What each view misses

- **Last click:** demand created earlier, view-only influence, sales without consent or on another device. It favours brand search, retargeting, and email.
- **Platform reports:** other channels, and what would have happened anyway. They include estimates.
- **GA4 data-driven:** still limited to what GA4 observed, and credit can change for days after the sale.
- **Blended numbers:** which channel worked. They also move with season, price, PR, and stock.

GA4 currently offers data-driven, paid and organic last click, and Google paid channels last click. First click, linear, time decay, and position-based were removed in 2023, so do not ask for them.

## Patterns

| What you see | Likely reading | Next check |
|---|---|---|
| Platform ROAS up, MER flat, new customers flat | Platforms claim more of the same sales, often through retargeting or brand | Share of spend on existing customers and brand search |
| Platform ROAS down, MER and new customers up | Tracking or window change, or the platform gets less credit than it earns | Consent, CAPI, and attribution setting changes |
| MER up, new customers down | Living on repeat buyers, or spend was cut | New customer revenue, next months' repeat sales |
| Spend up, nCAC up strongly | Extra spend reaches less interested people | Frequency, audience size, creative age |
| Everything up at the same time | Growth, or season | Same period last year |
| Last click down, MER stable | Measurement loss | Tracking audit |
| All views down | Demand, price, stock, or site problem | Conversion rate, stock, site changes |

These are starting points. Name at least one other explanation before recommending a budget change.

Sources: [GA4 attribution models](https://support.google.com/analytics/answer/10596866), [GA4 data freshness](https://support.google.com/analytics/answer/11198161), [Google Ads Conversion Lift](https://support.google.com/google-ads/answer/12003020).
