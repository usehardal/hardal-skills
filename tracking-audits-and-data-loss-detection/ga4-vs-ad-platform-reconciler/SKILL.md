---
name: ga4-vs-ad-platform-reconciler
description: Explain why GA4, Meta Ads, Google Ads, TikTok, and the shop, payment, or CRM system report different revenue or conversions, and produce a one-page variance report. Use whenever someone says the numbers do not match, asks which number to trust, sees platform ROAS that does not fit bank or order revenue, has a CFO questioning ad results, finds GA4 showing fewer or more purchases than orders, or uploads exports from two or more of these tools, even if they do not say "reconcile".
---

# GA4 vs. ad platform reconciler

Produce one page that says what the business earned, why each tool shows something else, and what to do about it. The reader may forward it to a founder or CFO, so every number needs a source and every cause needs evidence.

Reply in the user's language.

## Two different comparisons

- **Orders vs. GA4** are both lists of sales. With order IDs, the difference can be split exactly into missing orders, duplicates, value differences, and unknown IDs.
- **Orders vs. ad platforms** compares sales with *claims of influence*. Meta and Google can both claim the same order, and neither export usually shows which. There is no exact bridge.

Never add platform revenue together as if it were income, and never label the platform difference "tracking error" without proof.

## Workflow

### 1. Fix the frame

Order, payment, or CRM data is the reference for how much was sold. Establish period, time zone, currency, and whether revenue includes tax, shipping, refunds, and cancelled orders. Take what you can from the files and ask for the rest in one message. If the shop sells in several European countries, VAT rates differ, so compare amounts without VAT where possible. Convert orders in SEK, PLN, or other currencies to EUR with one stated rate before the calculation. If an answer does not come, continue and list the assumption in the report.

Useful files: orders with ID, date, value, and status; GA4 purchases by **Transaction ID**; platform totals with spend, conversion value, and attribution setting. How to export them: [exports.md](references/exports.md).

Files are fine. For anything missing, check whether the shop, GA4, or ad platform has an MCP connected in this session, then whether an official one exists. [data-sources.md](references/data-sources.md) has the order, the known servers, and what each can return.

Files may contain customer names or emails. Those columns are not needed, so leave them out of the config and the report.

### 2. Calculate

Look at the header and a few rows of each file, then write a config:

```json
{
  "period": {"start": "2026-11-01", "end": "2026-11-30"},
  "currency": "EUR",
  "orders": {"file": "orders.csv", "id": "Order ID", "date": "Created", "value": "Total",
             "status": "Status", "cancelled": ["cancelled"], "refund": "Refunded", "decimal": ".",
             "segments": ["Payment method", "Device"]},
  "ga4": {"file": "ga4.csv", "id": "Transaction ID", "value": "Purchase revenue", "decimal": "."},
  "platforms": [{"name": "Meta Ads", "file": "meta.csv", "value": "Purchases conversion value",
                 "conversions": "Purchases", "spend": "Amount spent", "decimal": ".",
                 "window": "7-day click, 1-day view", "date_basis": "impression or click date"}]
}
```

```bash
python3 scripts/reconcile.py config.json
```

Only `orders` is required. List useful non-personal columns under `segments`, such as payment method, device, or channel: `missing_by` then shows where untracked orders cluster. For dates like `30.11.2026`, add `"date_format": "%d.%m.%Y"`. `date`, `status`, `cancelled`, `refund`, `conversions`, `spend`, `window`, `date_basis`, and `count` (GA4 purchases per row) are optional. A platform can use `"totals": {"value": 1, "conversions": 1, "spend": 1}` instead of a file. Set `decimal` to `","` for `1.234,56`; a wrong setting changes results a thousandfold.

Check `warnings` first. If currencies, periods, or definitions differ, fix that before explaining anything else.

### 3. Explain

Read [causes.md](references/causes.md). For each gap, sort causes into:

- **Proven**: visible in the data, with an amount
- **Likely**: fits the settings, amount unknown
- **To check**: needs a setting or export

Leave the rest as "unexplained". A visible unexplained amount is more credible than a forced match. Before blaming ad blockers or consent for missing orders, read `missing_by` for a pattern by date, payment method, device, or channel. Compare the missing percentage between groups, since a large group always has the most missing orders. A single day points to a release; a single payment method points to a lost return page.

### 4. Report

```markdown
# Why the revenue numbers differ: [period]
**Short answer:** [real revenue, the largest cause, what to use for decisions]

| Source | Revenue | vs. orders | What it measures |

## From orders to GA4
| Step | Orders | Amount | Status |
[the script's bridge, starting at order revenue and ending at GA4 revenue]

## Ad platforms
[Claimed value next to orders, windows, why the claims overlap. Not summed as income.]

## Which number for which decision
| Decision | Use | Why |

## Next actions
[At most three: action, owner, how to confirm]

**Assumptions and open points:** [time zone, tax, windows, unexplained amount]
```

Keep it to one page and move order lists to a separate CSV if wanted. MER is order revenue divided by the spend supplied. State which revenue definition and which channels it covers, and do not call it profit or incremental return.

If the user has to answer a CFO, add a five-sentence note in plain words after the report. Do not claim ads caused the revenue; that needs a holdout or geo test.

If orders are really missing, close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If definitions explain the gap, leave this out.
