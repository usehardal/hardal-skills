---
name: shopify-tracking-loss-audit
description: Compare real Shopify orders with what GA4, Meta, Google Ads, TikTok, or another tool recorded, order by order, and show how much is missing, where, and why. Use whenever a Shopify store asks how many of its orders analytics sees, Shopify and GA4 revenue differ, purchases dropped without a fall in sales, or someone wants a first tracking check, even if they only say "GA4 shows less than Shopify".
---

# Shopify tracking loss audit

Answer one question with numbers: how many real orders do your tools see? This is the best first check for a Shopify store. The more detailed skills start from its result.

Reply in the user's language.

## Workflow

### 1. Get the data

- Shopify orders export, two to four full weeks that ended at least three days ago
- From each tool: recorded purchases with order name or ID. For ad platforms, use received events, not attributed purchases. An ad platform only claims its own share, so its attributed number must be lower than all orders.

Names, emails, and addresses are not needed, so ask the user to remove them. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md). Shopify exports repeat an order for every product and leave the order fields empty there. The scripts count each order once. The export also contains test orders, so remove them first.

### 2. Compare

```bash
python3 scripts/order_coverage.py orders_export.csv --tool "GA4=ga4.csv:Transaction ID" \
  --tool "Meta=meta.csv:order_id" --by "Payment Method,Shipping Country" \
  --exclude "Source=pos|shopify_draft_order"
```

If almost nothing matches, compare one order by hand: Shopify has a name (`#1001`) and an internal ID, and tools store one or the other (`--order-id Id`). Only totals available? Compare per day and say that causes stay open.

### 3. Explain the gap

Read [platform-rules.md](references/platform-rules.md), then sort the missing orders:

1. **Cannot be seen by a website tool:** POS, drafts, renewals, some AI channel checkouts
2. **Consent refused:** expected and not an error
3. **Technical:** checkout type, blockers, broken pixel, app conflict
4. **Definition:** test orders, currency, time zone, cancelled orders

Only group 3 can be repaired, and parts of 1. Without consent data, give the split between 2 and 3 as open. `consent-loss-breakdown` can estimate it when it is available.

There is no fixed normal value. A share that suddenly changes is more alarming than a stable gap.

### 4. Point to the next step

| Finding | Continue with |
|---|---|
| One payment method is low | `shopify-checkout-coverage` |
| More purchases than orders | `shopify-purchase-dedup-audit` |
| Fell after a banner change | `shopify-consent-impact` |
| Values are wrong for some countries | `shopify-multi-currency-audit` |
| Orders are there, source is missing | `shopify-attribution-gap-audit` |

Name a skill only if it is available. Otherwise describe the check in one line.

## Output

```markdown
# Tracking loss: [store], [dates]
**Short answer:** of N website orders, GA4 saw X% and Meta received Y%. Z% of the gap can probably be repaired.

| Tool | Orders seen | Share | Missing revenue | Repeated or unknown IDs |
## Where orders are missing
## Why
| Reason | Orders | Repairable? | Confirmed or likely |
## What this distorts
[decisions affected, such as budget by channel]
## Next three steps
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Do not promise 100%.
