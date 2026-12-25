# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Linking from an app to a web shop in Europe

- **Apple, EU:** links to a website for purchases are allowed under Apple's terms, with an entitlement, an information screen, monthly reports that include refunds and renewals, and a commission. Purchases may not be offered this way to children under 13.
- **Google Play, EEA:** possible through an enrolment programme with approval per app. Transactions are reported within 24 hours through an API, with a token created before each link. Fees apply. Enrolled apps cannot use Google Play Billing for in-app purchases, only alternative billing.
- Rates and rules changed several times in 2026, and pages contradict each other. Do not quote a rate from memory; open the pages below on the day.
- Rules for the external purchase token can help reporting, but the token is not a player ID or attribution data.

Sources: [Apple payment options in the EU](https://developer.apple.com/support/payment-options-on-the-app-store-in-the-eu), [Google Play external offers](https://support.google.com/googleplay/android-developer/answer/14372887), [Google integration guide](https://developer.android.com/google/play/billing/external/integration).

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

## Permission

- **Apple:** linking app data with other companies' data for ads or ad measurement needs the App Tracking Transparency permission. Without it, a hashed email or phone may not be used either. This also applies when a server sends the data. Fingerprinting is not allowed.
- **Europe:** Google requires valid consent for ad personalisation in the EEA, the UK, and Switzerland, passed on as `ad_user_data` and `ad_personalization`.
- Store both decisions with a time, check them before each send, and stop when the user changes their mind.
- Children: leave them out of ad signals. Store rules and law are stricter there.

Sources: [Apple](https://developer.apple.com/app-store/user-privacy-and-data-use/), [Google consent for apps](https://developers.google.com/tag-platform/security/guides/app-consent), [Google EU consent policy](https://www.google.com/about/company/user-consent-policy/).
