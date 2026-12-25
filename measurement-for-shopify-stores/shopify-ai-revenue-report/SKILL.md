---
name: shopify-ai-revenue-report
description: Report which visitors, orders, and products of a Shopify store come from ChatGPT, Gemini, Copilot, Perplexity, Claude, and other AI assistants, and what the number leaves out. Use whenever a merchant asks how much AI search earns, which products AI recommends or sells, how to see ChatGPT traffic in Shopify or GA4, or about agentic checkout orders, even if they only say "do we sell anything through ChatGPT?".
---

# Shopify AI revenue report

Report what can be proven about sales from AI assistants, and say clearly what stays hidden. The numbers are small for most stores, so honesty matters more than a big headline.

Reply in the user's language.

## Workflow

### 1. Get the data

Use what exists, best first:

1. Orders with referrer, landing page, or UTM source from the Shopify API or an app
2. GA4 report by session source, with sessions, purchases, and revenue. For products, add the item name.
3. Shopify's own Agentic report and AI channel fields

Names, emails, and addresses are not needed, so ask the user to remove them. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Keep three things apart

- **Referral:** a person clicked a link in an assistant and bought in the shop
- **AI checkout:** the order was placed inside the assistant. Pixels often do not run there; see [platform-rules.md](references/platform-rules.md). Only Shopify knows these orders.
- **AI crawlers:** bots reading pages. They are neither visitors nor sales.

Do not add the first two from different tools without checking for overlap: Shopify's Agentic report can contain both.

### 3. Calculate

```bash
python3 scripts/ai_revenue.py orders.csv --source "Referring Site,Landing Site,utm_source" \
  --value Total --order-id Name --product "Lineitem name" --quantity "Lineitem quantity" --price "Lineitem price"
```

Referrers are matched by domain. From landing pages the script reads only `utm_source`, never the path, so a product called Gemini does not count as an AI sale.

For a GA4 report leave out `--order-id` and add `--sessions Sessions --orders Purchases`. Rows are then totals.

### 4. Read it with care

- The result is a **lower limit**. Clicks from AI apps often arrive without a referrer and count as direct. AI answers inside Google Search count as organic search.
- With fewer than about 30 orders, name the products but do not calculate shares or trends.
- Compare with the shop average, not with a wish: average order, conversion rate, share of new customers.
- A rise can come from a new channel rule in the tool. Check the date.

### 5. Recommend

Look at products bought after an AI visit and at landing pages. Useful next steps are clear product facts, prices, availability, and shipping information in text, and complete product data in the feeds. Do not promise a position in AI answers.

To see more, ask "How did you hear about us?" after the purchase. `self-reported-attribution-check` compares the answers when it is available.

## Output

```markdown
# AI revenue: [store], [dates]
**Short answer:** at least €X from N orders came from AI assistants, Y% of revenue. The real number is higher, but not known.

| Assistant | Visits | Orders | Revenue | Average order |
## Products
| Product | Orders from AI | Share in AI | Share in shop |
## Orders placed inside an assistant
[from Shopify only, or "not checked"]
## What is missing in this number
## Next steps
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
