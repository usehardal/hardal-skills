---
name: b2b-conversion-lag-audit
description: Check whether a B2B sales cycle is longer than the attribution windows and upload limits of Google Ads, Meta, and LinkedIn, how much revenue falls outside, and which earlier signal to use instead. Use whenever deals close months after the click, ad platforms show leads but no revenue, offline conversions are rejected as too old, or someone asks about sales cycle and attribution windows, even if they only say "our deals take five months, so ads never get credit".
---

# B2B conversion lag audit

If deals take five months and the platform forgets after 30 or 90 days, it will never see its best results. Measure the overlap and choose signals that arrive in time.

Reply in the user's language.

First check that this fits: for shops and short decisions, use `conversion-lag-profiler` when it is available.

## Workflow

### 1. Get the data

One row per lead: date of first click or visit, or at least lead creation; dates for qualified, opportunity, and won; channel; deal value. Include leads that are still open, with empty dates. Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

The first click is often unknown. Lead creation is later, so the true time is longer. Say so.

### 2. Measure each stage

```bash
python3 scripts/lag_profile.py leads.csv --start first_visit --end won_date --channel source \
  --value deal_amount --windows 7,28,30,63,90,180 --observe-days 270
```

Repeat with the end set to `qualified_date` and `opportunity_date`. `--observe-days` must be clearly longer than the sales cycle and shorter than the history of the CRM. A young company has not seen its slow deals yet, so its median looks too short.

### 3. Compare with the platforms

Take the windows and upload limits from [platform-rules.md](references/platform-rules.md) and build one table: stage, median, 90% within, and the share that arrives in time per platform. Keep two limits apart:

- **Attribution window:** time between click and conversion that a platform counts
- **Upload limit:** age of an event when you send it. Sending every day solves this one.

### 4. Choose the signal

- The latest stage where most cases fall within the window **and** that is frequent enough is the bidding signal. For long cycles this is usually the qualified lead or the opportunity.
- Give this stage a value: win rate times average deal profit. Update it every quarter. Then a stage in week 2 can speak for revenue in month 5.
- Revenue itself is judged in the CRM by month of lead creation, and not in the ad platform.
- A longer window helps reporting. It does not repair bidding, because learning would still wait for months.

Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful.

### 5. Set expectations

Tell the team when a campaign can be judged: after 30 days on qualified leads, after about one sales cycle on opportunities, later on revenue. This prevents good campaigns from being stopped too early.

## Output

```markdown
# Sales cycle and ad platforms: [company], leads from [dates]
**Short answer:** half of deals close within X days. Only Y% of won value falls inside [platform]'s window of Z days.

| Stage | Median days | 90% within | Inside 30 days | Inside 90 days | Per month |
## By platform
| Platform | Window | Upload limit | Qualified in time | Won in time |
## Signal to use
[stage, value with calculation, why not later or earlier]
## When to judge campaigns
| After | Look at | Do not look at |
## Limits
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
