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
- Use totals by region and day or week. Save them as CSV and run the script. Follow pagination to the end.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| Shopify | Yes, Shopify's own connector in the Claude directory. | `list-orders` with delivery region and date | Sales by region report |
| WooCommerce | [Yes](https://developer.woocommerce.com/docs/features/mcp/), in developer preview. Runs on the store's own WordPress site and needs the MCP Adapter plugin. | `woocommerce/orders-query` through `mcp-adapter-execute-ability` | Orders export with region |
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for `date`, `region`, `purchaseRevenue`, `ecommercePurchases`. Region comes from the IP address, so shop data are better. | Exploration by date and region |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), `google-ads-mcp`. Runs locally or self-hosted. | `search` for cost by location | Location report |
| Meta | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview), hosted at `https://mcp.facebook.com/ads`. | `ads_get_ad_entities` for spend | Ads Manager report by region |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Campaign totals | Dashboard export |
