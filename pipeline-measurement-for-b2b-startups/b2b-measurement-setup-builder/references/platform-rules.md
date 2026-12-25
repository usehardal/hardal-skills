# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Events for sites and products

- Confirmed facts come from the backend: account created, trial started, payment received. Views and clicks come from the browser.
- GA4 has recommended names such as `sign_up`, `generate_lead`, `qualify_lead`, and `close_convert_lead` ([source](https://developers.google.com/analytics/devguides/collection/ga4/reference/events)). Use them where they fit.
- Sign-ups through Google, Microsoft, or SSO leave the site and come back. Send the event after the account exists, not on the click.
- Join visitor ID and user ID once, at sign-up. In shared accounts, add an account ID.
- Server events need the same consent check as browser events. Google does not allow emails, names, or phone numbers in GA4.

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

## Moving between domains

- GA4 cross-domain: Admin > Data streams > Web > Configure tag settings > Configure your domains. All domains use the same measurement ID. Without it, one person becomes two users ([source](https://support.google.com/analytics/answer/10071811)).
- The link carries `_gl`, which is valid for two minutes ([source](https://developers.google.com/tag-platform/devguides/cross-domain)). Redirects and links built with JavaScript can lose it. Forms are not covered unless it is switched on.
- Subdomains of one domain share first-party cookies, if the cookie is set for the main domain.
- A session has one source. New UTM tags in the middle of a visit do not change it in GA4 ([source](https://support.google.com/analytics/answer/11242841)), but other tools do start again. Never tag internal links.
- Frames: send the conversion from the parent page or the backend.

## Consent

- **Shopify:** where consent is required, pixels wait for the choice, and events of the same page are replayed after acceptance ([source](https://shopify.dev/docs/apps/build/marketing/pixels)). A custom pixel can be set to "not required" ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/manage)), so check this setting.
- Sessions in Shopify fall when visitors refuse cookies ([source](https://help.shopify.com/en/manual/reports-and-analytics/discrepancies)). Orders do not.
- **Google Consent Mode:** in the basic form nothing is sent before consent or after a refusal. In the advanced form, tags send signals without cookies ([source](https://developers.google.com/tag-platform/security/concepts/consent-mode)).
- Google Ads models missing conversions from 700 ad clicks in 7 days per country and domain group ([source](https://support.google.com/google-ads/answer/10548233)).
- GA4 models behaviour only with the advanced form, at least 1,000 events a day with refused consent for 7 days, and 1,000 daily users with consent on 7 of 28 days. It appears only in the "Blended" reporting identity ([source](https://support.google.com/analytics/answer/11161109)). Most small sites do not reach this.
- Whether signals without consent may be sent at all is a question for the user's privacy adviser.

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
