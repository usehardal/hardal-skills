---
name: shopify-new-customer-roas
description: Split campaign revenue into new and returning customers for a Shopify store, and calculate new customer ROAS and cost per new customer. Use whenever high ROAS campaigns may only reach people who would buy anyway, brand search or retargeting looks too good, growth stalls although ROAS is fine, or someone asks for nCAC, new customer ROAS, or existing customer settings in Meta and Google, even if they only say "are these ads bringing anyone new?".
---

# Shopify new customer ROAS

Find out which campaigns bring first-time customers and which mostly collect sales from people who already know the shop. Total ROAS mixes the two.

Reply in the user's language.

First check that this fits: products bought once (mattresses, wedding dresses) have few returning customers. Then normal ROAS already says enough.

## Workflow

### 1. Get the data

- **All** orders for at least 12 months before the period, because a customer is only new if no earlier order exists. Customer ID or email is used to compare and never printed.
- A campaign per order. The Shopify export has none, so join it from UTM data or an app.
- Spend per campaign for the reported period

The user can replace emails with a customer ID or a hash. If the file has the customer's order number, use `--order-index` and no history is needed; check that the first order is 1 and not 0. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Calculate

```bash
python3 scripts/new_customer_roas.py all_orders.csv --campaign Campaign --customer Email \
  --start 2026-10-01 --end 2026-11-30 --spend spend.csv
```

Read `warnings`: a short history makes too many customers look new. Orders without a campaign stay in `whole_shop`, which is the figure to trust most.

### 3. Judge

- Compare **cost per new customer** with the profit of the first order, or with later profit if the user has it. ROAS alone does not answer this.
- High ROAS with few new customers is normal for brand search and retargeting. It is a reason to limit budget, not to switch off at once.
- Low ROAS with many new customers can be the growth engine.
- Campaigns with fewer than about 30 orders are only a hint.
- "New" in GA4 means a new visitor, not a new buyer. Do not use it here.

Whether returning customers would have bought without the ad needs a test: `incrementality-test-designer` when it is available.

### 4. Turn it into settings

Read [platform-rules.md](references/platform-rules.md) for what Google and Meta offer now. Options changed in 2026, so check that a setting exists in the account before recommending it. The base is the same everywhere: a current customer list and a new or returning flag with the purchase.

## Output

```markdown
# New customer ROAS: [store], [dates]
**Short answer:** X% of ad revenue comes from returning customers. [Campaign] looks strongest, but brings Y% new customers.

| Campaign | Spend | ROAS | New customers | New customer ROAS | Cost per new customer |
## Whole shop
## Budget decision
[one move now, how to check it after four weeks]
## Settings and signals to add
## Limits
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
