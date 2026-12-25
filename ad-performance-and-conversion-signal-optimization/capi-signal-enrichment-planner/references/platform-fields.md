# Where each signal goes

Checked in December 2026.

| Signal | Meta CAPI | Google Ads |
|---|---|---|
| Order value | `value` and `currency` in `custom_data`, required for purchases and for value optimisation | Conversion value and currency |
| Margin | `net_revenue`, described as the margin value of the event. To bid on margin, `value` itself has to carry it. | Conversion value set to profit, or conversions with cart data plus cost of goods in Merchant Center for profit reporting |
| Lifetime value | `predicted_ltv`. Do not count on an effect on bidding. | As the conversion value, or a new customer value |
| New or returning | `customer_segmentation`, for example `new_customer_to_business`, `existing_customer_to_business` | New customer acquisition goal: "new customer value" or "new customers only" |
| Refund | No documented way to send refunds. Do not invent a negative purchase. | A changed value for the same transaction ID. Removing a conversion is not supported in the Data Manager API, and 0 does not remove it. |
| Qualified lead | Own event name; Conversion Leads for Instant Forms | Own conversion action through enhanced conversions for leads |
| Renewal | `Subscribe` or an own event, sent once per renewal | Own conversion action, usually not used for bidding |
| Store sale | `action_source: physical_store` | Store sales or offline import; check access |

**TikTok:** ask the account contact about value-based optimisation before promising support.

## Handling returns

Returns arrive after the platform has learned. Three options, simplest first:

1. **Expected value at purchase.** Multiply the order value by the usual keep rate of its category. Works everywhere and immediately.
2. **Correct later.** Google only, by transaction ID, soon after the sale. Check the current rules of the upload route.
3. **Exclude.** Leave heavy returners out through an audience, where consent and platform rules allow.

## Changing `value`

If `value` changes from revenue to margin, platform ROAS falls by the same factor on the same day. Tell everyone who reads reports, change targets at the same time, and keep revenue in the shop system as the truth. Where the platform allows it, send the new value as a separate conversion first.

## Consent in Europe

Google requires valid consent from people in the EEA, the UK, and Switzerland for ad personalisation, and records of it. Pass `ad_user_data` and `ad_personalization`. Meta's Limited Data Use option covers US rules and does not replace European consent. If someone refused, do not send their data from the server instead.

Sources: [Meta custom data](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/custom-data), [Meta server event](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/server-event), [Google cart data](https://support.google.com/google-ads/answer/9028254), [Google new customer goal](https://support.google.com/google-ads/answer/12080169), [Google adjustments](https://developers.google.com/data-manager/api/devguides/events/google-ads/conversion-adjustments), [Google EU consent policy](https://www.google.com/about/company/user-consent-policy/).
