# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Attribution windows

| Platform | Options | Default |
|---|---|---|
| Google Ads | 1 to 90 days after a click, 30 as the maximum for some sources | 30 days after a click, 3 after an engaged view, 1 after a view ([source](https://support.google.com/google-ads/answer/3123169)) |
| Meta | 1, 7, or 28 days after a click in reports; 1 day after a view or engagement. The windows of 7 and 28 days after a view ended on 12 January 2026 ([source](https://developers.facebook.com/blog/post/2025/10/16/ads-insights-api-metric-availability-updates/)) | Read it in the ad set |
| LinkedIn | 1, 7, 30, 90; for some types 180 and 365 | 30 after a click, 7 after a view ([source](https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads-reporting/conversions-api-schema?view=li-lms-2026-11)) |
| GA4 | 30, 60, or 90 days for key events | 90 days ([source](https://support.google.com/analytics/answer/10597962)) |

- Changes to a window work only for the future.
- In 2026 Meta moved conversions after likes, shares, and similar actions out of "click" ([source](https://about.fb.com/br/news/2026/03/simplificando-a-mensuracao-de-anuncios-para-um-mundo-social-first/), in Portuguese). Click results from before and after are not directly comparable.
- Google Ads: the segment "Days to conversion" shows the delay. Standard columns use the day of the click, "by conv. time" columns the day of the conversion ([source](https://support.google.com/google-ads/answer/6239119)).

## LinkedIn

- **Required:** conversion rule, time of the event, and at least one identifier. LinkedIn recommends hashed email plus `li_fat_id` ([source](https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads-reporting/conversions-api)).
- **Upload limit:** the event must be within the last 90 days. Reports can take 72 hours.
- **Windows:** 1, 7, 30, or 90 days; 180 and 365 only for some types such as leads, qualified leads, and purchases. Default 30 days after a click and 7 after a view.
- **Campaigns:** only campaigns linked to the rule get credit.
- **`li_fat_id`:** added to landing page addresses when enhanced conversion tracking is on. The cookie lives 30 days from the last ad click ([source](https://learn.microsoft.com/en-us/linkedin/marketing/conversions/enabling-first-party-cookies?view=li-lms-2026-11)).
- **Duplicates:** one rule per source with the same event ID. The Insight Tag event stays, the API event is dropped ([source](https://learn.microsoft.com/en-us/linkedin/marketing/conversions/deduplication?view=li-lms-2026-11)).
- **Bidding on qualified leads:** needs a lead generation campaign and leads from the API **or** a CRM connection, not both. LinkedIn must receive a lead's result within 30 days, or it does not count for the optimisation of the ad set. Five or more qualified leads in two weeks is advice, not a limit ([source](https://www.linkedin.com/help/lms/answer/a6553958)). Use `QUALIFIED_LEAD` as the rule type.
- **Revenue Attribution Report:** with Salesforce, Dynamics 365, or HubSpot; looks back up to 365 days. "Influenced" means contact before the deal, not cause ([source](https://www.linkedin.com/help/lms/answer/a715191)).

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

## CRM source fields

**HubSpot**

- Original traffic source is the first known source, latest traffic source the most recent. Drill-down 1 and 2 hold campaign, domain, or term, depending on the source ([source](https://knowledge.hubspot.com/properties/understand-traffic-source-properties)).
- "Offline sources" is a collection for records without a known visit: imports, integrations, API, and manual entry ([source](https://knowledge.hubspot.com/reports/understand-hubspots-traffic-sources-in-the-traffic-analytics-tool)).
- "Record source" says how a record was made. It was added in 2024 and is only partly filled for older records ([source](https://knowledge.hubspot.com/properties/view-and-use-the-record-source-property)).
- Forms sent from an own server need the value of the `hubspotutk` cookie, or earlier page views are not linked.
- A deal takes its source from its contacts, so a deal without a contact can lose it ([source](https://knowledge.hubspot.com/properties/hubspots-default-deal-properties)).
- Export headers follow the chosen language. Read them from the file.

**Salesforce** (confirm in the account)

- Lead Source moves to contact and opportunity at conversion. Own fields such as UTM or GCLID must be mapped by an admin.
- Campaign influence needs a campaign member with a contact role on the opportunity. Without contact roles, other people of the company stay invisible.

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
