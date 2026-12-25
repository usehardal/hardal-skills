---
name: shopify-ad-signal-coverage
description: Map which steps of the Shopify customer journey, from product view to refund, Meta, Google Ads, and TikTok can see, through which app or pixel, with which value, product ID, and customer data, and where they are blind. Use whenever a Shopify store wants to know what its ad platforms receive, one platform performs much worse than another, a new platform is added, or an agency takes over an account, even if they only say "does TikTok even get our purchases?".
---

# Shopify ad signal coverage

One table that shows what each ad platform knows about the shop. Most stores send too many small events and miss the ones that carry value.

Reply in the user's language.

## Workflow

### 1. Collect

- Ad platforms with monthly spend and the event each campaign optimises for
- Screenshots: Customer events in Shopify; Meta Events Manager overview; Google Ads conversion summary; TikTok Events Manager
- Orders per month in Shopify, as the real number to compare with

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Fill the matrix

Copy [signal-matrix.csv](assets/signal-matrix.csv). One row per step and platform:

- **Route:** channel app, custom pixel, GTM, server tool, or none
- **Side:** browser, server, or both
- **Received per week** and the real number, for add to cart, checkout, and purchase
- **Quality:** value, currency, product ID, event ID, hashed email

Write "unknown" where nothing proves the entry. An app being installed does not prove that events arrive. Since November 2026 Meta's old data sharing levels are gone, so check server events in Events Manager; see [platform-rules.md](references/platform-rules.md).

### 3. Judge the blind spots

Order by spend and by effect on bidding:

1. The event used for bidding is missing, doubled, or has no value
2. Purchases arrive from the browser only
3. Product IDs or currency are wrong
4. Valuable steps unknown to the platform: new customer, subscription, refund
5. Early steps such as search or wishlist

Items 1 to 3 come first. A missing early event rarely explains weak campaigns when purchases are complete and frequent. If purchases are rare, add to cart or checkout matter more.

### 4. Recommend the smallest fix

For each blind spot: the setting or app that solves it, before any new tool. Name one owner per event and platform. Do not add a second route to be safe, because it creates duplicates.

## Output

```markdown
# Ad signal coverage: [store]
**Short answer:** [platform] with €X a month does not see [event].

| Step | Meta | Google Ads | TikTok | Real number per week |
|---|---|---|---|---|
| Product view | | | | |
| Add to cart | | | | |
| Checkout started | | | | |
| Purchase, with value | | | | |
| New customer flag | | | | |
| Refund | | | | |

## Blind spots by importance
| Gap | Spend affected | Smallest fix | How to check |
## Leave as it is
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
