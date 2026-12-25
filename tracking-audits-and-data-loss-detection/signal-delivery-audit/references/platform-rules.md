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

## LinkedIn

- **Required:** conversion rule, time of the event, and at least one identifier. LinkedIn recommends hashed email plus `li_fat_id` ([source](https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads-reporting/conversions-api)).
- **Upload limit:** the event must be within the last 90 days. Reports can take 72 hours.
- **Windows:** 1, 7, 30, or 90 days; 180 and 365 only for some types such as leads, qualified leads, and purchases. Default 30 days after a click and 7 after a view.
- **Campaigns:** only campaigns linked to the rule get credit.
- **`li_fat_id`:** added to landing page addresses when enhanced conversion tracking is on. The cookie lives 30 days from the last ad click ([source](https://learn.microsoft.com/en-us/linkedin/marketing/conversions/enabling-first-party-cookies?view=li-lms-2026-11)).
- **Duplicates:** one rule per source with the same event ID. The Insight Tag event stays, the API event is dropped ([source](https://learn.microsoft.com/en-us/linkedin/marketing/conversions/deduplication?view=li-lms-2026-11)).
- **Bidding on qualified leads:** needs a lead generation campaign and leads from the API **or** a CRM connection, not both. LinkedIn must receive a lead's result within 30 days, or it does not count for the optimisation of the ad set. Five or more qualified leads in two weeks is advice, not a limit ([source](https://www.linkedin.com/help/lms/answer/a6553958)). Use `QUALIFIED_LEAD` as the rule type.
- **Revenue Attribution Report:** with Salesforce, Dynamics 365, or HubSpot; looks back up to 365 days. "Influenced" means contact before the deal, not cause ([source](https://www.linkedin.com/help/lms/answer/a715191)).
