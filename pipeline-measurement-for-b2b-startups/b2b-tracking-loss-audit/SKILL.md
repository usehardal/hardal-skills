---
name: b2b-tracking-loss-audit
description: Compare real sign-ups, trials, and demo requests in the backend, database, or CRM with what GA4, PostHog, Mixpanel, or ad platforms recorded, and find where records are missing. Use whenever a SaaS or B2B site sees fewer leads in analytics than in the CRM, Google or SSO sign-ups are not tracked, conversions dropped after a site change, or a startup wants to check its tracking, even if they only say "GA4 shows 60 sign-ups, we had 100".
---

# B2B tracking loss audit

Count the real sign-ups and demo requests, and see how many your tools know. In B2B the numbers are small, so every lost record matters.

Reply in the user's language.

First check that this fits: if the records are tracked and only their source is missing, use `crm-attribution-gap-audit` when it is available.

## Workflow

### 1. Get the data

- **Backend:** one row per real sign-up or demo request, with an ID, date, sign-up method, form, browser, and country if stored
- **Tools:** the same ID from each tool

The two need a shared ID. A user ID or lead ID is best. Emails work too: the script compares them as hashes and never prints them. Google does not allow emails in GA4, so finding them there is a fault to repair first. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

No shared ID? Compare counts per day and method, and recommend sending a lead ID with the event.

### 2. Compare

```bash
python3 scripts/lead_coverage.py signups.csv --id user_id --tool "GA4=ga4.csv:user_id" \
  --tool "PostHog=posthog.csv:distinct_id" --by "signup_method,browser,plan" \
  --exclude "signup_method=import|created_by_sales"
```

Exclude records that never touched the website: imports, invited team members, accounts created by sales.

### 3. Find the cause

| Pattern | Likely cause |
|---|---|
| Google, Microsoft, or SSO sign-ups missing | The event fires on the form, but these users come back from a login page |
| Demo requests missing from one form or booking tool | Embedded frame or other domain |
| More records in the tool than real ones | Event fires on button click, not on success; test accounts |
| Technical audience, one browser very low | Blockers. Common for developer products. |
| All groups low since a date | Release or banner change |
| Records with refused consent | Expected, not a fault |

Test the top suspicion with one sign-up per method.

### 4. Recommend

Send the event from the place that knows the truth: after the backend has created the account or lead, with a lead or user ID. Keep page views and clicks in the browser. Consent still counts for server events. See [platform-rules.md](references/platform-rules.md).

If only 5% is missing and the number is stable, say that no work is needed.

## Output

```markdown
# Tracking check: [product], [dates]
**Short answer:** of N real sign-ups, [tool] saw X%. Most missing ones come from [method].

| Tool | Real | Recorded | Coverage | Only in tool |
## Where they are missing
| Group | Real | Missing | Likely cause | Test |
## Repairs in order
## Decisions that were based on wrong numbers
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
