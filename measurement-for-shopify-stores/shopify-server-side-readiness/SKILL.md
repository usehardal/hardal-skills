---
name: shopify-server-side-readiness
description: Check whether a Shopify store is ready for server-side tracking, whether it needs it, and which way fits (channel apps, server-side GTM, a tracking app, or a platform such as Hardal). Use whenever a merchant asks about Conversions API, server-side GTM, first-party tracking, or replacing pixels on Shopify, compares tracking apps, or wants a rollout plan, even if they only say "do we need server-side?".
---

# Shopify server-side readiness

Give an honest go, partly, or not yet. Server-side tracking repairs some losses and adds work. A store with ten orders a week or a broken basic setup should fix other things first.

Reply in the user's language.

## Workflow

### 1. Find the reason

Ask which problem should be solved, and look for numbers: orders per month, ad spend, share of orders seen by GA4 and Meta, consent rate. If nobody knows the loss, run `shopify-tracking-loss-audit` first when it is available. Without a measured problem, success cannot be shown later. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Go through the gates

Fill [readiness-checklist.md](assets/readiness-checklist.md). It has eight gates: reason, order data, IDs, consent, senders, product IDs, people, and test plan. Mark each **ready**, **repair first**, or **unknown**, with the evidence. Ask at most five questions at a time.

Two gates stop the project:

- **Consent:** nobody can say how the choice reaches the server. Server-side is no way around consent.
- **Senders:** several apps already send purchases. Adding one more creates duplicates. Use `shopify-purchase-dedup-audit` when it is available.

### 3. Choose the way

| Way | Fits when | Watch out for |
|---|---|---|
| Channel apps with their server connection (Meta, Google, TikTok) | One or two platforms, standard events | Check that server events really arrive; each app has its own rules |
| Server-side GTM | A person who knows GTM, special rules | Hosting, upkeep, custom pixel limits |
| A tracking app or server-side platform | Several platforms, no developer | Another vendor and data processor; switch off old senders |
| Own server with order webhooks | A developer and special needs | Retries, consent, API changes |

Read [platform-rules.md](references/platform-rules.md). For an app, ask the vendor in writing which events are sent from confirmed orders, how repeats are joined, how consent is read, and what happens with refunds. App store pages rarely answer this.

### 4. Plan the rollout

One platform and one event first: purchase. Run old and new side by side only with a shared event ID or in a test account. Compare for two weeks against Shopify orders. Then switch off the old sender, and add the next platform.

## Output

```markdown
# Server-side readiness: [store]
**Verdict:** go / partly / not yet. [reason in one sentence]

| Gate | Status | Evidence | What to do |
## Recommended way
[and why not the others]
## First four weeks
| Week | Step | Owner | Check |
## Success measure
[coverage or match quality now, target, date]
## Open questions for the vendor
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Do not promise better ROAS. Expect more complete data; the effect on results depends on the size of the loss.
