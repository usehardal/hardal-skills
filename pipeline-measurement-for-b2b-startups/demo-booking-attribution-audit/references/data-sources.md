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
- Booking tools can be read through their own MCP, but check whether it returns UTM fields.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| Calendly | [Yes](https://developer.calendly.com/docs/mcp/supported-tools), hosted. | Scheduled events and invitees. Check whether tracking fields are included. | Events export with UTM fields |
| Cal.com | [Yes](https://cal.com/docs/mcp-server), hosted at `https://mcp.cal.com/mcp`. | Bookings and attendees. Check whether UTM fields are included. | Bookings export |
| HubSpot | [Yes](https://developers.hubspot.com/mcp), hosted at `https://mcp.hubspot.com`. | Contacts and meetings with source | Contacts and deals export |
| Salesforce | [Yes](https://developer.salesforce.com/docs/platform/hosted-mcp-servers/guide), hosted, Enterprise Edition and above. An admin must turn it on. Choose the read-only SObject Reads server. | Leads and events with source | Lead and opportunity report |
| Attio | [Yes](https://docs.attio.com/mcp/overview), hosted at `https://mcp.attio.com/mcp`. | Records with source and stage fields | CSV export |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), `google-ads-mcp`. Runs locally or self-hosted. | `search` for conversions by action | Conversion summary |
| Live page behaviour | Not applicable. Use a connected browser tool. | Not applicable. Use a connected browser tool. | Filled journey log |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Lead events by source | Dashboard export |
