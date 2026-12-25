---
name: value-based-bidding-calculator
description: Calculate the conversion values and ROAS targets for moving ad campaigns from counting conversions or raw revenue to value-based bidding on net margin, returns, or predicted lifetime value. Use whenever someone asks about value-based bidding, target ROAS, profit bidding, POAS, break-even ROAS, bidding on margin or pLTV, what value to send for a conversion, or says ROAS looks fine but there is no profit, even if they only ask "what should our target ROAS be".
---

# Value-based bidding calculator

Turn orders into the value the platform should bid on, and say whether the switch is worth it. The switch only helps when orders differ in profit. If every order has the same margin, bidding on profit gives the same result as bidding on revenue with a different target.

Reply in the user's language.

For lead stages such as MQL and SQL, use `lead-scoring-to-capi-bridge` when it is available: it calculates expected values per stage. The readiness rules and target logic below still apply.

## Workflow

### 1. Get the orders

Needed: an order export with value **without VAT**, and either a cost column or a known margin rate. Useful: refunded amount, category, country, new or returning, customer ID, date. Three to twelve months is best. Names, emails, and addresses are not needed; ask the user to remove them.

Also ask for the current bid strategy and target, monthly conversions per campaign, and ad spend. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Agree on what profit means here: value without VAT, minus refunds, product cost, and costs that grow with each order (shipping, payment fees, packaging). Rent and salaries stay out. Ad spend also stays out, since the platform compares it itself.

### 2. Calculate

```bash
python3 scripts/value_model.py orders.csv --value "Net total" --cost "Product cost" --refund "Refunded" \
  --extra-cost-rate 0.08 --segments "Category,Country,Customer type" --current-roas 4.0
```

- Without a cost column use `--margin-rate 0.45`, the margin before returns and extra costs.
- For amounts like `1.000,50` add `--decimal ,`. For dates like `30.11.2026` add `--date-format "%d.%m.%Y"`.
- For lifetime value add `--customer "Customer ID" --date "Created" --horizon 180`.
- If returned goods cannot be sold again, add `--returned-goods-lost`.

Read `warnings` first. Small groups are pulled towards the average so that ten lucky orders do not set a bid.

### 3. Decide whether to switch

Use [method.md](references/method.md) for the platform minimums and the reasoning. Three possible answers:

- **Switch:** profit differs clearly between groups, and volume is above the minimum
- **Do not switch, adjust the target:** profit hardly differs. Keep bidding on revenue with the right target.
- **Not yet:** too few conversions, unreliable values, or tracking faults

`revenue_share_off_by_20_pct` shows how much revenue sits in groups whose margin is at least 20% better or worse than average. As a rule of thumb, below about 20% the switch is hard to justify.

### 4. Set the values

Pick **one** split, the one with the clearest differences and data available at the moment of purchase. Give the developer a table: group, factor, example. `value = net order value × factor`.

- Prefer actual cost per product when the shop system has it. Use group factors when it does not.
- Never send a negative or zero value for a real sale. For loss-making groups, exclude the products or fix the price.
- With lifetime value, use profit within a fixed period such as 180 days, and only from customers old enough to have completed it. State that it is an estimate.

### 5. Convert the target

The old target does not carry over. At equal efficiency: new target = old target × average factor. A 400% revenue target with a 40% factor becomes 160%. On profit values, 100% is break-even before fixed costs. The script prints both.

Start at the converted target, not at a wish. Change it in small steps after the platform has settled.

## Output

```markdown
# Value-based bidding: [company]
**Decision:** [switch / keep revenue and adjust the target / not yet], because [difference, volume]

## What an order is worth
| Group | Orders | Net value | Kept after returns and costs | Factor |

## Targets
| | Now (revenue) | New (profit value) | Break-even |

## Rule for the developer
[formula, factor table, currency, rounding, where the numbers live, who updates them]

## Rollout
1. Send the new value as a separate conversion, not used for bidding
2. Wait for the reporting period the platform asks for
3. Switch one campaign with the converted target
4. Compare profit after ad spend, not ROAS

**Assumptions and sensitivity:** [what happens if margin is 5 points lower]
```

Warn that reported ROAS will drop on the day of the switch even if nothing got worse. Do not promise more profit; suggest a test when the budget is large.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
