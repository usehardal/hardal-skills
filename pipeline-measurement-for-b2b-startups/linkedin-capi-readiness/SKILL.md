---
name: linkedin-capi-readiness
description: Check whether a B2B company is ready to send qualified leads to LinkedIn through the Conversions API or a CRM connection and to optimise campaigns for them, covering IDs, volume, timing, rules, duplicates, and access. Use whenever someone plans LinkedIn CAPI, asks about li_fat_id, qualified leads optimisation, or the Revenue Attribution Report, or LinkedIn reports far fewer conversions than the CRM, even if they only say "can LinkedIn optimise for real leads?".
---

# LinkedIn CAPI readiness

Give a clear go, partly, or not yet for sending qualified leads to LinkedIn, with the shortest way to a first live event.

Reply in the user's language.

## Workflow

### 1. Clarify the goal

Better reporting, or bidding on qualified leads? The second needs a lead generation campaign and a regular flow of qualified leads. If campaigns aim at awareness, say that this is not the next step.

### 2. Choose the route

| Route | Fits when |
|---|---|
| LinkedIn's CRM connection (HubSpot, Salesforce, Dynamics) | The CRM is supported, and nobody wants to build |
| Conversions API with own code or a tool | Other CRM, own rules, website events too |
| Insight Tag only | Just forms and page visits, no CRM stages |

Do not use two routes for the same stage. Details and limits are in [platform-rules.md](references/platform-rules.md).

### 3. Check the data

One row per lead from LinkedIn, with created date, a date per stage, and stored IDs. Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

```bash
python3 scripts/lead_signal_check.py linkedin_leads.csv --created created --stages "Qualified date,Opportunity date" \
  --ids "email_present,li_fat_id" --max-days 90 --click-days 30 --min-per-month 10
```

`--min-per-month 10` stands for LinkedIn's advice of about five qualified leads in two weeks. `--click-days` is the conversion window you plan to use.

### 4. Go through the gates

| Gate | Ready when |
|---|---|
| IDs | Email or `li_fat_id` stored for most leads; both is better |
| Timing | Most leads qualify and are sent within 30 days. Later results do not count for bidding on qualified leads |
| Volume | About ten qualified leads a month or more |
| Rule | A conversion rule of the right type, with a source of its own, linked to the campaigns |
| Duplicates | Tag and API share the event ID, or only one of them sends |
| Access | Ad account role, and a token or approved tool |
| Consent | Legal basis for sending contact data is clear |

`li_fat_id` must be read from the landing page address and saved with the lead. This cannot be done later, so start there even if everything else waits.

### 5. First live event

One rule, one stage, one campaign group. Send ten real recent events, check the answer of the API, and look at the rule in Campaign Manager after three days. An accepted event is not yet a matched one. Switch bidding only when events have arrived steadily for some weeks.

## Output

```markdown
# LinkedIn readiness: [company]
**Verdict:** go / partly / not yet. [reason]

| Gate | Status | Evidence | Next step |
## Route
## Stage to send
[stage, per month, days after lead, value]
## First two weeks
| Day | Step | Owner | Check |
## Do not expect
[for example, no effect on bidding below the volume]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
