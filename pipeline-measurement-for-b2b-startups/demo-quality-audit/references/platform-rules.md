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
