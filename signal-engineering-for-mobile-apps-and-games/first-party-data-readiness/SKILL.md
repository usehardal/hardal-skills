---
name: first-party-data-readiness
description: Take stock of the first-party data an app, game, or online business owns and judge which fields can really improve ad optimisation, based on fill rate, freshness, matchability, and link to later value. Use whenever someone asks what first-party data they have, what they could use for Meta, Google, or TikTok, whether their data is good enough for LTV signals or audiences, or wants a data inventory before a tracking project, even if they only say "we have lots of data, now what?".
---

# First-party data readiness

Sort the company's own data into three piles: usable for ads now, usable after a repair, and not for ads. Having a column is not the same as having a signal.

Reply in the user's language.

## Workflow

### 1. List the sources

Ask which systems hold data about users: backend, billing, analytics, MMP, CRM, support, ad mediation, web shop. For each: owner, key, how often it updates, and why it was collected. Fill [data-inventory.md](assets/data-inventory.md). Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

A list of tables and columns is enough to begin. Do not ask for full exports first.

### 2. Measure one table

Choose the table closest to value, one row per user. Ask the user to remove names, emails, and phones, or to run the script on their own machine.

```bash
python3 scripts/profile_data.py players.csv --id player_id --outcome revenue_d90 --now 2026-11-30
```

Per column it shows how full, how fresh, and how varied it is, and with `--outcome` whether later value differs. Columns that look personal are only counted.

"Strong candidate" is a hint: the difference is large and unlikely to be chance. "Unclear" means the groups are too small or too mixed to tell; collect more rows. Users without revenue need a 0 in the outcome column, not an empty cell. Leave out columns that are only known **after** the outcome, such as total spend or last login, since they cannot guide an early signal.

### 3. Ask five questions per field

1. Is it filled for most **new** users, not only for old ones?
2. Is it known early enough?
3. Does it separate good users from others?
4. Can it be joined to an ID that ad platforms or the MMP accept?
5. May it be used for ads? Consent, privacy notice, original purpose, age of the user.

A "no" to question 5 ends the discussion. Leave out health, religion, politics, sexuality, precise location, and anything about children, also when a field only hints at it.

### 4. Turn fields into uses

| Use | Needs |
|---|---|
| **Event value** (paid amount, expected value) | Known early, joined to an event |
| **Optimisation event** (reached a level, trial kept) | Frequent, early, separates |
| **Audience or exclusion** (payers, existing customers) | Contact or device ID with permission |
| **Matching** (hashed email, device ID) | Permission, correct format |
| **Reports only** | Everything else |

Read [platform-rules.md](references/platform-rules.md) for what the platforms accept. Recommend at most three uses to begin with, and choose ones that can be checked within a month.

## Output

```markdown
# First-party data readiness: [company]
**Short answer:** ready now: [..]. After repair: [..]. Not for ads: [..].

| Field | Source | Filled | Fresh | Separates value | Join key | Allowed | Use |

## Start with
[up to three uses: field, form, platform, first test]
## Repairs
| Problem | Field | Fix | Owner |
## Leave out, and why
## Questions for the privacy owner
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
