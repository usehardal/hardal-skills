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
- Read only dates, stage, source, and value. Leave out names, emails, and notes.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| HubSpot | [Yes](https://developers.hubspot.com/mcp), hosted at `https://mcp.hubspot.com`. | `search_crm_objects` for contacts and deals with lifecycle stage dates | Contacts export with stage dates |
| Salesforce | [Yes](https://developer.salesforce.com/docs/platform/hosted-mcp-servers/guide), hosted, Enterprise Edition and above. An admin must turn it on. Choose the read-only SObject Reads server. | Leads and opportunities. Stage dates may need field history. | Lead and opportunity report |
| Meta | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview), hosted at `https://mcp.facebook.com/ads`. | `ads_get_ad_entities` for spend and leads per ad set | Ads Manager report |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), `google-ads-mcp`. Runs locally or self-hosted. | `search` for conversions by conversion action | Campaign report by conversion action |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Lead event totals by campaign | Dashboard export |
