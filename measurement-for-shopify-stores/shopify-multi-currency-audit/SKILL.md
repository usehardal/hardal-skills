---
name: shopify-multi-currency-audit
description: Check whether Shopify orders paid in other currencies are reported with the right value in GA4, Meta, Google Ads, or TikTok. Use whenever a store sells through Shopify Markets or in several currencies, revenue from one country looks far too high or low, currency is missing or always the same, or ROAS differs strangely by country, even if they only say "Sweden looks amazing in GA4".
---

# Shopify multi-currency audit

An order of 1,150 Swedish kronor that is reported as €1,150 is ten times too big. It then teaches the ad platform that Swedish customers are worth ten others.

Reply in the user's language.

## Workflow

### 1. Get the data

- Orders with the amount in **shop currency** and in the **customer's currency**. The normal export has only the shop currency, so use the API or a connected MCP for the second.
- Tracked purchases with order ID, value, and the currency sent with the event. In GA4, reports show converted values; the original currency is in the BigQuery export or in a recorded test order.

Names, emails, and addresses are not needed, so ask the user to remove them. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Compare

```bash
python3 scripts/currency_check.py orders.csv tracked.csv --order-id Name --shop-value Total \
  --customer-value presentment_total --customer-currency presentment_currency --shop-currency EUR \
  --tracked-id transaction_id --tracked-value value --tracked-currency currency
```

Add `--decimal ,` for amounts like `1.000,50`. Results per order:

- **customer amount labelled as another currency:** the dangerous fault. Value and currency come from different places.
- **shop amount labelled as another currency:** the same fault in reverse
- **right:** both fit, in either currency
- Small differences come from the exchange rate of the day, rounding, tax, or shipping, not from a wrong currency.

### 3. Explain

Read [platform-rules.md](references/platform-rules.md) for the three amounts Shopify keeps (what the customer pays, shop currency, payout) and how each platform converts. Typical causes: a fixed currency in a tag, the value from the checkout but the currency from the shop settings, one Google Ads action without currency, or two apps that send different amounts.

### 4. Decide one rule

Send value and currency of the **same** amount. Either the customer's amount with its currency, or the shop amount with the shop currency, in every tool alike. The second makes comparison with Shopify reports easier. Decide also whether tax and shipping are included, and write it down.

After a fix, bidding by value needs some time, and countries that looked great will fall. Prepare the team for that.

## Output

```markdown
# Currency check: [store], [dates]
**Short answer:** X% of orders have a wrong value. [Country] is reported Y times too high.

| Customer currency | Orders | Real revenue | Reported | Factor | Fault |
## Cause
## Rule
[one worked example with an order]
## Effect on ads
[campaigns or countries that were judged wrongly]
## Test orders
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
