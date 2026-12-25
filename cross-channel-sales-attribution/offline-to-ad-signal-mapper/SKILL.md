---
name: offline-to-ad-signal-mapper
description: Design the flow that sends CRM deals, call centre sales, bookings, and store purchases back to Meta, Google, TikTok, or LinkedIn as conversions. Use whenever sales close outside the website, someone asks about offline conversion import, store sales, call tracking, POS or CRM uploads, enhanced conversions for leads, or says ads bring calls and visits but the platform sees no sales, even if they do not say "offline conversions".
---

# Offline to ad signal mapper

Design a feed that tells ad platforms which clicks became real sales. The hard part is rarely the API. It is having an identifier on the sale record and sending it before the platform's time limit, so check both before designing anything.

Reply in the user's language.

If the main question is *which lead stage* to send, use `lead-scoring-to-capi-bridge` when it is available. This skill covers how sales get from their system to the platform.

## Workflow

### 1. Understand the sale

Ask in one message for what is missing:

- where the sale closes (CRM, call centre, POS, booking system) and which status means "sold"
- how the customer first makes contact: form, call, chat, walk-in
- usual time from first contact to sale, and monthly number of sales
- ad platforms in use, and what is already sent to them
- who can build: developer, automation tool, or CSV upload only

A sales export with 50 or more rows is worth more than any description. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Check readiness

```bash
python3 scripts/check_readiness.py sales.csv --sale-date "Closed at" --first-date "Created at" \
  --ids "gclid=GCLID,fbc=FBC,email=Email,phone=Phone,lead_id=Meta Lead ID" --sale-id "Deal ID" --segment "Source"
```

For dates like `30.11.2026` add `--date-format "%d.%m.%Y"`. Use `--upload-delay` for the planned number of days between sale and upload.

The script reports coverage and delays only. It never prints customer data. Remove columns that are not needed before sharing files.

It checks **two different clocks**:

- **Click to upload** (Google): a sale too long after the click is refused, however fast you upload.
- **Sale to upload** (Meta, LinkedIn): a sale uploaded too late is refused, however recent the click.

If few sales carry an identifier, the first project is capturing it, not building the feed. Say so plainly. Current limits and required fields are in [platform-requirements.md](references/platform-requirements.md).

### 3. Map each channel

For each sale type, fill one row: source system and status, link to the ad, destination, event name, value rule, timing, and owner. Choose the link in this order:

1. platform lead ID, for forms inside Meta or TikTok
2. click ID stored with the lead
3. hashed email or phone given by the customer
4. coupon, booking, or call tracking number that leads back to one of the above

Walk-in sales with no contact details cannot be matched to a person. Do not force them. Suggest a reason for the customer to identify (receipt by email, loyalty number) or measure stores by region.

### 4. Set the rules

- **Status:** one exact status sends the event, once. Reopened and re-saved deals must not send again. Use the sale ID as the duplicate key.
- **Time:** the time the sale happened, never the upload time. Do not alter it to pass a limit.
- **Value:** the same definition as web sales. State whether tax is included.
- **Overlap:** if the website already sent this order, do not send it again as offline.
- **Cancellations:** decide per platform. Some routes cannot remove a conversion, so waiting for the return period may be safer than correcting later.
- **Consent:** send only customers whose data may be used for ads, with the consent state where the platform supports it. Ask the user to confirm the legal basis with whoever owns privacy.
- **Failures:** log accepted and rejected rows. One old row can reject a whole Meta request.

### 5. Choose the lightest build

Native CRM integration > automation tool > scheduled job > own API integration. A CSV upload is a good two-week test before anyone builds.

## Output

```markdown
# Offline signal plan: [company]
**Short answer:** [ready or not, share of sales that can be matched, first step]

## Readiness
| Check | Result | Needed |

## Signal map
| Sale type | System and status | Link to the ad | Platform and event | Value | Sent when | Owner |

## Field mapping
| CRM or POS field | Clean-up | Platform field |

## Rules
[status, duplicates, cancellations, consent, errors]

## Build steps and acceptance test
[Ten known sales: sent, accepted, visible, same value]
```

Set expectations: matching is never complete, and a new signal needs weeks of data. Start it as an observed (secondary) conversion and use it for bidding only once counts are stable.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
