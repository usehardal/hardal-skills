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
- Row data with a shared ID gives the real answer. Totals per day are a start.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for sign-up and lead events by date and method | Key events report |
| PostHog | [Yes](https://posthog.com/docs/model-context-protocol), hosted at `https://mcp.posthog.com/mcp`. It has a read-only mode. | Events and persons through queries | Event or insight export |
| Mixpanel | [Yes](https://docs.mixpanel.com/docs/mcp), hosted at `https://mcp.mixpanel.com/mcp`; EU and India have their own addresses. | Event counts | Report export |
| Amplitude | [Yes](https://amplitude.com/docs/amplitude-ai/amplitude-mcp), hosted, with an address for the EU. Not on the Free and Growth plans. | Event counts | Chart or event export |
| HubSpot | [Yes](https://developers.hubspot.com/mcp), hosted at `https://mcp.hubspot.com`. | Contacts created by form and date | Contacts and deals export |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server), `google-ads-mcp`. Runs locally or self-hosted. | `search` for conversions by action and day | Conversion report |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Event counts such as `sign_up` and `generate_lead` | Dashboard export |
