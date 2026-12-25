---
name: trial-conversion-signal-planner
description: Decide which event a SaaS or trial-based startup should send to Google Ads, Meta, or LinkedIn for bidding, such as sign-up, trial start, activation, or paid conversion, based on volume, speed, and link to payment. Use whenever campaigns optimise for sign-ups that never pay, paid conversions are too rare or too late, or someone asks which trial event or value to send, even if they only say "should we optimise for trials or for customers?".
---

# Trial conversion signal planner

Choose the deepest event that is still frequent and fast enough. Sign-ups are frequent and weak. Payments are strong and often too rare. The best goal usually lies in between.

Reply in the user's language.

First check that this fits: for demo and sales-led funnels, use `qualified-lead-signal-audit` when it is available.

## Workflow

### 1. Get the data

One row per sign-up **from ads**, with sign-up date, date of trial start, activation, and payment, and stored IDs. Take at least three months. Also monthly spend per platform. Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

No activation event yet? Find one with `activation-to-paid-analysis` when it is available, or start with two simple candidates.

### 2. Check volume and speed

```bash
python3 scripts/lead_signal_check.py signups.csv --created signed_up_at \
  --stages "trial_started_at,activated_at,paid_at" --ids "email_present,gclid" \
  --max-days 90 --click-days 30 --min-per-month 30 --mature-days 45
```

Do it per platform. The limits and advice of each are in [platform-rules.md](references/platform-rules.md). Volume counts per campaign, or per group of campaigns that learn together, and not for the whole company.

### 3. Check the link to payment

For each event: how many of these users pay later? An event that 60% of sign-ups reach and that hardly changes the paid rate is no better than the sign-up.

### 4. Choose

| Situation | Send for bidding | Also send, for reporting |
|---|---|---|
| Enough payments soon after the click | Paid, with real value | Trial |
| Few payments, activation frequent and clearly linked | Activation | Paid |
| Activation rare too | Trial start or sign-up with work email | Activation, paid |
| Under about ten sign-ups a month from ads | Keep it simple: sign-up | Paid, and judge by hand |

A value per event helps if it is honest: paid rate times first-year profit. Do not send trial value and full payment value for the same person as two goals that both count for bidding, because this counts them twice.

### 5. Plan the build

For each event: trigger in the backend, name, value, IDs, consent, platform, sender, primary or secondary. Send from the backend after the event is confirmed. Fill [signal-plan.csv](assets/signal-plan.csv). Run the new event as secondary for two to four weeks, compare counts with the database, and then switch one campaign with a target that fits the new event.

## Output

```markdown
# Signal plan for trials: [product]
**Short answer:** bid on [event] on [platform]. Send [event] for reporting.

| Event | Per month from ads | Days after click | Later paid | With ID | Verdict |
## Plan per platform
## Value
[calculation with numbers, or "no value yet"]
## Switch
[test phase, new target, stop rule]
## When to go deeper
[volume at which the next event becomes possible]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
