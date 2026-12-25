---
name: mobile-revenue-gap-audit
description: Explain why revenue in AppsFlyer, Adjust, Singular, or another MMP differs from the App Store, Google Play, RevenueCat, or the backend, and split the gap into missing sales, duplicates, net versus gross, and refunds. Use whenever an app or game team says the MMP shows less or more revenue than the stores, ROAS looks wrong, purchases are missing, or finance and marketing disagree, even if they only say "AppsFlyer revenue is off".
---

# Mobile revenue gap audit

Turn "the numbers do not match" into a bridge from store revenue to MMP revenue in which every euro has a reason. Often a large part of the gap is a rule, such as store fees or VAT, and only the rest is lost signal. Fixing the wrong part wastes a sprint.

Reply in the user's language.

## Workflow

### 1. Get both sides

Needed for the same days, time zone, and currency:

- **Backend side:** paid transactions with transaction ID and value, from the billing tool, own backend, or store reports. Platform, type (one-time, renewal, web), and country help.
- **MMP side:** raw revenue events with the transaction ID and value

Also ask how revenue reaches the MMP (SDK, server, billing tool), whether values are gross or net, and whether ad revenue is included on one side only. Player names and contact data are not needed. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

No transaction ID in the MMP is a finding in itself: sales cannot be checked one by one, and duplicates cannot be proven. Then compare totals by day, platform, and type, and say that the reasons are estimates.

### 2. Build the bridge

```bash
python3 scripts/revenue_gap.py backend.csv mmp.csv --backend-id transaction_id --backend-value price \
  --mmp-id af_transaction_id --mmp-value af_revenue --by "Platform,Type"
```

Add `--decimal ,` for amounts like `1.000,50`. Refunds must be negative rows. With several currencies, convert first or run one at a time.

Read `warnings` first. If few IDs match, the two sides use different IDs. Fix that before reading anything else.

### 3. Name the causes

Read [platform-rules.md](references/platform-rules.md) and work from the largest bar down:

| Pattern | Likely cause | Direct check |
|---|---|---|
| Most values are the same share of the backend value | Net versus gross, store fee, VAT | Settings of the sender |
| Missing sales are nearly all renewals | Only the SDK sends purchases | Type split |
| Missing on one platform or app version | SDK call missing or failing there | Release notes, one test purchase |
| Missing web or web shop sales | Never connected | List of senders |
| Missing renewals and repeated IDs together | The MMP gets the original transaction ID for every renewal | Dates of the repeated rows |
| Duplicates | SDK and server both send | `iap-duplicate-detector` when it is available |
| Only in the MMP | Test purchases, failed or fake purchases, other days | Look up five IDs in the store |

State each cause as **confirmed** or **likely**. Store sales reports are not a perfect truth either: they follow the store's own days, fees, and exchange rates.

### 4. Recommend

Fix lost signals first, starting with the group that carries the most revenue and affects bidding. A net or gross difference needs a written decision, not a new pipeline. Historic data usually cannot be repaired in ad platforms; say so.

## Output

```markdown
# Revenue gap: [app], [dates]
**Short answer:** the MMP shows X% [less / more]. Y points are a definition, Z points are lost or double signals.

| From backend to MMP | Amount | Share | Cause | Confirmed? |

## Where sales go missing
| Platform or type | Sales | Missing | Share |

## Effect on ad decisions
[which campaigns or channels look too weak or too strong, if the data shows it]

## Fixes in order
| Fix | Recovers about | Owner | How to check |
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first. Do not promise that the gap will be zero. Agree on a normal range after the fix, and check it weekly.
