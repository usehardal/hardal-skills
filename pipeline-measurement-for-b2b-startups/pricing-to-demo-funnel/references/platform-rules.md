# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Events for sites and products

- Confirmed facts come from the backend: account created, trial started, payment received. Views and clicks come from the browser.
- GA4 has recommended names such as `sign_up`, `generate_lead`, `qualify_lead`, and `close_convert_lead` ([source](https://developers.google.com/analytics/devguides/collection/ga4/reference/events)). Use them where they fit.
- Sign-ups through Google, Microsoft, or SSO leave the site and come back. Send the event after the account exists, not on the click.
- Join visitor ID and user ID once, at sign-up. In shared accounts, add an account ID.
- Server events need the same consent check as browser events. Google does not allow emails, names, or phone numbers in GA4.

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

## A note on small numbers

- With 10 deals, one deal more or less changes a rate by 10 points. Give counts next to percentages.
- Use an earlier stage for comparison when the last stage has fewer than about 30 cases, and say that it is a stand-in.
- A longer period helps only if price, product, and target group stayed the same.
