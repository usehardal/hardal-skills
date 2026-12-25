---
name: subscription-lifecycle-audit
description: Check whether trial starts, conversions, renewals, billing problems, cancellations, and refunds from App Store, Google Play, RevenueCat, Stripe, or an own backend really reach the MMP, ad platforms, and analytics, on time and with the right value. Use whenever a subscription app optimises for trials, does not see renewals or refunds in AppsFlyer, Adjust, Meta, or GA4, asks about LTV or trial conversion signals, or handles store server notifications, even if they only say "we only see trials".
---

# Subscription lifecycle audit

Follow a subscription from trial to refund and mark where the signal stops. Most of the lifecycle happens while the app is closed, so an SDK alone cannot report it.

Reply in the user's language.

First check that this fits: if the app sells only one-time packs, use `mobile-revenue-gap-audit` when it is available.

## Workflow

### 1. Get the events

- **Billing side (needed):** events with subscription ID, type, time, and if possible value, for two to three months
- **Receiving side (useful):** the same from the MMP, ad platform, or analytics tool
- Plans, trial length, countries, and the event each campaign optimises for

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Map the names

Every store and tool has its own names. Read [platform-rules.md](references/platform-rules.md) and map them to one list: `trial_start`, `first_payment` (paid from day one), `trial_converted`, `renewal`, `billing_issue`, `recovered`, `cancel`, `expired`, `refund`, `product_change`. Store types alone are not enough: a renewal notification can be the first payment after a trial. Show the mapping to the user when anything is unclear.

### 3. Measure

```bash
python3 scripts/lifecycle_check.py billing.csv received.csv \
  --truth-id sub_id --truth-type type --truth-time time --truth-value price \
  --truth-map "trial_start=TRIAL,trial_converted=CONVERTED,renewal=RENEWAL,refund=REFUND" \
  --received-id sub_id --received-type event_name --received-time event_time --received-value revenue \
  --received-map "trial_start=af_start_trial,renewal=af_subscribe"
```

Without a second file it summarises the billing side only. Read `types_not_mapped` and `warnings` before calling a stage missing. If one received name stands for several stages, list it under each, such as `trial_converted=af_subscribe,renewal=af_subscribe`. If the warning names a time zone, run again with `--received-shift-hours`.

### 4. Judge each stage

| Stage | Why it matters for ads |
|---|---|
| Trial start | Fast and frequent, but says little about payment |
| Trial converted, first payment | Usually the best goal if it arrives soon enough |
| Renewal | Shows lifetime value; reports first, rarely a bidding goal |
| Billing issue, recovered | For product and CRM; not for ads |
| Cancel | Auto-renew switched off. Not a refund and not the end of access |
| Refund | Corrects revenue. Not every tool accepts negative values |

Cancelling right after the trial starts is common, and some of these users would never pay. A "trial still active after a few hours" event can be a better early signal. Check it against real conversions first.

### 5. Design the fix

One sender per stage. State ID, value (gross or net, always the same), currency, real event time, sandbox excluded, and how each renewal gets its own ID while keeping the original ID as a reference. Send trials without revenue; an expected value belongs in a separate, clearly named field or event.

## Output

```markdown
# Subscription signals: [app]
**Short answer:** [stages that arrive, stages that do not, revenue not visible]

| Stage | Billing | MMP | Meta | Google | Analytics | Delay | Value correct |
[numbers, "not sent", or "unknown". Never guess a status]

## Gaps, most important first
| Gap | Effect on decisions | Fix | Owner |
## Event mapping for the developer
## Test plan
[sandbox: trial, conversion, renewal, billing failure, cancel, refund]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
