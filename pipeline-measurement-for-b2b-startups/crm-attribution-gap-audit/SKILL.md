---
name: crm-attribution-gap-audit
description: Find out why so many leads or contacts in HubSpot, Salesforce, Attio, or Pipedrive have an unknown, offline, direct, or empty source, and which form, import, integration, or team habit causes it. Use whenever the CRM shows Offline Sources, Direct Traffic, or blank lead sources, UTM fields are empty, or marketing cannot prove its share, even if they only say "half of our leads have no source".
---

# CRM attribution gap audit

A missing source has a place where it got lost: a form, an import, an integration, or a person. Find that place, because repairing one of them often closes half the gap.

Reply in the user's language.

## Workflow

### 1. Get the data

All leads of the last three to six months with created date, every source field (original source, latest source, UTM fields, own fields), and how the record was made: record source, form, integration, owner. Deal value if available. Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Sort

```bash
python3 scripts/lead_source_gap.py contacts.csv --source "utm_source,Original Traffic Source" \
  --by "Record source,Form,Owner" --created "Create date" --own-domains "mysaas.eu,app.mysaas.eu"
```

Put the most trusted source column first. A warning tells you if data exists in a later column and is only not used. That is the cheapest repair of all.

### 3. Find the leak

| Pattern | Likely cause | Repair |
|---|---|---|
| Offline source and record source is an integration | A tool or own backend creates contacts through the API without the visitor ID | Pass UTM and, in HubSpot, the visitor cookie value |
| One form has a very high gap | Other form tool, or a form in a frame | Hidden fields, filled from the first visit |
| Owner stands out | Contacts added by hand | Required source field for manual records, with a short list |
| Booking or login page as source | Return from another domain | `demo-booking-attribution-audit` when it is available |
| Gap jumps in one month | Website, form, or banner change | Release list |
| Direct from known companies | Real direct demand, or a mail or chat link without UTM | UTM on own links |

CRM rules are in [platform-rules.md](references/platform-rules.md). In HubSpot, "Offline sources" is a collection for records without a known visit, not a channel.

### 4. Repair forward, not backward

- Store first source and latest source at the moment the lead is created, in fields that no later tool overwrites.
- For old records, fill only what is documented (UTM in a form log, event list). Mark these as added later. Never spread unknown leads over known channels.
- Add "How did you hear about us?" to the demo form. It finds what tracking cannot.

## Output

```markdown
# Source gap in the CRM: [company], leads from [dates]
**Short answer:** X% of leads have no usable source. Y points come from [form or integration].

| Kind | Leads | Share | Value | Repairable? |
## Where it gets lost
| Route | Leads | Without source | Part of the gap | Cause |
## Repairs in order
| Repair | Closes about | Owner | How to check |
## Field rules
[field, filled by, when, may it be overwritten?]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
