# Collecting evidence

## Marketer, no developer needed

In **Events Manager**, select the dataset, open the main conversion event, and choose **View details**. Capture:

- Event Match Quality score and the date range
- the list of parameters with their coverage
- the event deduplication or event coverage section
- anything under **Diagnostics**

Labels move between releases. If one is missing, describe the information needed instead of insisting on the label.

## Developer

Export 50 to 500 recent server events per important event, after hashing and exactly as sent to Meta. Include `event_name`, `event_time`, `event_id`, `action_source`, `event_source_url`, and `user_data`. Remove the access token. A file may be a list, JSON Lines, or a request body with `data`.

For browser events, record `event_name` and `event_id` (the `eventID` passed to `fbq`) for the same visits. In the Network panel these are `ev` and `eid` on requests to `facebook.com/tr`.

## Dataset Quality API

`GET https://graph.facebook.com/<VERSION>/dataset_quality` with `dataset_id` and fields such as:

```text
web{event_name,event_match_quality{composite_score,match_key_feedback{identifier,coverage{percentage}}},event_coverage{percentage,goal_percentage},dedupe_key_feedback{dedupe_key,browser_events_with_dedupe_key{percentage},server_events_with_dedupe_key{percentage}}}
```

The person running it uses their own token and shares only the response. EMQ here covers web events. Check the current field list in [Meta's documentation](https://developers.facebook.com/docs/marketing-api/conversions-api/dataset-quality-api) if a field is refused.
