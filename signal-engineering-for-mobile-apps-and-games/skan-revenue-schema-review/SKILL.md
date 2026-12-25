---
name: skan-revenue-schema-review
description: Review a SKAdNetwork or AdAttributionKit conversion value schema, including revenue buckets, unused values, top bucket limits, events, windows, and coarse values, tested on the app's own early revenue. Use whenever someone mentions SKAN, SKAdNetwork, AdAttributionKit, conversion values, fine or coarse values, iOS campaign ROAS, null conversion values, or Conversion Studio, even if they only say "iOS revenue in our campaigns makes no sense".
---

# SKAN revenue schema review

Test whether the schema can tell a good user from an average one. Apple passes on very little, so every value should separate users the team would bid differently for.

Reply in the user's language.

## Workflow

### 1. Get the schema and early revenue

Needed: the current schema (screenshot, table, or MMP export) and revenue per new iOS user inside the first window, normally days 0 to 2. Payers only is fine together with the number of installs. No IDs are needed.

Also ask which networks run on iOS, daily installs per campaign, the event or value they optimise for, the share of postbacks without a value, and where the schema is managed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Read [platform-rules.md](references/platform-rules.md), section on Apple. Keep the facts there separate from your judgement, because MMPs and networks add their own limits.

### 2. Test the revenue buckets

```bash
python3 scripts/schema_check.py payers.csv --revenue rev_d2 --edges "0.01,1,5,10,20,50" --installs 40000
```

Or `--schema schema.csv --from-column min --to-column max`. `difference_between_payers_kept_pct` shows how much of the difference in spending survives the buckets: 100 means all of it. `error_pct` shows how wrong total revenue is if the network uses the middle of each range.

The suggested edges separate payers best while keeping at least 1% of payers in each bucket. If they are not clearly better than the current ones, keep the current ones. Adjust them by hand: keep price points inside a bucket and not on its border, use round numbers, and merge buckets with too few users.

### 3. Review the rest

- **Are most payers visible in time?** If most first purchases come after day 2, more buckets do not help. Add an early event that predicts payment.
- **Purchases or revenue only?** Users who do not pay are the majority. Keep some values for steps such as tutorial finished or trial started.
- **Volume.** Small campaigns often get coarse or empty values because of Apple's privacy thresholds. Fewer campaigns can help more than a better schema.
- **Networks.** A network may ignore coarse values or need the schema in one place only.
- **Ad revenue.** If ads are a large part of income, the schema needs in-app and ad revenue together.
- **Later windows.** Only coarse values are available. Decide what low, medium, and high mean, and that someone uses it.
- **Lock early or wait.** Locking brings the postback sooner and stops later updates.

### 4. Plan the change

Changing the schema makes old and new postbacks mean different things. Change once, on a fixed date, in the MMP and networks together. Expect mixed data for some weeks because of the windows and delays, and do not judge campaigns during that time.

## Output

```markdown
# SKAN schema review: [app]
**Verdict:** [keep / adjust / rebuild], because [difference kept, top bucket, empty values]

| Check | Now | Problem | Change |
## Revenue buckets
| Value | From | To | Payers | Revenue share | Why |
## Other values, coarse values, and lock rule
## Change plan
[date, who changes what, weeks not to compare]
## What the schema cannot solve
```

Be clear that server events do not add revenue to Apple's postbacks: the app sets the value on the device. Backend data helps to *design* the schema and to compare the results. Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
