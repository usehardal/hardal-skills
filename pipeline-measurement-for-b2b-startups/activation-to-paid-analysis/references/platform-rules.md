# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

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
