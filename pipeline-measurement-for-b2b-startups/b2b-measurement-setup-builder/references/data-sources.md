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
- Reading existing events saves time. The plan itself is a file.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| Website or app code | Not applicable. Read the repository if it is open in this session. | Not applicable. Read the repository if it is open in this session. | Code extract from the developer |
| PostHog | [Yes](https://posthog.com/docs/model-context-protocol), hosted at `https://mcp.posthog.com/mcp`. It has a read-only mode. | Existing events and properties | Event or insight export |
| Mixpanel | [Yes](https://docs.mixpanel.com/docs/mcp), hosted at `https://mcp.mixpanel.com/mcp`; EU and India have their own addresses. | Existing events and properties | Report export |
| Amplitude | [Yes](https://amplitude.com/docs/amplitude-ai/amplitude-mcp), hosted, with an address for the EU. Not on the Free and Growth plans. | Existing events and properties | Chart or event export |
| HubSpot | [Yes](https://developers.hubspot.com/mcp), hosted at `https://mcp.hubspot.com`. | Contact properties and deal stages | List of properties and stages |
| Attio | [Yes](https://docs.attio.com/mcp/overview), hosted at `https://mcp.attio.com/mcp`. | Objects, fields, and stages | CSV export |
| Stripe | [Yes](https://docs.stripe.com/mcp), hosted at `https://mcp.stripe.com`. | `stripe_api_read` for products, plans, and trial settings | Customers or subscriptions export |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Event names and volume | Dashboard export |
