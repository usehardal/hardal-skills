# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Ad networks

**Meta Conversions API for apps**
- The dataset must be linked to the app, one app per dataset. `action_source` is `app`.
- `app_data` needs `advertiser_tracking_enabled` and `extinfo`: first position `i2` or `a2`, fifth position the system version, empty positions kept.
- `madid`, `anon_id`, and IP address are not hashed. Email and phone are.
- Duplicates are removed by the same `event_name` and `event_id` within 48 hours. An MMP postback only takes part if it carries your `event_id`; prove this with a test.
- Meta no longer recommends the older App Events API for new projects.

**Google Ads for apps**
- App conversions come from Google Analytics for Firebase, an MMP, or Google Play. Import a purchase from **one** of them.
- The App Conversion API is built mainly for measurement providers. For Europe it needs `eea`, `ad_user_data`, and `ad_personalization`.
- GA4 Measurement Protocol adds server events to an app that already uses Firebase. Times up to 72 hours back are accepted, and it reports success even for faulty events. Firebase already collects store purchases as `in_app_purchase`; a second event for the same sale counts twice.
- Target ROAS for App campaigns: at least 10 conversions a day or 300 in 30 days. For target CPA, Google suggests an action that at least 10 different users complete each day.

**TikTok**
- App events through the Events API exist, but the documentation describes them as open only to approved advertisers. Ask the TikTok contact before planning it. The MMP is the usual route.
- `event_id` removes repeats within 48 hours in general. Do not rely on it for repeats between MMP, SDK, and API. Use one sender.
- Confirm these points with TikTok before you build.

Sources: [Meta app events](https://developers.facebook.com/docs/marketing-api/conversions-api/app-events), [Meta duplicates](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events), [Google app conversions](https://support.google.com/google-ads/answer/6100665), [App Conversion API](https://developers.google.com/app-conversion-tracking/api/request-response-specs), [Measurement Protocol](https://developers.google.com/analytics/devguides/collection/protocol/ga4/sending-events), [Firebase automatic events](https://support.google.com/analytics/answer/9234069), [target ROAS](https://support.google.com/google-ads/answer/6268637), [TikTok app, web, and offline events](https://business-api.tiktok.com/portal/docs/report-app-web-offline-or-crm-events/v1.3).

## Permission

- **Apple:** linking app data with other companies' data for ads or ad measurement needs the App Tracking Transparency permission. Without it, a hashed email or phone may not be used either. This also applies when a server sends the data. Fingerprinting is not allowed.
- **Europe:** Google requires valid consent for ad personalisation in the EEA, the UK, and Switzerland, passed on as `ad_user_data` and `ad_personalization`.
- Store both decisions with a time, check them before each send, and stop when the user changes their mind.
- Children: leave them out of ad signals. Store rules and law are stricter there.

Sources: [Apple](https://developer.apple.com/app-store/user-privacy-and-data-use/), [Google consent for apps](https://developers.google.com/tag-platform/security/guides/app-consent), [Google EU consent policy](https://www.google.com/about/company/user-consent-policy/).
