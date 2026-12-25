# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## What a success answer means

| Destination | Success | What it does not prove | Batch behaviour |
|---|---|---|---|
| Meta Conversions API | `events_received` | Match or attribution | One event older than 7 days rejects the whole request. With other faults, valid events with an event ID are still accepted. [Source](https://developers.facebook.com/documentation/ads-commerce/conversions-api/using-the-api.md) |
| Google Data Manager API | HTTP 200 with `requestId` | Processing is still open. Ask for the status, first after 30 minutes. [Source](https://developers.google.com/data-manager/api/devguides/diagnostics) | One record with a missing required field rejects the request at the door. Later, a part can still fail. [Source](https://developers.google.com/data-manager/api/devguides/concepts/understand-errors) |
| GA4 Measurement Protocol | Any 2xx | Valid content. Use `/debug/mp/collect`. [Source](https://developers.google.com/analytics/devguides/collection/protocol/ga4/validating-events) | 25 events per request, up to 72 hours back |
| LinkedIn Conversions API | 201 | A match with a member | One invalid event rejects all. [Source](https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads-reporting/conversions-api) |
| TikTok Events API | `code` 0 | Match or attribution | Check the answer in a test |

- Meta test events with a `test_event_code` are not thrown away. Remove the code in production.
- Types matter: a value must be a number without a currency sign, and the currency a three-letter code.

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.

## Meta

- Browser and server events are joined if event name and event ID are the same, within 48 hours. Two browser events or two server events are not joined ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events)).
- `value` and `currency` are required for purchases ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/custom-data)).
- `content_ids` must match the catalog. `content_type` is `product` for single items and `product_group` for groups ([source](https://developers.facebook.com/docs/meta-pixel/reference)).
- **Shopify's Facebook & Instagram app:** the levels Standard, Enhanced, and Maximum ended on 11 November 2026. Stores that had Standard or sharing off still send no server events. Check Events Manager > dataset > event for server activity ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing)).
- Pixel code left in the theme next to the app creates duplicates ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-pixel)).
