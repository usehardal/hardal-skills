# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## New and returning customers

- **Google Ads:** the purchase tag can carry `new_customer` as true or false; leave it out if unsure. A customer counts as new after 540 days without a purchase by default ([source](https://support.google.com/google-ads/answer/12077475)). Campaigns can value new customers higher or target only them ([source](https://support.google.com/google-ads/answer/12080169)).
- **Meta:** `customer_segmentation` can mark new and existing customers ([source](https://developers.facebook.com/documentation/ads-commerce/conversions-api/parameters/server-event)). The budget limit for existing customers is no longer available for new Advantage+ campaigns. Use separate ad sets ([source](https://developers.facebook.com/documentation/ads-commerce/marketing-api/advantage-campaigns)).
- **GA4:** the purchase can carry `customer_type` as `new` or `returning`.
- **Shopify:** `customerOrderIndex` gives the place of an order in the customer's history, without test orders. Check on one first order whether it starts at 0 or 1 ([source](https://shopify.dev/docs/api/admin-graphql/latest/objects/CustomerJourneySummary)).

## Google Ads

- Primary actions count in "Conversions" and are used for bidding if the campaign uses their goal. Secondary actions are for observation, except inside a custom goal, where every action is used ([source](https://support.google.com/google-ads/answer/11461796)).
- Count "every" for sales and "one" for leads ([source](https://support.google.com/google-ads/answer/3438531)). Imported GA4 key events start as secondary, so that nothing counts twice ([source](https://support.google.com/analytics/answer/10632359)).
- The transaction ID removes duplicates only within one conversion action ([source](https://support.google.com/google-ads/answer/6386790)). Two primary actions for one sale can count twice.
- Values are converted to the account currency. Without a currency in the tag, the default of the action is used ([source](https://support.google.com/google-ads/answer/13064032)).
- For cart data, item IDs must equal the Merchant Center `id` ([source](https://support.google.com/google-ads/answer/9028254)). Dynamic remarketing also accepts the group ID ([source](https://support.google.com/google-ads/answer/7305793)).

## Meta

- Browser and server events are joined if event name and event ID are the same, within 48 hours. Two browser events or two server events are not joined ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events)).
- `value` and `currency` are required for purchases ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/custom-data)).
- `content_ids` must match the catalog. `content_type` is `product` for single items and `product_group` for groups ([source](https://developers.facebook.com/docs/meta-pixel/reference)).
- **Shopify's Facebook & Instagram app:** the levels Standard, Enhanced, and Maximum ended on 11 November 2026. Stores that had Standard or sharing off still send no server events. Check Events Manager > dataset > event for server activity ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing)).
- Pixel code left in the theme next to the app creates duplicates ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-pixel)).

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.

## Shopify order data

- The orders export repeats an order for each product and leaves most order fields empty there. Amounts are in the shop's currency ([source](https://help.shopify.com/en/manual/fulfillment/managing-orders/exporting-orders)). It holds no campaign, product ID, or variant ID.
- Test orders are in the export, but not in sales reports ([source](https://help.shopify.com/en/manual/reports-and-analytics/discrepancies/sales-discrepancies)).
- `Name` is the order number such as `#1001`; `Id` is the internal number. Tools store one or the other.
- The API gives orders of the last 60 days unless an app has permission for all orders ([source](https://shopify.dev/docs/api/admin-graphql/latest/objects/Order)).
- Net sales = gross sales minus discounts and reversals. Total sales add tax, duties, shipping, and fees. Reversals count on the day they are processed ([source](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports/sales-report)).
