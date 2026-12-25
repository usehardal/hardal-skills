---
name: shopify-purchase-dedup-audit
description: Find Shopify orders that reach Meta, GA4, Google Ads, or TikTok more than once because a pixel, the Conversions API, and one or more apps all report the same purchase, and decide who should send it. Use whenever a Shopify store sees more purchases in an ad platform than orders, ROAS jumped after installing an app or server-side tracking, or someone asks about event IDs or deduplication on Shopify, even if they only say "Meta shows double sales".
---

# Shopify purchase dedup audit

Prove which orders were counted more than once, by which senders, and how much revenue is wrong. Then choose one sender per platform. Shopify makes this fault easy, because every app can add its own pixel without knowing about the others.

Reply in the user's language.

## Workflow

### 1. List every sender

Ask for screenshots or a list of: **Settings > Customer events** (app pixels and custom pixels), installed tracking and marketing apps, sales channels (Facebook & Instagram, Google & YouTube, TikTok), GTM, code in the theme, and server-side tools. Often the list alone shows the cause.

### 2. Get the events

Best: one row per purchase event sent, with order ID, sender, event ID, platform, time, and value, for a few days. It can come from a server log, a tag tool, or a network recording of test orders. Also the Shopify orders export for the same days. Names, emails, and addresses are not needed, so ask the user to remove them. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

If nobody has sender-level events, compare purchases per platform with Shopify orders per day, and place one test order while recording the network. Say that this shows the pattern, not the exact amount.

### 3. Compare

```bash
python3 scripts/purchase_dupes.py events.csv --order-id order_id --sender sender --event-id event_id \
  --platform platform --time sent_at --value value --orders orders_export.csv
```

`counted_more_than_once` holds orders that the platform probably cannot join. `repeated_but_joined` is healthy: the same event ID arrived twice and is joined. For platforms that remove repeats by order ID, add for example `--same-order-id-is-enough "GA4"`, after checking [platform-rules.md](references/platform-rules.md).

### 4. Name the cause

| Pattern | Likely cause | Check |
|---|---|---|
| Channel app and another app | Both run a pixel or Conversions API | Customer events list |
| Pixel and server, different event IDs | The two sides build the ID in different ways | One test order |
| Two browser events | Old code in the theme or an old pixel next to the app | Theme search, `shopify-pixel-stack-audit` when it is available |
| Only some orders | Upsell page, reload of the thank-you page, or one payment type | Split by payment method |
| Two conversion actions in Google Ads | Google tag and GA4 import both used for bidding | Conversion summary |

Mark each cause **confirmed** or **likely**.

### 5. Choose one sender

For each platform pick one owner of the purchase, and switch the others off for purchases only. If browser and server stay side by side, both need the same event name and event ID, and the platform must be known to join them. Do not switch off the last working sender before the new one has passed a test order.

## Output

```markdown
# Duplicate purchases: [store], [dates]
**Short answer:** [platform] counts X% too many purchases because [A] and [B] both report them.

| Platform | Orders | Counted more than once | Extra value | Senders |
## Cause
## Decision
| Platform | Sender that stays | Switch off | Shared event ID |
## Test
[one order per payment method: exactly one purchase in each platform, with the right value]
## What changes in reports
[purchases and ROAS will fall; date to note; who adjusts targets]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Say before the change that reported ROAS will fall although nothing got worse.
