# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## LinkedIn

- **Required:** conversion rule, time of the event, and at least one identifier. LinkedIn recommends hashed email plus `li_fat_id` ([source](https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads-reporting/conversions-api)).
- **Upload limit:** the event must be within the last 90 days. Reports can take 72 hours.
- **Windows:** 1, 7, 30, or 90 days; 180 and 365 only for some types such as leads, qualified leads, and purchases. Default 30 days after a click and 7 after a view.
- **Campaigns:** only campaigns linked to the rule get credit.
- **`li_fat_id`:** added to landing page addresses when enhanced conversion tracking is on. The cookie lives 30 days from the last ad click ([source](https://learn.microsoft.com/en-us/linkedin/marketing/conversions/enabling-first-party-cookies?view=li-lms-2026-11)).
- **Duplicates:** one rule per source with the same event ID. The Insight Tag event stays, the API event is dropped ([source](https://learn.microsoft.com/en-us/linkedin/marketing/conversions/deduplication?view=li-lms-2026-11)).
- **Bidding on qualified leads:** needs a lead generation campaign and leads from the API **or** a CRM connection, not both. LinkedIn must receive a lead's result within 30 days, or it does not count for the optimisation of the ad set. Five or more qualified leads in two weeks is advice, not a limit ([source](https://www.linkedin.com/help/lms/answer/a6553958)). Use `QUALIFIED_LEAD` as the rule type.
- **Revenue Attribution Report:** with Salesforce, Dynamics 365, or HubSpot; looks back up to 365 days. "Influenced" means contact before the deal, not cause ([source](https://www.linkedin.com/help/lms/answer/a715191)).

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
