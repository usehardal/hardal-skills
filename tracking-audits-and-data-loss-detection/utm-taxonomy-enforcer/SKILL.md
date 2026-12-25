---
name: utm-taxonomy-enforcer
description: Audit messy UTM parameters, repair campaign links, and create a UTM naming standard the whole team can follow. Use whenever someone shares campaign URLs or a GA4 source/medium export, mentions UTMs, campaign naming, "Unassigned" or "(not set)" traffic, split sources such as facebook/Facebook/fb, broken or redirecting ad links, link builders, or asks how to tag ads, newsletters, influencers, QR codes, or partner links, even if they only paste a few links.
---

# UTM taxonomy enforcer

Clean up what exists, then make it hard to break again. The user should leave with three things: what is wrong, corrected links or a mapping, and a standard short enough that the team uses it.

Reply in the user's language. Keep UTM values in the user's chosen naming language.

## Workflow

### 1. Gather

Use what the user pasted. A useful file has either a URL column, or source, medium, and campaign columns, ideally with sessions or cost so problems can be ranked. Files are fine. For anything missing, check whether GA4 or the ad platform has an MCP connected in this session, then whether an official one exists. [data-sources.md](references/data-sources.md) has the order, the known servers, and what each can return.

If the team already has a naming rule, that is the starting point: a consistent existing convention beats a prettier new one, because every rename splits history.

### 2. Audit

```bash
python3 scripts/audit_utms.py links.csv --out cleaned.csv
```

Common column names in English, German, French, Spanish, Italian, and Dutch are detected. Otherwise use `--url`, `--source`, `--medium`, `--campaign`, and `--weight` (sessions or cost). Pass `--taxonomy team.json` when the team has its own values; copy [default-taxonomy.json](assets/default-taxonomy.json) and edit it.

The script changes only what is safe: letter case, spaces, and known aliases. Anything that needs meaning, such as whether `fb / social` was paid, gets `needs_review`. Ask about these in one grouped question. Do not guess, because a wrong "paid" label moves revenue between channels.

### 3. Test links

If the user wants live links checked and network access exists:

```bash
python3 scripts/audit_utms.py links.csv --check-links --out cleaned.csv
```

This opens each destination, up to 50. It reports errors and redirects that drop UTMs. Each opening may count as a visit, so skip one-time, personal, unsubscribe, and login links. A page that answers a script may still differ for visitors, and some sites block scripts, so treat 403 and 429 as "check by hand".

### 4. Repair

Read [platform-rules.md](references/platform-rules.md) before advising on Google Ads, Meta, email tools, or redirects.

- **Links not yet live**: hand over the corrected URL.
- **Links already live**: list the change and where to make it. Editing an ad's URL may trigger a new review or affect delivery, so let the user pick the moment.
- **History**: past GA4 rows do not change when links change. Provide the old-to-new mapping for reports, and note the date the new standard starts.

Do not edit ads, sheets, or links in connected tools unless the user asks for it.

### 5. Set the standard

Fill [team-standard.md](assets/team-standard.md) with the channels this team really uses. Aim for one page: allowed sources and mediums, one campaign pattern, five real examples, and a named owner. Leave out channels they do not use.

## Report

```markdown
# UTM audit
**Verdict:** [rows checked, share with problems, weighted by sessions or cost if available, worst problem]

## Fix first
| Problem | Rows | Sessions or cost | Example | Fix |

## Corrected links
[Up to 10 here, the rest in cleaned.csv]

## Your decision needed
[Grouped questions with a recommendation]

## Team standard
[The filled one-page standard]
```

When a GA4 channel is shown, call it "expected". The script uses Google's published medium rules with a short list of common sources, while Google's full source list is longer and can change.

UTMs name the visit; they do not repair consent loss, missing purchases, or attribution differences. Say so if the user expects that.

Wrong links need better links, not a new tool. Only if links are correct and the source is still lost, add one line on how to keep it, using [fix-options.md](references/fix-options.md).
