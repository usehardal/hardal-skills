---
name: demo-booking-attribution-audit
description: Check whether the real source of meetings booked through Calendly, Cal.com, HubSpot Meetings, or another scheduler reaches analytics, CRM, and ad platforms. Use whenever bookings show as direct or calendly.com, demos are booked in an embedded calendar, UTM fields of meetings are empty, or ad platforms do not see booked meetings, even if they only say "we don't know where our demo calls come from".
---

# Demo booking attribution audit

A booking tool stands between the website and the CRM, and it is often where the source gets lost. Find out if it does and choose the simplest repair.

Reply in the user's language.

## Workflow

### 1. Describe the way

Which tool, and how is it used: embedded on the page, popup, link to the tool's page, or link sent by sales in emails? These four behave differently. Which plan, and what happens after the booking (thank-you page, CRM connection, webhook)? Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Measure the gap

Export bookings with UTM fields and event type, and the leads created from them:

```bash
python3 scripts/lead_source_gap.py bookings.csv --source "UTM Source" --by "Event type" --created "Created at" \
  --own-domains "mysaas.eu"
```

Meetings booked through a link from a salesperson, reschedules, and customer calls are not marketing leads. Leave them out first, or the gap looks too large. Remove names, emails, and answers.

### 3. Test

One test booking per way, with `?utm_source=test&utm_medium=test&utm_campaign=booking_check` on the first page. Go to a **second** page before booking, because that is where it usually breaks. Note the addresses in [journey-log.csv](assets/journey-log.csv):

```bash
python3 scripts/check_handoff.py journey-log.csv
```

Then look for the test source in the booking tool, the webhook data, the CRM, and analytics. The user makes and cancels the bookings.

### 4. Find the cause

| Way | Usual cause | Repair |
|---|---|---|
| Embedded | UTMs are only in the address of the first page, not on the booking page | Store them on the first visit and hand them to the embed |
| Embedded, no conversion in analytics | The booking happens inside a frame | Listen to the tool's message on the page, or use the webhook |
| Link to the tool's page | New domain, source lost | Add UTM fields to the link when it is clicked |
| Thank-you page | The visit starts again and overwrites the source | Exclude the tool as referral; no personal data in the address |
| CRM | The connection does not pass UTM fields | Map the fields, or use the webhook |

What each tool passes on is in [platform-rules.md](references/platform-rules.md). Calendly accepts only the standard UTM fields, so click IDs such as `gclid` need another way: store them with a visitor or lead ID in your own backend.

### 5. Recommend

The strongest setup: save the source on the first visit, let the backend receive the booking webhook, join both by an ID, and create the lead in the CRM with its source. For a small team, UTM fields in the embed are a good first step. Count a booking once: a reschedule can arrive as a new booking.

## Output

```markdown
# Demo bookings and their source: [company]
**Short answer:** X% of marketing bookings have no source. It is lost at [step].

| Way to book | Bookings | Without source | Test result | Cause |
## Repair
| Step | Simple version | Strong version | Owner |
## Where the booking must arrive
| Tool | Event | Source included? | Sent by |
## Test cases
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
