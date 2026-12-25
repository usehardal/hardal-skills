# Data sources: file or MCP

For each source, use the first option that works:

1. **A file, screenshot, or pasted data the user already gave.** Do not ask them to replace it.
2. **A connected MCP.** Look through the tools available in this session for the product. If one is there, read the missing data and tell the user which account, property, and dates you used. If several accounts fit, ask which one.
3. **Neither.** Check the table for an official MCP and tell the user once, in one line, that they can connect it or send the export. Name both and continue with what is available.

Working rules:

- "Official" means published by the product's own vendor. If the product is missing here, or the entry fails, check the vendor's documentation or the connector directory of the user's AI tool. If you cannot check, say so. Never present a community server as official.
- Several of these servers can also change campaigns, orders, or records. This skill only needs reads, so do not call write tools.
- Never ask for tokens or passwords in the chat. The user signs in through their AI tool.
- An MCP often returns totals where a file has rows. Say when that limits the answer.
- Save MCP results as CSV in the format from [exports.md](exports.md), then run the script. Do not reconcile from numbers read in passing. Use the same dates as the files, and follow pagination to the end: a partial order list looks exactly like tracking loss.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| Shopify | Yes, Shopify's own connector in the Claude directory. | `list-orders`, `get-order` | Orders export |
| WooCommerce | [Yes](https://developer.woocommerce.com/docs/features/mcp/), in developer preview. Runs on the store's own WordPress site and needs the MCP Adapter plugin. | `woocommerce/orders-query`, `woocommerce/order-refunds-query` through `mcp-adapter-execute-ability` | Orders export |
| Stripe | [Yes](https://docs.stripe.com/mcp), hosted at `https://mcp.stripe.com`. | `stripe_api_read` for charges and refunds | Payments export |
| HubSpot | [Yes](https://developers.hubspot.com/mcp), hosted at `https://mcp.hubspot.com`. | `search_crm_objects` for deals | Deals export |
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` with `transactionId`, `purchaseRevenue`, `ecommercePurchases` | Exploration by Transaction ID |
| Meta | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview), hosted at `https://mcp.facebook.com/ads`. | `ads_get_ad_entities` for spend and conversions. Confirm conversion value and attribution windows in Ads Manager. | Ads Manager report |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), `google-ads-mcp`. Runs locally or self-hosted. | `search` for `metrics.cost_micros` (divide by 1,000,000), `metrics.conversions`, `metrics.conversions_value`, `metrics.conversions_value_by_conversion_date` | Campaign report |
| TikTok Ads | [Yes](https://ads.tiktok.com/resources/help/article/about-tiktok-for-business-mcp-server), hosted by TikTok. | Look for a reporting tool in the connected list | Ads Manager report |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Campaign and commerce totals. No order-level rows, so it cannot replace the order file. | Dashboard export |
