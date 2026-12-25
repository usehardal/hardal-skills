---
name: signal-value-backtest
description: Test different conversion value models, such as revenue, margin, fixed values, or predicted lifetime value, on past customers before sending them to Google, Meta, or TikTok, and show which one points best to the real later value. Use whenever someone plans value-based bidding, compares value rules or a predicted LTV model, doubts current conversion values, or asks if margin or pLTV would change budget decisions, even if they only say "which value should we send?".
---

# Signal value backtest

Before a new value steers the ad budget, try it on customers whose real worth is already known. That costs nothing and stops bad models early.

Reply in the user's language.

First check that this fits: to calculate margin factors and new ROAS targets, use `value-based-bidding-calculator` when it is available. This skill compares finished models.

## Workflow

### 1. Get the data

One row per past customer, order, or lead that is old enough for the truth to be known (for example 180 days):

- **Models:** one column per candidate, with the value it would have sent **at the time of conversion**
- **Actual:** the real later value, such as profit after returns
- Date and campaign, and spend per campaign for the same people if available

A model must not use anything learned later. A "predicted" value calculated today from today's data has seen the answer. Ask how each column was made. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md). Names, emails, and addresses are not needed, so ask the user to remove them.

If a candidate has no column yet, build it with the user in a simple way first: revenue, revenue times margin rate of the category, a fixed value per plan or product group.

### 2. Test

```bash
python3 scripts/value_backtest.py customers.csv --models revenue,margin_value,predicted_ltv \
  --actual profit_180d --campaign campaign --date first_order_date
```

With a date, the older half sets the scale and the newer half is the test. Without one, every model looks better than it is. Add `--decimal ,` for amounts like `1.000,50`.

### 3. Read the result

- **Actual value in the model's top 20%** compared with the best possible: does the model find the best customers? This matters most for bidding.
- **Rank agreement:** 0 means no relation, 1 perfect order.
- **Campaign places:** would the model rank campaigns like the real value does? If all models give the same order, a new value changes little.
- **Total error after scaling:** large differences mean that the relation changed over time.

Take the simplest model that is close to the best. A gain of two points is not worth a prediction model that someone has to maintain. Read [platform-rules.md](references/platform-rules.md) for what each platform needs: at least two different values, enough conversions, and a time limit for late values.

### 4. Plan the live step

A backtest cannot show how bidding would have changed who came. So start with one platform, send the new value as a secondary or test goal first, compare totals for some weeks, then switch one campaign, with a target converted to the new scale. For proof, plan a test with `incrementality-test-designer` when it is available.

## Output

```markdown
# Value backtest: [business], customers from [dates]
**Short answer:** use [model]. It finds X% of real value in its top 20%, against Y% today and Z% at best.

| Model | Top 20% finds | Rank agreement | Campaign places wrong | Effort | Verdict |
## Would budgets change?
| Campaign | Rank today | Rank with the new value | Rank by real value |
## Rule to send
[formula, currency, when, fallback if data is missing]
## Live step and stop rule
## Limits
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
