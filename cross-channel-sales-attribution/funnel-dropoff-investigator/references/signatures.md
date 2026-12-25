# Signatures of a drop

## Shape over time

| Shape | Points to |
|---|---|
| Falls to zero or near zero within an hour | Tag, release, or consent change |
| Step down, then flat at a new level | Release or tracking change for part of the traffic |
| Gradual slope over weeks | Demand, competition, creative fatigue, slow growth of blocking |
| Only the last one or two days | Data not complete yet. GA4 daily data can take 24 to 48 hours. |
| Repeats every week | Normal weekday pattern |

## Where it concentrates

| Concentration | Tracking cause | Real cause | Check that decides |
|---|---|---|---|
| One browser | Script error, cookie limits | Button or form broken there | Do the step in that browser |
| Mobile only | Tag blocked in in-app browser | Layout, keyboard covering the button | Session recording, manual test |
| One payment method | Customer does not return to the thank-you page | Provider outage | Payment provider's success rate |
| One country or language | Consent rules, banner translation | Price, shipping, translation error | Consent rate against backend orders |
| One campaign | Lost parameters, wrong landing page | Poor audience, bot traffic | Engagement and backend orders of that campaign |
| New app version only | SDK or event name changed | Crash | Crash rate, event list by version |
| All segments equally | Global tag, property, or filter | Price, stock, outage | Backend count |

## Relations between steps

- **Later step stable, earlier step falls:** tracking of the earlier step. People cannot check out more often than they add to cart, except through quick-buy paths.
- **Event count falls, users stable:** duplicates were removed, or repeat firing stopped. The old number may have been the wrong one.
- **Page views stable, one event gone:** that event's trigger.
- **All events fall together, ad clicks stable:** consent banner, tracker loading, or landing page speed.
- **Rate falls, volume of the step before rises:** often low-quality traffic. Check the mix effect before blaming the page.
- **Direct or Unassigned rises at the same time:** lost campaign data, not lost customers.

## Tool traps

- In a GA4 closed funnel, users must start at the first step. An open funnel counts entry at any step. A user is only counted in steps completed in order.
- User counts cannot be added across segments or days; the same person appears twice. Event counts can.
- Changing which event is a key event is not applied to the past.
- A thank-you page event counts reloads. Compare unique order IDs.

Sources: [GA4 funnel exploration](https://support.google.com/analytics/answer/9327974), [GA4 data freshness](https://support.google.com/analytics/answer/11198161).
