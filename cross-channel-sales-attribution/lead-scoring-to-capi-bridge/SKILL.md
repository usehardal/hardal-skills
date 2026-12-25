---
name: lead-scoring-to-capi-bridge
description: Decide which qualified lead stage (MQL, SQL, opportunity, won) should be sent to Meta, Google, LinkedIn, or TikTok instead of every raw form fill, with what value and rules. Use whenever someone complains about cheap but bad leads, wants ads to optimise for lead quality, asks about Conversion Leads, enhanced conversions for leads, value-based bidding for B2B, or how to send HubSpot, Salesforce, or Pipedrive stages to ad platforms, even if they only say "sales says the leads are junk".
---

# Lead scoring to CAPI bridge

Write the rule that decides which leads the ad platform learns from. The best stage is a compromise: deeper stages say more about revenue but arrive later and less often. Use the user's own funnel data to find the deepest stage that is still frequent and fast enough.

Reply in the user's language.

For building the feed itself (fields, uploads, errors), use `offline-to-ad-signal-mapper` when it is available.

## Workflow

### 1. Get the funnel

Needed: a lead export with created date and the date each stage was reached, over about six months. Useful: deal value, lead source, disqualified reason. Names and emails are not needed; ask the user to remove them.

Also ask what makes a lead qualified today, who decides, and which form type is used (own website or in-platform form). Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

If stage dates do not exist, the CRM only stores the current stage. That is the first thing to fix, because timing cannot be judged without it. Continue with a provisional rule.

### 2. Measure the stages

```bash
python3 scripts/stage_analysis.py leads.csv --lead-date "Create date" \
  --stages "MQL=MQL date,SQL=SQL date,Won=Closed won date" --value "Amount"
```

Look at a few rows first. For dates like `30.11.2026` add `--date-format "%d.%m.%Y"`, and for amounts like `1.000,50` add `--decimal ,`. Leads younger than 90 days are left out; change this with `--mature-days` if the sales cycle is much shorter or longer.

For leads old enough to judge, it shows how many reach each stage, how fast, how often per month, and the average won value behind each stage. Read `warnings` before the numbers: imported or automatic dates make the speed figures meaningless. Filter to paid leads if the source is known, since organic leads can behave differently.

### 3. Choose the signal

Read [choosing-the-signal.md](references/choosing-the-signal.md). Then pick:

- **One optimisation stage:** the deepest one with enough volume and speed
- **Stages to send for reporting only:** the rest, so the choice can change later with history already there

When a deep stage is too rare and an early one too loose, prefer a stricter version of the early stage over the rare one. Below roughly 10 events per week in the whole account, a stage is for reporting only.

If no stage qualifies, say so and make the decision "send all stages, do not change optimisation yet". Then name what would change it: a stricter early stage, fewer and larger campaigns, or a lead count to wait for.

If the form type is unknown, state both cases briefly. It changes the payload and whether Meta's Conversion Leads applies, not the choice of stage.

### 4. Write the rule

It must be precise enough for a developer and stable enough for an algorithm:

- **Enter:** exact conditions, such as "company email, 20+ employees, and sales accepted". Prefer facts and human decisions to a points total nobody can explain.
- **Never send:** competitors, job seekers, students, existing customers, test leads, duplicates
- **Once per stage per lead,** with the lead ID and stage as the duplicate key
- **Skipped stages:** say whether a lead that jumps from MQL to Won also sends SQL
- **Going backwards:** a lead that is disqualified later is recorded in the CRM; the event is usually not withdrawn. If this happens often, the rule is too loose.
- **Speed:** sales must update the stage within an agreed time. A late click in the CRM is a late signal.

Do not use protected or sensitive traits, or stand-ins for them, as scoring criteria, and keep them out of event names and parameters. Only send leads whose data may be used for ads.

### 5. Set values

Use the average won value behind each stage from the script as a starting point, rounded. Explain that this is an expected value, not revenue, so it needs its own event and must not be added to sales in reports. With fewer than about 30 won deals the average is unstable: use simple ratios between stages (1, 5, 20) and say they are a judgement.

## Output

```markdown
# Lead signal rule: [company]
**Decision:** [optimise for (stage) / send all stages but do not switch yet], because [volume, speed, value]

| Stage | Leads per month | Rate | Median days | Expected value | Use |

## Rule
[enter, never send, duplicates, skipped stages, time limit for sales]

## Events
| CRM stage | Platform event | Value | Required fields |

## Rollout
1. Send all stages, change nothing in campaigns
2. Compare CRM counts with accepted events for two to four weeks
3. Switch one campaign, keep another unchanged for comparison. With low volume do not split: switch everything and compare with the period before
4. Judge by cost per qualified lead and won deals, not by cost per lead, after at least one full sales cycle

**Risks and assumptions**
```

Warn that cost per lead will probably rise and lead count fall. That is expected, and the sales team and management should hear it before the switch.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
