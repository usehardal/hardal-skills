---
name: self-reported-attribution-check
description: Compare answers to "How did you hear about us?" with the source in analytics or CRM, and find channels that tracking misses, such as podcasts, word of mouth, AI assistants, or events. Use whenever a business has survey answers, a post-purchase survey, or a form field about the source, doubts its direct traffic, or argues whether brand, podcasts, or influencers work, even if they only say "people say they know us from a podcast, but GA4 doesn't".
---

# Self-reported attribution check

Put two imperfect witnesses side by side. Tracking knows the last click and not the conversation before it. People remember the conversation and not the click. Where both agree, confidence rises. Where they differ, there is something to learn.

Reply in the user's language.

## Workflow

### 1. Get the data

One row per customer or lead: the answer, the tracked source, and if possible value, date, and country. Include people without an answer, because the response rate matters. Remove names and emails; free text can contain them too. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

No question in place yet? Offer the setup in step 4 and stop.

### 2. Compare

```bash
python3 scripts/survey_check.py customers.csv --answer heard_from --tracked utm_source --by country \
  --map "Podcast=morning show|founders talk" --map "Influencer=anna"
```

The script sorts answers in several European languages into groups. Look at `frequent_answers_without_group` and add words with `--map` until less than about 10% is left over. Vague answers such as "internet" stay in their own group.

### 3. Interpret

- **Said a channel, tracked as direct or unknown:** the most useful number. It shows channels that tracking misses.
- **Said Google, tracked as something else:** Google is often the last step and the easiest answer, so it wins too many votes.
- **Tracked as paid search, said a friend:** the ad collected demand that a friend created. Think about this before raising the brand budget.
- **Low response rate** or a different source mix among those who answered: treat it as a hint.

Do not replace tracked numbers with answers, and do not average the two. Report both, and use the difference to choose what to test, for example a pause of the podcast in one country. Read [platform-rules.md](references/platform-rules.md) for how tools assign direct and AI visits.

### 4. Improve the question

One question, right after purchase or on the demo form. Free text gives honest answers and more work. A list needs a changing order, an "I don't remember" option, and "Other" with text. Ask "How did you **first** hear about us?" if discovery matters. Do not make it a required field in a checkout. Store the answer with the order or lead.

## Output

```markdown
# What customers say and what tracking says: [business], [dates]
**Short answer:** X% named [channel], but tracking shows only Y%. About Z% of direct customers named a clear channel.

| Channel | Said | Tracked | Difference | Reading |
## Channels that tracking misses
## Channels that get too much credit
## What to do
[one budget question to test, one tracking repair]
## How reliable is this?
[answers, response rate, differences between groups]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
