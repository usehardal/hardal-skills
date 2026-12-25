---
name: shopify-attribution-gap-audit
description: Find out how many Shopify orders have no usable traffic source because they appear as Direct, Unknown, Unattributed, a payment page, or the store's own domain, and why. Use whenever too much Shopify revenue sits in direct, orders have no conversion summary or UTM, sales by source look wrong, or someone asks where their orders really come from, even if they only say "half of our sales are direct".
---

# Shopify attribution gap audit

Separate orders with a real unknown source from orders whose source was lost on the way. Only the second group can be repaired.

Reply in the user's language.

## Workflow

### 1. Get the data

Orders with referrer, landing page, and UTM data. The normal orders export does not contain them. Sources, best first:

1. Shopify's customer journey data through a connected MCP or the API
2. An app or report export with order, referrer, and landing page
3. A Shopify sales report by referrer or marketing channel (totals only)

Names, emails, and addresses are not needed, so ask the user to remove them. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Also ask for the store's own domains, checkout domain, email tool, and link habits (are UTMs used in email, social, and influencer links?).

### 2. Sort the orders

```bash
python3 scripts/source_gap.py orders_with_source.csv --referrer "Referring Site" --landing "Landing Site" \
  --own-domains "mystore.eu,mystore.myshopify.com" --by "Payment Method,Device"
```

`repairable_pct` covers payment pages, own domains, and click IDs without a campaign name. `not_website_orders` never had a visit.

### 3. Explain

| Pattern | Likely cause | Fix |
|---|---|---|
| Payment page as source | Return from PayPal, Klarna, or a bank starts a new visit | `shopify-payment-referral-audit` when it is available |
| Own domain as source | Domain change between shop, landing page tool, and checkout | Cross-domain setup |
| Direct after email or SMS sends | Links without UTM | UTM in the email tool |
| Direct in in-app browsers | Social app hides the referrer | UTM on every ad and bio link |
| No journey data at all | Cookies refused, draft or POS order, or data not ready yet | Wait 48 hours; see [platform-rules.md](references/platform-rules.md) |
| Direct on brand days | Real demand from people who know the shop | None. Say so. |

Do not turn unknown orders into a channel by guessing. A share-out in the ratio of the known channels is only an assumption and must be marked as one.

### 4. Check the definition

Shopify, GA4, and ad platforms use different rules for direct and different time windows. Before comparing two reports, write down the attribution model of each.

## Output

```markdown
# Attribution gap: [store], [dates]
**Short answer:** X% of website revenue has no usable source. About Y points can be repaired.

| Group | Orders | Revenue | Repairable? | Main reason |
## Causes with evidence
## Fixes in order
| Fix | Affects about | Owner | How to check |
## What will stay unknown
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
