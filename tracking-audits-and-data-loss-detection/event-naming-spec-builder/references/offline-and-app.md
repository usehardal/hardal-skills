# Offline and app events

## Offline: store, phone, CRM

An offline sale can only be tied to an ad if something links the two. Put the link in the plan as its own task, because it must be captured at the first visit or the form:

| Link | Capture | Used for |
|---|---|---|
| `lead_id` | Form success; also stored in the CRM | Joining CRM stages to the original lead |
| Click IDs (`gclid`, `gbraid`, `wbraid`, `fbc`) | Landing page, stored with the lead when consent allows | Ad platform imports |
| Email or phone given by the customer | Form or checkout, sent only in hashed match fields | Ad platform matching |
| Coupon or appointment code | Store or call centre | Matching without personal data |

For each offline event specify: the system that owns the truth, the status that triggers it (`Closed Won`, not "sale done"), the time it **happened**, delivery frequency, and what happens on cancellation.

Timing limits matter when a system sends in batches:

- **GA4 Measurement Protocol** accepts timestamps up to 72 hours back. Session and conversion attribution windows are shorter: 24 and 48 hours. Use the real `client_id` and `session_id` from the visit and never generate one. It returns a success code even for faulty events, so use its validation endpoint.
- **Meta** refuses requests with events older than 7 days. Its offline page also mentions 62 days for store sales, so plan daily uploads and test older sales separately ([offline events](https://developers.facebook.com/docs/marketing-api/conversions-api/offline-events)).
- **Google Ads**: since 15 June 2026, new offline imports go through the Data Manager API. Developers who already imported through the Google Ads API can continue while they move. Uploads must arrive within 90 days of the last click with a GCLID, or 63 days for enhanced conversions for leads ([announcement](https://developers.google.com/ads/blog/posts/2026/05/changes-to-offline-click-conversion), [limits](https://support.google.com/google-ads/answer/15081888)).

Slow B2B deals often close after these windows. Send an earlier stage such as `qualify_lead` as the optimisation signal, and report won deals from the CRM.

## App

- Same event names and parameters as the web. The Firebase SDK collects `first_open`, `session_start`, and others by itself, so do not send them again.
- Specify app purchases once. Store purchases may be collected automatically as `in_app_purchase`; a separate `purchase` for the same payment counts it twice.
- Name the owner of attribution if an app measurement partner such as AppsFlyer or Adjust is used, and list which events it receives. Its event names are set by the team, so keep the plan's names.
- State what happens offline: queue the event and keep the original time.
- For web-to-app journeys, name the identifier that survives the jump, usually `user_id` after login. Without one, web and app are two separate people in reports.
- iOS tracking permission and consent are separate decisions. Record both where they apply.
