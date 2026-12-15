# Backend and mobile event collection

Use the Hardal HTTP collection API for confirmed backend actions such as purchases and CRM leads, or for iOS, Android, and cross-platform app events. Reuse the connected collection host when adding this sender to a web integration. Both start with one event in a test source.

## Request contract

Send `POST https://<COLLECTION_HOST>/collect` using the dashboard's collection URL.

| Field | Value |
|---|---|
| `Content-Type` | `application/json` |
| `User-Agent` | The application's user agent or the original client user agent when forwarding a request |
| `x-hrd-session-id` | Optional UUID. Reuse it for the current app session or pass the available originating web session UUID. |
| `x-hrd-consent` | Use `granted` only when permitted. Use `denied` for declined or unknown identity consent when anonymous collection is allowed. |
| `X-Forwarded-For` | Optional original client IP from a trusted request context when permitted by consent and policy |

Send a top-level `tenantId`, `type`, and `eventName`, with `sourceId` and the original event timestamp in Unix milliseconds inside `payload`. Put event properties in `payload.data`. To batch, use top-level `tenantId` and an `events` array with an individual `type`, `eventName`, and `payload` per entry. See [Send Events](https://docs.usehardal.com/push/hardal) for the available fields. Keep any queued event's original occurrence time on retry. A server event without originating session context will have its own grouping.

## Send one test event

Use the approved test source, a real application User-Agent, and one UUID for this test session. For mobile, start with `app_open` and use the language sample in [Mobile Setup](https://docs.usehardal.com/setup/mobile). This backend example creates a new test event at the time the command runs.

```bash
EVENT_TIME_MS=$(($(date +%s) * 1000))
curl -i --request POST "https://<COLLECTION_HOST>/collect" \
  --header "Content-Type: application/json" \
  --header "User-Agent: ${USER_AGENT:?Set USER_AGENT to the application User-Agent}" \
  --header "x-hrd-session-id: ${SESSION_ID:?Set SESSION_ID to the current session UUID}" \
  --header "x-hrd-consent: denied" \
  --data-binary @- <<JSON
{
  "tenantId": "<TENANT_ID>",
  "type": "event",
  "eventName": "generate_lead",
  "payload": {
    "sourceId": "<SOURCE_ID>",
    "timestamp": $EVENT_TIME_MS,
    "data": { "lead_id": "TEST-LEAD-001", "lead_source": "crm" }
  }
}
JSON
```

## Deliver each business outcome once

For a server-confirmed purchase, choose the authoritative completed order state and one sender. Use the stable order ID as `transaction_id`. Implement duplicate prevention at that sender to cover repeated webhooks, worker retries, and browser reloads if the browser owns the event. Hardal does not deduplicate submissions by a shared transaction ID alone. Treat a timeout after submission as uncertain and reconcile before replaying the event. Keep the original occurrence time and available originating session on delayed delivery.

[Business event planning](events.md) covers event names, parameters, and ownership. [Hardal Server-Confirmed Purchases](https://docs.usehardal.com/setup/events/guides/server-confirmed-purchases) covers the purchase contract and verification.

## Verify

Check for HTTP `202` and `data.accepted` in the response. `data.skipped: true` means it was ignored. Read the returned reason and check the original or application User-Agent. For `400`, read the error details and compare the required fields and IDs against Setup.

Open **Engagement → Events** for the same source and a range that includes the original timestamp. Verify the event, parameters, and expected session context. For a purchase, check Commerce and look for duplicate records for the same order. Use the [verification guide](verify-troubleshoot.md) if a test event is accepted but stays absent.

Sources: [API & Server-side Setup](https://docs.usehardal.com/setup/api), [Mobile Setup](https://docs.usehardal.com/setup/mobile), [Send Events](https://docs.usehardal.com/push/hardal).
