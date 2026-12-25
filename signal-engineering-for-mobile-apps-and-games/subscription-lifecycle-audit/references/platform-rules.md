# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Stores

| Stage | App Store Server Notifications V2 | Google Play notifications (number) |
|---|---|---|
| Start | `SUBSCRIBED` with `INITIAL_BUY` or `RESUBSCRIBE` | Purchased (4) |
| Trial or paid | `offerDiscountType` is `FREE_TRIAL` for a trial | Read the subscription through the API |
| Renewal | `DID_RENEW` | Renewed (2) |
| Billing problem | `DID_FAIL_TO_RENEW`, with `GRACE_PERIOD` if access continues | Grace period (6), on hold (5) |
| Recovered | `DID_RENEW` with `BILLING_RECOVERY` | Recovered (1) |
| Auto-renew off | `DID_CHANGE_RENEWAL_STATUS` with `AUTO_RENEW_DISABLED` | Cancelled (3) |
| Ended | `EXPIRED`, `GRACE_PERIOD_EXPIRED` | Expired (13) |
| Refund | `REFUND`; `REVOKE` for Family Sharing | Voided purchase notification; revoked (12) |
| One-time purchase | `ONE_TIME_CHARGE` | One-time product purchased (1) |

- **Apple IDs:** `transactionId` is new for each renewal, `originalTransactionId` stays for the whole subscription. A restore can also create a new `transactionId` without a payment.
- **Apple price** is in thousandths: 9990 means 9.99. Apple says not to use it for accounting. `environment` marks sandbox purchases.
- **Google:** each automatic renewal gets a new order ID. A notification is only a hint; read the full state through the API.
- The first payment after a trial arrives as an ordinary renewal in both stores. Detect it from the earlier trial.

Sources: [Apple notification types](https://developer.apple.com/documentation/appstoreservernotifications/notificationtype), [Apple transaction fields](https://developer.apple.com/documentation/appstoreserverapi/jwstransactiondecodedpayload), [Google Play notifications](https://developer.android.com/google/play/billing/rtdn-reference).

## MMPs

**AppsFlyer**
- A server event needs `appsflyer_id`, stored at first open. For iOS the app ID needs the `id` prefix; without it the answer is "OK" and nothing is recorded.
- **Server events are not deduplicated.** Only SDK events are, and only if an identical one arrived less than 10 seconds before.
- Events that arrive before 02:00 UTC on the next day keep their time. Later ones get the arrival time.
- Negative revenue is accepted, for example for refunds.
- ROI360 store revenue (paid plan) removes duplicate transactions, calculates net revenue, and covers renewals; refunds for one-time purchases need a higher plan. Sending own purchase events next to it doubles revenue. The older receipt validation call also creates its own `af_purchase`.

**Adjust**
- A server event needs the app token, event token, `s2s=1`, and a device identifier. Events older than 58 days are rejected, and events per device and token must arrive in time order.
- The SDK remembers a limited number of deduplication IDs (10 by default). For server events no deduplication is documented, and Adjust asks you to validate transactions before sending.
- Revenue below 0.001 is not accepted, so refunds cannot be sent as negative revenue.

**RevenueCat to an MMP or Meta**
- Sends renewals and trial conversions from the server. You choose gross or net. RevenueCat asks you to remove purchase tracking from the SDK, or revenue counts twice.
- Negative revenue: AppsFlyer yes, Adjust and Meta no.
- For Meta, the Meta SDK and RevenueCat do not share an event ID.

Other MMPs: open the vendor's documentation before naming a limit.

Sources: [AppsFlyer events](https://support.appsflyer.com/hc/en-us/articles/115005544169-In-app-events-Overview), [AppsFlyer S2S](https://support.appsflyer.com/hc/en-us/articles/207034486), [ROI360](https://support.appsflyer.com/hc/en-us/articles/42138855425297-About-ROI360-store-revenue), [Adjust S2S](https://dev.adjust.com/en/api/s2s-api/events), [Adjust SDK events](https://dev.adjust.com/en/sdk/android/features/events/), [RevenueCat and AppsFlyer](https://www.revenuecat.com/docs/integrations/attribution/appsflyer), [and Adjust](https://www.revenuecat.com/docs/integrations/attribution/adjust), [and Meta](https://www.revenuecat.com/docs/integrations/attribution/meta-ads).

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
