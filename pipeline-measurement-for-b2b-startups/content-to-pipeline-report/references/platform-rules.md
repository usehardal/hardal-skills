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

## Events for sites and products

- Confirmed facts come from the backend: account created, trial started, payment received. Views and clicks come from the browser.
- GA4 has recommended names such as `sign_up`, `generate_lead`, `qualify_lead`, and `close_convert_lead` ([source](https://developers.google.com/analytics/devguides/collection/ga4/reference/events)). Use them where they fit.
- Sign-ups through Google, Microsoft, or SSO leave the site and come back. Send the event after the account exists, not on the click.
- Join visitor ID and user ID once, at sign-up. In shared accounts, add an account ID.
- Server events need the same consent check as browser events. Google does not allow emails, names, or phone numbers in GA4.

## AI assistants as a source

- **GA4** has had a channel "AI Assistant" since 13 May 2026. It is set by referrer, and Google does not publish the full list ([source](https://support.google.com/analytics/answer/9756891)). A jump in May can come from this rule. UTM tags on a link can move the visit into another channel.
- **ChatGPT** adds `utm_source=chatgpt.com` to links. Do not assume the same for other assistants.
- **AI answers in Google Search** count as organic search. Search Console and GA4 have a report for them with clicks, but it is not connected with sales ([source](https://support.google.com/analytics/answer/19061024)).
- **HubSpot** has "AI Referrals" as a traffic source with the platform's domain in drill-down 1 ([source](https://knowledge.hubspot.com/properties/understand-traffic-source-properties)).
- **Shopify:** the Agentic report joins referrals and orders placed inside assistants ([source](https://help.shopify.com/en/manual/online-sales-channels/agentic-storefronts/agentic-home.md)). In the checkouts of Copilot, Meta, and Google, GA and custom pixels do not fire. These checkouts are open to customers in few countries, for example the US for Copilot ([source](https://help.shopify.com/en/manual/online-sales-channels/agentic-storefronts)). EU shops should mostly expect referrals.

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
