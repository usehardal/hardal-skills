---
name: shopify-consent-impact
description: Explain why measured revenue or conversions of a Shopify store fell after a cookie banner or consent change, and split the fall into real sales change and lost measurement. Use whenever GA4 or Meta numbers dropped after installing or changing a consent banner, Consent Mode, or Shopify privacy settings, the accept rate changed, or management fears that sales collapsed, even if they only say "since the new banner our numbers are half".
---

# Shopify consent impact

Separate two things that look the same in a report: fewer sales, and fewer measured sales. Shopify knows the real orders, so the answer can be calculated.

Reply in the user's language.

First check that this fits: without a known change date, use `consent-loss-breakdown` when it is available.

## Workflow

### 1. Get the data

One row per day, four weeks before and after the change: real revenue or orders from Shopify, the same number from GA4 or the ad platform, and if possible visitors who saw the banner and who accepted. Country as a column if the banner differs by region. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Ask what else changed on that day: theme, apps, checkout, campaigns, prices, sale season.

### 2. Calculate

```bash
python3 scripts/consent_shift.py days.csv --shop shopify_revenue --tracked ga4_revenue \
  --change 2026-10-14 --accepted accepted --shown shown --by country
```

`from_real_sales` is the part the shop really lost, `from_measurement` the part that only the tool lost. The day of the change is left out.

### 3. Check that the banner is the reason

- Did the tracked share move like the accept rate? Then the choice explains it.
- Did the tracked share fall much more than the accept rate? Then something is broken: tags may not start after "accept", or the banner app and Shopify's own privacy setting do not talk to each other.
- Did regions without a banner fall too? Then look for another cause.

Read [platform-rules.md](references/platform-rules.md) for how Shopify pixels wait for consent, and what basic and advanced Consent Mode do. Test it: refuse, accept, and accept later on a second page, and look at which requests are sent.

### 4. Recommend

Possible repairs, in this order: a banner that works technically, one consent source for all tools, an honest and clear banner text, Consent Mode where it fits. Do not suggest tricks such as hiding the refuse button, and do not suggest server-side tracking as a way around a refusal. Legal questions, such as which regions need a banner, go to the user's privacy adviser.

For decisions, use Shopify revenue and total ad spend until the measurement is stable. Bidding may need lower targets for a while, because the platform sees fewer sales.

## Output

```markdown
# Consent impact: [store], change on [date]
**Short answer:** measured revenue fell by X% per day. Y points are real, Z points are lost measurement.

| | Before | After | Change |
|---|---|---|---|
| Shopify revenue per day | | | |
| Tracked revenue per day | | | |
| Tracked share | | | |
| Accept rate | | | |

## Is it the banner?
## Repairs
| Repair | Who | How to check |
## How to read reports until then
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
