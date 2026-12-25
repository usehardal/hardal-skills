---
name: shopify-refund-impact
description: Measure how refunds, returns, and cancellations change real revenue and ROAS by campaign, product group, or country for a Shopify store, and decide whether and how to tell the ad platforms. Use whenever ad platforms still count refunded orders as sales, a campaign sells products with high return rates, someone asks for ROAS after returns or net revenue, or whether refunds can be sent to Meta or Google, even if they only say "half of it comes back".
---

# Shopify refund impact

Show what campaigns earn after returns. Ad platforms keep the value of the day of purchase, so a campaign that sells products with many returns can look like the winner.

Reply in the user's language.

## Workflow

### 1. Check that it matters

Ask for the refund rate first. Below about 3% with little difference between campaigns, a note in the report is enough and no new signal is needed. Say so and stop there.

### 2. Get the data

- Shopify orders export with `Total` and `Refunded Amount`, over at least three months
- A column to split by. The export has no campaign, so it must be joined from UTM data or an app. Without it, use country, product type, or discount code.
- Spend per campaign for the same order dates

Names, emails, and addresses are not needed, so ask the user to remove them. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md). Shopify exports repeat an order for every product and leave the order fields empty there. The scripts count each order once. The export also contains test orders, so remove them first.

### 3. Calculate

```bash
python3 scripts/refund_impact.py orders_export.csv --by "Campaign,Shipping Country" \
  --spend spend.csv --mature-days 45
```

Set `--mature-days` to the return period plus the usual processing time. Young orders look too good because their returns are still on the way; compare `older_orders_refund_rate_pct` with the total. Add `--decimal ,` for amounts like `1.000,50`.

### 4. Decide what to do with it

| Finding | Action |
|---|---|
| Rank of campaigns stays the same | Raise the ROAS target: current target ÷ (1 − refund share). With 20% refunds, a target of 4.0 becomes 5.0. No new signal. |
| Rank changes and one product group explains it | Separate campaigns or targets for this group; check size guide and product page |
| Rank changes across campaigns | Send values that already include the expected returns, or adjust values where the platform allows it |
| Fully refunded orders cluster in one source | Check for fraud or misleading ads |

Read [platform-rules.md](references/platform-rules.md) before naming an adjustment. Not every platform accepts refunds, and each has a time limit. An expected value sent at purchase, such as order value times one minus the usual refund rate of that product, reaches all platforms in time. It must not be combined with later corrections, or returns are counted twice.

## Output

```markdown
# Refund impact: [store], [dates]
**Short answer:** X% of revenue is refunded. After returns, [campaign] falls from rank 1 to 4.

| Group | Orders | Revenue | Refund rate | Kept | ROAS before | ROAS after | Rank |
## What this means for budget
## Should the platforms know?
| Platform | Possible? | Time limit | Recommended way |
## Limits
[young orders, orders without campaign, small groups]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Revenue after returns is not profit. Name product cost and shipping as the next step if the user wants profit.
