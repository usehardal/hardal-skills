---
name: sdk-vs-server-event-audit
description: Decide which mobile app events should stay in the SDK, which the backend can confirm, and which should move to the server, using real counts from both. Use whenever a team tracks everything through an app SDK and asks about server-side or S2S tracking, sees different purchase or signup counts in the app and backend, loses events after an app update, or worries about fake events, even if they only ask "can our backend verify this?".
---

# SDK versus server event audit

Go through the event list and find the facts the backend already knows. Those can be confirmed, compared, and often sent from there. Taps and screens exist only on the device and should stay there.

Reply in the user's language.

## Workflow

### 1. Get the list and the counts

Needed: SDK events, and what the backend stores with a time (accounts, orders, subscriptions, progress, rewards). Best: counts for the same days from both, by platform and app version. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Classify

| Class | Meaning | Examples |
|---|---|---|
| **Server owns** | The backend decides that it happened | Validated purchase, renewal, refund, account created |
| **Server can confirm** | The app acts first, the backend stores a trace | Level reached, reward given, content unlocked |
| **SDK only** | Nothing reaches the backend | Tap, screen, tutorial step in an offline game |
| **MMP SDK owns** | Attribution depends on it | Install, session, deep link open |

Judge from what the backend stores, not from what sounds likely. An offline game syncs later, so its backend times are not the real times.

### 3. Compare

```bash
python3 scripts/event_parity.py sdk.csv backend.csv --sdk-event event --sdk-count count \
  --backend-event type --backend-count count --map "order_paid=purchase,user_created=sign_up" --by "platform,app_version"
```

Leave out the count options when files have one row per event. The backend is the reference, so 85% means the SDK missed 15%.

| Pattern | Likely reason |
|---|---|
| Low on one app version | Broken call in that release |
| Low everywhere by a few points | App closed before sending, no network, blocked, or no consent |
| Above 100% | Fires on tap instead of success, repeats, test or fake users |
| Low only on iOS or only in some countries | Consent or permission logic |

Users who refused tracking are a correct gap. Do not list it as something to recover.

### 4. Decide

Move an event only when it gains accuracy, timing, or a value. Read [platform-rules.md](references/platform-rules.md) for what a server event needs. For each move, name the ID that must be stored at first open, and the date on which the SDK version of the event ends. Running both without one shared ID creates duplicates.

## Output

```markdown
# SDK versus server: [app]
**Short answer:** [N] of [M] events can be confirmed by the backend; move [..] first.

| Event | Class | SDK | Backend | SDK share | Decision | ID needed | Reason |

## Problems found in the SDK events
## Move plan
[one event at a time: parallel run without sending both to the same tool, compare, switch, check]
## Stays in the SDK, and why
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
