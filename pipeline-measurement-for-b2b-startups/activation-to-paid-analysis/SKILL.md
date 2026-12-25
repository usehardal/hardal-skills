---
name: activation-to-paid-analysis
description: Find which early product actions of trial or free users go together with becoming a paying customer, how strong the link is, and which activation event is useful for the team. Use whenever a SaaS or product-led startup looks for its activation metric or aha moment, asks why trials do not convert, or which product event predicts payment, even if they only say "what do our paying users do differently?".
---

# Activation to paid analysis

Find early actions that separate later customers from the rest. The result is a well-founded guess about what helps users, and not a proof.

Reply in the user's language.

## Workflow

### 1. Get the data

One row per sign-up, better one row per **company account**, because in B2B the team pays:

- Sign-up date, and paid yes or no (or the date)
- One column per action: count or yes/no **within the same early window**, for example the first 7 days
- Optional: plan, source, company size

Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

The window matters most. If actions are counted over the whole lifetime, paying users have had more time and everything looks important. Leave out actions that belong to buying, such as "opened billing page".

### 2. Calculate

```bash
python3 scripts/activation_analysis.py accounts.csv --paid paid_at --actions "invited_user,connected_source,created_report" \
  --signup signed_up_at --mature-days 28 --by source
```

`--mature-days` is trial length plus about two weeks. For counts, the script tests a few levels, such as at least 3 invites.

### 3. Choose

A useful activation event has all four:

1. **Clear difference** in paid rate, also inside each group of `--by`
2. **Covers** a good part of payers. An action only 5% of payers take is no milestone.
3. **Reachable** by a new user on their own in the first days
4. **Meaning:** it shows value received, not only activity

With fewer than about 50 paying accounts, name two candidates and no winner. Talk to five customers about them.

### 4. Test it

Keen users do more of everything. So before the roadmap changes, help a random half of new users to reach the action (onboarding step, email, call), and compare the paid rate. If that is too slow, use a before and after comparison and say that it is weaker.

Whether the event also suits ad platforms is a different question: `trial-conversion-signal-planner` when it is available.

## Output

```markdown
# Activation to paid: [product], sign-ups from [dates]
**Short answer:** accounts that [action] in the first [N] days pay in X% of cases, others in Y%. Best candidate: [event].

| Action | Users | Paid with | Paid without | Payers covered | Sure? |
## Candidate and definition
[event, count, window, one row per user or account]
## Why this could be misleading
## Test
[change, groups, measure, minimum duration]
## Events to track better
```

If product events are missing, add one line on how to collect them, using [fix-options.md](references/fix-options.md). See [platform-rules.md](references/platform-rules.md) for how events should be named and confirmed.
