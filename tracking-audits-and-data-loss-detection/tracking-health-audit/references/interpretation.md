# Interpreting the evidence

## Consent

| Observation | Meaning |
|---|---|
| Google requests before a choice or after refusal | Expected in **advanced** consent mode, where tags send cookieless measurements. In **basic** mode, tags are blocked until the visitor interacts. Ask which was intended. |
| Google requests with no `gcs` | Consent mode may be absent. Check the page's consent default before concluding. |
| `gcs=G1xy` | Commonly read as x = `ad_storage`, y = `analytics_storage`; 1 granted, 0 denied. Google documents that `gcs` carries these two signals but its debugging page does not publish the value table, so confirm in Tag Assistant. |
| `gcd` present | Sent whether or not consent mode is active. Its presence proves nothing. |
| Meta, TikTok, or similar before a choice or after refusal | Google consent mode does not control these. They need their own condition in GTM or the CMP. |
| `_fbp`, `_ga`, `_gcl_*` set after refusal | Observed cookie writing after refusal. Send to the privacy owner. |

Consent mode v2 implementations should set defaults for `ad_storage`, `analytics_storage`, `ad_user_data`, and `ad_personalization`, before tags run.

Google Ads modeling needs, among other conditions, 700 ad clicks over 7 days per country and domain group. Smaller accounts should not count on modeled recovery.

## Duplicates

- Same tool, tag ID, event, and event ID twice: often a retry or two triggers. Meta can deduplicate a browser/server pair, but does not promise to clean browser-only repeats.
- Same event, different event IDs, seconds apart: likely two installs (theme, GTM, app or plugin). This is the harmful case.
- Two different tag IDs: may be deliberate, for example agency and brand. Ask who owns each.
- One `PageView` per route change in a single-page app is normal.

## Missing tags

A missing browser request does not prove missing tracking. Server APIs, native platform integrations, consent, region rules, and lazy loading all hide tags. An ID found only in a GTM container may belong to a paused or conditional tag.

Requests to a first-party subdomain, such as `/g/collect` on the site's own domain, suggest a server container. What it forwards is invisible from the browser.

## Reading the loss number

`1 - tracked / backend` is a **net** gap. Duplicates hide losses, so check duplicate transaction IDs first. A negative gap means over-counting. Phone, marketplace, subscription renewal, and test orders must be removed from the backend side, because the site could never track them.

A gap can come from refusal, blocked scripts, broken triggers, payment redirects that never return, or different definitions. Assign shares only when separate evidence supports them.

Sources: [Consent mode](https://developers.google.com/tag-platform/security/concepts/consent-mode), [Consent debugging](https://developers.google.com/tag-platform/security/guides/consent-debugging), [Consent mode modeling](https://support.google.com/google-ads/answer/10548233), [Meta deduplication](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events).
