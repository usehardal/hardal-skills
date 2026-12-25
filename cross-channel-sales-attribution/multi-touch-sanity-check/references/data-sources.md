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
- Follow pagination to the end when counting orders or new customers. A partial list looks like falling sales.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| Shopify | Yes, Shopify's own connector in the Claude directory. | `list-orders`; the first-order flag for new customers | Sales report by new and returning customers |
| WooCommerce | [Yes](https://developer.woocommerce.com/docs/features/mcp/), in developer preview. Runs on the store's own WordPress site and needs the MCP Adapter plugin. | `woocommerce/orders-query` through `mcp-adapter-execute-ability` | Orders export |
| Stripe | [Yes](https://docs.stripe.com/mcp), hosted at `https://mcp.stripe.com`. | `stripe_api_read` for charges, refunds, and customers | Payments export |
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for `purchaseRevenue` by session channel, source, and medium | Traffic acquisition report |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), `google-ads-mcp`. Runs locally or self-hosted. | `search` for `metrics.cost_micros` (divide by 1,000,000) and `metrics.conversions_value` | Campaign report |
| Meta | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview), hosted at `https://mcp.facebook.com/ads`. | `ads_get_ad_entities` for spend and conversions. Confirm conversion value in Ads Manager. | Ads Manager report |
| TikTok Ads | [Yes](https://ads.tiktok.com/resources/help/article/about-tiktok-for-business-mcp-server), hosted by TikTok. | Look for a reporting tool in the connected list | Ads Manager report |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Campaign and commerce totals | Dashboard export |
