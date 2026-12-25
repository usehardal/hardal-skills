# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Events for sites and products

- Confirmed facts come from the backend: account created, trial started, payment received. Views and clicks come from the browser.
- GA4 has recommended names such as `sign_up`, `generate_lead`, `qualify_lead`, and `close_convert_lead` ([source](https://developers.google.com/analytics/devguides/collection/ga4/reference/events)). Use them where they fit.
- Sign-ups through Google, Microsoft, or SSO leave the site and come back. Send the event after the account exists, not on the click.
- Join visitor ID and user ID once, at sign-up. In shared accounts, add an account ID.
- Server events need the same consent check as browser events. Google does not allow emails, names, or phone numbers in GA4.

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.

## Consent

- **Shopify:** where consent is required, pixels wait for the choice, and events of the same page are replayed after acceptance ([source](https://shopify.dev/docs/apps/build/marketing/pixels)). A custom pixel can be set to "not required" ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/manage)), so check this setting.
- Sessions in Shopify fall when visitors refuse cookies ([source](https://help.shopify.com/en/manual/reports-and-analytics/discrepancies)). Orders do not.
- **Google Consent Mode:** in the basic form nothing is sent before consent or after a refusal. In the advanced form, tags send signals without cookies ([source](https://developers.google.com/tag-platform/security/concepts/consent-mode)).
- Google Ads models missing conversions from 700 ad clicks in 7 days per country and domain group ([source](https://support.google.com/google-ads/answer/10548233)).
- GA4 models behaviour only with the advanced form, at least 1,000 events a day with refused consent for 7 days, and 1,000 daily users with consent on 7 of 28 days. It appears only in the "Blended" reporting identity ([source](https://support.google.com/analytics/answer/11161109)). Most small sites do not reach this.
- Whether signals without consent may be sent at all is a question for the user's privacy adviser.

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
