---
name: demo-quality-audit
description: Find out which campaigns, ads, or channels bring demo requests that become real opportunities and which bring demos that lead nowhere. Use whenever sales complains about bad leads, demos are booked by students or tiny companies, no-shows are high, cost per lead is low but nothing closes, or a team wants to optimise ads for qualified demos, even if they only say "marketing sends us junk".
---

# Demo quality audit

Settle the argument between marketing and sales with the same table for both sides.

Reply in the user's language.

First check that this fits: for all channels and revenue, use `source-to-pipeline-report` when it is available. This skill looks at demo requests and why they fail.

## Workflow

### 1. Agree on "good"

Ask sales for a definition that fits in one sentence and can be read from CRM fields, for example "company with 20 to 500 employees, meeting took place, next step agreed". Without a fixed definition, quality is an opinion.

### 2. Get the data

One row per demo request with created date, campaign or source, and a date or yes for: booked, took place, qualified, opportunity, won. Also the reason for rejection, form answers such as company size, and spend per campaign. Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 3. Calculate

```bash
python3 scripts/pipeline_by.py demos.csv --group "Campaign" --stages "Held,Qualified,Opportunity,Won" \
  --created "Create date" --mature-days 30 --spend spend.csv --amount Amount --deal-id "Deal ID"
```

Run it again with `--group` on reason, country, form, or keyword to find the cause.

### 4. Find the reason

| Pattern | Likely cause | Try |
|---|---|---|
| Many requests, few held | Long wait for a date, no reminder, weak interest | Shorter wait, reminder, confirm by email |
| Held, but wrong company size | Targeting or ad text too broad | Name price or customer type in the ad |
| Bad only from one form | Prefilled lead form, no effort | One more question, or the website form |
| Many private email addresses | Students, competitors, tiny firms | Ask for the company website; do not block people silently |
| Quality equal, sales follow-up differs | Response time per person | Look at time to first contact |

Check the last row before blaming a campaign. Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful.

### 5. Tell the ad platform

If only some requests are good, the platform should learn from good ones. That needs enough qualified demos and an ID stored with the lead: `qualified-lead-signal-audit` when it is available. Limits are in [platform-rules.md](references/platform-rules.md). Do not send a rejected lead as a negative event unless the platform supports it.

## Output

```markdown
# Demo quality: [company], requests from [dates]
**Short answer:** X% of demos are qualified. [Campaign] has the cheapest leads and the most expensive qualified demos.

Good means: [definition agreed with sales]

| Campaign | Requests | Held | Qualified | Spend | Cost per request | Cost per qualified demo |
## Why demos fail
| Reason | Count | Mainly from | Try |
## This month
1. [campaign change] 2. [form or process change] 3. [signal to send back]
## How sure is this?
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
