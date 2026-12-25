---
name: mobile-signal-routing-planner
description: Plan which mobile app or game event goes to which platform, from which sender (SDK or server), by which route (MMP or direct), with which ID, value, and permission check, and test the plan for double counting. Use whenever a team connects several ad networks, an MMP, analytics, and a backend, asks where an event should go, plans S2S or Conversions API for an app, or wants to tidy up a grown setup, even if they only ask "should this go through AppsFlyer or directly to Meta?".
---

# Mobile signal routing planner

Write one table that the whole team can work from: every event, every destination, one route each. Then test the table before anyone writes code.

Reply in the user's language.

If the events themselves are still open, start with `mmp-signal-enrichment-audit` when it is available.

## Workflow

### 1. Collect

Events with their business purpose, destinations in use, SDKs in the app, server senders, the MMP, and what the backend stores per user. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Choose routes

Decide in this order:

1. **Does the destination need the event?** Name the decision it supports. No purpose, no route.
2. **Who knows the truth?** Installs and sessions: the MMP SDK. Money: server or billing tool. Behaviour on the device: SDK.
3. **Through the MMP or direct?** The MMP is the default for ad networks, since rules stay in one place. Go direct only for data the MMP cannot pass on, or when no MMP is used.
4. **Which ID?** One that exists at the moment of sending and that the destination accepts.
5. **What is allowed?** On iOS, tracking permission; in Europe, consent. The rules are the same for SDK and server.

Read [platform-rules.md](references/platform-rules.md) before fixing a direct route.

### 3. Fill and test the table

Copy [routing.csv](assets/routing.csv), one row per event, system, and destination:

- `sender`: sdk or server. `route`: mmp or direct. `status`: live, planned, or off.
- For events that go through the MMP, write one row to the MMP and one row per network with route `mmp`.
- `identifiers`: separated by `;`. `shared_id`: the field that carries the same value on both routes.
- `permission_checked`: yes only if the code checks it.

```bash
python3 scripts/check_routes.py routing.csv
```

Fix every `fix`. Explain every `check` that stays. A clean result means the table has no contradictions, not that the setup works.

### 4. Plan for failure

For server events define: retry with the same ID, a limit for late events per destination, an alert when volume drops, a log without personal data, and who looks at it. Keep event time and send time apart.

### 5. Order the work

Start with one paid event to one network. Then renewals and refunds, then further networks. Change campaign goals last.

## Output

1. **Principles in five lines**
2. **Routing table** as CSV, plus a readable version by event
3. **Flow diagram** in Mermaid
4. **Conflicts found and how they were solved**
5. **Routes to switch off**, with date and owner
6. **Build order and acceptance test** per route

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
