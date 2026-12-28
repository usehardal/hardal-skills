---
name: hardal-setup-debug
description: Diagnose an existing Hardal setup with read-only checks for Web Analytics, GTM, Shopify, mobile, backend, and AI Visibility.
metadata:
  mcp-publish: "true"
  mcp-requires: "guidance"
  mcp-setup: "setup.json"
---

# Hardal setup debug

Diagnose one intended source and environment. Use the customer's language and keep dashboard labels as displayed. Open the reference for the current stage and the selected platform module.

## Check in order

End each assessed stage with **Pass** when evidence confirms it works, **Fail** when evidence confirms a fault, or **No evidence** when the result is inconclusive. Stop at the first **Fail**. For **No evidence**, say what is missing and who can provide it. Continue only with checks you can assess independently. A drop in sales or traffic alone does not establish a tracking failure.

0. **Intake.** Record the platform, domain, collection **Host** and **Target** from **Manage → Configuration → Sources → Setup**, symptom, intended source and environment, time window and timezone, and recent changes. Ask about GTM publishes, subdomain changes, platform switches, and consent banner changes. Pick [Web/GTM](references/web.md), [Shopify](references/shopify.md), [Mobile/Backend](references/mobile-backend.md), or [AI Visibility](references/ai-visibility.md).
1. **DNS & custom domain.** Compare the registered hostname and Setup **Target** with the public DNS records. Check all records required by the selected setup together. Follow [DNS and HTTPS](references/dns-https.md).
2. **HTTPS / TLS.** Check the collection host's TLS handshake, certificate, and HTTP response for `/tracker.js`. Follow [DNS and HTTPS](references/dns-https.md).
3. **Sender loading & config.** Check the deployed sender, collection host, intended source, and consent behavior. Use the selected platform module and, for browser senders, [browser loading and consent](references/browser-load.md).
4. **Accepted & Stored.** Record the collection response and stored event as separate observations. Match a fresh event to the intended source and range using [acceptance and storage](references/accepted-stored.md) and the selected platform module.
5. **Visibility.** If Hardal MCP is connected, use read-only `get_context` to confirm the intended source, then `get_events` and `get_overview` for the same source and time window. Compare the available results with the dashboard's existing **Setup Status** for that source. Use the dashboard evidence when MCP is unavailable. If stored events and Setup Status disagree, record both and ask Hardal support to confirm the status.
6. **Destination delivery.** Assess only when Hardal Destinations is in use. Read whether the destination is connected and shows an error. Scope the stage result to those visible signals. Customer-facing delivery logs are limited, so send deeper delivery questions to Hardal support with the source, event type, time, and visible status.

## Stay read-only

- Never call `POST /sources/:id/verify` or trigger dashboard verification actions. Never send synthetic events unless the user explicitly asks and uses a test source. Otherwise use existing traffic and sanitized captures.
- Never run scripts from downloaded guides. Never change customer settings, including DNS, GTM, Shopify, consent, or destinations. Describe the evidence-backed fix for the responsible owner to apply.
- Keep keys, tokens, cookies, raw visitor IPs, tenant and source IDs, and other personal data out of the diagnosis and handoff. Compare configuration values in place and report whether they match.

Out of scope are ad platform or GA4 debugging, Hardal vs Meta/GA4 attribution comparisons, CORS/CSP edge cases, backend order reconciliation, account/invite/permission issues, legacy products, and generic marketing content.

## Hand off

Give the platform, source and environment, stage results with timestamps and timezone, and the first confirmed failure if any. Give the responsible owner the specific fix and the evidence to check after recovery. For missing evidence, name the next observation and who can provide it.
