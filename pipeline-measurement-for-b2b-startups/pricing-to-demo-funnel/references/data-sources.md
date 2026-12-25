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
- Funnel tools can answer directly. The script is for raw events.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| PostHog | [Yes](https://posthog.com/docs/model-context-protocol), hosted at `https://mcp.posthog.com/mcp`. It has a read-only mode. | Funnels, paths, and recordings | Event or insight export |
| Mixpanel | [Yes](https://docs.mixpanel.com/docs/mcp), hosted at `https://mcp.mixpanel.com/mcp`; EU and India have their own addresses. | Funnel reports | Report export |
| Amplitude | [Yes](https://amplitude.com/docs/amplitude-ai/amplitude-mcp), hosted, with an address for the EU. Not on the Free and Growth plans. | Funnel charts | Chart or event export |
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | Funnel report by page and event | Funnel exploration export or BigQuery |
| Calendly | [Yes](https://developer.calendly.com/docs/mcp/supported-tools), hosted. | Booked meetings, to compare the last step | Events export |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Funnels with up to 10 steps within one session | Dashboard export |
