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

## Booking tools

**Calendly**

- Keeps the five standard UTM fields and a Salesforce ID, on all plans, and no other parameters ([source](https://calendly.com/help/how-to-source-track-your-calendly-embed-with-utm-parameters)). Click IDs are not kept under their own names.
- Webhooks are available on every plan. A reschedule creates a new invitee, so count with care ([source](https://developer.calendly.com/docs/webhooks/overview)).
- An embedded calendar tells the page `calendly.event_scheduled`, with IDs but without name, email, or UTM ([source](https://developer.calendly.com/api-docs/overview/embedding/notifying-the-parent-window)).
- The redirect with event details (paid plans) puts the email into the address ([source](https://calendly.com/help/how-to-redirect-invitees-to-another-site-after-booking)). Remove it before analytics loads.

**Cal.com**

- States that a booking keeps UTM tags from the link ([source](https://cal.com/embed)). An embed does not pass on the page's parameters unless this is switched on ([source](https://cal.com/help/embedding/embed-auto-forward-query-params)).
- The documented webhook data for a new booking shows no UTM field ([source](https://cal.com/help/webhooks)). Test before you rely on it.

For other tools, check the same four points: UTM fields, webhook content, message to the page, redirect.

## Moving between domains

- GA4 cross-domain: Admin > Data streams > Web > Configure tag settings > Configure your domains. All domains use the same measurement ID. Without it, one person becomes two users ([source](https://support.google.com/analytics/answer/10071811)).
- The link carries `_gl`, which is valid for two minutes ([source](https://developers.google.com/tag-platform/devguides/cross-domain)). Redirects and links built with JavaScript can lose it. Forms are not covered unless it is switched on.
- Subdomains of one domain share first-party cookies, if the cookie is set for the main domain.
- A session has one source. New UTM tags in the middle of a visit do not change it in GA4 ([source](https://support.google.com/analytics/answer/11242841)), but other tools do start again. Never tag internal links.
- Frames: send the conversion from the parent page or the backend.

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
