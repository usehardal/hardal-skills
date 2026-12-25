---
name: capi-signal-enrichment-planner
description: Plan which first-party signals (margin, refunds, new or returning customer, predicted lifetime value, subscription renewals, qualified leads) to add to an existing pixel or Conversions API setup, in what order, and in which field or event. Use whenever someone asks what else to send to Meta, Google, or TikTok, wants to feed the algorithm better data, says ads find cheap buyers who return everything or never come back, or has CAPI running and asks "what next", even if they do not name a signal.
---

# CAPI signal enrichment planner

Choose the few signals that would change who the platform looks for, and plan how to add them safely. Most teams can name ten possible signals. Two or three usually matter, and none help while the basic purchase event is wrong.

Reply in the user's language.

Neighbouring skills, when available: `value-based-bidding-calculator` works out the numbers, `lead-scoring-to-capi-bridge` picks the lead stage, `meta-emq-diagnostics` repairs match quality.

## Workflow

### 1. Understand the business and the setup

Ask in one message for what is missing:

- what is sold, and what makes one customer worth more than another
- current events, sender (browser, server, app, partner), and what each campaign optimises for
- ad platforms and monthly spend
- where margin, refunds, customer history, and lead stages are stored, and how soon each is known
- who can build and maintain it

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Check the foundation

Stop and fix these first, because extra signals multiply existing errors: purchases counted twice or missing, wrong value or currency, value that mixes amounts with and without VAT, no consent control, very low match quality. If one is unknown, make it the first task in the plan.

### 3. Judge each signal

Fill [signal-inventory.md](assets/signal-inventory.md). A signal is worth adding when all four answers are yes:

1. **Does it vary?** If every product has a 40% margin, sending margin teaches nothing: all values shrink by the same factor.
2. **Is it known in time?** Hours are good, days are workable, months are too late. For slow facts, use an early estimate.
3. **Can the platform use it?** Some fields only appear in reports. See [platform-fields.md](references/platform-fields.md).
4. **Can the team keep it right?** A margin table nobody updates becomes a wrong signal.

Then rank by expected effect on decisions and by effort. Recommend at most three for the first round.

### 4. Choose the form

- **Change the value** of the purchase event when campaigns should pay more for better orders.
- **Add a separate event** when it is a different fact at a different time, such as a renewal or a qualified lead. Never send it as a second purchase.
- **Add a field** when it describes the same event, such as new or returning customer.
- **Exclude or build an audience** when the answer is simply "not these people". This is often easier than a signal.

Send margin and lifetime value from the server. Anything in the browser can be read by competitors.

### 5. Protect people and the business

Send only data of people whose consent covers ad use. Lifetime value and customer scores are profiling, so ask the user to involve whoever owns privacy. Never send health, religion, or other sensitive facts, and check that product names or categories do not reveal them.

### 6. Roll out one change at a time

Send the new signal next to the current one, compare for two to four weeks, then let one campaign use it. Changing what campaigns optimise for can restart learning and changes reported ROAS. Say this before anyone is surprised.

Do not promise faster learning. A better signal gives the platform a more accurate goal. Deeper or rarer signals can slow learning down.

## Output

```markdown
# Signal plan: [company]
**Short answer:** add [signals], in this order, because [reason]. Do not add [signals] yet.

## Foundation
| Check | Status | Action |

## Signals
| Priority | Signal | Varies | Known after | Form | Platform and field | Source system | Effort |

## Build notes for the developer
[per signal: trigger, field or event, example with fake values, duplicate key, error handling]

## Rollout
[one change at a time: start, check, decision date, who decides]

## Left out, and why
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
