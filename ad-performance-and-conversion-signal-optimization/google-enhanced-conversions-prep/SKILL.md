---
name: google-enhanced-conversions-prep
description: Prepare data, consent, tags, and accounts for Google Ads Enhanced Conversions for web, Enhanced Conversions for Leads, and offline conversion import with GCLID, GBRAID, or WBRAID, and produce a readiness checklist. Use whenever someone wants to set up or fix enhanced conversions, sees a low match or "needs attention" status, asks how to hash emails for Google, has to move uploads to the Data Manager API, or asks which click IDs to store, even if they only say "Google asks us to turn on enhanced conversions".
---

# Google enhanced conversions prep

Get everything ready so that the setup works the first time. Most failed setups come from missing consent, empty fields, or wrong formats, not from the setting itself.

Reply in the user's language.

This skill covers Google only. For designing how CRM, phone, or store sales reach several platforms, use `offline-to-ad-signal-mapper` when it is available.

## Workflow

### 1. Choose the route

| Situation | Route |
|---|---|
| The sale completes on the website and the customer types an email | **Enhanced conversions for web** |
| A form on the website, the sale closes later in a CRM | **Enhanced conversions for leads**, with the GCLID as well |
| Only click IDs were stored, no contact data | **Offline import by click ID** |
| The conversion action is imported from GA4 | Not supported for enhanced conversions. Create a Google Ads conversion action first. |

Several can apply. Ask in one message for what is missing: where the conversion happens, how the tag is installed (Google tag, GTM, server container, plugin), the CMP, whether uploads already run and through which tool, and countries served.

Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Check the data

Contact data is personal. Ask the user to run the script on their own machine or let it run on a local file, and never paste rows into the chat. Do not open the file to look at contact columns; read the header only. The script prints counts, never values.

```bash
python3 scripts/check_ec_data.py leads.csv --email Email --phone Phone --country Country \
  --gclid GCLID --time "Converted at" --click-time "Created at" --transaction-id "Order ID" --consent "Ads consent"
```

Pass only the columns that exist. Add `--default-prefix 49` only if every phone number without a country code is from that country. For dates like `30.11.2026 14:05` add `--date-format "%d.%m.%Y %H:%M"`.

For the web route without a file, check the live page instead: whether the email is available on the confirmation step, and whether the conversion request carries a filled `em` value after a test the user performs.

### 3. Go through the checklist

Read [requirements.md](references/requirements.md) and mark each item **ready**, **missing**, or **unknown**, with evidence. Never mark an item ready because someone believes it is on. Blocking items come first:

1. Consent for ad use is collected and passed on
2. Customer data terms are accepted in Google Ads, by someone with the right to do so
3. The conversion action is the right type and counts correctly
4. Email or another identifier is present at the moment of conversion
5. The upload route is still open to this account
6. Click IDs are captured and stored unchanged

### 4. Hand over

Split tasks by person: marketer (account settings), developer (tag, form, CRM fields), privacy owner (consent, terms). The terms and consent wording are theirs to accept; do not accept or change settings for them.

## Output

```markdown
# Enhanced conversions readiness: [company]
**Short answer:** [ready / ready after N fixes / blocked by ...]. Route: [...]

## Checklist
| # | Item | Status | Evidence | Who | Fix |

## Data quality
[script results: usable emails, phones, click IDs, time limits]

## Field mapping
| Our field | Clean-up | Google field |

## Test plan
[one test conversion, what to see in the browser or upload result, then diagnostics after about three days]

## After launch
[what to compare, and when]
```

Say what to expect: Google gives about 30 days until the effect is visible. More conversions may be *observed*; it does not mean more sales happened. Conversions from people who refused consent do not come back.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
