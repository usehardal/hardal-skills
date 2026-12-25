---
name: shopify-payment-referral-audit
description: Find payment pages, banks, wallets, and the store's own domains that appear as traffic sources for Shopify orders in GA4 or other reports, measure the revenue they take from real channels, and fix it. Use whenever PayPal, Klarna, Stripe, Shop Pay, checkout.shopify.com, or a bank shows up under referral, self-referrals appear, or paid campaigns lose credit to a payment provider, even if they only say "why is PayPal my best channel?".
---

# Shopify payment referral audit

A buyer leaves for PayPal or a bank, comes back, and the report thinks PayPal sent them. The campaign that really brought the buyer loses the sale. This is one of the few attribution faults that is quick to repair.

Reply in the user's language.

## Workflow

### 1. Get the report

GA4: Reports > Acquisition > Traffic acquisition, by session source, with sessions, purchases, and revenue, for 28 to 90 days. Also ask for payment methods in use and all own domains (shop, checkout, landing pages, help centre). Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Search

```bash
python3 scripts/referral_check.py traffic.csv --source "Session source" --purchases Purchases \
  --revenue "Total revenue" --own-domains "mystore.eu,mystore.myshopify.com"
```

Look at `unusual_sources` too: a source where nearly every session ends in a purchase is probably a step of the checkout and not a channel.

### 3. Confirm before excluding

Some names have two roles. Klarna and Amazon also send real shoppers from their own apps and sites. Compare sessions and purchases: a real referral has many sessions without a purchase. Also check the landing page: returns land on the checkout or thank-you page.

### 4. Fix

- **GA4:** add confirmed domains to the unwanted referrals list; path and limits in [platform-rules.md](references/platform-rules.md)
- **Own domains:** cross-domain setup instead of an exclusion, so the visitor stays the same person
- **Shopify reports and other tools:** each has its own rule. The GA4 setting does not change them.
- Do not set the "ignore referrer" option on all pages. It hides real sources too.

The list works on new data. Old reports stay as they are, so note the date. For past months, give the amount per provider and leave it as "credited to payment pages", because the true channel is not known from this report.

### 5. Check after a week

The source should fall to near zero for new sessions, and direct should not grow by the same amount. If it does, the visitor ID is lost on the way back. Then it is a hand-off problem: `cross-domain-handoff-audit` when it is available.

## Output

```markdown
# Payment pages as sources: [store], [dates]
**Short answer:** €X (Y% of revenue) is credited to payment pages and own domains.

| Provider | Sources | Purchases | Revenue | Share | Exclude? |
## Channels that lost this credit
[only if a second report shows it; otherwise "not known"]
## Settings
[domain list to copy, path, owner]
## Check on [date]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
