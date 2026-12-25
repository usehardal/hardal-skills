# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Traffic source in Shopify

- First and last visit of an order, with referrer, landing page, and UTM, are in the API under `customerJourneySummary`. Check `ready` first ([source](https://shopify.dev/docs/api/admin-graphql/latest/objects/CustomerJourneySummary)).
- An order has no conversion summary if it began as a draft, came from outside the online store, cookies were blocked, or data is not ready yet, which can take 48 hours ([source](https://help.shopify.com/en/manual/fulfillment/managing-orders/analytics/conversion-summary)).
- Marketing reports offer several models: last non-direct click, last click, first click, any click, linear. "Any click" adds up to more than real sales ([source](https://help.shopify.com/en/manual/reports-and-analytics/shopify-reports/report-types/default-reports/marketing-reports)). Read the model in the report's menu before comparing.
- "Unattributed" means that a sale cannot be linked to a visit. "Unknown" means that the source fits no category.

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

## AI assistants as a source

- **GA4** has had a channel "AI Assistant" since 13 May 2026. It is set by referrer, and Google does not publish the full list ([source](https://support.google.com/analytics/answer/9756891)). A jump in May can come from this rule. UTM tags on a link can move the visit into another channel.
- **ChatGPT** adds `utm_source=chatgpt.com` to links. Do not assume the same for other assistants.
- **AI answers in Google Search** count as organic search. Search Console and GA4 have a report for them with clicks, but it is not connected with sales ([source](https://support.google.com/analytics/answer/19061024)).
- **HubSpot** has "AI Referrals" as a traffic source with the platform's domain in drill-down 1 ([source](https://knowledge.hubspot.com/properties/understand-traffic-source-properties)).
- **Shopify:** the Agentic report joins referrals and orders placed inside assistants ([source](https://help.shopify.com/en/manual/online-sales-channels/agentic-storefronts/agentic-home.md)). In the checkouts of Copilot, Meta, and Google, GA and custom pixels do not fire. These checkouts are open to customers in few countries, for example the US for Copilot ([source](https://help.shopify.com/en/manual/online-sales-channels/agentic-storefronts)). EU shops should mostly expect referrals.
