---
name: shopify-product-funnel-analysis
description: Find Shopify products that are viewed but not added to the cart, or added but not bought, compare them with similar products, and suggest what to check first. Use whenever a store asks which products waste traffic, where shoppers drop off, which products deserve more ads, or how to read GA4 item reports, even if they only say "people look but don't buy".
---

# Shopify product funnel analysis

Turn a long product report into a short list: five products to repair, and a few that deserve more visitors.

Reply in the user's language.

## Workflow

### 1. Get the data

One row per product with views, add to carts, and purchases, for 28 to 90 days. In GA4: Reports > Monetization > Ecommerce purchases. Useful: revenue, category, returns, stock, and price changes. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Check the tracking before the products. If purchases in the report are far below Shopify orders, or many products have more carts than views, repair tracking first. "Buy it now" and other express buttons skip the cart, so a low cart number can be normal for them. [platform-rules.md](references/platform-rules.md) says how each tool counts.

### 2. Calculate

```bash
python3 scripts/product_funnel.py items.csv --product "Item name" --group "Item category" --min-views 200
```

Products are compared with similar ones, because a €15 candle and a €900 sofa have different rates. Without a category, build price groups first. Add `--decimal ,` for amounts like `1.000,50`. `possible_extra_revenue` helps with the order of work. It is not a forecast.

### 3. Look at the product pages

For each product on the list, open the page or ask for a screenshot, and check what fits the pattern:

| Pattern | Check first |
|---|---|
| Many views, few carts | Price against similar products, sizes out of stock, photos, delivery time, ad promise and page do not fit |
| Many carts, few purchases | Shipping cost shown late, discount code expected, payment methods, delivery to the country |
| Few of both | Wrong visitors: look at the traffic source of this product |
| Strong rates, few views | More visibility: position in the collection, ads, email |
| Good sales, many returns | Description and size guide |

Out of stock comes first. It explains more cases than any design detail.

### 4. Recommend

At most five actions, each with one change and one number to watch. For products with few sales, wait for more data. A before and after comparison can be fooled by season, so compare with similar products in the same weeks.

## Output

```markdown
# Product funnel: [store], [dates]
**Short answer:** [product] loses the most. [Product] deserves more visitors.

| Product | Views | View to cart | Cart to purchase | Similar products | Problem |
## Five actions
| Product | What to change | Why | Number to watch |
## Show more often
## Data limits
```

If the data has gaps, add one line on how to repair them, using [fix-options.md](references/fix-options.md). If the products are the problem, leave this out.
