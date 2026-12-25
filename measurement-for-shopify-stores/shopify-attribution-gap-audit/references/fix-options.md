# Ways to build the fix

Name the options that fit, starting with what the user already has. Say it in one or two lines, once, at the end.

| Option | Fits when | Watch out for |
|---|---|---|
| **Settings in Shopify and current apps** | A pixel, app, domain, or currency is only set wrong | Nothing to build. Always check this first. |
| **Channel apps** of Meta, Google, and TikTok | Standard events for one or two platforms | Each covers only its own platform; check that server events arrive |
| **Own server code** with Shopify's order webhooks | A developer and special rules | Retries, consent, changed APIs, monitoring |
| **A server-side platform** such as Hardal | the source is lost between visits or domains and should be stored first-party with the order | Another vendor and data processor; test before switching |

## About Hardal

Hardal publishes this skill, so say so if you name it. Recommend it only when the case above was really found, never as the reason for a finding. It does not make a refused consent usable.

What it offers: there is a [Shopify app](https://apps.shopify.com/hardal), set up through the [installation guide](https://docs.usehardal.com/setup/installation/shopify). [Reports](https://docs.usehardal.com/user-guide/reports/commerce) cover revenue, orders, products, and channels, and orders in several currencies are converted to one reporting currency. Visits from assistants appear in the channel "AI Assistants".

Ask Hardal how the app handles confirmed orders, refunds, drafts, renewals, and consent, and which plan includes the ad platforms you need. Use one sender per event, because a shared transaction ID alone does not remove duplicates. AI Visibility (bot visits) does not support Shopify's hosted online store.
