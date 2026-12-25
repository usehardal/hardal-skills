---
name: shopify-catalog-id-check
description: Check whether the product IDs in Shopify pixel, Conversions API, or tag events match the IDs in the Meta catalog, Google Merchant Center feed, or TikTok catalog, and find the rule that repairs them. Use whenever a store has a low catalog match rate, dynamic or Advantage+ catalog ads show wrong products, dynamic remarketing or cart data reports unknown items, or someone mixes product ID, variant ID, SKU, and shopify_XX_ IDs, even if they only say "my catalog ads don't work".
---

# Shopify catalog ID check

A Shopify product has several IDs: product, variant, SKU, and the long form used in Google feeds. If the event sends one and the catalog holds another, the platform cannot tell which product was viewed or bought. This skill finds the mismatch and the one rule that fixes it.

Reply in the user's language.

## Workflow

### 1. Get both lists

- **Events:** product IDs sent with view, add to cart, and purchase, per platform. From a tag tool, server log, unmatched ID download, or network recording.
- **Catalog:** the feed export of the same platform, with its ID column
- **If the IDs are of different kinds:** a Shopify product list with product ID, variant ID, and SKU. The normal product export has no IDs, so use the API or a bulk edit app.

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Do not open files with long IDs in Excel first: it rounds long numbers and destroys them. The script warns about this.

### 2. Compare

```bash
python3 scripts/catalog_ids.py events.csv catalog.csv --event-ids content_ids --catalog-id id \
  --event-name event --shopify products.csv
```

`possible_rules` lists changes that would raise the match rate, such as "event sends the variant ID; build shopify_COUNTRY_product_variant". Run it once per platform and market, because every feed can use its own format.

### 3. Judge

- Read [platform-rules.md](references/platform-rules.md) for which ID each platform expects. Take the format from the live catalog and never from memory.
- A mismatch in only one event points to one tag or app. A mismatch in all events points to a wrong rule or the wrong catalog.
- Match on group level can be correct for Meta if the event says `product_group`.
- IDs that match no rule are often deleted products, products not published to the channel, or another market's feed.

### 4. Choose the side to change

Change the event, not the catalog, when the catalog already runs ads: new catalog IDs restart product history. Change the feed only if it is new or several tools agree on another ID.

## Output

```markdown
# Catalog ID check: [store]
**Short answer:** X% of product IDs in [platform] events match the catalog. The events send [kind], the catalog holds [kind].

| Platform | Event | Example sent | Example in catalog | Match now | Match after the rule |
## Rule for the developer or app
[input, output, one worked example]
## IDs that still do not match
## How to check
[date, screen in the platform, expected level]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Ask the user to look at the platform's own match screen a few days after the change.
