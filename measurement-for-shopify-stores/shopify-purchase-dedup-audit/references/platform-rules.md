# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Shopify pixels

- App pixels run in a closed web worker. Custom pixels run in a closed frame and cannot reach the shop page ([source](https://shopify.dev/docs/apps/build/marketing/pixels)). Click and scroll triggers for a normal page do not work there.
- `checkout_completed` fires once per checkout, normally on the thank-you page. With upsells it fires on the first upsell page. If the page does not load, it does not fire ([source](https://shopify.dev/docs/api/web-pixels-api/standard-events/checkout_completed)).
- `checkout_started` can fire every time a customer enters the checkout. Count checkout tokens, not events ([source](https://shopify.dev/docs/api/web-pixels-api/standard-events/checkout_started)).
- GTM in a custom pixel is possible with Shopify's tutorial, but Shopify gives no support for custom pixels. Tag Assistant's troubleshooting does not work there ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/gtm-tutorial)).
- App pixels have a data sharing setting. Under "Optimized", Shopify can pause a pixel ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/app-pixels)). Check it when an app receives nothing.
- Shopify does not document which ID joins browser and server events. Its own Meta sample code sends no event ID ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/code)).

## Meta

- Browser and server events are joined if event name and event ID are the same, within 48 hours. Two browser events or two server events are not joined ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events)).
- `value` and `currency` are required for purchases ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/custom-data)).
- `content_ids` must match the catalog. `content_type` is `product` for single items and `product_group` for groups ([source](https://developers.facebook.com/docs/meta-pixel/reference)).
- **Shopify's Facebook & Instagram app:** the levels Standard, Enhanced, and Maximum ended on 11 November 2026. Stores that had Standard or sharing off still send no server events. Check Events Manager > dataset > event for server activity ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing)).
- Pixel code left in the theme next to the app creates duplicates ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-pixel)).

## Google Ads

- Primary actions count in "Conversions" and are used for bidding if the campaign uses their goal. Secondary actions are for observation, except inside a custom goal, where every action is used ([source](https://support.google.com/google-ads/answer/11461796)).
- Count "every" for sales and "one" for leads ([source](https://support.google.com/google-ads/answer/3438531)). Imported GA4 key events start as secondary, so that nothing counts twice ([source](https://support.google.com/analytics/answer/10632359)).
- The transaction ID removes duplicates only within one conversion action ([source](https://support.google.com/google-ads/answer/6386790)). Two primary actions for one sale can count twice.
- Values are converted to the account currency. Without a currency in the tag, the default of the action is used ([source](https://support.google.com/google-ads/answer/13064032)).
- For cart data, item IDs must equal the Merchant Center `id` ([source](https://support.google.com/google-ads/answer/9028254)). Dynamic remarketing also accepts the group ID ([source](https://support.google.com/google-ads/answer/7305793)).

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.

## TikTok

- Events with the same name and event ID are joined within 48 hours. The first one stays. This also works for two browser or two server events ([source](https://ads.tiktok.com/help/article/event-deduplication?lang=en)).
- `content_id` must equal the SKU ID in the catalog. Events made with the Event Builder send no parameters ([source](https://ads.tiktok.com/help/article/how-to-troubleshoot-catalog-match-rate-issues?lang=en)).
