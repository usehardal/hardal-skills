---
name: ai-to-pipeline-report
description: Report whether visitors from ChatGPT, Perplexity, Gemini, Copilot, Claude, and other AI assistants become demos, sign-ups, opportunities, and customers for a B2B company, compared with other sources. Use whenever a B2B or SaaS team asks if AI search brings leads, wants AI referrals in the CRM, sees chatgpt.com as a source, or must report on AEO or GEO work, even if they only say "do people from ChatGPT ever buy?".
---

# AI to pipeline report

Follow visitors from AI assistants into the CRM. Numbers are usually small and quality is often said to be high. Check that with the user's own data before repeating it.

Reply in the user's language.

## Workflow

### 1. Get the data

One row per lead with source, UTM source, referrer or landing page, created date, stage dates, and deal value. Also visits by source from analytics, for the first step. Use contact or company IDs. Names and phone numbers are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

If the form asks "How did you hear about us?", include the answers. For AI they often show more than the referrer.

### 2. Calculate

```bash
python3 scripts/pipeline_by.py leads.csv --ai --group "utm_source,Original Traffic Source,Drill-down 1" \
  --stages "Qualified date,Opportunity date,Won date" --amount "Deal amount" --deal-id "Deal ID" --created "Create date" --mature-days 60
```

`--ai` joins several columns, finds the assistants, and puts everything else into "Not AI". Search Google is not AI here, because AI answers inside search cannot be separated by the referrer.

### 3. Read with care

- The number is a **lower limit**. Many people read an answer and type the address later, or click in an app that hides the source.
- Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful. Compare the ranges of AI and other sources. If they overlap, say "no difference shown".
- AI crawlers in server logs are not people. More bot visits can come before more referrals, but they are not leads.
- A new CRM or analytics rule can create a jump. Check when the category was added; see [platform-rules.md](references/platform-rules.md).

### 4. Make it useful

- **Landing pages:** where do AI visitors arrive? These pages need clear facts, prices or price ranges, comparisons, and a next step.
- **Questions:** ask new leads what they asked the assistant. Three answers are worth more than a dashboard.
- **Tracking:** keep the raw referrer and first page with the lead, and add "AI assistant" to the answer list on the form.

Do not promise a place in AI answers, and do not move the whole budget because of three deals.

## Output

```markdown
# AI assistants and pipeline: [company], [dates]
**Short answer:** at least N leads and M opportunities came from AI assistants (€X). [Better, worse, or no clear difference] compared with other sources.

| Source | Visits | Leads | Qualified | Opportunities | Won | Value |
## Where they land
## What customers say themselves
## What we cannot see
## Next steps
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
