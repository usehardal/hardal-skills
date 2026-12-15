# Set up AI Visibility

Use this for AI-only collection or when adding crawler measurement to an existing Hardal setup. Start with the source's connected collection host and the active collection URL, Tenant ID, and Source ID from Setup. The sender runs where the original page request is visible.

AI Visibility records eligible agent visits and the public paths they reached. Explain Trainer, Searcher, and Fetcher as roles when useful. Use recorded crawler coverage to identify which pages an agent reached during the selected time range. Treat citations, human referrals, and conversion intent as separate measurements.

Docs: [AI Visibility Setup](https://docs.usehardal.com/setup/ai-visibility), [Installation Examples](https://docs.usehardal.com/setup/ai-visibility-cdn), [Send Agent Events](https://docs.usehardal.com/push/agent-events).

## Pick the collection point

Ask: "Where does your site run, and what sits in front of it?" Then:

| Their setup | Path | Source |
|---|---|---|
| Cloudflare proxies the website (orange cloud on `www`/apex) | **Cloudflare Worker** on the website route | Generated in dashboard |
| Next.js on Vercel or self-hosted | **`proxy.ts`** (Next 16+) / **`middleware.ts`** (Next ≤15) | Dashboard generates only `proxy.ts` (see Next.js notes below) |
| Node.js / Express server | **Express middleware** `hardalAgentEvents` | Generated in dashboard |
| Netlify | **Edge Function** | Full code below (Hardal docs) |
| AWS CloudFront | Real-time logs → Kinesis → Lambda consumer | Field mapping below |
| Azure Front Door | Access logs → Event Hubs → Function | Field mapping below |
| Any other backend (PHP, Python, Go, Rails…) | **HTTP API**: POST per page request from middleware | Request format below |
| Shopify-hosted Online Store | Confirm whether a customer-controlled layer sees the original requests. The documented Shopify example covers headless storefronts. | — |
| Static hosting with no server or edge logic (e.g. GitHub Pages) | Requires an edge or server under the customer’s control that sees the requests | — |

**More than one layer?** Collect at the outermost configurable layer that sees the original visitor and the public page requests, including cache hits where relevant. For a proxied website in front of Vercel, prefer the Worker if that is the layer with the reliable original request. Confirm proxy topology from the deployment settings and use the platform's trusted client IP source.

**Next.js version.** The dashboard generates `proxy.ts` with `export function proxy` for every Next.js version. On Next.js 16+, use it as generated. On Next.js 15 and older, rename the file to `middleware.ts` and the exported function to `middleware`. Keep everything else unchanged. Merge with existing routing or auth, preserve the matcher and return behavior, and verify a covered route in the deployed runtime.

**Get the generated code from the dashboard:** **Manage → Configuration → (source) → Installation → 4 AI Visibility** → tabs **HTTP API / Next.js / Node.js / Cloudflare** → **Copy**. It already contains their collection URL, Tenant ID and Source ID. Ask the user to paste it to you if you need to merge it into their code (e.g. an existing `proxy.ts` / `middleware.ts` / Worker). Don't hand-write a replacement for the generated Next.js, Node or Cloudflare code when the generated one is available.

## Forward only the required metadata
- **One forwarding path per request.** Don't run Worker *and* middleware, or visits double-count.
- **Scope to public page routes.** Forward only eligible GET/HEAD requests. Keep the dashboard-generated forwarding code unchanged when merging it, including how it sends the path. Leave private routes, static assets, cookies, and authorization headers out of the payload.
- **Use the real client IP** from a trusted source: `CF-Connecting-IP` on Cloudflare, Netlify `context.ip`, Express `req.ip` with `trust proxy` configured correctly, Vercel's forwarded header. Never trust an arbitrary `X-Forwarded-For` the client could set.
- **Send in the background** using the platform lifecycle API, such as `waitUntil`, and a bounded timeout. Record status and sanitized diagnostics. Keep raw IP addresses and full user agents out of debug logs.
- If the CDN serves cached pages without hitting the origin, origin middleware won't see those requests. Collect at the CDN instead.
- Cloudflare: keep the `collect.` hostname **separate** from the Worker route (route the Worker on `www.example.com/*`, not on `collect.`).
- Next.js: merge into an existing proxy/middleware instead of replacing it, and check the `matcher` covers public pages.

## Request format (HTTP API / any backend)

```
POST https://<COLLECT_HOST>/agent-events
Content-Type: application/json
tenant-id: <TENANT_ID>
```
```json
{
  "path": "/pricing",
  "ip": "<original client IP>",
  "userAgent": "<raw User-Agent header>",
  "eventTime": "2026-04-29T15:12:17.836Z",
  "sourceId": "<SOURCE_ID>"
}
```

All five body fields are required. `eventTime` is ISO 8601 (the request time, not processing time). The docs write `/agent-events` and the dashboard writes `/agent-events/`; both forms appear in Hardal's own examples. Prefer whatever the dashboard generated.

Example request shape. In a deployed sender, read the actual request data from the platform. For a connectivity test, use the opt-in probe described below.

```bash
curl --request POST 'https://<COLLECT_HOST>/agent-events/' \
  --header 'Content-Type: application/json' \
  --header 'tenant-id: <TENANT_ID>' \
  --data @- <<JSON
{
  "sourceId": "<SOURCE_ID>",
  "path": "/pricing",
  "ip": "203.0.113.10",
  "userAgent": "Original-Request-User-Agent",
  "eventTime": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
}
JSON
```

### Netlify Edge Function (verbatim from Hardal docs, values filled)
`netlify/edge-functions/hardal-agent-events.js`, then update `config.path` to their public routes:

```javascript
const endpoint = "https://<COLLECT_HOST>/agent-events";
const tenantId = "<TENANT_ID>";
const sourceId = "<SOURCE_ID>";

export const config = {
  path: ["/", "/docs/getting-started", "/products/example"],
  method: ["GET", "HEAD"],
};

export default function captureAgentRequest(request, context) {
  const userAgent = request.headers.get("user-agent");
  if (!context.ip || !userAgent) return;

  const body = {
    path: new URL(request.url).pathname,
    ip: context.ip,
    userAgent,
    eventTime: new Date().toISOString(),
    sourceId,
  };

  context.waitUntil(
    fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", "tenant-id": tenantId },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(3000),
    }).then((response) => {
      if (!response.ok) console.error("Hardal agent forwarding failed", response.status);
    }).catch((error) => console.error("Hardal agent forwarding failed", error.message))
  );
}
```

### Log-based CDNs (CloudFront / Azure Front Door)

| Hardal field | CloudFront real-time logs | Azure Front Door access logs |
|---|---|---|
| `path` | `cs-uri-stem` | pathname of `RequestUri` |
| `ip` | `c-ip` | `SocketIp` |
| `userAgent` | `cs-user-agent` | `UserAgent` |
| `eventTime` | `timestamp` → ISO 8601 | `Time` → ISO 8601 |
| `sourceId` | Source ID | Source ID |

CloudFront: real-time logs at 100% sampling → Kinesis → Lambda; include `x-host-header` and `cs-method` and filter to the site host and page requests. Azure: Front Door Access Log → Event Hubs → Function reading `records`. One POST per eligible record. Link the [examples page](https://docs.usehardal.com/setup/ai-visibility-cdn) for the details.

## Verify

- A `202` means the endpoint accepted the event for processing. An empty `204` means the request was filtered. Inspect `X-Agent-Event-Rejection-Reason`: `user-agent-mismatch` is expected for an ordinary visitor, `ip-mismatch` calls for checking the original IP from the trusted proxy, and `verification-unavailable` means verification could not complete. For `400`, inspect request fields, IDs, and error details.
- For a deliberate connectivity test, [the shell helper](../scripts/check_setup.sh) sends one ordinary test request only with `--probe-agent-events` and both UUIDs. `204 user-agent-mismatch` confirms the probe reached a filtering endpoint. Verify forwarding from the actual CDN/server and the report separately.
- In **Setup Status → AI Visibility**, use **Check AI Visibility data**. Verify a real, recognized crawler visit in **AI Visibility → Agents → Last Events** or **Pages**. Match the source, time, agent, and path. If the forwarding is deployed and no eligible crawler has arrived, report the integration as awaiting crawler verification.

## After it's live (what to look at)

Point them to the report and two quick wins: [audit important page coverage](https://docs.usehardal.com/user-guide/ai-visibility/guides/audit-ai-page-coverage) (key pages with no Searcher visits) and [agent roles](https://docs.usehardal.com/user-guide/ai-visibility/guides/identify-ai-crawlers) (Trainer vs Searcher vs Fetcher) before drawing conclusions. Blog explainers: https://usehardal.com/ai-crawler-traffic-for-marketers, https://usehardal.com/blog/how-to-measure-chatgpt-user-traffic.
