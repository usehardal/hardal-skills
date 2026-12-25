---
name: event-schema-drift-detector
description: Compare tracking events from before and after a release and find parameters that disappeared, were renamed, changed data type, are filled less often, or always hold the same value. Use whenever a website, app, tag, or data layer release went live, a value turned from number to text, items or transaction IDs are suddenly empty, event volume changed after a deploy, or someone wants a tracking regression test, even if they only say "tracking broke after the last release".
---

# Event schema drift detector

Most tracking faults arrive silently with a release: the event still fires, but a parameter is empty or `49.90` became `"49,90 €"`. Compare two samples and name every change that matters.

Reply in the user's language.

First check that this fits: to plan events from scratch, use `event-naming-spec-builder` when it is available.

## Workflow

### 1. Get two samples

One sample from before and one from after the release, from the same source: data layer log, server log, BigQuery export, or the export of an analytics tool. JSON, JSON lines, or CSV. A few hundred events per important event name are enough. Take the same weekdays, so that volume can be compared. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Values can contain personal data. The script prints names, types, and rates and no values, but the user should still remove emails and names first.

Only one sample? Then compare with the tracking plan, and say that you cannot prove when the fault began.

### 2. Compare

```bash
python3 scripts/schema_drift.py before.json after.json --event event --params params \
  --days-before 2 --days-after 2
```

Leave out `--params` if the parameters stand next to the event name. For BigQuery exports of GA4, flatten `event_params` into one object per event first.

### 3. Sort by damage

| Change | Why it matters |
|---|---|
| Transaction, event, or user ID gone or constant | Duplicates or lost matching |
| Value or currency changed type, empty, or constant | Wrong revenue and wrong bids |
| Items or product IDs changed | Catalog ads and product reports break |
| Consent field changed | Data may be sent against the choice. Tell the privacy owner. |
| Descriptive parameter gone | Reports get thinner |

A change is not always a fault. New checkout, fewer promotions, or a planned rename look the same in the data. Compare with release notes and the tracking plan, and ask the developer about each unclear item. Read [platform-rules.md](references/platform-rules.md) for how platforms react to wrong types.

`possibly_renamed` is only a guess based on similar names. A rename breaks every tag and report that uses the old name, so list those.

### 4. Repair and prevent

Give the developer one line per fault with event, parameter, old and new form, and an example. Then suggest a small regression test for each release: five key events, required parameters, types. Repaired events do not fix old data, so note the time range.

## Output

```markdown
# Tracking changes: [site or app], release [version or date]
**Short answer:** N harmful changes. The most important: [parameter] in [event] since [date].

| Event | Parameter | Change | Before | After | Harm | Planned? |
## Tell the developer
## Affected reports and platforms
## Test for the next release
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
