# S2S rules by vendor

Checked against vendor documentation in December 2026.

## AppsFlyer

- `appsflyer_id` is required. It is created at first install, so store it with your user ID.
- One event per request. Revenue is a plain number without symbols, and the event value is a stringified JSON.
- `eventTime`: events that arrive before 02:00 UTC on the following day keep their time. Later ones get the arrival time. A nightly batch can therefore move revenue to the wrong day.
- Events sent right after install can be marked organic because the install is not processed yet. Wait briefly.
- Server events are not deduplicated. Only identical SDK events less than 10 seconds apart are ([source](https://support.appsflyer.com/hc/en-us/articles/115005544169-In-app-events-Overview)). Use one sender.

## Adjust

- Needs the app token, event token, `s2s=1`, and a device identifier. Requests need an authorization token when S2S security is on.
- `created_at_unix` and IP address (IPv4) are recommended. Without a time, Adjust uses the arrival time.
- Events older than 58 days are rejected. Events for the same device and event token must arrive in time order.
- Send only custom events. Installs and sessions come from the SDK.
- The SDK remembers 10 deduplication IDs by default ([source](https://dev.adjust.com/en/sdk/android/features/events/)). No deduplication is documented for server events, so use one sender.

## Meta Conversions API for app events

- `action_source` is `app`. The dataset must be linked to the app, one app per dataset.
- `app_data` needs `advertiser_tracking_enabled` and `extinfo`. In `extinfo`, position 0 is `a2` (Android) or `i2` (iOS) and position 4 is the OS version. Keep empty positions as empty strings.
- `event_id` with `event_name` removes duplicates across Conversions API, SDK, and App Events API. Do not assume that MMP postbacks take part.
- Do not hash the advertising ID, anonymous ID, or IP address.

## GA4 for apps (Measurement Protocol)

- Uses `firebase_app_id` and `app_instance_id`. Reuse the client's `session_id` and never invent one.
- Accepts times up to 72 hours back. Joining with client events needs arrival within 48 hours.
- Returns success for faulty events, so use the validation endpoint. App events sent this way do not fill Google Ads search audiences for app users.

## Others

For Branch, Singular, Kochava, Google Ads app conversions, or TikTok, open the vendor's current documentation before giving limits. If you cannot, give the design and mark limits as "to confirm".

## Apple

- Tracking permission covers linking app data with other companies' data for ads or measurement, whichever server sends it. Fingerprinting is prohibited.
- AdAttributionKit and SKAdNetwork results are separate from user-level events. Server events do not fill in missing Apple postbacks. Never add the two totals together.

Sources: [AppsFlyer S2S](https://support.appsflyer.com/hc/en-us/articles/207034486), [Adjust S2S](https://dev.adjust.com/en/api/s2s-api/events), [Meta app events](https://developers.facebook.com/docs/marketing-api/conversions-api/app-events), [GA4 Measurement Protocol](https://developers.google.com/analytics/devguides/collection/protocol/ga4/sending-events?client_type=firebase), [Apple tracking rules](https://developer.apple.com/app-store/user-privacy-and-data-use/).
