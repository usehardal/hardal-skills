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

## Product IDs

- Shopify publishes no official format for the IDs that its Google, Meta, and TikTok apps use. Merchants often report `shopify_COUNTRY_productID_variantID` for Google. Copy the ID from the live catalog instead of trusting a pattern.
- Shopify's sample code for a custom Meta pixel uses the **variant ID** ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/code)). This does not prove what the app sends.
- Meta shows matched and unmatched IDs in Commerce Manager, TikTok in Catalog Manager, and Google in the diagnostics of the conversion action.

## Reading item reports

- GA4 counts units in `itemsViewed`, `itemsAddedToCart`, and `itemsPurchased`, not people. One buyer of three pieces counts as three.
- Hardal's Commerce report shows totals per item too. Its rate is units bought divided by item views, and not a rate per visit ([source](https://docs.usehardal.com/user-guide/reports/guides/product-interest-to-purchase)).
- Different tools give different rates for the same product. Compare products within one tool.
