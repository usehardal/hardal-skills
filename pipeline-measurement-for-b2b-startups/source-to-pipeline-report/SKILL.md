---
name: source-to-pipeline-report
description: Report which marketing channels and campaigns bring qualified leads, opportunities, and paying customers in a B2B CRM such as HubSpot, Salesforce, Attio, or Pipedrive, with cost per stage and return. Use whenever a B2B team asks where its customers come from, which channel creates pipeline, for CAC by channel, or needs a board slide on marketing results, even if they only say "which channel actually works for us?".
---

# Source to pipeline report

Follow each source from lead to revenue. A channel with cheap leads and no deals is expensive, and the CRM knows it.

Reply in the user's language.

First check that this fits: if a large part of leads has no source, start with `crm-attribution-gap-audit` when it is available. A ranking on half the data misleads.

## Workflow

### 1. Get the data

- **Leads:** one row per lead with created date, source, the date of each stage, deal ID, and deal value. Use contact or company IDs. Names and phone numbers are not needed.
- **Spend:** per source or campaign for the same months, with the same names. Include tools, freelancers, and events if they are known.

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Agree on two definitions first: what counts as qualified, and which source field is used (first or latest). [platform-rules.md](references/platform-rules.md) explains the fields in HubSpot and Salesforce.

### 2. Calculate

```bash
python3 scripts/pipeline_by.py leads.csv --group "Original Traffic Source" \
  --stages "Qualified date,Opportunity date,Won date" --amount "Deal amount" --deal-id "Deal ID" \
  --created "Create date" --mature-days 60 --spend spend.csv --spend-name Source
```

Set `--mature-days` to about the usual sales cycle. Without it, new channels look bad only because their leads are young. Add `--decimal ,` for amounts like `1.000,50`. A date or a yes in a stage column counts as reached.

### 3. Read

- Compare on the deepest stage with enough cases. Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful.
- Look at the ranges, not only the percentages. If they overlap, the difference is not proven.
- Cost per qualified lead and cost per opportunity say more than cost per lead.
- One large deal can decide the picture. Show the result with and without it.
- The source is the first or last recorded contact, and not the cause of the deal. Content, events, and referrals often work before it.

### 4. Recommend

One move of budget, one repair of data, one number to watch. Say what would change your mind, for example five more opportunities from the same channel.

## Output

```markdown
# Source to pipeline: [company], leads created [dates]
**Short answer:** [channel] brings most pipeline per euro. [Channel] brings leads, but no opportunities.

| Source | Leads | Qualified | Opportunities | Won | Won value | Spend | Cost per opportunity |
## What is certain, and what is not
## Decision
## Data repairs
## Definitions
[source field, qualified, period, waiting time]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
