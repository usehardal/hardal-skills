---
name: conversion-lag-profiler
description: Measure how long each marketing channel takes from first click or contact to conversion, how much falls outside the attribution window, and when campaign results are complete enough to judge. Use whenever someone asks about conversion lag, time to purchase, which attribution window to use, why last week's ROAS looks weak, or when to judge a new campaign, even if they only say "how long should we wait before we stop this campaign?".
---

# Conversion lag profiler

Answer two everyday questions with the user's own data: how long do customers take, and from which day on can a result be trusted?

Reply in the user's language.

First check that this fits: for B2B deals that take months, use `b2b-conversion-lag-audit` when it is available.

## Workflow

### 1. Get the data

One row per customer or lead: date of first click or contact, date of conversion, channel, and if possible value. Best are rows for people who have not converted too, with an empty conversion date. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Ask what the start date really is. First visit, last click, and lead creation give very different answers. A tool can only see a start while its cookie lives, so long journeys look shorter than they are.

No row data? Google Ads has a "days to conversion" segment, which can be read as a table.

### 2. Calculate

```bash
python3 scripts/lag_profile.py customers.csv --start first_click --end purchase_date --channel channel \
  --value revenue --windows 1,7,28,30,90 --observe-days 60
```

Only starts older than `--observe-days` are used, so that slow buyers have had their chance. Choose at least twice the time you expect. If conversions are longer than that, repeat with a larger value.

### 3. Translate into rules

- **Waiting time:** take the day on which about 90% of conversions have arrived (`results_complete_after`). Do not judge a campaign on younger clicks, or compare it only with others of the same age.
- **Window:** compare `inside_window_pct` with the window in each platform; options are in [platform-rules.md](references/platform-rules.md). A longer window counts more sales, but does not create any. It also gives ads credit for sales that would have come anyway.
- **Channels:** slow channels look worse in a short window. Name those that lose most.
- **Bidding:** if few conversions arrive within the window, an earlier step may be a better goal.

Groups marked `small` give only a rough idea. Do not turn a median from 20 customers into a rule.

## Output

```markdown
# Conversion lag: [business], starts between [dates]
**Short answer:** half of customers buy within X days, 90% within Y days. Judge campaigns after Z days.

| Channel | Conversions | Median days | 90% within | Inside 7 days | Inside 30 days |
## Rules for the team
- Judge campaigns after: [days]
- Window per platform: [value and reason]
- Factor for young results: [for example, after 7 days about 60% has arrived]
## Which channels look too weak today
## Limits
```

Offer to repeat this twice a year and after a price or product change. Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
