---
name: content-to-pipeline-report
description: Show which blog posts, landing pages, docs, and case studies people read before they became leads, opportunities, or customers, and what to write, update, or stop. Use whenever a B2B team asks if content brings customers, which articles work, for content ROI, or gets lots of blog traffic without demos, even if they only say "is our blog worth it?".
---

# Content to pipeline report

Connect pages with pipeline, without pretending that an article closed the deal.

Reply in the user's language.

## Workflow

### 1. Get the data

- **Page views:** visitor or contact ID, page, time, for people who became leads and if possible for everyone
- **Leads:** the same ID, lead date, qualified, won, deal value

The two files need the same ID. HubSpot links earlier page views to a contact after a form; product analytics does it after login. Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

No joined data? Then use landing pages of leads from analytics, and say that only the first page is known.

### 2. Calculate

```bash
python3 scripts/content_pipeline.py views.csv leads.csv --visitor contact_id --page url --time viewed_at \
  --lead-id contact_id --lead-date created --qualified qualified_date --won won_date --amount deal_amount \
  --content "/blog,/docs,/customers,/compare" --lookback-days 90
```

Read first how many leads have earlier page views at all. Consent and device changes hide many. Add `--decimal ,` for amounts like `1.000,50`.

### 3. Read

| Pattern | Meaning |
|---|---|
| Started many leads | Opens doors. Keep it up to date. |
| Read by many leads, rarely first | Helps to decide. Use it in sales mails. |
| Many readers, no leads | Wrong topic, or no next step on the page |
| Few readers, high share of leads | Give it more visibility |
| Docs before the lead | Technical buyers check first |

- Use `won_value_shared` for sums. `won_value_touched` counts the same deal several times.
- People close to buying read more, so "readers convert better" is partly true by nature.
- Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful. With few deals, compare qualified leads.
- Pages such as login, careers, and support do not belong in the list.

### 4. Recommend

Three lists with at most three pages each: **strengthen**, **repair** (add a next step, update), **stop writing about**. Name one topic from real sales questions that is missing. Content needs months, so judge new pieces by qualified readers first and not by revenue.

## Output

```markdown
# Content and pipeline: [company], leads from [dates]
**Short answer:** X% of leads read content before. [Page] started the most qualified leads.

| Page | Readers | Started leads | Read by leads | Qualified | Won value, shared |
## Strengthen, repair, stop
| Page | Decision | Reason | Next step |
## Missing topic
## What this does not show
[people without consent, other devices, talks and communities]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Rules for CRM and page data are in [platform-rules.md](references/platform-rules.md).
