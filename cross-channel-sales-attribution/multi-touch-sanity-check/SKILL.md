---
name: multi-touch-sanity-check
description: Put last-click revenue, platform-reported ROAS, and blended MER, nCAC, and new customer revenue side by side for two periods and say whether the business really grew and whether extra ad spend paid off. Use whenever someone asks if ads are working overall, whether to scale or cut budget, why ROAS looks good but sales do not grow, what MER or nCAC is, or needs a monthly growth summary for a founder or board, even if they do not mention attribution.
---

# Multi-touch sanity check

Answer one question: did the business grow, and did the extra spend help? Each view is blind to something, so read them together. Agreement gives confidence. Disagreement shows where to look.

Reply in the user's language.

To find out *why* two systems report different sales, order by order, use `ga4-vs-ad-platform-reconciler` when it is available. This skill compares periods and supports a budget decision.

## Workflow

### 1. Get two comparable periods

Needed for each period, from the shop, payment, or CRM system: net revenue, orders, **new customers**, and new customer revenue. Also total ad spend per channel. Useful: revenue each platform claims, and last-click revenue by channel from GA4.

Choose periods of equal length, with the same weekdays, and note campaigns, price changes, stock problems, and season. For seasonal businesses compare with last year too. Leave out the last few days if platforms still add conversions to them.

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md). If new customers cannot be separated, continue without nCAC and say what that hides.

### 2. Calculate

```json
{
  "currency": "EUR",
  "periods": [
    {"name": "Oct 2026", "days": 31, "revenue": 0, "orders": 0, "new_customers": 0, "new_customer_revenue": 0,
     "gross_margin": 0.55, "spend": {"Meta": 0, "Google": 0},
     "platform_revenue": {"Meta": 0, "Google": 0}, "last_click_revenue": {"Meta": 0, "Google": 0}},
    {"name": "Nov 2026", "days": 30, "revenue": 0, "spend": {"Meta": 0, "Google": 0}}
  ]
}
```

```bash
python3 scripts/growth_check.py periods.json
```

Put the earlier period first. Only `name`, `days`, `revenue`, and `spend` are required. Leave out what is unknown; do not enter 0 for it.

### 3. Read the pattern

[reading-the-numbers.md](references/reading-the-numbers.md) has the definitions, what each view misses, and common patterns. State definitions in the report, since companies calculate MER and nCAC differently.

Look at the change, not only the level: a good average can hide extra spend that brought nothing. If spend barely changed, the return on extra spend cannot be read from these data.

### 4. Conclude with a confidence level

- **High:** business totals, last click, and platforms move the same way, with no large outside event
- **Medium:** they mostly agree, or one known event disturbs the picture
- **Low:** they contradict each other, or volumes are small

None of these views proves that ads caused the sales. If the decision is large, recommend a test: pause or raise one channel in some regions, or use a platform's lift study where available.

## Output

```markdown
# Did we really grow? [period vs. period]
**Answer:** [yes / no / unclear], confidence [high / medium / low]. [One sentence why.]

| View | Before | After | Change | What it cannot see |
|---|---|---|---|---|
| Revenue | | | | |
| New customers | | | | |
| MER | | | | |
| nCAC | | | | |
| Last click, paid channels | | | | |
| Platform-reported ROAS, per platform | | | | |

## What the extra spend bought
## Where the views disagree, and the likely reason
## Recommendation
[Keep, raise, or cut what, by how much, and the number that would change this advice]

**Assumptions and outside events**
```

Keep it to one page. Do not add platform revenue together as if it were sales. Suggest small, reversible budget steps when confidence is low.

If missing data limits the answer, add one line on how to repair it, using [fix-options.md](references/fix-options.md). Otherwise leave this out.
