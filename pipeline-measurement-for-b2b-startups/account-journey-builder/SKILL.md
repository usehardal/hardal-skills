---
name: account-journey-builder
description: Join website visits, demos, emails, events, and ad contacts of several people from the same company into one account journey up to the deal. Use whenever a B2B team sells to buying groups, wants to know which touches came before a deal, how many people were involved, or sees each contact separately in the CRM, even if they only say "three people from one company looked at us, but we can't see it".
---

# Account journey builder

In B2B a company buys, not a person. One person reads the blog, another joins the webinar, a third signs. Put their touches on one timeline.

Reply in the user's language.

## Workflow

### 1. Get the data

- **Touches:** one row per touch with time, channel, and company website or work email. From CRM activities, form submissions, event lists, email clicks, product sign-ups.
- **Deals:** company website, created date, won or not

Emails are only used to read the domain and count people, and never printed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Agree on the company key

The website domain is the best key. Company names differ too much ("Acme", "Acme GmbH"). Clean these first: private mail addresses, agencies that work for a client, groups with several domains, and shared office providers. Anonymous website visits without a login or form have no company. Do not guess one from the IP address.

### 3. Build

```bash
python3 scripts/account_journey.py touches.csv deals.csv --account email --person contact_id --time date \
  --channel channel --deal-account company_domain --deal-date created --deal-won is_won --lookback-days 180
```

Read `without_touches_pct` first. If a third of deals has no touch, the journeys describe only the visible part.

### 4. Read

- **First touch** shows what opens doors, **last touch** what comes right before a deal, **any touch** what is present.
- A channel in many journeys can simply be common. Compare with accounts that had contact and did **not** become a deal, if the user has them.
- Several people in one account before the deal is often a good sign. Check in the data whether accounts with two or more active people win more often.
- Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful. With few deals, tell three real journeys instead of percentages.

### 5. Make it last

Name what to store so that the next report needs no manual work: company domain on every contact, contacts linked to the deal, source per touch, time in one format. [platform-rules.md](references/platform-rules.md) has the CRM rules; in Salesforce and HubSpot a contact that is not linked to the deal is easily lost.

## Output

```markdown
# Account journeys: [company], deals from [dates]
**Short answer:** a typical deal has X touches from Y people over Z days. [Channel] often opens, [channel] often comes last.

| Channel | First touch | Last touch | In any journey |
## Three journeys
[company or code name: date and channel in order, people, days to deal]
## Won compared with not won
## Blind spots
## What to store from now on
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Use code names for companies if the report leaves the team.
