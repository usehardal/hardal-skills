---
name: shopify-pixel-stack-audit
description: Find conflicting, duplicate, and dead tracking code in a Shopify store across the theme, GTM, custom pixels, app pixels, channel apps, and old checkout scripts, and plan a safe clean-up. Use whenever a store has many tracking apps, GTM and apps run side by side, tags stopped after the checkout upgrade, a theme was changed, or someone inherits a store with unknown pixels, even if they only say "we have too many pixels".
---

# Shopify pixel stack audit

List everything that tracks, find what conflicts, and remove it in a safe order. Old code rarely announces itself: uninstalled apps can leave snippets in the theme, and unused pixels keep sending.

Reply in the user's language.

## Workflow

### 1. Collect the five places

| Place | How to get it |
|---|---|
| Theme code | Online Store > Themes > Download theme file |
| Custom pixels | Settings > Customer events, copy each pixel's code into a text file |
| App pixels and channels | Screenshot of Customer events and the app list |
| GTM | Admin > Export container (JSON) |
| Old checkout scripts | Settings > Checkout, order status and post-purchase scripts |

Ask the user to remove access tokens before sharing. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Scan the code

```bash
python3 scripts/scan_theme.py theme_export.zip custom_pixel_1.txt custom_pixel_2.txt
```

The script works offline. It lists tracking IDs, tools, and purchase calls with file and line. It cannot see app pixels, tags inside GTM, or code loaded by other scripts. For those, use the screenshots, the GTM export, and one recorded visit (`tracking-health-audit` when it is available).

### 3. Build the inventory

One line per sender: tool, ID, place, events, owner, still needed? Then look for:

- **Same ID in two places:** probably counted twice
- **Two IDs for one platform:** an old account or agency still receives data
- **Code in places that no longer run:** see [platform-rules.md](references/platform-rules.md) for the dates when old checkout scripts stopped
- **GTM in a custom pixel:** it runs in a closed frame, so click and scroll triggers written for a normal page do not work
- **Consent:** a custom pixel set to "not required", or theme code that loads before the choice
- **Unknown IDs:** ask who owns them. Until then treat it as customer data going to a stranger.

### 4. Plan the clean-up

Work on a copy of the theme. One change at a time, starting with code that surely sends nothing useful. Before removing a purchase sender, prove that another one works. After each step: one test order, then two days of comparison with Shopify orders. The user or their developer makes the changes. Do not publish a theme or disconnect a pixel yourself.

## Output

```markdown
# Pixel stack: [store]
**Short answer:** N senders found, X report purchases, Y can go.

| Tool and ID | Where | Events | Problem | Decision: keep, move, remove |
## Conflicts
## Clean-up order
| Step | Change | Test | Way back |
## Not visible in this check
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Fewer senders is the goal. Do not recommend a new tool before the old ones are sorted out.
