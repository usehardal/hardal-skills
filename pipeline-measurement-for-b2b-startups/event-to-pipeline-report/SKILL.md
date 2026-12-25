---
name: event-to-pipeline-report
description: Measure what webinars, meetups, trade fairs, dinners, and community events did for pipeline, separating new deals from deals that were already open, with cost per deal. Use whenever a B2B team asks if an event was worth it, wants event ROI, has attendee lists from Luma, Zoom, or a badge scanner, or plans next year's event budget, even if they only say "was the conference worth the money?".
---

# Event to pipeline report

Say what happened to the companies after the event, without claiming every later deal for it.

Reply in the user's language.

## Workflow

### 1. Get the data

- **Registrations:** event, date, company domain or work email, attended (yes or no, or the check-in time; "approved" and "going" only mean registered)
- **Deals:** company domain, created date, value, won, closing date
- **Costs:** per event, including travel, stand, tools, and work time if known

Emails are only used to read the domain and never printed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Calculate

```bash
python3 scripts/event_pipeline.py registrations.csv deals.csv --event event --event-date date --account email \
  --attended attended --deal-id deal_id --deal-account company_domain --deal-date created --deal-value amount \
  --deal-won is_won --deal-closed closed_at --window-days 90 --costs costs.csv
```

Choose the window from the usual sales cycle, and use the same one for all events.

### 3. Keep three groups apart

- **New after the event:** a deal was created within the window. The event may have helped.
- **Already open:** the deal existed before. The event may have moved it, but did not create it.
- **Registered, but absent:** a natural comparison. If these companies buy just as often, interest already existed before the event.

A deal can follow several events. Never add the totals of events together.

### 4. Judge

Startups often have few deals. Say how many cases a statement rests on, and do not rank sources that rest on a handful. One or two events with a few deals cannot be ranked. Then report companies reached, talks held, and next steps, and set a date for the next check. Events marked `still_running` have not had their full time.

Some value does not show in pipeline: partner talks, hiring, customer care. Name it in words and do not invent euros for it.

### 5. Prepare the next event

Its own link with UTM per event, one list with company domain, a yes/no for attended, follow-up within two days with an owner, and the event as a source or campaign in the CRM. Consent for follow-up mails must be asked at registration. CRM rules are in [platform-rules.md](references/platform-rules.md).

## Output

```markdown
# Events and pipeline: [company], [period]
**Short answer:** [event] was followed by N new deals worth €X at a cost of €Y. [Event] mostly met companies already in talks.

| Event | Companies | New deals | Value | Already open | Cost | Cost per new deal |
## Attended compared with absent
## Repeat, change, or stop
| Event | Decision | Reason | How sure |
## Set up before the next event
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
