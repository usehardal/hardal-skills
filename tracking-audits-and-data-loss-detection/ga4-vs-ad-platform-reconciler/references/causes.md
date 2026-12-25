# Causes of a difference

## Orders vs. GA4

| Pattern | Usual cause | Check |
|---|---|---|
| Orders missing, spread evenly | Refused consent, blocked scripts, closed page before the tag | Consent rate, server log, browser split |
| Missing for one payment method | Customer never returns from the bank or wallet page | Return URL, server-side purchase |
| Missing from one day on | Release, GTM publish, banner change | Change history on that date |
| Orders never on the site | Phone, marketplace, POS, renewals | Order source; exclude from the comparison |
| Repeated transaction ID | Thank-you page reload, two tags | GA4 deduplicates the same ID, but the same ID must not be shared across users |
| Many purchases with one or blank ID | Hardcoded or empty `transaction_id` | GA4 treats empty strings as the same ID, so real sales disappear |
| IDs only in GA4 | Test orders, different ID format, payment later failed | Compare `#1001` with `1001`; check order status |
| Constant percentage value difference | Tax included on one side only | Compare a few orders by hand |
| Constant amount difference | Shipping fee | Same |
| Late-night orders on the other day | Time zones | GA4 property vs. shop time zone |
| Refunds | GA4 only knows refunds that are sent to it | Which revenue metric was exported, and are `refund` events sent |

## Orders vs. ad platforms

| Cause | Effect |
|---|---|
| Overlap | Several platforms claim one order. Claims can exceed total sales while each platform follows its own rules. |
| Date basis | Google Ads puts conversions on the **click** date by default. Its "by conv. time" columns use the conversion date. Recent days keep filling up. |
| Window | Google Ads defaults: 30 days click, 3 days engaged view, 1 day view-through. View-through is outside the main Conversions column. For Meta, read the attribution setting on the ad sets instead of assuming a default. |
| View credit | A sale may be claimed without a click. Compare click-only and full-window columns. |
| Modeling | Platforms estimate conversions they cannot observe, so there is no order ID to find. |
| Refunds and cancellations | Not removed automatically from Google Ads; they need conversion adjustments. Check how the Meta integration handles them. |
| Counting | "Every" vs. "one" conversion per click; primary vs. all conversions. |
| Duplicates | Pixel and server event without a shared event ID. Check this when one platform's purchases exceed all orders. |

GA4 session reports use last non-direct click, so GA4's revenue *by channel* is also a model. GA4 being lower than a platform does not prove the platform wrong, nor the reverse.

## Which number for which decision

- Income, tax, margin: order or finance system
- Total marketing efficiency: order revenue divided by total spend
- Comparing campaigns inside one platform: that platform, one fixed window
- Site behaviour and channel trends: GA4
- Did the ads cause the sales: holdout or geo experiment

Sources: [Google Ads conversion columns](https://support.google.com/google-ads/answer/6270625), [conversion windows](https://support.google.com/google-ads/answer/3123169), [adjustments](https://support.google.com/google-ads/answer/7686447), [GA4 vs. Google Ads](https://support.google.com/analytics/answer/14452452), [GA4 transaction IDs](https://support.google.com/analytics/answer/12313109), [GA4 freshness](https://support.google.com/analytics/answer/11198161).
