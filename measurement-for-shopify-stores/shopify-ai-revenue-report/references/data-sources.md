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
- GA4 and Shopify each see a part.

Checked in December 2026. These servers change often.

| Source | Official MCP | Useful reads | Export instead |
|---|---|---|---|
| Shopify | Yes, Shopify's own connector in the Claude directory. | Read-only query for orders with `customerJourneySummary`; the AI fields in analytics queries, if they are available | Agentic report and orders export with source |
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP), `analytics-mcp`. Runs locally or self-hosted, so it needs some technical setup. | `run_report` for sessions, purchases, and revenue by `sessionSource` and channel group; add `itemName` | Traffic acquisition report |
| Google Search Console | Not announced by Google when this was checked. Use the export if no official connector is available. | Generative AI performance report, clicks only | Performance export |
| Hardal, if the user has it | [Yes](https://usehardal.com/mcp), hosted, read-only. | Acquisition with the AI Assistants channel; Commerce report with AI credit per product | Dashboard export |
