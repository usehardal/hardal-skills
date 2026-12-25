# Requirements

Checked on Google's pages in December 2026. Google changed this area several times in 2026, so open the source before a build.

## What changed in 2026

- Enhanced conversions for web and for leads were combined into a single setting. It can accept data from website tags, Data Manager, and the API at once.
- From 15 June 2026, offline imports and enhanced conversions for leads go through the **Data Manager API**. Only developers who already uploaded through the Google Ads API may continue for a time. Old scripts and connectors can fail for this reason alone.

## Contact data

| Field | Before hashing |
|---|---|
| Email (preferred) | Trim, lowercase. Only for `gmail.com` and `googlemail.com`: remove dots before the @, and for API uploads also `+` and everything after it. Leave dots and `+` in all other addresses. |
| Phone | E.164 with `+` and country code: `+4915112345678`. Best together with an email. |
| Name and address | First name, last name, postal code, and country together. Street and city are optional. |

- Hash with SHA-256. Google's tags can hash for you. If a plain email is placed in the data layer for this, other tags on the page can read it too, so check who has access or hash it first.
- Hash once. A hash of a hash matches nobody.
- Leave a field out when it is empty. The hash of an empty text looks valid.
- Do not use placeholder or shop addresses such as `noreply@`.

## Web route

- Data must be on the page when the conversion fires. If the thank-you page has no email, keep it from the previous step.
- Send a transaction ID with every conversion. It is required when data is added through the API and prevents double counting.
- Google's API page says data can be added within 24 hours of the conversion.
- According to the API documentation, it does not work for clicks that carry only GBRAID or WBRAID.
- **Check in the browser:** in the request to `googleadservices.com/pagead/conversion/`, `em` should start with `tv.1~em` followed by a hash. `tv.1~em` alone means the field was empty.

## Leads and offline route

- Store the GCLID with the lead and send it along with the hashed contact data. It is required if no tag collects contact data on the form.
- Time limits after the last click: **90 days** with a GCLID, **63 days** for enhanced conversions for leads.
- Wait 4 to 6 hours after creating a conversion action before the first upload.
- Use a transaction ID. Sending it again changes the value; it does not add a sale. Removing a conversion is not supported in the Data Manager API.
- Include the time zone in every time value.

## Click IDs

- `gclid`: most clicks. `gbraid` and `wbraid`: some iOS journeys, without a personal identifier. Capture all three from the landing page URL.
- They are case-sensitive. Databases, spreadsheets, or clean-up rules that change letters destroy them.
- Store them in the CRM as text with at least 255 characters, together with the click time. Keep the last one and do not overwrite it with an empty value.
- Storing click IDs needs the visitor's consent in the same way as other advertising identifiers. Let the privacy owner confirm.

## Consent in Europe

- Google requires valid consent in the EEA, the UK, and Switzerland, and records of it.
- Consent mode has `ad_storage`, `analytics_storage`, `ad_user_data`, and `ad_personalization`. `ad_user_data` covers sending user data to Google for advertising.
- For uploads, store the consent state with the lead and send it with the event. Leave out people who refused.

## After launch

- Tag diagnostics appear after about 48 to 72 hours.
- The effect is visible after about 30 days.
- Compare conversions with the shop or CRM. A sudden jump above real sales points to double counting.

Sources: [about enhanced conversions](https://support.google.com/google-ads/answer/9888656), [Google tag setup](https://support.google.com/google-ads/answer/13258081), [GTM setup](https://support.google.com/google-ads/answer/13262500), [API for web](https://developers.google.com/google-ads/api/docs/conversions/enhanced-conversions/web), [for leads](https://support.google.com/google-ads/answer/15713840), [import guidelines](https://support.google.com/google-ads/answer/15081888), [Data Manager API](https://developers.google.com/data-manager/api/devguides/events/google-ads/offline), [consent mode](https://developers.google.com/tag-platform/security/guides/consent), [EU consent policy](https://www.google.com/about/company/user-consent-policy/).
