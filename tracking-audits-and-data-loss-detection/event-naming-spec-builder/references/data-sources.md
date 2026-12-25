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
- An event list shows names and volume, not whether the trigger is right. Confirm triggers in code, GTM, or with a test.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for `eventName` and `eventCount` over 90 days, `list_key_events`, `get_custom_dimensions_and_metrics` | Reports > Engagement > Events as CSV, plus the key event list |
| Google Tag Manager | No official Google server. Community servers exist, for example from Stape. | - | GTM > Admin > Export Container (JSON) |
| Meta | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview), hosted at `https://mcp.facebook.com/ads`. | `ads_get_datasets`, `ads_get_dataset_stats` for events received | Events Manager screenshot |
| HubSpot, for lead and deal stages | [Yes](https://developers.hubspot.com/mcp), hosted at `https://mcp.hubspot.com`. | Properties and pipeline stage names, not contact records | List of stages and fields |
| Website or app code | Not applicable. Read the repository if it is open in this session. | Existing tracking calls and data layer | Code extract from the developer |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Event names and volume | Dashboard export |
