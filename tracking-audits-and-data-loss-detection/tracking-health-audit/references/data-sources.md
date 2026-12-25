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
- Behaviour in the browser still needs a HAR file or a browser tool. An MCP shows what arrived, not what was sent or blocked.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| Live page behaviour | Not applicable. Use a connected browser tool. | Network requests per consent choice | HAR files |
| Google Tag Manager | No official Google server. Community servers exist, for example from Stape. | - | GTM > Admin > Export Container (JSON) |
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for unique `transactionId` and `eventCount` by `eventName`; `list_key_events` | Purchases by Transaction ID |
| Meta | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview), hosted at `https://mcp.facebook.com/ads`. | `ads_get_dataset_stats` and `ads_get_dataset_details`: shows server events that the browser cannot | Events Manager screenshot |
| Shopify | Yes, Shopify's own connector in the Claude directory. | `list-orders`, `get-order` | Order count and total for the period |
| WooCommerce | [Yes](https://developer.woocommerce.com/docs/features/mcp/), in developer preview. Runs on the store's own WordPress site and needs the MCP Adapter plugin. | `woocommerce/orders-query` for the order count and total through `mcp-adapter-execute-ability` | Orders export |
| Stripe | [Yes](https://docs.stripe.com/mcp), hosted at `https://mcp.stripe.com`. | `stripe_api_read`: count of successful charges for the period | Payments export |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Event counts and commerce totals | Dashboard export |
