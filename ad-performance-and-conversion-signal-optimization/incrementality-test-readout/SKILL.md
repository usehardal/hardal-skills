---
name: incrementality-test-readout
description: Analyse a finished geo test, holdout, or platform lift study, calculate extra sales, a range, and incremental ROAS, check that the test was valid, and give a clear budget recommendation. Use whenever a lift test, geo experiment, or pause test has ended, someone has test and control numbers, asks whether a lift is significant, or must decide after an experiment, even if they only say "the test is over, what now?".
---

# Incrementality test readout

Turn a finished test into a decision. Check first whether the test is valid, then what it shows, then what to do. In that order, because a nice number from a broken test is worse than none.

Reply in the user's language.

First check that this fits: to plan a test, use `incrementality-test-designer` when it is available.

## Workflow

### 1. Collect the plan and the data

- **Plan:** question, start and end, test and control groups, budget change, decision rule. If the rule was not written down before, ask for it **before** showing results.
- **Geo test:** sales per week or day and region, from at least three months before the start until after the end
- **Holdout or lift study:** users and conversions per group, spend
- Break-even ROAS: 1 divided by the margin after returns and order costs

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Check validity

Ask and look: Were all planned regions kept? Did a sale, price change, store opening, or stock problem hit only one side? Did the ads really run or stop as planned? Was the test ended early because the numbers looked good? Did other channels fill the gap? A yes needs a clear note, and sometimes the answer "not usable".

### 3. Calculate

Geo test:

```bash
python3 scripts/read_geo_test.py sales.csv --date week --region region --metric revenue \
  --test-regions "Bavaria,Hesse" --start 2026-10-05 --end 2026-11-15 --cooldown-days 7 \
  --extra-spend 24000 --break-even-roas 2.5
```

Holdout or lift study:

```bash
python3 scripts/read_holdout.py --test-users 80000 --test-conversions 1760 --control-users 20000 \
  --control-conversions 400 --planned-test-share 0.8 --spend 4000 --value-per-conversion 60 --break-even-roas 2
```

For a pause test, use negative extra spend: the lift is then negative too, and the incremental ROAS stays readable. The geo method compares the change in test regions with control regions and measures normal noise in earlier weeks. More in [platform-rules.md](references/platform-rules.md).

### 4. Decide

| Range against break-even | Decision |
|---|---|
| Whole range above | Keep or raise in steps, then measure again |
| Whole range below | Cut or change the campaign |
| Break-even inside the range | Not decided. Keep the budget, and test longer or with a larger change |

"Not clear" does not mean "no effect". Say what size of effect the test could have missed: the end of the range. The result is valid for this channel, budget, season, and country. Do not carry it over to other channels.

Do not try other end dates, regions, or metrics until something becomes significant. If a second look is useful, mark it as an idea for the next test.

## Output

```markdown
# Test result: [channel], [dates]
**Decision:** [one sentence].
**Result:** €X extra sales (range €A to €B), incremental ROAS Y (range C to D), break-even E.

## Is the test valid?
| Check | Result |
## Numbers
## What this means for platform ROAS
[platform ROAS in the same period, and the factor between the two, only for this channel]
## Next step
[budget change, date of next check, or design of the next test]
## What the test does not show
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
