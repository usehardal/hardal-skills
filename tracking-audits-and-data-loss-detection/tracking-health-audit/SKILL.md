---
name: tracking-health-audit
description: Audit what a live website actually tracks - ad pixels, Google Tag Manager, GA4, cookies, and consent behaviour - and measure how much conversion data is missing. Use whenever someone asks if their tracking, pixel, GTM, cookie banner, or consent mode works, why conversions or purchases are missing or doubled, what tags a site runs, how much data they lose to consent or ad blockers, or wants a pre-launch or agency-handover tracking check, even if they only paste a URL.
---

# Tracking health audit

Find out what a site really sends, to whom, and under which consent choice. Then size the loss with the user's own numbers. The reader is usually a marketer without a data team, so finish with fixes they can hand to a developer.

Reply in the user's language. Keep tag names, event names, and dashboard labels as displayed.

## What each kind of evidence can prove

| Evidence | Proves | Cannot prove |
|---|---|---|
| Page source and public GTM container | A tag is referenced | That it fires |
| Browser network capture (HAR or browser tool) | Which requests left this browser, when, with which IDs and consent state | What a server sent, or what other visitors experience |
| Backend orders vs. tracked purchases | The size of the gap | The cause of the gap |

This matters because the common mistake is turning a source scan into a loss percentage. Label every finding with the evidence behind it, and treat server-side delivery as "not visible from here" until someone shows Events Manager, server logs, or a delivery report.

## Workflow

### 1. Scope

Start with the URL and proceed with whatever the user gave. Ask in one message for what is missing and useful: the main conversion, whether anything sends conversions from a server, and backend orders vs. GA4 purchases for the same dates. Audit sites the user owns or works on.

Files are fine. For anything missing, check whether GA4, Meta, or the shop system has an MCP connected in this session, then whether an official one exists. [data-sources.md](references/data-sources.md) has the order, the known servers, and what each can return.

### 2. Scan the source

```bash
python3 scripts/scan_site.py https://example.com https://example.com/product/x
```

Include a landing page and a product or form page. The script reads public HTML and GTM containers. If there is no network access, ask the user for a HAR and continue from step 3.

### 3. Capture real behaviour

Capture separate clean sessions, since consent from one contaminates the next:

1. `no_choice`: load the page and leave the banner alone
2. `reject`: refuse, then browse
3. `accept`: accept, then browse to the last safe step before purchase

Use a browser tool if one is available. Otherwise give the user the steps in [capture-guide.md](references/capture-guide.md). Do not place an order or submit a real form without the user's go-ahead. Choosing "accept" on the banner also needs their OK.

```bash
python3 scripts/analyze_har.py no_choice=a.har reject=b.har accept=c.har
```

HAR files hold cookies and tokens. The script prints names, never values. Do not paste raw HAR content into the report.

### 4. Interpret

Read [interpretation.md](references/interpretation.md) before judging consent signals, duplicates, or missing tags. Several normal patterns look like bugs, such as Google requests after a refusal under advanced consent mode.

### 5. Size the loss

With counts for the same period, time zone, and order definition:

```bash
python3 scripts/estimate_loss.py --backend-orders 1240 --tracked-orders 905 --aov 85 --currency EUR
```

Add `--consent-rate 0.62` to show how many visits sit behind a refusal. That is exposure, not lost conversions: people who refuse usually convert at a different rate, and modeling recovers some.

Without backend numbers, write "Loss not measured" and name the two numbers needed. An invented benchmark would undo the trust this audit is meant to build.

### 6. Report

```markdown
# Tracking health: [site]
**Verdict:** [one sentence: what works, what is broken, the measured gap or "not measured"]

## Fix first
| # | Problem | Evidence | Business effect | Fix | Owner |

## What runs
| Tool | ID | Source | No choice | Reject | Accept |

## Data gap
[Measured numbers and formula, or the inputs still needed]

## Not checked
[Server-side sends, checkout, app, other countries or browsers, untested consent states]
```

Rank by effect on the main conversion: missing or double purchase first, then consent violations, wrong IDs or values, missing match data, tidy-up. Keep "Fix first" to five rows. Each fix should say how to confirm it worked.

Describe consent findings as observed behaviour ("Meta fired before any choice") and suggest that the privacy owner reviews them. Whether that is unlawful depends on facts a scan cannot see.

Recommend server-side collection only when the evidence points to browser loss. A tag that is missing or doubled needs fixing first, because server-side delivery would copy the mistake.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
