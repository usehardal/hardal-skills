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
- The first-window revenue per user usually comes from the backend or a raw data export. No user IDs are needed.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| AppsFlyer | [Yes, in beta](https://support.appsflyer.com/hc/en-us/articles/36349070304785--Beta-AppsFlyer-MCP), at `https://mcp.appsflyer.com/auth/mcp`. | `multi-platform_skan_get_app_data` | Conversion schema screenshot or export |
| Adjust | [Yes](https://help.adjust.com/en/article/adjust-mcp), at `https://mcp.adjust.com/mcpo`. Adjust must enable it for the account. | `reporting_tool` for SKAdNetwork figures | Conversion value setup screenshot |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), `google-ads-mcp`. Runs locally or self-hosted. | `search` for iOS campaign results | Campaign report |
| Meta | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview), hosted at `https://mcp.facebook.com/ads`. | `ads_get_ad_entities` for iOS campaigns | Ads Manager report |
