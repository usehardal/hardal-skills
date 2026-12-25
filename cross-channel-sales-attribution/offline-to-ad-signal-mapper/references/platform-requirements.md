# Platform requirements

Checked in December 2026. Limits change; open the source before a build starts.

| | Google Ads | Meta CAPI | LinkedIn CAPI | TikTok Events API |
|---|---|---|---|---|
| **Route** | Data Manager API. The Google Ads API accepts offline imports only from developers who already used it before 15 June 2026. | Dataset, `/events` | Conversion rule, then `/conversionEvents` | CRM or offline event set, `/event/track/` |
| **Link** | `gclid`, `gbraid`, `wbraid`; hashed email or phone | Hashed email, phone, and other customer fields; `lead_id` for Instant Forms (not hashed) | Hashed email, hashed phone, LinkedIn's first-party ad ID | `lead_id` preferred for leads; hashed email or phone |
| **Time limit** | Within 90 days of the last click with GCLID; 63 days for enhanced conversions for leads | See note | Conversion within the last 90 days | Confirm with TikTok |
| **Duplicate key** | `transactionId` | `order_id`, or the customer fields if missing | `eventId`; confirm in the documentation | Confirm |
| **Action source** | Event source field | Store: `physical_store`. Phone: `phone_call`. CRM stage: `system_generated` | - | CRM: `crm` |

**Meta time limit.** The documentation says two things: `event_time` may be up to 7 days old, and store events should be uploaded within 62 days. An event past the limit makes Meta refuse the **whole request**. Design for daily uploads, and test an older store sale in a separate request before relying on 62 days. Never change the event time.

**Meta store data.** Offline events are only deduplicated against other offline events, so an order already sent as a web event will count twice.

**Google corrections.** In the Data Manager API, sending the same `transactionId` again changes the value. Setting the value to 0 does not remove the conversion, and removal is not supported there. Adjustments are not available for store sales or call conversions.

**Google setup.** After creating a conversion action, wait 4 to 6 hours before the first upload. Send the GCLID together with hashed data whenever it exists.

**Hashing.** SHA-256 after clean-up: email trimmed and lowercase; phone with country code. Google wants E.164 with the `+`; Meta and LinkedIn want digits only, without the `+`. LinkedIn takes a phone (`SHA256_PHONE`) from API version 202611. Format before hashing, since a wrong format still gives a valid-looking hash.

Sources: [Google import guidelines](https://support.google.com/google-ads/answer/15081888), [Google API change](https://developers.google.com/ads/blog/posts/2026/05/changes-to-offline-click-conversion), [Data Manager API](https://developers.google.com/data-manager/api/devguides/events/google-ads/offline), [adjustments](https://developers.google.com/data-manager/api/devguides/events/google-ads/conversion-adjustments), [Meta offline events](https://developers.facebook.com/docs/marketing-api/conversions-api/offline-events), [Meta server events](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/server-event), [LinkedIn CAPI](https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads-reporting/conversions-api), [TikTok CRM events](https://ads.tiktok.com/resources/help/article/how-to-postback-signals-through-events-api).
