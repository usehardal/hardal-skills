---
name: b2b-measurement-setup-builder
description: Build a lean measurement plan for a new or early B2B SaaS product, covering which events to track, where to send them from, what to store with each lead and user, which tools to use, and in which order to build. Use whenever a startup sets up tracking from zero, launches a product, asks which events matter, picks analytics tools, or has events everywhere without a plan, even if they only say "we just launched, what should we measure?".
---

# B2B measurement setup builder

Give an early team a plan that fits on two pages and can be built in days. Most startups track too much and still cannot answer where their customers come from.

Reply in the user's language.

First check that this fits: for a large tracking plan with names for many channels, use `event-naming-spec-builder` when it is available.

## Workflow

### 1. Ask at most six questions

1. How do people buy: on their own (trial, free plan), through a demo, or both?
2. Which three decisions should the numbers support in the next three months?
3. Which tools exist (website, auth, payment, CRM, analytics, booking)?
4. How many sign-ups or demos a month, and which channels?
5. Website and app: same domain, subdomain, or different domains?
6. Who will build it, and how much time is there?

If a code repository is open, read existing tracking calls first. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Choose eight to twelve events

Start from [event-plan.csv](assets/event-plan.csv) and delete what does not serve a decision. Core for most:

- Website: page view, `pricing_viewed`, `demo_clicked`
- Lead: `generate_lead`, `meeting_booked`, `meeting_held`, `lead_qualified`
- Product: `sign_up`, `trial_started`, one `activated`, `subscription_started`, `subscription_cancelled`

**Rule for the place:** if the backend or CRM decides whether it happened, send it from there. If only the browser sees it, send it from there. Never both without a shared event ID.

### 3. Plan the IDs and the source

This matters more than the events, because it cannot be added later:

- One user ID and one account ID, not the email, in every event after sign-up
- First source, latest source, landing page, click IDs, and time, stored with each lead and user
- Company domain on leads and accounts
- Consent choice with time

Rules for cross-domain, CRM fields, and consent are in [platform-rules.md](references/platform-rules.md).

### 4. Pick tools

Use what is there. An early team usually needs one website and attribution tool, one product analytics tool, the CRM, and the payment tool. One tool can do two jobs. Compare on: is the data kept long enough for the sales cycle, EU storage, export, price at ten times the volume, and startup programmes. Name two options with reasons, and do not present one vendor as the only way.

### 5. Order of work

Week 1: IDs, source fields, `sign_up` or `generate_lead` from the backend, consent. Week 2: activation and payment, CRM stages. Week 3: one dashboard with five numbers, a test of every event. Later: signals to ad platforms, once there are enough qualified leads.

## Output

```markdown
# Measurement plan: [product]
**Decisions it supports:** 1. ... 2. ... 3. ...

## Events
| Event | When exactly | Sent from | Properties | Decision |
## Stored with each lead and user
| Field | Filled when | May it change? |
## Tools
| Job | Tool | Why | Alternative |
## Three weeks
| Week | Task | Owner | Done when |
## Five numbers for Monday
## Not now
[what we leave out, and when to add it]
```

Also save the filled event plan as CSV for the developer. Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
