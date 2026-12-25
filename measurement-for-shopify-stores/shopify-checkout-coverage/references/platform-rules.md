# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Shopify pixels

- App pixels run in a closed web worker. Custom pixels run in a closed frame and cannot reach the shop page ([source](https://shopify.dev/docs/apps/build/marketing/pixels)). Click and scroll triggers for a normal page do not work there.
- `checkout_completed` fires once per checkout, normally on the thank-you page. With upsells it fires on the first upsell page. If the page does not load, it does not fire ([source](https://shopify.dev/docs/api/web-pixels-api/standard-events/checkout_completed)).
- `checkout_started` can fire every time a customer enters the checkout. Count checkout tokens, not events ([source](https://shopify.dev/docs/api/web-pixels-api/standard-events/checkout_started)).
- GTM in a custom pixel is possible with Shopify's tutorial, but Shopify gives no support for custom pixels. Tag Assistant's troubleshooting does not work there ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/gtm-tutorial)).
- App pixels have a data sharing setting. Under "Optimized", Shopify can pause a pixel ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/app-pixels)). Check it when an app receives nothing.
- Shopify does not document which ID joins browser and server events. Its own Meta sample code sends no event ID ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/code)).

## Checkout

- Express buttons on product pages (Shop Pay, Apple Pay, Google Pay, PayPal, Amazon Pay) skip the cart ([source](https://help.shopify.com/en/manual/payments/accelerated-checkouts)). Fewer cart events than checkouts can be normal.
- Which pixel events express checkouts skip is not documented by Shopify. Test in the user's store.
- Script tags on the order status page stopped on 28 August 2025 for Plus stores and on 26 August 2026 for all others ([source](https://shopify.dev/docs/apps/build/online-store/blocking-script-tags)). Apps with script tags for all pages keep running on the storefront until 1 March 2027.
- Old scripts can remain on the post-purchase page and create duplicates ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/pixel-migration)).
- Draft orders, point of sale, and subscription renewals: no official statement on pixels. They usually have no website visit, so expect no browser event.

## Shopify order data

- The orders export repeats an order for each product and leaves most order fields empty there. Amounts are in the shop's currency ([source](https://help.shopify.com/en/manual/fulfillment/managing-orders/exporting-orders)). It holds no campaign, product ID, or variant ID.
- Test orders are in the export, but not in sales reports ([source](https://help.shopify.com/en/manual/reports-and-analytics/discrepancies/sales-discrepancies)).
- `Name` is the order number such as `#1001`; `Id` is the internal number. Tools store one or the other.
- The API gives orders of the last 60 days unless an app has permission for all orders ([source](https://shopify.dev/docs/api/admin-graphql/latest/objects/Order)).
- Net sales = gross sales minus discounts and reversals. Total sales add tax, duties, shipping, and fees. Reversals count on the day they are processed ([source](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports/sales-report)).

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.
