---
name: shopify-checkout-coverage
description: Find out which Shopify orders are missing in Meta, GA4, Google Ads, or TikTok by checkout type, such as Shop Pay, PayPal, Apple Pay, Klarna, draft orders, subscriptions, or point of sale, and why. Use whenever purchase events are lost in express or accelerated checkouts, tracking looks fine for card payments but not for others, or a store asks whether Shop Pay and PayPal orders are tracked, even if they only say "PayPal orders don't show up".
---

# Shopify checkout coverage

Show which way of paying or ordering loses the purchase event. An average coverage of 88% can hide a payment method at 40%, and campaigns that bring those buyers then look bad.

Reply in the user's language.

First check that this fits: for coverage of all orders across tools, use `shopify-tracking-loss-audit` when it is available. This skill goes deeper into the checkout.

## Workflow

### 1. Get the data

- Shopify orders export for two to four weeks, with `Payment Method` and `Source`
- Recorded purchases from each tool, with the order name or ID. A GA4 report by transaction ID is enough to start.

Names, emails, and addresses are not needed, so ask the user to remove them. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md). Shopify exports repeat an order for every product and leave the order fields empty there. The scripts count each order once. The export also contains test orders, so remove them first.

### 2. Compare by checkout type

```bash
python3 scripts/order_coverage.py orders_export.csv --tool "GA4=ga4.csv:Transaction ID" \
  --by "Payment Method,Source,Shipping Method" --exclude "Source=pos|shopify_draft_order"
```

Repeat `--tool` for more tools. If nothing matches, the tool may store the internal order ID; use `--order-id Id`. Read `warnings` first.

Orders from point of sale, drafts, and subscription renewals have no visit on the website. No pixel can see them. Report them on their own line and not as a fault.

### 3. Find the reason

| Pattern | Likely cause | Check |
|---|---|---|
| One wallet or payment method is low | The buyer does not reach the thank-you page, or returns in another browser or app | Test order with this method on a phone |
| Purchases arrive, checkout steps do not | Express buttons skip the cart and parts of checkout | Compare `checkout_started` with orders |
| All methods are equally low | Consent, blockers, or a pixel fault, not the checkout | `shopify-consent-impact` when it is available |
| Low since a date | App update or checkout change | Coverage per day |
| Orders with upsells differ | The event fires on the first upsell page | Test with and without upsell |

Read [platform-rules.md](references/platform-rules.md) for what Shopify documents and what it leaves open. For express checkouts there is no official list of events, so test in the user's own store.

### 4. Give a test plan

One order per important payment method, on iPhone and desktop, with consent accepted. Note order name, time, and which tools show it. Use real small orders with refund, or Shopify's test mode if it covers the method. The user places the orders.

### 5. Recommend

If buyers do not reach the page where the pixel runs, no pixel setting repairs it. Then the purchase has to come from the confirmed order in Shopify, sent by a server. Say that server events still need consent and an ID that lets the platform match them.

## Output

```markdown
# Checkout coverage: [store], [dates]
**Short answer:** X% of website orders are recorded. The gap is mainly [method].

| Checkout or payment | Orders | Recorded | Missing | Missing revenue |
## Not a fault
[POS, drafts, renewals]
## Causes
| Finding | Cause | Confirmed or likely | Next check |
## Test orders
## Fixes in order
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
