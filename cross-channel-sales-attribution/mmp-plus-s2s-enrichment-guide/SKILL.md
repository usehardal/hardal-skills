---
name: mmp-plus-s2s-enrichment-guide
description: Design how server-to-server events and Conversions API signals work next to a mobile measurement partner such as AppsFlyer, Adjust, Branch, Singular, or Kochava without counting anything twice. Use whenever a mobile app or gaming team asks about S2S events, app events through Meta CAPI, sending subscription renewals, refunds, ad revenue, or LTV signals to ad platforms, improving match quality for app campaigns, or whether they still need an MMP, even if they only say "our app campaigns are not learning".
---

# MMP plus S2S enrichment guide

Design one event flow in which each fact has one owner and each ad platform receives each event through one route. The MMP stays the referee for installs. The server adds what the SDK cannot see: renewals, refunds, validated purchases, and later value.

Reply in the user's language.

## Workflow

### 1. Learn the current flow

Ask in one message for what is missing:

- MMP, its SDK, and which partner postbacks are switched on
- ad platforms and the event each campaign optimises for
- where money is confirmed: store server notifications, RevenueCat, own backend, ad mediation
- events the server already sends, and to whom
- iOS and Android share, main countries, and the tracking permission rate if known

Accept files as they are. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Decide what needs the server

Only move an event when it gains something:

| Event | Usual owner | Why |
|---|---|---|
| Install, session, re-attribution | MMP SDK | Attribution is decided here. Do not send these from the server. |
| Tutorial, level, screen events | SDK | They happen on the device |
| First purchase | Server after validation, or SDK. Choose one. | Server removes fake and failed purchases |
| Renewal, refund, cancellation, trial converted | Server | The app may never open |
| Predicted value, payer tier | Server | Needs data the device does not have |
| Ad revenue | MMP or mediation integration | Already aggregated there |

If nothing in the table gains from the server, say so. An extra pipeline has a running cost.

### 3. Choose one route per platform

For each ad platform and event, choose exactly one main route:

- **Through the MMP:** server > MMP > partner postback. The default, because attribution and postback rules stay in one place.
- **Direct to the platform:** server > Meta CAPI or similar. Choose it when the platform needs data the MMP postback does not carry.
- **Both:** only with a documented shared ID on both routes. If the MMP cannot pass your `event_id` to the platform, turn off that event's postback before switching on the direct route.

Fill [routing-matrix.md](assets/routing-matrix.md). It is the main deliverable. Technical requirements per vendor are in [s2s-rules.md](references/s2s-rules.md); read it before writing payloads.

### 4. Plan identity and permission

The server cannot send what the app did not store. List the IDs to capture at first open and login: MMP device ID, own user ID, app instance ID, advertising ID where permitted, and permission state.

**S2S is not a way around Apple's tracking permission.** The same rules apply to data sent from a server, and Apple rejects hashed email as a substitute. Send the permission state with the event and drop identifiers that are not allowed. Explain that the gain comes from better event quality and later value, not from recovering users who said no.

### 5. Roll out safely

One event, one platform, one country or app version first. Run in the sandbox or with a test event, then compare for at least a week: server records, MMP events, platform events. Change the campaign's optimisation event only after counts agree, since the change can restart learning.

## Output

1. **Decision in five lines:** what stays in the SDK, what moves, which route, what it will improve, what it will not
2. **Flow diagram** in Mermaid or plain text
3. **Routing matrix**
4. **ID list** with where each is captured and stored
5. **Payload example** per route with fake values and no tokens
6. **Rollout and acceptance checks**, including the duplicate test: one real purchase, one record in each system

Mark any vendor rule you could not verify. MMP features depend on contract and SDK version, so ask the user to confirm paid features with their account manager.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
