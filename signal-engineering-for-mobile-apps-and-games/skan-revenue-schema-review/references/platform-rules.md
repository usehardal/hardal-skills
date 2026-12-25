# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Apple: SKAdNetwork 4 and AdAttributionKit

| Window | Days after install | Value | Postback arrives after the window or lock |
|---|---|---|---|
| 1 | 0 to 2 | Fine (0 to 63) or coarse | 24 to 48 hours |
| 2 | 3 to 7 | Coarse only | 24 to 144 hours |
| 3 | 8 to 35 | Coarse only | 24 to 144 hours |

- Coarse values are low, medium, and high.
- What arrives depends on Apple's privacy tier, which grows with volume. The lowest tier gets only the first postback, and the fine value needs a higher tier. Apple does not publish the thresholds.
- In SKAdNetwork 4 a value may go up or down. Locking ends updates in that window.
- The app must call the update inside each window. A closed app does not update, and a server cannot set the value.
- AdAttributionKit can handle overlapping re-engagement conversions from iOS 18.4, and lets you set attribution windows and cooldowns.

**Google App campaigns on iOS** use only fine values, not coarse ones. The schema must be set in one place: Google Analytics, the MMP, or the API. Google suggests events with more than 10 conversions a day and about 50 installs a day.

The bucket advice here is a method, not a platform requirement. Check the rules of Meta and TikTok in their ad accounts.

Sources: [conversion windows](https://developer.apple.com/documentation/storekit/receiving-postbacks-in-multiple-conversion-windows), [update call](https://developer.apple.com/documentation/storekit/skadnetwork/updatepostbackconversionvalue(_:coarsevalue:lockwindow:completionhandler:)), [SKAdNetwork 4 session](https://developer.apple.com/videos/play/wwdc2022/10038/), [attribution rules](https://developer.apple.com/documentation/adattributionkit/configuring-attribution-rules-for-your-app), [Google on SKAdNetwork](https://support.google.com/google-ads/answer/13286653).

## Permission

- **Apple:** linking app data with other companies' data for ads or ad measurement needs the App Tracking Transparency permission. Without it, a hashed email or phone may not be used either. This also applies when a server sends the data. Fingerprinting is not allowed.
- **Europe:** Google requires valid consent for ad personalisation in the EEA, the UK, and Switzerland, passed on as `ad_user_data` and `ad_personalization`.
- Store both decisions with a time, check them before each send, and stop when the user changes their mind.
- Children: leave them out of ad signals. Store rules and law are stricter there.

Sources: [Apple](https://developer.apple.com/app-store/user-privacy-and-data-use/), [Google consent for apps](https://developers.google.com/tag-platform/security/guides/app-consent), [Google EU consent policy](https://www.google.com/about/company/user-consent-policy/).
