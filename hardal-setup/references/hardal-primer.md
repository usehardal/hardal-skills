# Hardal primer (background for explanations)

Use this to answer "what/why" questions in plain language. Don't recite it; pull the one or two sentences that answer the user's question.

## What Hardal is

Hardal (https://usehardal.com) calls itself a **first-party data and agentic analytics platform**. It collects data **server-side** from websites, apps, backends and AI agents through the customer's **own domain**. It reports on traffic, attribution, funnels, commerce, leads and AI-agent visits, and can forward cleaned events server-side to ad and analytics platforms (Meta CAPI, TikTok Events API, GA4, Google Ads and others). Customers are mostly mid-market and enterprise brands (e-commerce, automotive, travel, finance, gaming). It's ISO 27001/27701 certified, with GDPR and KVKK oriented data handling and regional hosting options.

Modules you may mention:
- **Web Analytics**: Overview, Events, Sessions, Funnels, Acquisition/Campaigns, Commerce, Leads, Attribution. https://usehardal.com/analytics
- **AI Visibility**: which AI agents read which pages; agent traffic kept separate from human analytics. https://usehardal.com/ai-visibility
- **Destinations**: server-side delivery to ad/analytics platforms, consent-aware. https://usehardal.com/destinations
- **Server-side hosting**: managed sGTM, Meta CAPI Gateway, TikTok gateway. https://usehardal.com/server-side-hosting
- **Hardal MCP**: read-only access to your analytics from AI assistants. https://usehardal.com/mcp
- **Shopify app**: https://apps.shopify.com/hardal

## Glossary

| Term | Plain meaning |
|---|---|
| **Organization** | The company or agency account; members have roles Owner / Admin / Viewer |
| **Tenant** | A reporting workspace, usually one brand. Has the **Tenant ID** (UUID), report type (Default / Commerce / Lead), attribution settings, and the **collection hostname prefix** (default `collect`) |
| **Source** | One place data comes from inside a tenant, e.g. a website or app, with its own **Source ID** (UUID) and domain. Status Active / Paused / Archived |
| **Tracking domain / collection host / first-party URL** | `<prefix>.<source domain>`, e.g. `collect.example.com`, connected by CNAME. Serves `tracker.js`, `/collect`, `/agent-events` |
| **tracker.js** | The web script; JS API `hrd.track()`, `hrd.consent()`, `hrd.consentStatus()`, `hrd.identify()` |
| **/collect** | Endpoint for web, mobile and backend events |
| **/agent-events** | Endpoint for AI Visibility (server-side request metadata) |
| **Standard events** | Predefined names and params (`purchase`, `generate_lead`, `add_to_cart`…) |
| **Custom events** | Your own names when no standard event fits |
| **Key Events / conversion events** | Events you mark as important for engagement or campaign credit (separate settings) |
| **Trainers / Searchers / Fetchers** | AI agent roles: training crawlers (GPTBot, ClaudeBot), AI search indexers (OAI-SearchBot, PerplexityBot), live user-triggered fetches (ChatGPT-User, Claude-User) |
| **Legacy** | The older Hardal platform: "Signal", `data-website-id`, `hardal.track()`, `/hardal` script, `app.usehardal.com`. Don't mix legacy instructions into a current setup. If a user sees *Signal URL / Signal ID*, they're in legacy mode |

Dashboard: https://app.hardal.ai. Setup lives under **Manage → Configuration**.

## The "why" talking points

**Why server-side / first-party?**
- Browser tracking pixels are increasingly blocked or cut short by ad blockers, Safari ITP and privacy features, so platforms see fewer conversions than really happened.
- Collecting on your own domain and processing on the server means fewer blocked requests and more complete data.
- Backend events (payment confirmed, CRM lead) count even if the visitor closed the tab.
- You control what's sent onward: hash, mask or strip fields before any vendor sees them.
- One script instead of many vendor pixels → lighter pages.

**Why the CNAME?** It connects the source's first-party collection hostname. Hardal provisions HTTPS after DNS verification. See [collection domain setup](custom-domain-dns.md).

**Why events?** Auto-tracking covers page views, scroll and outbound clicks. Revenue, leads, funnels, attribution and ad-platform forwarding all need the business events.

**Why AI Visibility?** Many agents request pages without running browser JavaScript. Server or CDN forwarding measures the recognized agents and public paths they reached during the selected time range.

**Why consent wiring?** Hardal can measure anonymously when the implementation permits it. A granted choice allows identity processing. A denied choice clears an existing identity cookie. Synchronize the current choice and follow the customer's collection policy. See [web consent](consent.md).

## Honesty rules

- Hardal's own material says server-side tracking **does not bypass consent** and that a CNAME alone **does not guarantee** longer cookie life. Don't claim otherwise.
- Don't quote recovery percentages or pricing. If they ask about results, Hardal's site lists customer-reported case studies (https://usehardal.com/customers). Call them customer-reported.
- Don't give legal advice on GDPR/KVKK; say requirements depend on their implementation and applicable law, and suggest their DPO/legal team.
- If docs and dashboard disagree, **the dashboard's generated values win** (they're specific to the customer's source).
