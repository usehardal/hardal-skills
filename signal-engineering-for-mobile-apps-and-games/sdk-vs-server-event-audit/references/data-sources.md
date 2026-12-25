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
- Counts by event, platform, app version, and day are enough.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for `eventCount` by `eventName`, `platform`, `appVersion` | Events report |
| Amplitude | [Yes](https://amplitude.com/docs/amplitude-ai/amplitude-mcp), hosted at `https://mcp.amplitude.com/mcp` (EU: `https://mcp.eu.amplitude.com/mcp`). | Event counts by version | Event export |
| Mixpanel | [Yes](https://docs.mixpanel.com/docs/mcp), hosted at `https://mcp.mixpanel.com/mcp`; EU and India have their own addresses. | Event counts by version | Event export |
| PostHog | [Yes](https://posthog.com/docs/model-context-protocol), hosted at `https://mcp.posthog.com/mcp`. It has a read-only mode. | Event counts by version | Event export |
| AppsFlyer | [Yes, in beta](https://support.appsflyer.com/hc/en-us/articles/36349070304785--Beta-AppsFlyer-MCP), at `https://mcp.appsflyer.com/auth/mcp`. | `domain_list_apps`, `analytics_fetch_aggregated_data` | Events report |
| Adjust | [Yes](https://help.adjust.com/en/article/adjust-mcp), at `https://mcp.adjust.com/mcpo`. Adjust must enable it for the account. | `reporting_tool` | Events report |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Event volume | Dashboard export |
