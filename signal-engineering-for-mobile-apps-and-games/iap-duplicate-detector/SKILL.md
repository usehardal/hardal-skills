---
name: iap-duplicate-detector
description: Find in-app purchases and subscriptions that are counted twice because the SDK, a server, or a billing tool all report the same sale to AppsFlyer, Adjust, Meta, Firebase, or another tool. Use whenever mobile revenue looks too high, ROAS jumped after an SDK or server-side release, RevenueCat and the SDK are both connected, or someone asks about deduplication or event IDs in an app, even if they only say "we see every purchase twice".
---

# IAP duplicate detector

Prove which purchases were counted twice, by which senders, and how much revenue is wrong. Then choose one sender. A filter treats the symptom, one owner per event removes the cause.

Reply in the user's language.

## Workflow

### 1. Get the events

Needed: raw purchase events with time, value, and a user or device ID. Very useful: transaction ID, event name, a column that says SDK or server, product, app version. A few days are enough. Names and emails are not needed.

Also ask which systems can send a purchase: own SDK code, the MMP's automatic purchase tracking, a billing tool, the backend, Firebase. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Search

```bash
python3 scripts/find_duplicates.py events.csv --time event_time --value revenue --user appsflyer_id \
  --id transaction_id --event event_name --source event_source --by "Platform,App Version"
```

- **certain:** same transaction ID within a day
- **probable:** same user, product, and amount within ten minutes, from two different senders
- **possible:** the same from one sender. Players really do buy the same pack twice, so check samples and do not count these.

An ID that returns weeks later is normally a renewal sent with the *original* transaction ID. That is a naming fault, and a duplicate filter would delete real revenue. Report it separately.

### 3. Find the cause

`sender_pairs` and `event_name_pairs` usually name it. Read [platform-rules.md](references/platform-rules.md) for how each tool treats repeats. Common cases:

- Billing tool and SDK both send revenue
- Automatic purchase tracking and a manual purchase event
- The app repeats a purchase after a restart or a restore
- The server retries without the same ID
- Two event names for one sale, both marked as revenue

If the start date is known, compare it with app and server releases.

### 4. Decide the owner

Choose one sender per event and destination. The server or billing tool is usually best for paid events, since it knows validated purchases, renewals, and refunds. The SDK keeps installs and in-app behaviour.

Where two routes must stay, both need the same event ID, and the destination must be known to use it. Switch off the old sender in the same release window, and keep in mind that old app versions continue to send for weeks. The server can skip users on those versions during that time.

## Output

```markdown
# Duplicate purchases: [app], [dates]
**Short answer:** revenue is X% too high because [sender A] and [sender B] both report [event].

| Evidence | Events | Revenue | Certainty |
## Cause
## Decision
| Event | Owner | Switch off | Shared ID | Old app versions |
## Acceptance test
[one sandbox purchase, one renewal, one refund: exactly one record each, in each tool]
## Effect on reports and bids
[ROAS will fall after the fix; new target or note for the team; date to mark in reports]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Say before the fix goes live that reported revenue will fall and that nothing got worse.
