---
name: signal-delivery-audit
description: Show how many server-side events were really accepted, rejected, retried, late, or never sent to Meta Conversions API, Google, TikTok, LinkedIn, GA4 Measurement Protocol, or another destination, and why. Use whenever someone runs server-side tracking and wants to know if events arrive, sees rejected or delayed events, gets error codes, or trusts a green status without proof, even if they only say "are our CAPI events getting through?".
---

# Signal delivery audit

Follow server events to the platform's door: sent, accepted, rejected, late, or never sent. Many teams only log what they send and never read the answer.

Reply in the user's language.

First check that this fits: if events arrive but match quality is low, use `meta-emq-diagnostics` when it is available.

## Workflow

### 1. Get the log

One row per attempt, for a few days: platform, event ID or order ID, status or response code, error text, time sent, and time of the event. Very useful: a list of all events that should have been sent, such as paid orders. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Remove access tokens and personal data. If no responses are stored, that is the first finding. Give the developer the fields to log and stop there.

### 2. Count

```bash
python3 scripts/delivery_report.py log.csv --platform platform --id event_id --status status --error error \
  --event event_name --sent-at sent_at --event-time event_time --expected orders.csv --expected-id order_id
```

Several attempts for one ID count as one event. `never_sent` is only known with a list of expected events, and it is often larger than the rejected part.

### 3. Read the answers correctly

A success code means different things. Read [platform-rules.md](references/platform-rules.md) before judging:

- One old event can make Meta reject the whole batch.
- GA4's Measurement Protocol says success even for faulty events. Use its validation endpoint.
- Google's Data Manager accepts a request first and processes it later. Ask for the status of the request.
- LinkedIn rejects all events of a batch if one is invalid.

"Accepted" is never the same as matched or attributed.

### 4. Find causes

| Pattern | Likely cause |
|---|---|
| Rejected in blocks at the same time | One bad event in a batch, or an expired token |
| Rejected with one constant error | Missing or badly formatted field |
| Accepted after a retry | Timeouts or rate limits; check that the same event ID is used again |
| Delay in steps of hours | Batch job; move purchases to a faster queue |
| Accepted more than once | Retries without a fixed ID |
| Never sent | Consent check, filter, queue, or crash. Separate consent from faults. |

### 5. Recommend

Fix expired tokens and batch rejects first, because they lose whole blocks. Then a queue with retries, a fixed event ID, and an alarm: tell the team when the accepted share falls under an agreed value or no event arrives for an hour in the daytime. Resend old events only while the platform still accepts them, and with their original ID.

## Output

```markdown
# Signal delivery: [destinations], [dates]
**Short answer:** of N expected events, X% were accepted. The largest loss is [reason] at [platform].

| Platform | Expected | Sent | Accepted | Rejected | Never sent | Median delay | Late |
## Reject reasons
| Platform | Error | Events | Meaning | Fix |
## Fixes in order
## Can lost events be sent again?
## Alarm
[measure, limit, who gets it]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
