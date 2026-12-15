# Verify and troubleshoot

Open **Manage → Configuration** for the source that received the installation. Owners and admins can refresh a row or use **Check all setup statuses**. Use the checks for the requested flow.

| Check | Evidence |
|---|---|
| **Tracking domain** | **Connected** in Setup, the expected CNAME, and a working HTTPS response |
| **Web Analytics** | **Data received** or **Verified**, plus the matching `page_view` in **Engagement → Events** |
| **Backend or mobile** | The test event appears in **Engagement → Events** with its source, occurrence time, parameters, and available session context |
| **AI Visibility** | A real, recognized bot visit appears for the source in **AI Visibility → Agents → Last Events** or **Pages** |

`Waiting for data` means a row has yet to verify activity. The overall **Setup Verification** badge can stay **In progress** when one flow is intentionally unused or awaiting an eligible visit. Report completion for the requested integration.

## Shell checks

From the skill directory, supply the collection Host and expected Target shown in Setup.

```bash
bash scripts/check_setup.sh measure.example.com --expected-cname target.example.net
```

For a browser setup, add `--check-tracker` and optionally `--site-url https://www.example.com/affected-page` to inspect the actual deployed page. The helper checks the tracker response and lists final CSP headers. Use the browser to confirm script execution, effective CSP, tracker IDs, and the collection request.

For an explicit Agent Events connectivity test, add `--probe-agent-events --tenant-id UUID --source-id UUID` with the two real source values. Supply `--agent-path /agent-events/` if Setup generates the trailing-slash path. This sends one synthetic POST to the collection host. A `204 user-agent-mismatch` shows that the endpoint filtered the probe. Forwarding and reporting need their own evidence. Exit `0` means no check failed, so review any WARN or SKIP. Exit `1` means a check failed. Exit `2` means invalid arguments or a missing prerequisite.

## Verify data

- **Web tracker or GTM.** Reload an affected page in DevTools outside GTM Preview. Confirm `tracker.js` and `POST /collect/` hit the right collection host. Check the tenant, source, and `page_view` in the batch. Check `data.accepted` or `data.skipped` if the response is visible, then confirm storage in **Engagement → Events**.
- **Web interactions.** Once the base event is verified, test a scroll milestone and an external HTTP(S) link. Check stored `scroll` with its `percent` and `outbound_click` with link fields. Hardal describes `scroll_depth` as an earlier tracker event, while its verification guide also mentions it. Check the installed tracker and the reported events before treating its absence as a failure.
- **Shopify.** Use the installed app's web pixel and confirm storefront events in **Engagement → Events**. Test the order path to discover the commerce events the current app sends before adding another sender.
- **Backend or mobile.** Check `202` and `data.accepted`. Open the stored event with the intended timestamp, source, parameters, and session. For a confirmed order, compare it to the test order in Commerce and check duplicate count.
- **AI Visibility.** Check the sender's deployment, route coverage, and status from the real request path. Match a recognized crawler event by source, time, and path. An installed sender with no eligible visit yet is awaiting crawler verification.

## Troubleshooting

| Symptom | Check |
|---|---|
| `tracker.js` fails HTTPS or returns 404 | Compare the URL with Setup and check the CNAME, TLS, and any proxy or redirect. |
| Tracker missing from Network | Check the deployed layout, consent gate, GTM trigger and publication, or the Shopify app installation. |
| CSP console error or script loads but event is blocked | Inspect both script and connection directives on the actual deployed page. See [CSP](csp.md). |
| `ERR_BLOCKED_BY_CLIENT` | Try a clean browser profile and check extensions. |
| `/collect` CORS error | Compare request URL, origin, redirects, and tracker configuration with the generated snippet. |
| `202` without a visible event | Inspect `data.accepted` and `data.skipped`. Compare tenant, source, test time, timezone, and report filters. |
| Duplicate views or purchases | Check every active sender, app pixel, route hook, and retry path. Assign one sender per event. |
| SPA records only the first page | Check `data-spa`, History API navigation, and actual URL changes. |
| Business event missing | Check that the confirmed action occurred and the tracker was ready when the event fired. Inspect the batch and report. |
| Server event skipped or rejected | Check application User-Agent, error details, `payload.sourceId`, and timestamp in milliseconds. See [server and mobile](server-mobile.md). |
| AI requests filtered or pending | Inspect response reason. Check original IP and User-Agent, route matching, and CDN cache coverage. Await an eligible crawler for report verification. |
| Returning users are anonymous unexpectedly | Check the CMP's current and saved choice and the tracker's [consent status](consent.md#verify). |
| **Domain missing** | [Configure the source domain](intake.md#dashboard-values). |

For support, share the source, collection host, timestamp and timezone, request ID when available, status, and a short description of the attempts. Redact secrets, cookies, raw personal data, and unnecessary request bodies from any screenshots or logs.

## Handoff

For a full setup, summarize in the conversation or in a file if requested. Use the rows relevant to the installation.

```text
Source and environment:
Scope:
Collection Host → expected CNAME Target:
Deployment and changed files:
Verified checks, with evidence and timestamps:
Pending checks and owner:
Relevant docs:
```

Sources: [Hardal Verify Your Setup](https://docs.usehardal.com/setup/verify-setup), [Events Overview](https://docs.usehardal.com/setup/events/overview), [Send Events](https://docs.usehardal.com/push/hardal), [Send Agent Events](https://docs.usehardal.com/push/agent-events).
