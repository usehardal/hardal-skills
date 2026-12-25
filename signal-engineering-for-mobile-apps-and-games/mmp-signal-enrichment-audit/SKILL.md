---
name: mmp-signal-enrichment-audit
description: Find the valuable events a mobile app or game knows about but does not send to its MMP, such as validated purchases, renewals, refunds, ad revenue, payer tier, early retention, or predicted value, and rank them. Use whenever someone asks which events to send to AppsFlyer, Adjust, Singular, Kochava, or Branch, says campaigns optimise for installs or tutorial only, or wants better UA signals from backend data, even if they only ask "what are we missing in our MMP?".
---

# MMP signal enrichment audit

Compare what the company knows about a user with what the MMP knows. The result is a short list of events worth adding, not a longer event list. Many apps send eighty events and none of them says who will pay.

Reply in the user's language.

This audit answers *what is missing*. For the technical flow use `mmp-plus-s2s-enrichment-guide`, and for the plan across all platforms `mobile-signal-routing-planner`, when they are available.

## Workflow

### 1. Collect both lists

- **Known:** backend tables, billing tool, store notifications, ad mediation, CRM
- **Sent:** MMP event list with volume over the last 30 days, and which events go on to ad networks

Ask how the app earns (packs, subscription, ads, web shop), what makes a user valuable, and what each campaign optimises for. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Compare

Fill [event-gap-list.md](assets/event-gap-list.md). Give each candidate a status from evidence: **sent**, **sent but unusable** (no value, no ID, late, double, not passed on), **not sent**, or **unknown**. "Sent but unusable" is often the best place to start, since the event already exists.

### 3. Rank

An event earns a place when it:

1. **separates** users who become valuable from those who do not. Check on past users: compare later revenue of people with and without the event.
2. comes **early**, ideally within the first days
3. is **frequent enough**. See the volume guidance in [platform-rules.md](references/platform-rules.md).
4. is **hard to fake**, which favours validated purchases
5. **may be used** for ads, given permission and consent

Good early candidates: first validated purchase, second purchase, reaching a level that payers typically reach, return on day 1 or 3, trial still active after a few hours, ad revenue above a threshold. Test them, do not assume them.

If no data exists to check the first point, mark the event as a hypothesis and give the test.

### 4. Limit the list

Recommend at most five new or repaired events and name events to stop sending. Consider age: games used by children need stricter rules, and signals about minors do not belong in ad targeting.

## Output

```markdown
# MMP signal audit: [app]
**Short answer:** the MMP knows [..], but not [..]. Add first: [..].

| Event | Status | Where it is known | Separates payers? | Known after | Per day | Priority |

## Add or repair first
[per event: exact trigger, sender, value, ID, networks that should receive it]
## Stop sending
## Needs a test first
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
