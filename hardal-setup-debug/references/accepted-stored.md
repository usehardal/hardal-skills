# Acceptance and storage

## Collection response

Match the existing request to the intended source and event. Read `data.accepted`, `data.skipped`, and any returned reason. For mobile or backend, check HTTP `202` as well. An HTTP success alone does not confirm that the event was accepted. Use the AI Visibility module for `/agent-events` responses.

## Stored event

- In **Engagement → Events**, check the intended source, range, timezone, and filters. For Web/GTM and Shopify, match a fresh `page_view` to its occurrence time. Stale traffic or traffic from another source does not count. Use the platform module for app, server, or crawler evidence.
- For e-commerce, check that `purchase` appears once and includes `order_id` or `transaction_id`, numeric `value`, and currency. For zero revenue, distinguish an intentional zero from an empty or incorrectly mapped value. Compare the observed sender fields with the stored event and **Commerce** where applicable.
- For a missing purchase, use existing evidence to check whether the confirmation page closed before delivery. For duplicates, trace which senders emitted the same business action and hand off to the owner of the confirmed duplicate path.
- For server-side GTM (sGTM), check whether the sender forwards the original visitor IP through `X-Forwarded-For` from a trusted hop, the original `User-Agent`, and the current consent state where policy permits. Missing country/city often reflects IP forwarding, and missing source/medium often reflects attribution. Neither field alone proves the install is broken.

If acceptance is confirmed but storage remains unconfirmed, give Hardal support the sanitized response status, source label, event type, and occurrence time with timezone. Ask the sender owner for missing response evidence and the dashboard owner for missing storage evidence.
