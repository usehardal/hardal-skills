# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Moving between domains

- GA4 cross-domain: Admin > Data streams > Web > Configure tag settings > Configure your domains. All domains use the same measurement ID. Without it, one person becomes two users ([source](https://support.google.com/analytics/answer/10071811)).
- The link carries `_gl`, which is valid for two minutes ([source](https://developers.google.com/tag-platform/devguides/cross-domain)). Redirects and links built with JavaScript can lose it. Forms are not covered unless it is switched on.
- Subdomains of one domain share first-party cookies, if the cookie is set for the main domain.
- A session has one source. New UTM tags in the middle of a visit do not change it in GA4 ([source](https://support.google.com/analytics/answer/11242841)), but other tools do start again. Never tag internal links.
- Frames: send the conversion from the parent page or the backend.

## GA4

- Purchases with the same `transaction_id` from the same user are counted once. An empty ID (`""`) joins all such purchases into one ([source](https://support.google.com/analytics/answer/12313109)). Joining purchases from several senders is in beta and covers only the last days ([source](https://support.google.com/analytics/answer/16391665)).
- Unwanted referrals: Admin > Data streams > Web > Configure tag settings > Show all > List unwanted referrals, up to 50 per stream ([source](https://support.google.com/analytics/answer/10327750)).
- If `value` is set, `currency` is needed. Reports convert with the rate of the day before ([source](https://support.google.com/analytics/answer/9796179)).
- `purchaseRevenue` is after refunds, `grossPurchaseRevenue` before. "New" users are new visitors, not new customers ([source](https://developers.google.com/analytics/devguides/reporting/data/v1/api-schema)).
- Data can take 24 to 48 hours, and the credit for key events can change for up to 12 days ([source](https://support.google.com/analytics/answer/11198161)).
- Emails and names must not be sent to GA4.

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
