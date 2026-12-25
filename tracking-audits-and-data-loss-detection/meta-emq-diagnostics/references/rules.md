# Meta matching rules

Checked against Meta's developer documentation in December 2026.

## Match keys

| Key | Format before sending | Hash |
|---|---|---|
| `em` | trim, lowercase | SHA-256 |
| `ph` | digits only, country code included, no leading zeros: `4915112345678` | SHA-256 |
| `fn`, `ln` | lowercase, no punctuation, UTF-8 | SHA-256 |
| `ct`, `st` | lowercase, no spaces or punctuation; US state as two letters | SHA-256 |
| `zp` | lowercase, no spaces or dash; US first five digits | SHA-256 |
| `country` | two-letter ISO code, lowercase: `de` | SHA-256 |
| `db`, `ge` | `YYYYMMDD`; `f` or `m` | SHA-256 |
| `external_id` | stable ID, same form in every channel | recommended |
| `fbc`, `fbp` | as below | never |
| `client_ip_address`, `client_user_agent` | the visitor's, not the server's | never |

Hashing hides formatting errors: a phone without its country code still looks like a valid hash. Review the code or a fake test value to rule that out.

## fbc and fbp

- `fbc` = `fb.<subdomainIndex>.<milliseconds>.<fbclid>`
- `fbp` = `fb.<subdomainIndex>.<milliseconds>.<random number>`
- Meta's Parameter Builder adds a suffix to both, a dot and 2 or 8 characters, such as `fb.1.1596403881668.1116446470.ABcDEFGh`. This is valid. Send it unchanged.
- `fbclid` is case-sensitive. Lowercasing a URL destroys it.
- No `_fbc` cookie but `fbclid` in the URL: build `fbc` with index 1 and the time the click ID was first seen. Without either, leave it out. Never invent one.
- Common loss points: redirect drops the query, landing page loads the pixel late or without consent, checkout is on another domain, the server does not read the cookies.

## Required for website events

`event_name`, `event_time` (Unix **seconds**, at most 7 days old), `user_data`, `action_source`, `event_source_url`, and `client_user_agent`. One event older than 7 days makes Meta reject the whole request. Purchase also needs a correct `value` and `currency` for value reporting.

## Deduplication

- Browser `eventID` must equal server `event_id`, and the event names must be equal, for the same pixel within 48 hours.
- Generate the ID once per action and pass it to both. An order ID works well for Purchase. Two random generators never match.
- Similar content: Meta generally keeps the event received first. Within about five minutes it favours the browser event.
- Fallback without `event_id`: matching `event_name` plus `fbp` or `external_id`, only when the browser event arrives first. It does not remove repeats from a single source.
- The same `event_id` reused for different orders can discard real purchases.

Dataset Quality API's `event_coverage` is the share of Pixel events also covered by CAPI with shared dedup keys. Use the returned `goal_percentage` rather than a remembered target.

Sources: [customer information](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/customer-information-parameters), [fbp and fbc](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/fbp-and-fbc), [deduplication](https://developers.facebook.com/docs/marketing-api/conversions-api/deduplicate-pixel-and-server-events), [server event](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/server-event), [Dataset Quality API](https://developers.facebook.com/docs/marketing-api/conversions-api/dataset-quality-api).
