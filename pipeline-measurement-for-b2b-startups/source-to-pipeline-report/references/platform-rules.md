# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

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

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
