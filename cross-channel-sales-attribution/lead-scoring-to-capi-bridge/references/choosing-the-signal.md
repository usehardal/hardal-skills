# Choosing the signal

## Four tests for a stage

| Test | Question | Guide |
|---|---|---|
| Meaning | Do leads at this stage become customers clearly more often than average? | Compare the won rate behind each stage. If MQLs close no better than raw leads, the MQL rule is not useful. |
| Volume | Does each campaign get enough of them? | See below |
| Speed | Do they happen inside the platform's window? | See below |
| Consistency | Do two salespeople decide the same way? | Compare rates per person or team |

A stage reached by nearly every lead teaches nothing. A stage reached by almost none starves the campaign.

## Platform facts

**Meta, Conversion Leads (Instant Forms only).** Meta's published fit criteria: at least 200 leads per month, uploads at least daily, a stage that happens within 28 days of the lead, and a stage rate between 1% and 40%. Store the 15 to 17 digit Meta Lead ID in the CRM. Send every stage, including the raw lead.

Payload: `event_name` is your stage name, `action_source` is `system_generated`, `user_data.lead_id` is the lead ID, `custom_data.event_source` is `crm`, and `custom_data.lead_event_source` is the CRM's name. `event_time` must be after the lead was created and at most 7 days old when sent. Batches hold up to 1,000 events, and one bad event discards the batch.

**Meta, website forms.** The Conversion Leads setup above does not apply. Send the qualified stage as its own event through CAPI, with hashed contact data and the stored `fbc`. Speed matters more here: Meta normally credits a click for up to 7 days, so a stage reached later may arrive without credit. Confirm the attribution setting on the ad set, and prefer a stage most leads reach within a week of the click.

**Meta learning phase.** Around 50 optimisation events per ad set per week is a common rule of thumb. Check the ad set's delivery status.

**Google Ads.** Use enhanced conversions for leads. Upload within 63 days of the last click, or 90 days with a GCLID. Create one conversion action per stage and mark only the chosen one as primary. Values allow value-based bidding once they are stable.

**LinkedIn.** Conversion within the last 90 days. Needs a conversion rule linked to campaigns.

**TikTok.** CRM events use a CRM event set, with TikTok's Lead ID as the preferred match.

## Common mistakes

- Sending "Lead" again when the lead is qualified. The platform then sees two leads. Use a separate event name.
- Changing the scoring rule every few weeks. Each change changes what the platform is learning.
- Sending predicted value as `Purchase`. It inflates ROAS.
- Judging the test after one week when the sales cycle is two months.
- Letting the score use the ad source. The signal then confirms the existing budget instead of testing it.

Sources: [Meta Conversion Leads](https://developers.facebook.com/docs/marketing-api/conversions-api/conversion-leads-integration), [Meta CRM payload](https://developers.facebook.com/documentation/ads-commerce/conversions-api/conversion-leads-integration/crm-integration/3-implementing-the-crm-integration), [Google enhanced conversions for leads](https://support.google.com/google-ads/answer/15713840), [Google time limits](https://support.google.com/google-ads/answer/15081888), [LinkedIn CAPI](https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads-reporting/conversions-api), [TikTok CRM events](https://ads.tiktok.com/resources/help/article/how-to-postback-signals-through-events-api).
