---
name: pricing-to-demo-funnel
description: Show where visitors of the pricing page stop on the way to a demo request or sign-up, step by step and by device or source, and suggest what to test first. Use whenever a B2B or SaaS site has pricing traffic but few demos, asks where people drop off, wants a pricing or demo form funnel, or redesigns its pricing page, even if they only say "people look at pricing and leave".
---

# Pricing to demo funnel

People on the pricing page are the warmest visitors a B2B site has. Find the step where most of them stop.

Reply in the user's language.

First check that this fits: if the rate fell suddenly, use `funnel-dropoff-investigator` when it is available.

## Workflow

### 1. Define the steps

Usual path: pricing page > click on demo or trial > form or calendar seen > form started > request sent or slot booked. Ask what counts as success; a booked meeting is better than a click. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Get the events

One row per event with visitor or session ID, event or page, time, and device. An export from GA4 (BigQuery), PostHog, Mixpanel, or a tag log works. If only totals per step exist, make the table by hand and say that people cannot be followed.

```bash
python3 scripts/step_funnel.py events.csv --visitor visitor_id --event event --time timestamp \
  --steps "/pricing*,demo_click,form_start,form_submit|booking" --by device --window-days 14
```

`|` joins names for one step, `*` matches beginnings such as `/pricing-de`.

### 3. Check the tracking first

A step at 0% or a later step with more events than an earlier one means missing tracking, not lost interest. Booking tools in a frame are the usual blind spot. Compare the last step with real requests in the CRM.

### 4. Look for the reason

Open the page at the weak step, on a phone too:

| Weak step | Look at |
|---|---|
| Pricing to click | Is it clear for whom each plan is? Is "Contact us" the only answer? Is the button visible on a phone? |
| Click to form | Slow calendar, long form, other domain |
| Form seen to started | Number of fields, phone number required, reason to ask |
| Started to sent | Error messages, company email rule, no free slots |
| Not a pricing problem | Job seekers, customers, and competitors also look at prices |

Leave out existing customers and logged-in users if possible.

### 5. Recommend one test

Choose the step with the largest loss that you can change. With small traffic, an A/B test takes months. Then change one clear thing, watch the step before and after, and talk to three people who did not book. Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful.

## Output

```markdown
# Pricing to demo: [site], [dates]
**Short answer:** X of 100 pricing visitors request a demo. The largest loss is between [step] and [step].

| Step | Visitors | From the step before | From start |
## By device or source
## Tracking gaps
## First change
[what, why, number to watch, for how long]
## Questions for three visitors
```

If events are missing, add one line on how to collect them, using [fix-options.md](references/fix-options.md). Event advice is in [platform-rules.md](references/platform-rules.md).
