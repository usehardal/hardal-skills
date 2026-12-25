---
name: incrementality-test-designer
description: Design a geo-lift, regional pause, or holdout test that shows whether ads cause extra sales, with minimum budget, duration, region split, and decision rule. Use whenever someone asks if a channel is really incremental, wants a geo experiment, conversion lift, holdout, or a "turn it off and see" test, doubts retargeting or brand search, or needs proof before a large budget change, even if they do not know the word incrementality.
---

# Incrementality test designer

Design a test that can answer the question, or say clearly that it cannot. A test that is too small is worse than none: it costs money and "no effect found" gets read as "ads do not work".

Reply in the user's language.

## Workflow

### 1. Agree on the decision

Ask in one message for what is missing:

- which channel or campaign, and what will change depending on the result
- weekly spend there, and how much extra or less spend is acceptable
- countries and regions served, and sales data by region
- stock limits, store openings, promotions, holidays, and other tests in the period
- what the team expects: the revenue one extra euro brings (iROAS)

If no result would change the plan, advise against the test.

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Choose the type

| Type | Use when | Weak when |
|---|---|---|
| **Platform lift study** (Google, Meta, TikTok) | The platform offers it to the account | Access is limited, and the platform measures itself |
| **Geo test, extra spend** | Growing a channel, sales known by region | Few regions, small effect |
| **Geo test, pause** | Doubting a channel that already runs | Losing sales for some weeks is not acceptable |
| **User holdout** | Email, app push, or retargeting with own user lists | Ads where the exposed group cannot be controlled |

Read [design-guide.md](references/design-guide.md) for region rules in Europe and common mistakes.

### 3. Calculate

**Geo test.** Needs daily or weekly sales per region for at least 20 weeks, better a year. Columns: date, region, sales.

```bash
python3 scripts/design_geo_test.py sales.csv --date Date --region Region --metric Revenue \
  --block-size 2 --expected-iroas 3 --exclude "Berlin"
```

It pairs regions of similar size, picks the test regions at random, replays the test on past weeks where nothing happened, and shows for 2 to 8 weeks the smallest effect it could detect and the extra spend needed. `--block-size 4` puts only one region in four into the test group. `--seed` keeps the split reproducible.

Use orders or new customers when revenue is distorted by a few large orders; then give `--expected-iroas` as orders per euro.

**User holdout.**

```bash
python3 scripts/holdout_size.py --conversion-rate 0.03 --lift 0.10 --holdout-share 0.2
```

### 4. Judge honestly

Compare the detectable effect with what is plausible. A channel with 10% of sales cannot cause a 20% rise in total sales. If the needed budget or time is unrealistic, say **"do not run this test"** and offer the nearest one that works: fewer, larger changes; a longer test; a more frequent metric; or a full pause.

### 5. Fix the rules before the start

Write down the metric, start and end, test regions, analysis method, and what each result will lead to. No changes and no stopping early because the first week looks good or bad.

## Output

```markdown
# Incrementality test: [channel]
**Recommendation:** [run / do not run], because [smallest detectable effect vs. plausible effect]

| Design | |
|---|---|
| Question and decision | |
| Type | |
| Test regions / control regions | |
| Duration: before, test, after | |
| Extra or removed spend | |
| Smallest effect we can detect | |

## Decision rule
| Result | We will |
| Clear effect above break-even | |
| Clear effect below break-even | |
| Not clear | |

## Set-up checklist
[location targeting by presence, budgets separated, other channels unchanged, regional promotions off]

## Risks
## How we will read the result
```

Include the "not clear" row always. It is the most common outcome, and it means "between these limits", not "zero".

If sales data is too incomplete for the test, add one line on how to repair it first, using [fix-options.md](references/fix-options.md). Otherwise leave this out.
