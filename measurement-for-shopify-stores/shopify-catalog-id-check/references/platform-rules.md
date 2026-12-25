# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Product IDs

- Shopify publishes no official format for the IDs that its Google, Meta, and TikTok apps use. Merchants often report `shopify_COUNTRY_productID_variantID` for Google. Copy the ID from the live catalog instead of trusting a pattern.
- Shopify's sample code for a custom Meta pixel uses the **variant ID** ([source](https://help.shopify.com/en/manual/promoting-marketing/pixels/custom-pixels/code)). This does not prove what the app sends.
- Meta shows matched and unmatched IDs in Commerce Manager, TikTok in Catalog Manager, and Google in the diagnostics of the conversion action.

## Meta

- Browser and server events are joined if event name and event ID are the same, within 48 hours. Two browser events or two server events are not joined ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events)).
- `value` and `currency` are required for purchases ([source](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/custom-data)).
- `content_ids` must match the catalog. `content_type` is `product` for single items and `product_group` for groups ([source](https://developers.facebook.com/docs/meta-pixel/reference)).
- **Shopify's Facebook & Instagram app:** the levels Standard, Enhanced, and Maximum ended on 11 November 2026. Stores that had Standard or sharing off still send no server events. Check Events Manager > dataset > event for server activity ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-data-sharing)).
- Pixel code left in the theme next to the app creates duplicates ([source](https://help.shopify.com/en/manual/promoting-marketing/analyze-marketing/meta-pixel)).

## Google Ads

- Primary actions count in "Conversions" and are used for bidding if the campaign uses their goal. Secondary actions are for observation, except inside a custom goal, where every action is used ([source](https://support.google.com/google-ads/answer/11461796)).
- Count "every" for sales and "one" for leads ([source](https://support.google.com/google-ads/answer/3438531)). Imported GA4 key events start as secondary, so that nothing counts twice ([source](https://support.google.com/analytics/answer/10632359)).
- The transaction ID removes duplicates only within one conversion action ([source](https://support.google.com/google-ads/answer/6386790)). Two primary actions for one sale can count twice.
- Values are converted to the account currency. Without a currency in the tag, the default of the action is used ([source](https://support.google.com/google-ads/answer/13064032)).
- For cart data, item IDs must equal the Merchant Center `id` ([source](https://support.google.com/google-ads/answer/9028254)). Dynamic remarketing also accepts the group ID ([source](https://support.google.com/google-ads/answer/7305793)).

## TikTok

- Events with the same name and event ID are joined within 48 hours. The first one stays. This also works for two browser or two server events ([source](https://ads.tiktok.com/help/article/event-deduplication?lang=en)).
- `content_id` must equal the SKU ID in the catalog. Events made with the Event Builder send no parameters ([source](https://ads.tiktok.com/help/article/how-to-troubleshoot-catalog-match-rate-issues?lang=en)).
