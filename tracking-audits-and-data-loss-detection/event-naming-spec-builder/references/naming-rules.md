# Naming rules

Checked against vendor documentation in December 2026.

## Convention

- `snake_case`, lowercase, English: `object` and `action` in plain words, such as `quote_requested`
- Follow GA4's own order for its recommended names (`add_to_cart`, `view_item`)
- Name the action, not the page, button, campaign, or colour
- No version numbers, dates, or platform names in event names
- One type per parameter everywhere. Prices are numbers (`84.9`), not text (`"84,90 €"`). IDs are text.

## GA4 limits

| Item | Limit |
|---|---|
| Event name | 40 characters; letters, numbers, underscore; starts with a letter; case-sensitive |
| Parameters per event | 25 |
| Parameter name / value | 40 / 100 characters (longer allowed for page title, referrer, location) |
| User properties | 25; name 24, value 36 characters |
| Event-scoped custom dimensions | 50 on standard GA4 |
| Item-scoped custom dimensions | 10 on standard GA4 |

Extra parameters are collected but do not appear in standard reports until registered as a custom dimension or metric. Do not register IDs, timestamps, or free text: too many distinct values make reports unusable.

**Avoid as event names:** names GA4 collects or reserves, including `page_view`, `click`, `scroll`, `form_start`, `form_submit`, `file_download`, `video_start`, `video_progress`, `view_search_results`, `session_start`, `first_visit`, `first_open`, `user_engagement`, `error`, `app_remove`, `app_update`, `in_app_purchase`. The published list is not exhaustive.

**Avoid as parameter prefixes:** `_`, `firebase_`, `ga_`, `google_`, `gtag.`

## Common events and their platform names

| Moment | GA4 | Meta | TikTok | Key parameters |
|---|---|---|---|---|
| Product seen | `view_item` | `ViewContent` | `ViewContent` | `currency`, `value`, `items` |
| Added to cart | `add_to_cart` | `AddToCart` | `AddToCart` | `currency`, `value`, `items` |
| Checkout started | `begin_checkout` | `InitiateCheckout` | `InitiateCheckout` | `currency`, `value`, `items` |
| Payment details added | `add_payment_info` | `AddPaymentInfo` | `AddPaymentInfo` | `payment_type` |
| Order placed | `purchase` | `Purchase` | `Purchase` | `transaction_id`, `value`, `currency`, `items` |
| Refund | `refund` | - | - | `transaction_id`, `value`, `currency` |
| Lead received | `generate_lead` | `Lead` | `SubmitForm` | `lead_id`, `lead_source` |
| Lead qualified | `qualify_lead` | agree with the ads team | agree with the ads team | `lead_id` |
| Deal won | `close_convert_lead` | agree with the ads team | agree with the ads team | `lead_id`, `value`, `currency` |
| Account created | `sign_up` | `CompleteRegistration` | `CompleteRegistration` | `method` |
| Trial started | custom `trial_start` | `StartTrial` | `StartTrial` | `plan` |
| Search | `search` | `Search` | `Search` | `search_term` |

- GA4 needs `currency` whenever `value` is set. `value` is the sum of price and quantity, without tax and shipping. Meta requires `value` and `currency` for Purchase.
- Each item needs `item_id` or `item_name`. Use the same ID as the product feed.
- `lead_id` is this library's recommendation for joining CRM results later. It is not a GA4 requirement.
- Google Ads uses conversion actions created in the account, so map events to those rather than to fixed names.
- TikTok and Meta names use capitals. The mapping layer handles this; the site keeps one naming style.

## Checklist without the script

- [ ] Names are unique, valid, and not reserved
- [ ] Each trigger is a confirmed success that can be tested
- [ ] One sender per action, or a shared ID for browser and server
- [ ] `value` always has `currency`; `purchase` has `transaction_id` and `items`
- [ ] Every parameter has a type, example, and source
- [ ] No personal data in parameters
- [ ] Old names have a replacement and a changeover date

Sources: [GA4 naming rules](https://support.google.com/analytics/answer/13316687), [collection limits](https://support.google.com/analytics/answer/9267744), [custom dimensions](https://support.google.com/analytics/answer/14240153), [GA4 events](https://developers.google.com/analytics/devguides/collection/ga4/reference/events), [Meta Pixel events](https://developers.facebook.com/docs/meta-pixel/reference), [TikTok events](https://ads.tiktok.com/help/article/standard-events-parameters).
