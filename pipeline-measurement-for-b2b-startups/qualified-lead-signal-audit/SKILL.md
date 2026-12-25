---
name: qualified-lead-signal-audit
description: Check whether Google Ads, Meta, and LinkedIn learn which leads became qualified, opportunities, or customers, how much of that reaches them, and what is missing. Use whenever B2B campaigns optimise for form submissions, qualified leads exist only in the CRM, offline conversions or enhanced conversions for leads are half set up, or a team asks if its ad platforms know good leads from bad ones, even if they only say "Google thinks every form is a success".
---

# Qualified lead signal audit

The CRM knows which leads are good. This check shows whether the ad platforms know it too.

Reply in the user's language.

First check that this fits: to choose stage and value for the first time, `lead-scoring-to-capi-bridge` goes deeper when it is available. For LinkedIn only, use `linkedin-capi-readiness`.

## Workflow

### 1. See what each platform gets today

For each platform: conversion events, which of them is used for bidding, source (tag, upload, API, CRM connection), last upload, and errors. Then the same stages from the CRM: qualified, opportunity, won. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Get the leads

One row per lead **from this platform's ads**, with lead ID, created date, a date per stage, and the IDs stored (email as yes/no, `gclid`, `fbclid`, `li_fat_id`, Meta lead ID). Use contact or company IDs. Names and phone numbers are not needed. If possible also a list of events the platform received, with lead ID and stage.

### 3. Check

```bash
python3 scripts/lead_signal_check.py google_leads.csv --created created --stages "Qualified date,Opportunity date,Won date" \
  --ids "email_present,gclid" --max-days 63 --click-days 63 --min-per-month 15 \
  --lead-id lead_id --sent uploads.csv --sent-id lead_id --sent-stage conversion --stage-names "qualified,opportunity,won"
```

Run it once per platform with that platform's limits from [platform-rules.md](references/platform-rules.md). `--max-days` is the oldest event it accepts, `--click-days` the longest time after the click. A yes/no column works for IDs: empty means missing.

### 4. Judge

- **Not sent at all:** the platform optimises for forms.
- **Sent, but far below the CRM:** missing IDs, late uploads, or a filter.
- **Sent, but not used for bidding:** fine as a first step for some weeks, but not for ever.
- **Stage too rare or too late:** choose an earlier stage. Sending later stages for reporting is still useful.
- **Two routes for one stage,** such as a CRM connection and an upload: one must go.

Startups often have fewer than 15 qualified leads a month per platform. Say so openly: then the signal helps reporting, and bidding should stay on a more frequent event.

### 5. Plan

One platform and one stage first, the one with the most spend and enough cases. Store the click ID on the form today, because this cannot be repaired later.

## Output

```markdown
# Qualified lead signals: [company]
**Short answer:** [platform] knows X% of our qualified leads and optimises for [event].

| Platform | Spend | Bids on | Qualified in CRM | Sent | Gap | Main reason |
## Which stage to send
| Stage | Per month | Days after lead | With ID | In time | Verdict |
## First step
[platform, stage, value, route, owner]
## What to store from today
## Check after four weeks
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Contact data for matching needs a legal basis. Name this as a question for the privacy owner.
