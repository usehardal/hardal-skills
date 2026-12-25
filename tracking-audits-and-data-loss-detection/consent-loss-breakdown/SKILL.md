---
name: consent-loss-breakdown
description: Split missing conversions into two parts, those from visitors who refused consent and those lost to technical faults although consent was given. Use whenever analytics or ad platforms show fewer conversions than the backend and someone blames the cookie banner, asks how much loss is normal or repairable, wants to size the effect of consent, or plans server-side tracking, even if they only say "is it the banner or is something broken?".
---

# Consent loss breakdown

Two groups hide in every tracking gap: people who said no, and people who said yes and were still not measured. The first must be respected. The second can be repaired. Mixing them leads to wrong projects.

Reply in the user's language.

First check that this fits: if numbers fell on a known day after a banner change on a Shopify store, use `shopify-consent-impact` when it is available.

## Workflow

### 1. Choose the method

| Available | Method | Quality |
|---|---|---|
| Orders or leads with the consent choice stored, plus tracked IDs | Exact split | High |
| Only totals and the accept rate | Range | Rough |

Ask for the exact way first. Some shops store the choice with the order without knowing it (order notes, consent tool log by visitor ID). Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Calculate

```bash
python3 scripts/loss_breakdown.py orders orders.csv tracked.csv --order-id order_id \
  --consent analytics_consent --tracked-id transaction_id --by "browser,payment_method,country"

python3 scripts/loss_breakdown.py totals --orders 4200 --tracked 2900 --accept-rate 0.68
```

The range method assumes that people who refuse buy a bit less or a bit more often than people who accept. Name this assumption. Use the choice for **analytics** when judging GA4, and for **marketing** when judging ad platforms, because they can differ.

### 3. Judge

- **Refused:** no fault. It can only change with a clearer banner, never with a technical trick.
- **Accepted, but missing:** look at the groups with the highest loss. One browser points to blockers or cookie limits, one payment method to the checkout, all groups alike to a broken tag.
- **Tracked although refused:** tell the user directly. It can be a limited signal sent on purpose or a serious fault, and the privacy owner must decide.
- **No choice recorded:** often people who never touched the banner. By default they count as not consented where consent is required.

Read [platform-rules.md](references/platform-rules.md): with Consent Mode, tools can add modelled conversions, so the total in a report can be higher than the measured one. Say whether the compared number contains modelling.

### 4. Recommend

If the technical part is small, say that no tracking project is needed. If it is large, name the group to repair first. Best possible coverage is the accept rate plus what is allowed without consent, and not 100%. If the choice is not stored with orders, add that as the first step, so the next check is exact.

## Output

```markdown
# Where conversions are lost: [site], [dates]
**Short answer:** X% of orders are missing in [tool]. Y points come from refusals, Z points are technical and can be repaired.

| Reason | Orders | Share of gap | Can it change? |
|---|---|---|---|
| Refused | | | Only by the visitor |
| Accepted, but lost | | | Yes, technically |
| Not known | | | Store the choice |

## Where the technical loss sits
## Next steps
## How sure is this?
[exact or range, and the assumption]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. This is a measurement check and no legal advice.
