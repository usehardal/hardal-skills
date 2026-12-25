# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Consent

- **Shopify:** where consent is required, pixels wait for the choice, and events of the same page are replayed after acceptance ([source](https://shopify.dev/docs/apps/build/marketing/pixels)). A custom pixel can be set to "not required" ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/manage)), so check this setting.
- Sessions in Shopify fall when visitors refuse cookies ([source](https://help.shopify.com/en/manual/reports-and-analytics/discrepancies)). Orders do not.
- **Google Consent Mode:** in the basic form nothing is sent before consent or after a refusal. In the advanced form, tags send signals without cookies ([source](https://developers.google.com/tag-platform/security/concepts/consent-mode)).
- Google Ads models missing conversions from 700 ad clicks in 7 days per country and domain group ([source](https://support.google.com/google-ads/answer/10548233)).
- GA4 models behaviour only with the advanced form, at least 1,000 events a day with refused consent for 7 days, and 1,000 daily users with consent on 7 of 28 days. It appears only in the "Blended" reporting identity ([source](https://support.google.com/analytics/answer/11161109)). Most small sites do not reach this.
- Whether signals without consent may be sent at all is a question for the user's privacy adviser.

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.

## Google Ads

- Primary actions count in "Conversions" and are used for bidding if the campaign uses their goal. Secondary actions are for observation, except inside a custom goal, where every action is used ([source](https://support.google.com/google-ads/answer/11461796)).
- Count "every" for sales and "one" for leads ([source](https://support.google.com/google-ads/answer/3438531)). Imported GA4 key events start as secondary, so that nothing counts twice ([source](https://support.google.com/analytics/answer/10632359)).
- The transaction ID removes duplicates only within one conversion action ([source](https://support.google.com/google-ads/answer/6386790)). Two primary actions for one sale can count twice.
- Values are converted to the account currency. Without a currency in the tag, the default of the action is used ([source](https://support.google.com/google-ads/answer/13064032)).
- For cart data, item IDs must equal the Merchant Center `id` ([source](https://support.google.com/google-ads/answer/9028254)). Dynamic remarketing also accepts the group ID ([source](https://support.google.com/google-ads/answer/7305793)).

## Shopify pixels

- App pixels run in a closed web worker. Custom pixels run in a closed frame and cannot reach the shop page ([source](https://shopify.dev/docs/apps/build/marketing/pixels)). Click and scroll triggers for a normal page do not work there.
- `checkout_completed` fires once per checkout, normally on the thank-you page. With upsells it fires on the first upsell page. If the page does not load, it does not fire ([source](https://shopify.dev/docs/api/web-pixels-api/standard-events/checkout_completed)).
- `checkout_started` can fire every time a customer enters the checkout. Count checkout tokens, not events ([source](https://shopify.dev/docs/api/web-pixels-api/standard-events/checkout_started)).
- GTM in a custom pixel is possible with Shopify's tutorial, but Shopify gives no support for custom pixels. Tag Assistant's troubleshooting does not work there ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/gtm-tutorial)).
- App pixels have a data sharing setting. Under "Optimized", Shopify can pause a pixel ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/app-pixels)). Check it when an app receives nothing.
- Shopify does not document which ID joins browser and server events. Its own Meta sample code sends no event ID ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/code)).
