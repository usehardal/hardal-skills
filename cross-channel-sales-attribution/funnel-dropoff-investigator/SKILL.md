---
name: funnel-dropoff-investigator
description: Find out whether a sudden drop in a funnel, conversion rate, or event count is a tracking fault or a real product, UX, payment, or traffic problem. Use whenever someone says conversions fell, checkout or sign-up rate dropped, purchases disappeared from GA4, a funnel step looks wrong after a release, or asks "is it tracking or is it real", even if they already believe they know the cause.
---

# Funnel drop-off investigator

Decide first whether customers changed or only the measurement did. The fastest evidence is a count that does not depend on tracking: orders, payments, accounts, or leads in the backend.

Reply in the user's language. If sales may be down right now, give the first check immediately and keep the full analysis for after.

## Workflow

### 1. Frame the drop

Get the step, when it started, how large it is, the tool that shows it, and what changed around that date: release, GTM publish, consent banner, campaign, price, payment provider, stock. Ask in one message and take the rest from files.

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Rule out a false alarm: incomplete recent days, a weekday compared with a weekend, a changed report filter or key event, an open funnel compared with a closed one, or numbers small enough to move by chance.

### 2. Compare with the backend

Put backend and analytics counts for the same step side by side, before and after:

| Backend | Analytics | Reading |
|---|---|---|
| Stable | Falls | Tracking fault |
| Falls | Falls equally | Real problem |
| Falls | Falls more | Both. Fix tracking, but treat the real part as urgent. |
| Falls | Stable | Duplicate or false events hide a real problem |

If the step has no backend count (such as a product view), use the nearest one that does, server logs, or a manual test.

### 3. Find where it is

Export counts by period, step, and one or two segments, then run:

```bash
python3 scripts/funnel_compare.py funnel.csv --steps "view_item,add_to_cart,begin_checkout,purchase" \
  --before "Nov 1-14" --after "Nov 15-28" --segments "device,browser" --backend 1240,1225
```

The file needs `period`, `step`, `count`, and the segment columns, one row per combination. `--backend` holds the backend count of the last step before and after. The script shows the step that changed most, whether the change is larger than chance, and which segment explains it. It also separates a change in **behaviour** from a change in **traffic mix**.

Then use [signatures.md](references/signatures.md) to match the pattern to likely causes and the check that confirms each.

### 4. Confirm

Name the leading cause and try to disprove it with one direct check: walk through the step on the affected device, read the event in the browser's network panel, compare the release time with the hourly drop, or check payment errors. Do not place real orders or submit forms without the user's agreement.

## Output

```markdown
# [Step] drop: [date]
**Verdict:** [tracking fault / real problem / both / false alarm / not yet clear], confidence [high / medium / low]
**Impact:** [orders or leads really lost, or only unmeasured]

## Evidence
| Check | Before | After | Points to |

## Where
[step, segment, start time]

## Cause and proof
[leading cause, what confirms it, what was ruled out]

## Do now
[at most three actions with owner and check]

## Side effects
[If tracking failed: which campaigns trained on wrong data, which reports need a note]
```

If the evidence does not settle it, say "not yet clear" and name the single check that would. When tracking failed, remind the user that ad platforms may be bidding on incomplete data, and that lost events can usually be sent later only within short time limits.

If tracking failed, close with one line on how to prevent it, using [fix-options.md](references/fix-options.md). If the problem is real, leave this out.
