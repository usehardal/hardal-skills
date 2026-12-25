# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Lead signals: limits and volume

| Platform | Time limit | Volume | Note |
|---|---|---|---|
| Google Ads with click ID | 90 days after the last click | About 15 conversions in 30 days is Google's advice for value bidding on leads ([source](https://support.google.com/google-ads/answer/13775965?hl=en)) | Bid on one stage of the funnel |
| Google Ads with hashed contact data | 63 days ([source](https://support.google.com/google-ads/answer/15081888?hl=en)) | Same | File uploads go through Data Manager |
| Meta, Conversion Leads goal | Stage reached within 28 days, upload at least daily | About 200 leads a month | **Only for Meta's own instant forms**, not for website leads ([source](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration.md)) |
| Meta, website events | Event at most 7 days old | About 50 results a week per ad set | An own event for qualified leads is possible, but often too rare |
| LinkedIn | 90 days | Five or more qualified leads in two weeks, as advice | See the LinkedIn documentation for rule types |

- Google has its own categories for this: "qualified lead" and "converted lead" ([source](https://support.google.com/google-ads/answer/11459091?hl=en)).
- Small teams rarely reach these numbers on every platform. Start with one.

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

## Events for sites and products

- Confirmed facts come from the backend: account created, trial started, payment received. Views and clicks come from the browser.
- GA4 has recommended names such as `sign_up`, `generate_lead`, `qualify_lead`, and `close_convert_lead` ([source](https://developers.google.com/analytics/devguides/collection/ga4/reference/events)). Use them where they fit.
- Sign-ups through Google, Microsoft, or SSO leave the site and come back. Send the event after the account exists, not on the click.
- Join visitor ID and user ID once, at sign-up. In shared accounts, add an account ID.
- Server events need the same consent check as browser events. Google does not allow emails, names, or phone numbers in GA4.

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
