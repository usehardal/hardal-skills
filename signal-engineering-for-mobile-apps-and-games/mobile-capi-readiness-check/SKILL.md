---
name: mobile-capi-readiness-check
description: Check whether a mobile app or game is ready to send server-side conversions to Meta, Google, TikTok, or an MMP, covering IDs, consent, event quality, payload format, ownership, and monitoring, and give a clear go or no-go. Use whenever someone asks if their app can use the Conversions API, S2S, or app events from the backend, shares an app event payload, or gets errors about extinfo, advertiser_tracking_enabled, or action_source, even if they only ask "are we ready for server-side?".
---

# Mobile CAPI readiness check

Answer one question: can this app start sending server-side conversions now, and if not, what is missing? The usual blocker is not the API. It is that nobody stored the right ID when the user first opened the app.

Reply in the user's language. For websites use `meta-emq-diagnostics` when it is available.

## Workflow

### 1. Set the goal

Which event, to which platform, for which campaign? If there is no answer, the readiness check is too early. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Go through the gates

Use [readiness-checklist.md](assets/readiness-checklist.md). Mark each item **ready**, **missing**, or **unknown**, with evidence. The first three gates block a start:

1. **Event:** the backend knows the event, with time, value, currency, and its own ID
2. **Identity:** an ID the platform accepts is stored with the user, for enough of the active users
3. **Permission:** iOS tracking permission and European consent are stored on the server and checked before sending
4. **Route:** exactly one route per platform, or one shared event ID
5. **Access:** app linked to the dataset or account, API access granted, secrets stored on the server
6. **Operation:** retries, late events, monitoring, one responsible person

Ask for the share of recent buyers with each stored ID. It is the most useful number in this check. Counts are enough; no user data.

### 3. Check a payload

For Meta, if the user has a sample with tokens removed:

```bash
python3 scripts/check_app_payload.py events.json
```

It prints problems and counts, never the content. Older samples need `--now` with the time of the export in Unix seconds. For Google, TikTok, and MMPs compare by hand with [platform-rules.md](references/platform-rules.md).

### 4. Decide

- **Go:** gates 1 to 3 ready, the rest has an owner and date
- **Go for part of it:** for example Android only, logged-in users only, or one event
- **Not yet:** a blocking gate is missing. Say what to build and how long until enough users have it, since a new ID only fills up as people open the updated app.

Server-side sending does not replace the MMP, does not bring back users who refused tracking, and does not fill Apple's postbacks. State this when the user expects it.

## Output

```markdown
# Server-side readiness: [app], [event] to [platform]
**Decision:** [go / go for part / not yet], because [..]

| Gate | Status | Evidence | Fix | Owner |
## Payload problems
## Shortest way to a first live event
1. ...
## Test and stop rules
[test tool, one real purchase, daily comparison, when to switch it off]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
