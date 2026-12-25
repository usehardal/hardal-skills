# Method and platform minimums

Checked in December 2026.

## Google Ads

| Topic | What Google states |
|---|---|
| Target ROAS, Search and Shopping | At least 15 conversions in the past 30 days |
| Display | At least 15 conversions with valid values in the past 30 days |
| Demand Gen | 50 in 35 days with 10 in the last 7, or 100 in 35 days in the account |
| Video action | 30 in 30 days |
| App | 10 per day or 300 in 30 days |
| Values before switching | One page says 4 weeks or 3 conversion cycles, another 4 weeks or 1 to 2 cycles, whichever is longer. Use the longer reading. |
| Variety | At least two different values above zero |

These are minimums, not a sign that results will be stable. When judging ROAS, leave out the most recent days, because late conversions are still missing.

Other tools to know: **conversion value rules** change values by audience, location, or device without a developer. Good for a country or new-customer difference. **Conversions with cart data** report profit when product cost is in Merchant Center. Do not apply the same difference twice, once in the value and once in a rule.

## Meta

- Value optimisation uses the goal `VALUE` and the purchase `value`. A minimum ROAS can be set with it.
- Eligibility is decided per ad account. Check whether "Maximise value" is offered in the ad set.
- `net_revenue` exists for margin, but do not count on campaigns optimising on it.

## TikTok

Confirm the requirements in Ads Manager.

## Reasoning

- **Factor** = (value − refunds − product cost − order costs) / value, per group.
- **Break-even ROAS on revenue** = 1 / factor. With a factor of 0.40 it is 250%.
- **Break-even ROAS on profit value** = 100%.
- Break-even on the first order is too strict if customers come back, and too loose if fixed costs are high. Let the user decide how much profit per order to give up for growth.
- **VAT:** European shop totals often include it. A 19% or 25% VAT left in the value overstates margin, and differs by country, which looks like a real country difference. Remove it first.

## Traps

- Using list margin and forgetting returns. Fashion can lose the whole advantage of a "high-margin" category that way.
- Lifetime value from old customers applied to new ones from a discount campaign. Compare the same kind of first order.
- Too many splits. Category by country by device leaves five orders per cell.
- Factors that never get updated. Set a quarterly date and an owner.
- Values changing during a promotion week, then judging the switch by it.

Sources: [Target ROAS](https://support.google.com/google-ads/answer/6268637), [value-based bidding practices](https://support.google.com/google-ads/answer/14792795), [value rules](https://support.google.com/google-ads/answer/10518330), [cart data](https://support.google.com/google-ads/answer/9028254), [Meta bid strategies](https://developers.facebook.com/docs/marketing-api/bidding/overview/bid-strategy), [Meta custom data](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/custom-data).
