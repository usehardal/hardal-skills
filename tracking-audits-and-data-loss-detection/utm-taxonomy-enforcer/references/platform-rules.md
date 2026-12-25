# Platform rules

## GA4

- Always use `utm_source`, `utm_medium`, and `utm_campaign`. Google also recommends `utm_id` and `utm_source_platform`. Missing parameters show as `(not set)`.
- Values are case-sensitive: `Google` and `google` become two rows. Channel rules ignore case, so the channel can look right while the source report is split.
- Paid media needs a medium that matches `^(.*cp.*|ppc|retargeting|paid.*)$`. `cpc` and `paid_social` qualify. `social_paid`, `ads`, and `sponsored` do not.
- The source also matters. With a paid medium but a source outside Google's list, traffic lands in **Paid Other**. Using `meta` instead of `facebook` or `instagram` can do this, so check in the property.
- `utm_creative_format` and `utm_marketing_tactic` are not reported in GA4.
- Email needs source or medium `email`, `e-mail`, `e_mail`, or `e mail`. `newsletter` as a medium does not qualify.
- Affiliate: `affiliate`. SMS: `sms`. Push: a medium ending in `push`.

## Google Ads

Keep auto-tagging on. It carries the click ID that GA4 and conversion import use, and linked Google Ads traffic is classified from Google Ads data. Add UTMs only for other tools that need them. If used, set them once in the account's final URL suffix. Never paste a `gclid` into a link.

## Meta

Use the ad's **URL parameters** field rather than the website URL:

```text
utm_source=facebook&utm_medium=paid_social&utm_campaign={{campaign.name}}&utm_content={{ad.name}}&utm_id={{campaign.id}}
```

Names in `{{...}}` bring the ad account's spelling into analytics, so campaign names must follow the standard too. IDs survive renaming. `{{site_source_name}}` separates placements but returns short codes such as `fb` and `ig`; use it only if reports map them. A dynamic value is fine in an ad template. In GA4 data, a literal `{{campaign.name}}` means it was not replaced.

## Everything else

- **Email tools** often add UTMs themselves. Use the tool or manual tags, not both.
- **Links within your own site** should carry no UTMs. They overwrite where the visitor came from. Use event parameters for banner tracking.
- **Redirects and short links** must keep the query string. Test the final address.
- **Order**: `https://site.com/page?utm_source=x#section`. UTMs after `#` are not in the query.
- **Influencers**: medium `influencer` keeps reports readable but is Unassigned in GA4's default channels. Either add a custom channel group, or use `paid_social` with the real platform as source and the creator in `utm_content`. Let the team choose one.
- **QR and print**: medium `qr` or `offline` becomes Unassigned by default. That is acceptable if the team adds a custom channel group.
- **Personal data**: no emails, phone numbers, names, or customer IDs. URLs end up in analytics, logs, and referrers.

Sources: [GA4 channel rules](https://support.google.com/analytics/answer/9756891), [GA4 URL parameters](https://support.google.com/analytics/answer/10917952), [traffic source processing](https://support.google.com/analytics/answer/11242841).
