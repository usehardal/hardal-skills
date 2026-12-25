---
name: primary-conversion-audit
description: Check which conversion actions Google Ads, Meta, and other campaigns really optimise for, and find conflicts such as two primary purchase actions, page views next to sales, missing values, or dead goals. Use whenever conversions look too high, leads are cheap but bad, an account was taken over, GA4 import and the Google tag run together, or someone asks about primary and secondary conversions, even if they only say "what are our campaigns optimising for?".
---

# Primary conversion audit

Ad platforms do exactly what the goal says. A wrong goal is the most expensive fault in an account, and it takes ten minutes to check.

Reply in the user's language.

## Workflow

### 1. Get the list

All conversion actions with status, role (primary or secondary), source, counting (one or every), value, conversions of the last 30 days, and the campaigns that use them. For Meta: the optimisation event and attribution setting of each ad set. Fill [conversion-actions.csv](assets/conversion-actions.csv), or use a connected MCP. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Also ask what a sale or a good lead is worth and how many there really were in the same 30 days.

### 2. Check

```bash
python3 scripts/conversion_setup.py conversion-actions.csv
```

The kind of each action is guessed from its name, so look through the guesses first. Add `--decimal ,` for amounts like `1.000,50`.

### 3. Judge with context

| Finding | Why it matters | Usual repair |
|---|---|---|
| Two primary purchase actions, such as Google tag and GA4 import | One sale can count twice, and bids go up | Keep one primary, set the other to secondary |
| Purchase and small steps are both primary | The system buys the cheap step | Small steps to secondary, or their own campaign |
| Lead counted "every" | Double forms look like more leads | Count one |
| Purchase without value | Value bidding has nothing to learn from | Send the order value |
| Primary, but no conversions | Broken tag or old goal | Repair or remove |
| Secondary action inside a custom goal | It is used for bidding all the same | Clean the custom goal |
| Meta ad sets of one campaign type use different events | Results cannot be compared | One event per purpose |

Compare platform conversions with real sales. If they are far above, look for a doubled goal first. The exact rules are in [platform-rules.md](references/platform-rules.md).

Low volume is a real reason for an earlier goal. If there are too few sales to learn from, choose the deepest step that is frequent enough, and check that it leads to sales. For leads, `lead-scoring-to-capi-bridge` can do that when it is available.

### 4. Change with care

Every change of a primary goal can restart learning. Change one goal at a time, not during a sale, and adjust the target CPA or ROAS in the same step: after removing a duplicate, the reported ROAS falls although sales stay the same. Give the user the list. Do not change the account yourself.

## Output

```markdown
# Conversion goals: [account]
**Short answer:** campaigns optimise for [events]. [Main conflict].

| Platform | Action | Role | Source | Count | Value | 30 days | Verdict |
## Conflicts
| Conflict | Effect | Campaigns and spend affected | Repair |
## Target setup
[one table: action, primary or secondary, count, value]
## Order of changes
[step, new target, waiting time, what to watch]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
