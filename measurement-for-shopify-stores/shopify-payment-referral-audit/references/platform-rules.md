# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.

## Checkout

- Express buttons on product pages (Shop Pay, Apple Pay, Google Pay, PayPal, Amazon Pay) skip the cart ([source](https://help.shopify.com/en/manual/payments/accelerated-checkouts)). Fewer cart events than checkouts can be normal.
- Which pixel events express checkouts skip is not documented by Shopify. Test in the user's store.
- Script tags on the order status page stopped on 28 August 2025 for Plus stores and on 26 August 2026 for all others ([source](https://shopify.dev/docs/apps/build/online-store/blocking-script-tags)). Apps with script tags for all pages keep running on the storefront until 1 March 2027.
- Old scripts can remain on the post-purchase page and create duplicates ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/pixel-migration)).
- Draft orders, point of sale, and subscription renewals: no official statement on pixels. They usually have no website visit, so expect no browser event.

## Traffic source in Shopify

- First and last visit of an order, with referrer, landing page, and UTM, are in the API under `customerJourneySummary`. Check `ready` first ([source](https://shopify.dev/docs/api/admin-graphql/latest/objects/CustomerJourneySummary)).
- An order has no conversion summary if it began as a draft, came from outside the online store, cookies were blocked, or data is not ready yet, which can take 48 hours ([source](https://help.shopify.com/en/manual/fulfillment/managing-orders/analytics/conversion-summary)).
- Marketing reports offer several models: last non-direct click, last click, first click, any click, linear. "Any click" adds up to more than real sales ([source](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports/marketing-reports)). Read the model in the report's menu before comparing.
- "Unattributed" means that a sale cannot be linked to a visit. "Unknown" means that the source fits no category.
