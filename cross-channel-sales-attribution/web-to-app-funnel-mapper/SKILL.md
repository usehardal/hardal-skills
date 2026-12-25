---
name: web-to-app-funnel-mapper
description: Map the journey from a web ad or page to an app install, app login, or web2app paywall purchase, and find the exact step where attribution breaks. Use whenever someone runs web campaigns for an app, sees installs or subscriptions as organic or direct, uses OneLink, Branch, Adjust links, smart banners, deep links, or a web checkout for an app, asks why web and app numbers do not connect, or plans a web2app funnel, even if they do not say "attribution".
---

# Web-to-app funnel mapper

Draw the real journey step by step and show which identifier carries the campaign across each step. Attribution breaks where one identifier ends and nothing hands over to the next, so the map is a list of handovers, not a list of screens.

Reply in the user's language.

## Workflow

### 1. Identify the journey

There are three common shapes, and one company may have several:

- **A. Web to store:** ad > landing page > app store > install > first open
- **B. Web2app paywall:** ad > web quiz or landing page > web payment > store > install > access unlocked
- **C. Existing user:** ad or email > link > installed app opens

Ask in one message for what is missing: the ad channels and landing URL, iOS and Android, the link or attribution tool (AppsFlyer, Adjust, Branch, none), where payment happens, and whether the user logs in on both sides. Draft with stated assumptions if some answers do not come.

Use files the user gave. For missing numbers, check whether the attribution, subscription, or analytics tool has an MCP connected in this session, then whether an official one exists: [data-sources.md](references/data-sources.md).

### 2. Map the handovers

Copy [journey-map.md](assets/journey-map.md) and fill one row per step: what the user does, which identifier arrives, which identifier leaves, who records the event, and the status:

- **Works:** seen in a test or in data
- **Partly:** works for some users. Give the share.
- **Broken:** seen to fail
- **Unknown:** not tested. Do not mark a step as working because it is configured.

A step can move the customer and still lose the campaign, so judge both and say which one failed.

Use one table for the shared web steps, then one table each for iOS and Android from the store onward, because the mechanisms differ. If counts are not split by system, show the combined number once and say so. Read [handovers.md](references/handovers.md) for what survives each step and the usual failures.

If you have browser access and the user agrees, open the landing page with a test campaign link and check whether the parameters are still in the store or app link. Do not pay, install, or log in. Those steps go to the user as a test.

### 3. Size the break

Where counts exist, put them next to each step for the same dates: clicks, landing sessions, store clicks, installs, first opens, sign-ups or purchases. Separate three losses:

- **People left.** Fewer users reach the next step.
- **The link was lost.** Users arrive, but as organic or direct.
- **They paid but got no access.** Compare payments with unlocked accounts. This is a customer problem first and a measurement problem second.

A rise in organic installs or direct app revenue that follows web spend points to a lost link. It is a sign, not a proof.

### 4. Fix in order

If paying customers lack access, fix that first: find them, give access, then repair the cause. After that, recommend the smallest fix that restores the most valuable handover. Typical order for attribution: keep parameters on every web link, use one attribution link to the store, then set a shared user ID at login or payment, then send the web purchase from the server.

Do not propose fingerprinting to fill iOS gaps. Apple prohibits it, and it puts the app at risk. Without permission on iOS some journeys stay unknown at user level; say so and use campaign-level totals instead.

## Output

```markdown
# Web-to-app map: [product]
**Short answer:** [where the campaign is lost, how much is affected, first fix]

[Journey tables: shared web steps, iOS, Android]

## Breaks, most expensive first
| Break | Evidence | Users or revenue affected | Fix | Owner |

## What stays unknown, and what to use instead

## Test script
[Exact steps on one iPhone and one Android phone, with the value expected at each step]
```

Finish with the test script even when the user did not ask for it. It is the only way to turn "Unknown" into "Works".

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
