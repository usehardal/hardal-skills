# What survives each handover

Checked against vendor documentation in December 2026.

## Landing page to store

| Mechanism | What it carries | Limits |
|---|---|---|
| Attribution link (AppsFlyer OneLink, Adjust, Branch) | Campaign, and a page to open after install | Must be built from the visitor's current URL. A hardcoded store button loses everything. AppsFlyer's Smart Script copies incoming parameters into the OneLink. |
| Android Install Referrer | Referrer string from the Play link, plus click and install-start times | Android with Google Play only. The app must read it. |
| Apple campaign link (`pt`, `ct`, `mt`) | Campaign totals in App Store Connect | No user level. A first download counts within 24 hours of the link; a campaign needs at least 5 users before metrics show. |
| AdAttributionKit / SKAdNetwork web ads | Aggregated install credit from Apple to the ad network | The ad network must support it. In the web-ad flow Apple's documentation describes for SKAdNetwork, postbacks have no conversion value. |

**Usual failures**

- In-app browsers (Instagram, TikTok) open the page. A universal link may then open the page instead of the app. Test from a real ad preview, not from Safari or Chrome.
- A redirect or link shortener drops the query string.
- The button is a plain `apps.apple.com` or `play.google.com` link.
- A QR code or "continue on your phone" step has no campaign in it.
- The consent banner blocks the script that builds the link.

## Web payment to app access

The strongest handover, because payment gives a verified identity.

- **Login before payment:** use the same user ID on web and in the app. Best option.
- **Anonymous payment:** use a one-time redemption link. See below for RevenueCat's version.
- **Email match only:** fails when the app account uses another address, such as Apple's private relay.

**RevenueCat Redemption Links** work once and expire after 60 minutes. Tapping an expired link sends a new one by email automatically, unless that recovery is switched off for the app. The usual reasons customers stay locked out:

- The app was not installed when they tapped. The success page and email must say: install first, then tap on this phone.
- They opened the email on a computer. Offer a QR code.
- The app does not handle the "expired" result, so they see nothing and do not check their inbox.
- The installed app version is too old to accept the link.
- The purchase already belongs to another app user.

Record the web sale once, from the payment system. If the app also reports the unlocked subscription as a new purchase, revenue doubles. Later renewals belong to the first campaign only if the original click ID or campaign was stored with the customer.

External payment rules for apps differ by country and change often. Tell the user to check the current store rules; do not give a legal opinion.

## Install to known user

- Before login, web and app are two people. Joining needs a shared user ID, a redemption link, or a deferred deep link.
- GA4 needs the same User-ID sent from both web and app streams.
- Apple's tracking permission applies when app data is linked with other companies' data for ads. Apple states that hashed emails and phone numbers are not a way around it. Tracking inside an app's web view also counts.
- Apple also requires this permission for deferred deep-link tools that pass unique identifiers for ad targeting or measurement. For iOS users without permission, use the link to open the right page, keep unique identifiers out of ad measurement, and read campaign results from totals. Ask the link vendor how its product does this.

Sources: [AppsFlyer Smart Script](https://support.appsflyer.com/hc/en-us/articles/360000677217), [Install Referrer](https://developer.android.com/google/play/installreferrer), [Apple campaign links](https://developer.apple.com/help/app-store-connect/view-app-analytics/manage-campaigns), [Apple ad attribution](https://developer.apple.com/app-store/ad-attribution), [Apple tracking rules](https://developer.apple.com/app-store/user-privacy-and-data-use/), [RevenueCat Redemption Links](https://www.revenuecat.com/docs/web/redemption-links).
