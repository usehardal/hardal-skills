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
- Page views per contact are easiest in the CRM or product analytics.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| HubSpot | [Yes](https://developers.hubspot.com/mcp), hosted at `https://mcp.hubspot.com`. | Contacts with first page, recent conversion, and page views if available | Contacts export and page performance export |
| PostHog | [Yes](https://posthog.com/docs/model-context-protocol), hosted at `https://mcp.posthog.com/mcp`. It has a read-only mode. | Page view events with person ID | Event or insight export |
| Mixpanel | [Yes](https://docs.mixpanel.com/docs/mcp), hosted at `https://mcp.mixpanel.com/mcp`; EU and India have their own addresses. | Page view events with user ID | Report export |
| Amplitude | [Yes](https://amplitude.com/docs/amplitude-ai/amplitude-mcp), hosted, with an address for the EU. Not on the Free and Growth plans. | Page view events with user ID | Chart or event export |
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for key events by landing page, totals only | Landing page report |
| Google Search Console | Not announced by Google when this was checked. Use the export if no official connector is available. | Clicks and queries by page | Performance export |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Entry pages, page flow, and attribution by page | Dashboard export |
