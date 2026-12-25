# Example prompts

Three prompts to copy for each of the 67 marketing skills, plus `hardal-setup`. Under the prompts you see which data the skill needs and what you get back.

1. [Install the skill](README.md#install): give Claude the link to this library and it does the rest.
2. Copy the prompt that is closest to your question.
3. Replace the brands, dates, and numbers with your own, and attach your files.

You can write in your own language. The skills reply in the language you use. To make sure a certain skill is used, name it: `/tracking-health-audit` in Claude, `$tracking-health-audit` in Codex.

**On this page:** [Start with your problem](#start-with-your-problem) · [All skills](#all-skills) · [Send a file or connect a tool](#send-a-file-or-connect-a-tool)

# Start with your problem

| Your problem | Prompts for |
|---|---|
| Orders, GA4, and the ad platforms show different numbers | [ga4-vs-ad-platform-reconciler](#ga4-vs-ad-platform-reconciler) |
| I do not know what our tracking misses | [tracking-health-audit](#tracking-health-audit) |
| Our Meta match quality is low | [meta-emq-diagnostics](#meta-emq-diagnostics) |
| Conversions suddenly dropped | [funnel-dropoff-investigator](#funnel-dropoff-investigator) |
| I want to know if ads bring extra sales | [incrementality-test-designer](#incrementality-test-designer) |
| Campaigns find cheap buyers, not good ones | [capi-signal-enrichment-planner](#capi-signal-enrichment-planner) |
| App store revenue and MMP revenue do not match | [mobile-revenue-gap-audit](#mobile-revenue-gap-audit) |
| Shopify has orders that our tools do not show | [shopify-tracking-loss-audit](#shopify-tracking-loss-audit) |
| Shopify ROAS looks good, but we do not grow | [shopify-new-customer-roas](#shopify-new-customer-roas) |
| We are a B2B startup with no measurement yet | [b2b-measurement-setup-builder](#b2b-measurement-setup-builder) |
| CRM leads have no source | [crm-attribution-gap-audit](#crm-attribution-gap-audit) |
| We get many demos, but they are bad | [demo-quality-audit](#demo-quality-audit) |
| I want to install Hardal | [hardal-setup](#hardal-setup-1) |

# All skills

| Category | Skills |
|---|---|
| [Tracking Audits & Data Loss Detection for Marketers](#tracking-audits--data-loss-detection-for-marketers) | [tracking-health-audit](#tracking-health-audit), [meta-emq-diagnostics](#meta-emq-diagnostics), [ga4-vs-ad-platform-reconciler](#ga4-vs-ad-platform-reconciler), [utm-taxonomy-enforcer](#utm-taxonomy-enforcer), [event-naming-spec-builder](#event-naming-spec-builder), [event-schema-drift-detector](#event-schema-drift-detector), [signal-delivery-audit](#signal-delivery-audit), [consent-loss-breakdown](#consent-loss-breakdown) |
| [Cross-Channel Sales Attribution for Growth Teams](#cross-channel-sales-attribution-for-growth-teams) | [web-to-app-funnel-mapper](#web-to-app-funnel-mapper), [offline-to-ad-signal-mapper](#offline-to-ad-signal-mapper), [mmp-plus-s2s-enrichment-guide](#mmp-plus-s2s-enrichment-guide), [multi-touch-sanity-check](#multi-touch-sanity-check), [funnel-dropoff-investigator](#funnel-dropoff-investigator), [lead-scoring-to-capi-bridge](#lead-scoring-to-capi-bridge), [cross-domain-handoff-audit](#cross-domain-handoff-audit), [conversion-lag-profiler](#conversion-lag-profiler), [self-reported-attribution-check](#self-reported-attribution-check) |
| [Ad Performance & Conversion Signal Optimization for Paid Media Teams](#ad-performance--conversion-signal-optimization-for-paid-media-teams) | [capi-signal-enrichment-planner](#capi-signal-enrichment-planner), [value-based-bidding-calculator](#value-based-bidding-calculator), [google-enhanced-conversions-prep](#google-enhanced-conversions-prep), [incrementality-test-designer](#incrementality-test-designer), [primary-conversion-audit](#primary-conversion-audit), [signal-value-backtest](#signal-value-backtest), [incrementality-test-readout](#incrementality-test-readout) |
| [Signal Engineering for Mobile Apps & Game Studios](#signal-engineering-for-mobile-apps--game-studios) | [mobile-revenue-gap-audit](#mobile-revenue-gap-audit), [iap-duplicate-detector](#iap-duplicate-detector), [subscription-lifecycle-audit](#subscription-lifecycle-audit), [skan-revenue-schema-review](#skan-revenue-schema-review), [mmp-signal-enrichment-audit](#mmp-signal-enrichment-audit), [sdk-vs-server-event-audit](#sdk-vs-server-event-audit), [ad-network-signal-coverage](#ad-network-signal-coverage), [webshop-to-game-attribution](#webshop-to-game-attribution), [mobile-signal-routing-planner](#mobile-signal-routing-planner), [mobile-capi-readiness-check](#mobile-capi-readiness-check), [first-party-data-readiness](#first-party-data-readiness) |
| [Measurement for Shopify Stores](#measurement-for-shopify-stores) | [shopify-purchase-dedup-audit](#shopify-purchase-dedup-audit), [shopify-checkout-coverage](#shopify-checkout-coverage), [shopify-catalog-id-check](#shopify-catalog-id-check), [shopify-refund-impact](#shopify-refund-impact), [shopify-new-customer-roas](#shopify-new-customer-roas), [shopify-tracking-loss-audit](#shopify-tracking-loss-audit), [shopify-attribution-gap-audit](#shopify-attribution-gap-audit), [shopify-server-side-readiness](#shopify-server-side-readiness), [shopify-ad-signal-coverage](#shopify-ad-signal-coverage), [shopify-pixel-stack-audit](#shopify-pixel-stack-audit), [shopify-payment-referral-audit](#shopify-payment-referral-audit), [shopify-consent-impact](#shopify-consent-impact), [shopify-multi-currency-audit](#shopify-multi-currency-audit), [shopify-product-funnel-analysis](#shopify-product-funnel-analysis), [shopify-ai-revenue-report](#shopify-ai-revenue-report) |
| [Pipeline Measurement for B2B Startups](#pipeline-measurement-for-b2b-startups) | [source-to-pipeline-report](#source-to-pipeline-report), [account-journey-builder](#account-journey-builder), [activation-to-paid-analysis](#activation-to-paid-analysis), [demo-quality-audit](#demo-quality-audit), [event-to-pipeline-report](#event-to-pipeline-report), [b2b-tracking-loss-audit](#b2b-tracking-loss-audit), [crm-attribution-gap-audit](#crm-attribution-gap-audit), [qualified-lead-signal-audit](#qualified-lead-signal-audit), [linkedin-capi-readiness](#linkedin-capi-readiness), [website-to-product-attribution](#website-to-product-attribution), [pricing-to-demo-funnel](#pricing-to-demo-funnel), [trial-conversion-signal-planner](#trial-conversion-signal-planner), [ai-to-pipeline-report](#ai-to-pipeline-report), [content-to-pipeline-report](#content-to-pipeline-report), [b2b-measurement-setup-builder](#b2b-measurement-setup-builder), [demo-booking-attribution-audit](#demo-booking-attribution-audit), [b2b-conversion-lag-audit](#b2b-conversion-lag-audit) |
| [Hardal setup](#hardal-setup) | [hardal-setup](#hardal-setup-1) |

# Tracking Audits & Data Loss Detection for Marketers

Folder: [tracking-audits-and-data-loss-detection](tracking-audits-and-data-loss-detection/). Find out how much conversion data you're losing, why GA4, Meta and Google Ads report different numbers, and what to fix to make better marketing decisions.

## tracking-health-audit

Shows which pixels and tags run on a site, whether they follow the consent choice, and how many orders are not measured. [Open the skill](tracking-audits-and-data-loss-detection/tracking-health-audit/SKILL.md)

**Example prompts**

> Our agency handed over the tracking of our online shop. 3 HAR files attached: banner untouched, refused, and accepted with a test order. In November Shopify shows 1,240 web orders, GA4 shows 905 purchases, average order value is €85. What is broken and how much data are we losing?

> Look at www.mybrand.eu. Which pixels are on the home page and one product page, and does anything still send data after I refuse the cookie banner? Do not place an order or submit a form.

> We launched a new site yesterday. GA4 shows almost no purchases today, but WooCommerce has sales. GA4 and WooCommerce are connected, so compare the last 7 days there. Tell me where the problem is and what to tell the developer.

**What to provide**

| | |
|---|---|
| **Required** | Site address or HAR files (the browser's network recording) |
| **Helpful** | Three separate HARs: banner untouched, refused, accepted. For the same period: web orders in the shop, GA4 purchases, average order value, consent rate |
| **Can come from MCP** | GA4 purchases, events received by Meta, Shopify or WooCommerce orders, Stripe payments |
| **You get** | A ranked fix list, a consent table per tool, the measured data gap, and what could not be checked |

## meta-emq-diagnostics

Finds out why Meta cannot match events to people and why it may count sales twice. [Open the skill](tracking-audits-and-data-loss-detection/meta-emq-diagnostics/SKILL.md)

**Example prompts**

> Our Purchase EMQ score in Meta fell to 4.1 from about 7 last month. Meta also shows more sales than Shopify. The latest CAPI events and the browser events of the same visits are attached. What is wrong, and what do I tell the developer?

> Events Manager screenshots for Purchase and Lead are attached. Which parameters are missing, and which one should we fix first? I am not technical, so keep it simple.

> Meta Ads is connected. Get the EMQ score for every event in our dataset and rank the problems, starting with the event we spend most on. Where you are not sure, tell me which file to ask for.

**What to provide**

| | |
|---|---|
| **Required** | One of these: Events Manager screenshot, CAPI event file (JSON), Dataset Quality API response, or a connected Meta Ads MCP |
| **Helpful** | Browser events from the same visits (`event_name`, `event_id`), the earlier EMQ score, the tool used for CAPI |
| **Can come from MCP** | EMQ score and parameter coverage. Raw events and deduplication need a file |
| **You get** | A ranked fix list, an `em` / `ph` / `fbc` / `fbp` table, the deduplication result, and a note to copy to the developer |

Leave access tokens out of the file, and send emails and phone numbers hashed.

## ga4-vs-ad-platform-reconciler

Explains on one page why orders, GA4, and ad platforms show different revenue. [Open the skill](tracking-audits-and-data-loss-detection/ga4-vs-ad-platform-reconciler/SKILL.md)

**Example prompts**

> Our CFO asks: Meta says 3x ROAS, but that money is not in the bank. Shopify orders, GA4, Meta, and Google Ads exports for November 2026 are attached. Everything is in EUR, orders include VAT. Write a one-page report that explains the gap and a short note I can send to the CFO.

> GA4 showed 18% less sales than Stripe last month. The Stripe payments file is attached, with order ID and payment method (card, iDEAL, SEPA, Klarna). If GA4 is connected, read it there; if not, tell me which report to download. Do the missing sales cluster in one payment method or on certain days?

> We are a B2B SaaS. HubSpot has 42 deals won in Q3, Google Ads says 96 conversions, LinkedIn says 61. Files attached. Why do they not match, and which number should I use in the budget meeting?

**What to provide**

| | |
|---|---|
| **Required** | Order, payment, or CRM data (order ID, date, amount, status) and at least one source to compare |
| **Helpful** | GA4 sales by Transaction ID; ad spend, conversion value, and attribution setting; refunds, payment method, country, device; whether amounts include VAT and shipping |
| **Can come from MCP** | Shopify, WooCommerce, Stripe, or HubSpot records, GA4 sales, Google Ads and Meta results |
| **You get** | A step-by-step table from orders to GA4, the platform claims, which number to use for which decision, and a CFO note if you want one |

Remove customer names, emails, and addresses from the file. They are not needed.

## utm-taxonomy-enforcer

Fixes messy UTMs and broken campaign links, and writes a one-page naming standard for the team. [Open the skill](tracking-audits-and-data-loss-detection/utm-taxonomy-enforcer/SKILL.md)

**Example prompts**

> Unassigned is very high in GA4 and facebook appears in 4 separate rows. I collected the team's ad and newsletter links, attached. Clean them up and write a standard for the team. We use Meta ads, Google Ads, newsletters, and influencers. Do not open the links.

> We prepared 25 links for Friday's campaign in Germany, France, and Spain, list attached. Check them before launch: are the UTMs right, do the links open, do redirects to the country sites drop the UTMs? Give me the corrected list as CSV.

> We work with three agencies and each writes UTMs differently. GA4 is connected, so get source / medium / campaign for the last 90 days. Show the mistakes that affect the most traffic and write a one-page rule I can send to the agencies.

**What to provide**

| | |
|---|---|
| **Required** | A list of links or a GA4 source / medium / campaign report. A few links pasted into the chat are enough |
| **Helpful** | A sessions or cost column, your current naming rule, the channels you use |
| **Can come from MCP** | GA4 traffic report, Google Ads links and URL suffixes, the Google Sheet with your links |
| **You get** | Corrected links (CSV), an old-to-new mapping, open questions for you, and a team standard |

## event-naming-spec-builder

Writes which events to send for web, app, and offline, with names and parameters. A developer can build it in one go. [Open the skill](tracking-audits-and-data-loss-detection/event-naming-spec-builder/SKILL.md)

**Example prompts**

> We have a Shopify store for women's fashion that ships across the EU, and we just launched an iOS app. We use GA4, Meta, and TikTok. Write a tracking plan I can hand to the developer in one go: which event, when it fires, which parameters.

> GA4 has over 70 events and the same thing arrives under three names (formSubmit, form_sent, lead_form). The event list is attached. Which ones should we keep, merge, or remove? Do not break our key events and ad conversions.

> We sell B2B software. The demo form is on the web, deals close in HubSpot, and some customers call us. I want to see which ad brings real customers. Write the event plan from form to closed deal, and tell me what to store at the form.

**What to provide**

| | |
|---|---|
| **Required** | What you sell and the 1 to 3 results that mean money for you (order, qualified lead, subscription) |
| **Helpful** | Current event list, site or app code, channels (web, iOS, Android, store, phone, CRM), where the data goes (GA4, Meta, Google Ads, TikTok), and whether a server already sends events |
| **Can come from MCP** | Existing events and key events in GA4, events received by Meta, HubSpot stage names |
| **You get** | A tracking plan (document and CSV), an old-to-new name table, a build order, an acceptance test, and the decisions you need to make |

## event-schema-drift-detector

Finds event parameters that broke, vanished, or changed type between two releases. [Open the skill](tracking-audits-and-data-loss-detection/event-schema-drift-detector/SKILL.md)

**Example prompts**

> We released a new checkout on Tuesday. Since then GA4 revenue looks strange. Two event exports are attached, before and after. What changed?

> Compare these two data layer logs and tell me which parameters disappeared or changed their type. The developer needs a clear list.

> Every second release breaks our tracking. Can you build a check from our five most important events that we run before each release?

**What to provide**

| | |
|---|---|
| **Required** | Two samples of events, one from before and one from after the release (JSON or CSV) |
| **Helpful** | Tracking plan, release notes, days covered by each sample |
| **Can come from MCP** | GA4 event volume, Mixpanel or PostHog event lists. Parameters need a file |
| **You get** | A list of changes ranked by harm, a note for the developer, affected reports, and a small test for the next release |

Remove emails and names from the samples.

## signal-delivery-audit

Shows how many of your server events the platforms accept, reject, or get late. [Open the skill](tracking-audits-and-data-loss-detection/signal-delivery-audit/SKILL.md)

**Example prompts**

> We send purchases to Meta, Google, and TikTok from our backend. The log of last week is attached. How many events really arrive, and why are some rejected?

> Our server GTM says 200 for everything, but GA4 shows fewer purchases. How can that be?

> Compare this list of paid orders with our CAPI log. Which orders were never sent?

**What to provide**

| | |
|---|---|
| **Required** | A log with platform, event ID, and response per attempt |
| **Helpful** | Error text, event time and sending time, a list of all orders that should have been sent |
| **Can come from MCP** | Meta received events, Google Ads upload results. The log comes from your developer |
| **You get** | Delivery rate per platform, reject reasons with fixes, delays, and an alarm rule |

Remove access tokens and personal data.

## consent-loss-breakdown

Splits missing conversions into refused consent and technical loss. [Open the skill](tracking-audits-and-data-loss-detection/consent-loss-breakdown/SKILL.md)

**Example prompts**

> We had 4,200 orders in November, GA4 shows 2,900, and 68% of visitors accept our banner. How much of the gap can we repair?

> Everyone here blames the cookie banner for our missing conversions. The file has every order with the consent choice, browser, and payment method. Is that true?

> Before we pay for server-side tracking: how much would it really bring back? We are active in Germany, France, and Italy.

**What to provide**

| | |
|---|---|
| **Required** | Either orders with the stored consent choice and tracked order IDs, or totals: orders, tracked orders, and accept rate |
| **Helpful** | Browser, country, and payment method per order |
| **Can come from MCP** | GA4 purchases, Shopify orders, Hardal revenue by consent |
| **You get** | Both parts of the gap, where the technical loss sits, and whether a project is worth it |

This is no legal advice.

# Cross-Channel Sales Attribution for Growth Teams

Folder: [cross-channel-sales-attribution](cross-channel-sales-attribution/). Understand which marketing channels bring paying customers, even when the journey starts with an online ad and ends in a mobile app, a physical store or a sales call.

## web-to-app-funnel-mapper

Maps the way from a web ad to an app install or a web2app payment, step by step, and shows where the campaign gets lost. [Open the skill](cross-channel-sales-attribution/web-to-app-funnel-mapper/SKILL.md)

**Example prompts**

> We run Meta ads to our website, and a button there leads to the App Store and Google Play. We use AppsFlyer, but most installs show as organic. Landing page: www.mybrand.eu/app. Where does the campaign get lost, and what should we fix first?

> We have a web2app funnel: ad, quiz, payment on the web, then app download. Payment is in Stripe, subscriptions are in RevenueCat. Some customers pay but get no access in the app, and we cannot see which ad they came from. Map the journey and show the breaks.

> Links in our newsletter open the website even for people who have the app. Write how it should work on iOS and Android, and give me step-by-step tests for my phone.

**What to provide**

| | |
|---|---|
| **Required** | Ad channel, landing page, iOS or Android, and the link or measurement tool (AppsFlyer, Adjust, Branch, or none) |
| **Helpful** | The link behind the store button, counts per step (clicks, installs, purchases), where payment happens, whether users log in on web and app |
| **Can come from MCP** | AppsFlyer or Adjust installs, RevenueCat sales, GA4 landing page sessions, Meta clicks |
| **You get** | A journey map for iOS and Android, the breaks and their size, a fix order, and test steps for a phone |

## offline-to-ad-signal-mapper

Designs how CRM, call centre, or store sales go back to Meta, Google, TikTok, and LinkedIn. It first checks whether the sales can be matched to ads at all. [Open the skill](cross-channel-sales-attribution/offline-to-ad-signal-mapper/SKILL.md)

**Example prompts**

> Ads bring in forms, but sales close on the phone. Meta and Google never see these sales. The sales file for the last 6 months is attached, names removed. How many can we link to ads, and what do we need to build to send them back?

> We have 12 stores in Germany and Austria and one Shopify site. We want to send store sales to Meta. About 40% of customers give an email for the digital receipt. Design a flow that never counts an order twice, and list what to check about consent.

> HubSpot is connected. How many deals won in the last 6 months have a GCLID, and how many days pass from first contact to sale? Is that enough for Google Ads, and if not, what should we change in the form?

**What to provide**

| | |
|---|---|
| **Required** | Where the sale closes (CRM, phone, store) and the ad platforms you use |
| **Helpful** | A sales file: sale date, first contact date, sale ID, source, and GCLID, fbc, or lead ID columns if you have them. Remove names, addresses, and notes first |
| **Can come from MCP** | HubSpot or Salesforce deals, Shopify store (POS) orders, Google Ads conversions, events received by Meta |
| **You get** | The share of sales that can be matched, a signal map, field mapping, rules for cancellations and repeats, build steps, and a 10-sale acceptance test |

## mmp-plus-s2s-enrichment-guide

Designs, for app and gaming teams, which events the server should send next to AppsFlyer or Adjust, and by which route. Nothing is counted twice. [Open the skill](cross-channel-sales-attribution/mmp-plus-s2s-enrichment-guide/SKILL.md)

**Example prompts**

> We have a subscription app and use AppsFlyer. Our Meta campaigns optimise for trials, but most trials never pay. Renewals and refunds are in RevenueCat. Which events should our server send, and by which route? I do not want double counting.

> We are a mobile game studio with Adjust. We send purchases from both the SDK and the server, and revenue looks too high in Meta. The event list is attached. Write a table that says who sends each event.

> Our investor says "set up CAPI and you get your iOS data back". We use Adjust. Is that true, what would we really gain, and how many steps is the setup? Explain it to someone who is not technical.

**What to provide**

| | |
|---|---|
| **Required** | Your MMP, ad platforms, and the event your campaigns optimise for |
| **Helpful** | SDK event list, active partner postbacks in the MMP, events the server already sends, where payment is validated, iOS / Android share, iOS permission rate |
| **Can come from MCP** | AppsFlyer or Adjust events, RevenueCat renewals and refunds, Meta dataset status and EMQ |
| **You get** | An event routing table, a flow diagram, IDs to store, an example payload, a rollout plan, and a duplicate test |

## multi-touch-sanity-check

Puts last click, platform ROAS, MER, and nCAC side by side for two periods. It tells you whether you really grew and whether extra spend paid off. [Open the skill](cross-channel-sales-attribution/multi-touch-sanity-check/SKILL.md)

**Example prompts**

> We spent €40,000 on ads in October and €65,000 in November. Meta says ROAS is 4.2, but I do not see the growth. Shopify sales, new customers, and ad spend are attached. Did we really grow, and what did the extra €25,000 bring?

> I am preparing a monthly summary for the board. Shopify, GA4, Meta, and Google Ads are connected. Compare the last two months: MER, nCAC, last click, and platform ROAS in one table, with three sentences of comment below.

> We want to double our Google Ads budget. The numbers for the last two quarters are attached, gross margin is 55%. Do these data support the decision? If not, how can we test it, for example in one EU country first?

**What to provide**

| | |
|---|---|
| **Required** | Net revenue and ad spend per channel for two periods |
| **Helpful** | New customers and their revenue, number of orders, revenue claimed by platforms, GA4 last-click revenue, gross margin, special events such as promotions or stock problems |
| **Can come from MCP** | Shopify, WooCommerce, or Stripe sales, GA4 channel revenue, Google Ads, Meta, and TikTok spend |
| **You get** | A one-page verdict: growth or not, confidence level, return on extra spend, where the views disagree, and a budget recommendation |

## funnel-dropoff-investigator

Finds out whether a sudden funnel drop is a tracking fault or a real product, payment, or traffic problem. [Open the skill](cross-channel-sales-attribution/funnel-dropoff-investigator/SKILL.md)

**Example prompts**

> Purchases in GA4 have been down 35% since Tuesday. We launched a new checkout on Monday evening. Shopify orders and GA4 event counts are attached, split by device. Are we losing sales, or is the measurement broken?

> Our sign-up form's conversion rate fell from 8% to 5% in two weeks. We raised TikTok spend in the same period. Is the form broken, or did the traffic change? GA4 is connected, look there.

> Fewer mobile users go from cart to payment in the Netherlands; desktop and other countries are the same. Stripe and GA4 are connected. Rank the possible causes and give me the fastest check for each. Do not place a test order.

**What to provide**

| | |
|---|---|
| **Required** | Which step fell, when, and by how much |
| **Helpful** | Counts per step before and after (by device, browser, country, or payment method), real orders or sign-ups for the same dates, changes made around that time |
| **Can come from MCP** | GA4, Amplitude, Mixpanel, or PostHog funnels, Shopify or WooCommerce orders, failed Stripe payments |
| **You get** | A verdict (tracking fault, real problem, both, or false alarm), evidence, the device or segment affected, and at most 3 things to do now |

## lead-scoring-to-capi-bridge

Writes the rule for sending only qualified leads (MQL, SQL) to ad platforms instead of every form fill. It uses your own data to choose the stage. [Open the skill](cross-channel-sales-attribution/lead-scoring-to-capi-bridge/SKILL.md)

**Example prompts**

> We get 400 leads a month from Meta, and sales says most of them are junk. The HubSpot lead file is attached, with MQL, SQL, and won dates and values in EUR. Which stage should we send to Meta? Write the rule so I can give it to the developer.

> We sell B2B software and get 60 leads and 4 new customers a month. Google Ads optimises for form fills. Do we have enough data to switch to SQL? If not, what should we do?

> Salesforce is connected. Which lead stage best predicted a sale in the last 6 months, and what is each stage worth on average in EUR? Suggest the values to send to Google Ads and write a short explanation for the sales team.

**What to provide**

| | |
|---|---|
| **Required** | The lead stages in your CRM and what makes a lead qualified today |
| **Helpful** | A lead file for the last 6 months: created date, date of each stage, deal value, source. Remove names and emails first |
| **Can come from MCP** | HubSpot or Salesforce leads and deals, Meta and Google Ads spend |
| **You get** | The chosen stage and the reason, a stage table (volume, rate, speed, expected value), the sending rule, an event list, and a rollout plan |

## cross-domain-handoff-audit

Finds where the source is lost between website, checkout, booking tool, and app. [Open the skill](cross-channel-sales-attribution/cross-domain-handoff-audit/SKILL.md)

**Example prompts**

> Our shop is on mybrand.eu, checkout on checkout-mybrand.eu. GA4 shows our own shop as the best referral. I recorded a test visit, the addresses are attached.

> People book appointments on another domain, and all bookings show as direct. We cannot add our tag there. What can we do?

> We have a marketing site, a help centre, and an app login on three domains. Help me plan a test and tell me what to write down.

**What to provide**

| | |
|---|---|
| **Required** | The domains a customer passes, and the addresses copied from a test visit |
| **Helpful** | Client ID per step, screenshots, GA4 report by hostname |
| **Can come from MCP** | GA4 sessions by source and hostname |
| **You get** | The first break, its cause, a repair that fits each system, and how to check it |

## conversion-lag-profiler

Shows how long each channel takes to turn into a customer. [Open the skill](cross-channel-sales-attribution/conversion-lag-profiler/SKILL.md)

**Example prompts**

> Our Meta campaigns look bad after three days, so we stop them. How long do our customers really take? First click and purchase dates are attached.

> Which attribution window should we use on Google and Meta? We sell sofas for about €1,200.

> It is the 5th, and my boss wants the ROAS of last month. How much is still missing from the last two weeks?

**What to provide**

| | |
|---|---|
| **Required** | One row per customer or lead with first contact date, conversion date, and channel |
| **Helpful** | Order value, people who have not converted yet, attribution windows in use |
| **Can come from MCP** | Shopify journey data, HubSpot or Salesforce dates, Google Ads days to conversion |
| **You get** | Median and slow journeys by channel, sales outside the window, and a waiting rule for the team |

## self-reported-attribution-check

Compares what customers say with what tracking shows. [Open the skill](cross-channel-sales-attribution/self-reported-attribution-check/SKILL.md)

**Example prompts**

> We ask 'How did you hear about us?' after purchase. The answers and the UTM source are attached. Which channels does our tracking miss?

> 22% of demo requests say 'podcast', but our CRM has no podcast at all. Should we spend more on podcasts?

> We want to add this question to our checkout in Germany, France, and Spain. How should we ask it, and what do we do with the answers?

**What to provide**

| | |
|---|---|
| **Required** | One row per customer or lead with the answer to 'How did you hear about us?' and the tracked source |
| **Helpful** | People without an answer, order value, country, words for your own podcasts or partners |
| **Can come from MCP** | HubSpot or Salesforce fields, Shopify order attributes, GA4 sources |
| **You get** | Said and tracked share per channel, channels that tracking misses, and one test to run |

Remove names and emails, also from free text.

# Ad Performance & Conversion Signal Optimization for Paid Media Teams

Folder: [ad-performance-and-conversion-signal-optimization](ad-performance-and-conversion-signal-optimization/). Get better results from your advertising budget by helping ad platforms optimize for qualified leads, profitable orders and high-value customers.

## capi-signal-enrichment-planner

Plans which of your own signals (margin, returns, new customers, lifetime value, qualified leads) to add to your pixel or CAPI setup, in what order, and where. [Open the skill](ad-performance-and-conversion-signal-optimization/capi-signal-enrichment-planner/SKILL.md)

**Example prompts**

> We run an online fashion store in Germany and the Netherlands and spend €30,000 a month on Meta and Google. Pixel and CAPI work, we send order value. About 35% of orders come back. Which signals should we add, and in which order?

> We sell a subscription at €19 a month. Meta optimises for trials, but many trials cancel. Renewals and refunds are in Stripe. What should we send to Meta and Google, and as which event? Write it for the developer.

> Our agency wants to send margin, predicted LTV, loyalty level, and new customer status all at once. We spend €12,000 a month. Which of these are worth it for us, and what are the risks in the EU?

**What to provide**

| | |
|---|---|
| **Required** | What you sell, your ad platforms, and what your campaigns optimise for today |
| **Helpful** | Current event list, how CAPI is set up, monthly spend, where margin, returns, and customer data are stored, who can build it |
| **Can come from MCP** | Meta events and EMQ, Google Ads conversion actions, Shopify or WooCommerce returns, Stripe renewals |
| **You get** | At most three signals to add first, the platform field for each, notes for the developer, a rollout plan, and what to leave out |

## value-based-bidding-calculator

Calculates what each order is really worth after returns and costs, converts your ROAS target, and tells you whether switching to value-based bidding is worth it. [Open the skill](ad-performance-and-conversion-signal-optimization/value-based-bidding-calculator/SKILL.md)

**Example prompts**

> We bid on revenue with a 400% target ROAS in Google Ads, but profit is falling. The order file for the last 6 months is attached, with net value, product cost, refunds, category, and country. Should we switch to margin, and what is our new target?

> What is our break-even ROAS? Average margin is 45% before returns, returns are 20%, and shipping and payment cost about 8% of the order. The order file is attached. Returned goods can be sold again.

> Shopify is connected. For customers who first bought at least 180 days ago, calculate what they are worth by first product category. Is that difference big enough to use for bidding?

**What to provide**

| | |
|---|---|
| **Required** | An order file with value without VAT, and either a cost column or your margin rate |
| **Helpful** | Refunds, category, country, new or returning customer, customer ID and date (for lifetime value), current target ROAS, conversions per campaign |
| **Can come from MCP** | Shopify, WooCommerce, or Stripe orders and refunds, Google Ads and Meta campaign results |
| **You get** | A clear decision (switch, only adjust the target, or not yet), a value table for the developer, old and new ROAS targets, break-even, and a rollout plan |

Remove names, emails, and addresses from the file.

## google-enhanced-conversions-prep

Prepares data, consent, tags, and accounts for Google Enhanced Conversions and offline import with GCLID, GBRAID, or WBRAID. [Open the skill](ad-performance-and-conversion-signal-optimization/google-enhanced-conversions-prep/SKILL.md)

**Example prompts**

> Google Ads recommends enhanced conversions. We have a Shopify store and use GTM and Cookiebot. Tell me what we need before we turn it on, who has to do what, and how we test it.

> We upload offline conversions with an old Google Ads API script, and since the summer it returns errors. We store GCLID and email in HubSpot. What changed, and what do we need to move?

> Check leads.csv: how many rows could Google match? The columns are Email, Phone, Country, GCLID, Created, Won date, and Ads consent. Show only counts, no personal data.

**What to provide**

| | |
|---|---|
| **Required** | Where the conversion happens (website, form, CRM) and how the Google tag is installed |
| **Helpful** | A lead or order file for a local check, a GTM container file, the consent tool you use, how you upload today |
| **Can come from MCP** | Google Ads conversion actions, HubSpot or Salesforce field names |
| **You get** | The right route for you, a checklist (ready, missing, unknown), data quality counts, field mapping, and a test plan |

The script checks contact data on your computer and prints only counts. Do not paste emails or phone numbers into the chat.

## incrementality-test-designer

Designs a geo or holdout test that shows whether ads bring extra sales. It calculates the budget, duration, and region split, and says so when a test would not work. [Open the skill](ad-performance-and-conversion-signal-optimization/incrementality-test-designer/SKILL.md)

**Example prompts**

> We spend €25,000 a month on Meta in Germany and are not sure it brings extra sales. Weekly sales by federal state for the last year are attached. Design a test: which states, how long, and how much budget?

> Our CFO wants to stop Google brand search because "these people would buy anyway". It costs €6,000 a month in France. How can we test this without losing too many sales? Sales by region are attached.

> We want to test TikTok with €5,000 for two weeks in Belgium. Is that enough to see a real effect? If not, tell me what would be enough or what to do instead.

**What to provide**

| | |
|---|---|
| **Required** | The channel to test and the decision that depends on it |
| **Helpful** | Sales by region per day or week (at least 20 weeks, better a year), weekly spend, expected return, promotions and holidays |
| **Can come from MCP** | Shopify or WooCommerce sales by region, GA4 sales by region, Google Ads and Meta spend |
| **You get** | Run or do not run, test and control regions, duration, minimum budget, smallest effect you can detect, a decision rule, and a checklist |

## primary-conversion-audit

Shows what your campaigns really optimise for, and where goals conflict. [Open the skill](ad-performance-and-conversion-signal-optimization/primary-conversion-audit/SKILL.md)

**Example prompts**

> Google Ads reports 310 purchases for November, our shop had 170 orders. A screenshot of the conversion summary is attached. What counts twice?

> We took over an account with 14 conversion actions. Which should be primary, and which can go?

> Our lead campaigns bring cheap leads that never answer. Check what they optimise for.

**What to provide**

| | |
|---|---|
| **Required** | List or screenshots of conversion actions with role, source, count, value, and conversions |
| **Helpful** | Optimisation event per Meta ad set, real sales or leads in the same period, spend per campaign |
| **Can come from MCP** | Google Ads conversion actions and goals, Meta ad set settings, GA4 key events |
| **You get** | Conflicts with their effect, a clean target setup, and a safe order of changes |

## signal-value-backtest

Tests value models on past customers before you send them to ad platforms. [Open the skill](ad-performance-and-conversion-signal-optimization/signal-value-backtest/SKILL.md)

**Example prompts**

> We send revenue to Google today. Would margin or our predicted LTV have been better? 6,000 customers with all three values and the profit after 180 days are attached.

> Our data scientist built an LTV model. Check on last year's customers if it beats simple margin values.

> We sell three subscription plans. Is one fixed value per plan good enough for bidding, or do we need a prediction?

**What to provide**

| | |
|---|---|
| **Required** | One row per past customer with the value each model would have sent, and the real later value |
| **Helpful** | Date, campaign, spend per campaign, how each value is calculated |
| **Can come from MCP** | Shopify or Stripe order history, HubSpot deals, Google Ads and Meta spend |
| **You get** | A comparison of models, the effect on campaign ranking, a rule to send, and a careful live step |

Use customer IDs instead of names and emails.

## incrementality-test-readout

Turns a finished lift or geo test into a budget decision. [Open the skill](ad-performance-and-conversion-signal-optimization/incrementality-test-readout/SKILL.md)

**Example prompts**

> Our geo test with Meta ended last week. Weekly sales by region are attached, test regions were Bavaria and Hesse, 5 October to 15 November, €24,000 extra spend. What do we do now?

> Meta's lift study says 12% lift with 80% certainty. Is that good enough to raise the budget?

> We paused brand search in Belgium for four weeks. Did we lose sales or only save money?

**What to provide**

| | |
|---|---|
| **Required** | Geo test: sales per region and week from before, during, and after. Holdout: users and conversions per group |
| **Helpful** | Extra spend, margin or break-even ROAS, the decision rule from before the test, notes about unusual events |
| **Can come from MCP** | Shopify sales by region, Google Ads and Meta spend |
| **You get** | A validity check, extra sales and incremental ROAS with a range, and a clear decision |

# Signal Engineering for Mobile Apps & Game Studios

Folder: [signal-engineering-for-mobile-apps-and-games](signal-engineering-for-mobile-apps-and-games/). For teams that want ad platforms to understand what their users and players are really worth.

## mobile-revenue-gap-audit

Shows why MMP revenue differs from the stores or your backend, and which part is really lost. [Open the skill](signal-engineering-for-mobile-apps-and-games/mobile-revenue-gap-audit/SKILL.md)

**Example prompts**

> AppsFlyer shows about 25% less revenue than our backend for November. Both files are attached with transaction IDs. Which part is store fees, and which part is really missing?

> Our mobile game earns with packs and a monthly pass. Meta ROAS in Adjust looks bad, but finance says revenue is growing. Check whether renewals reach Adjust.

> RevenueCat is connected. Compare last month with the AppsFlyer export I attached and tell me what to fix first, by lost revenue.

**What to provide**

| | |
|---|---|
| **Required** | Paid transactions from the store, billing tool, or backend, and MMP revenue events for the same days, both with transaction ID and value |
| **Helpful** | Platform, type (one-time, renewal, web), country, whether values are gross or net |
| **Can come from MCP** | RevenueCat, Stripe, AppsFlyer, and Adjust totals. Row files are needed for the exact reasons |
| **You get** | A bridge from backend to MMP revenue, where sales go missing, causes, and fixes in order |

Remove player names and emails from the files.

## iap-duplicate-detector

Finds purchases that are reported twice by the SDK, server, or billing tool, and decides who should send them. [Open the skill](signal-engineering-for-mobile-apps-and-games/iap-duplicate-detector/SKILL.md)

**Example prompts**

> Since we added server-side purchases on 3 November, ROAS went up 60%. That looks too good. The raw events from AppsFlyer are attached. Are we counting twice?

> We use RevenueCat and also log purchases in the Firebase and Adjust SDKs. Which of these should we switch off, and what happens to players on old app versions?

> Check this event file for duplicate in-app purchases. Players often buy the same €4.99 pack twice, so please separate real repeat purchases from errors.

**What to provide**

| | |
|---|---|
| **Required** | Raw purchase events with time, value, and a user or device ID |
| **Helpful** | Transaction ID, event name, SDK or server column, product, app version, release dates |
| **Can come from MCP** | AppsFlyer, Adjust, and GA4 totals by day. Proof needs a row file |
| **You get** | Duplicate revenue with a certainty level, the cause, one owner per event, and a test plan |

## subscription-lifecycle-audit

Checks whether trials, conversions, renewals, billing problems, and refunds reach your MMP, ad platforms, and analytics. [Open the skill](signal-engineering-for-mobile-apps-and-games/subscription-lifecycle-audit/SKILL.md)

**Example prompts**

> Our fitness app has a 7-day trial and costs €49.99 a year. Meta optimises for trial starts, but only 22% pay. Which subscription events are missing in our setup, and which one should we optimise for?

> The files show App Store notifications and AppsFlyer events for October. Which renewals and refunds never arrived, and how late are the others?

> We are moving from RevenueCat to our own backend. List every subscription event we need to send to Adjust and GA4, with the App Store and Google Play names.

**What to provide**

| | |
|---|---|
| **Required** | Subscription events from the store, RevenueCat, Stripe, or your backend, with ID, type, and time |
| **Helpful** | The same events from the MMP or ad platform, values, trial length, campaign goals |
| **Can come from MCP** | RevenueCat charts, Stripe subscriptions, AppsFlyer, Adjust, Meta event volume |
| **You get** | A coverage table by stage with delays, gaps in order of importance, event mapping, and a sandbox test plan |

## skan-revenue-schema-review

Tests your SKAdNetwork or AdAttributionKit conversion values on your own early revenue and improves the buckets. [Open the skill](signal-engineering-for-mobile-apps-and-games/skan-revenue-schema-review/SKILL.md)

**Example prompts**

> Our SKAN schema has 6 revenue buckets up to €50, but some players spend €300 in the first two days. Payer revenue for days 0 to 2 is attached. We had 40,000 installs. What should the buckets look like?

> We run Google App campaigns and Meta on iOS with one AppsFlyer schema. Review it. A screenshot is attached. Which values are wasted?

> Half of our iOS postbacks have no conversion value. Is our schema the problem, or our campaign structure? We run 14 campaigns with about 30 installs a day each.

**What to provide**

| | |
|---|---|
| **Required** | The current schema, and revenue per new iOS user in the first days (payers only is fine) |
| **Helpful** | Installs per day and campaign, networks in use, share of postbacks without a value, ad revenue |
| **Can come from MCP** | AppsFlyer and Adjust SKAdNetwork reports, Google Ads and Meta iOS campaigns |
| **You get** | A verdict (keep, adjust, rebuild), new revenue buckets, a plan for the change, and what the schema cannot solve |

## mmp-signal-enrichment-audit

Finds the valuable events that your backend knows but your MMP does not. [Open the skill](signal-engineering-for-mobile-apps-and-games/mmp-signal-enrichment-audit/SKILL.md)

**Example prompts**

> We send 62 events to AppsFlyer and still optimise for tutorial_complete. Our puzzle game earns 60% from ads and 40% from purchases. Which events are missing?

> Our backend knows validated purchases, refunds, guild joins, and player level. Adjust only gets installs and purchases from the SDK. What is worth adding first?

> Attached: early actions and 90-day revenue for 20,000 players. Which early action would be the best signal for our UA campaigns?

**What to provide**

| | |
|---|---|
| **Required** | How your app earns, and the list of events in your MMP |
| **Helpful** | Event volume, backend tables, partner settings, later revenue of past users |
| **Can come from MCP** | AppsFlyer and Adjust events, RevenueCat products, Amplitude, Mixpanel, or PostHog events |
| **You get** | At most five events to add or repair, with trigger, sender, value, and ID, plus events to stop sending |

## sdk-vs-server-event-audit

Sorts your app events into those the backend can confirm and those that must stay in the SDK, and compares the counts. [Open the skill](signal-engineering-for-mobile-apps-and-games/sdk-vs-server-event-audit/SKILL.md)

**Example prompts**

> Here are our SDK event counts and backend counts for last week, by app version. Which events can we trust, and which should come from the server?

> Our app reports 8% more sign-ups than our database. Android only. What could cause this, and how do we check it?

> We track everything with the Adjust SDK. Our CTO asks which events the backend could verify. Make a list with reasons. We store accounts, orders, levels, and rewards.

**What to provide**

| | |
|---|---|
| **Required** | The SDK event list and what the backend stores |
| **Helpful** | Counts for the same days by platform and app version, recent releases |
| **Can come from MCP** | GA4, Amplitude, Mixpanel, PostHog, AppsFlyer, or Adjust event counts |
| **You get** | A decision for each event, faults in the SDK events, and a plan for moving events without duplicates |

## ad-network-signal-coverage

Shows in one table which user actions Meta, Google, and TikTok can see for your app, and where they are blind. [Open the skill](signal-engineering-for-mobile-apps-and-games/ad-network-signal-coverage/SKILL.md)

**Example prompts**

> We spend €40,000 a month on Meta, €25,000 on Google, and €10,000 on TikTok for our game. Screenshots of the event pages are attached. What does each network see, and what is missing?

> TikTok performs much worse than Meta. Does TikTok receive our purchases at all? We use Adjust.

> Make a table for our agency: sign-up, trial, payment, renewal, refund. Show for iOS and Android whether Meta and Google see them and by which route.

**What to provide**

| | |
|---|---|
| **Required** | The ad networks you use, and screenshots of their app event pages or your MMP partner settings |
| **Helpful** | Spend per network, campaign goals, iOS and Android share, backend counts |
| **Can come from MCP** | Meta datasets, Google Ads conversion actions, AppsFlyer or Adjust events |
| **You get** | A coverage matrix by network and system, blind spots by spend, and the smallest fix for each |

## webshop-to-game-attribution

Connects web shop purchases to players and to the campaign that brought them. [Open the skill](signal-engineering-for-mobile-apps-and-games/webshop-to-game-attribution/SKILL.md)

**Example prompts**

> We opened a web shop in September. In-app revenue fell, and all our UA campaigns now look worse. Orders and players are attached. Which campaigns really brought the web shop buyers?

> Players type their ID by hand in our web shop, and many orders have no match. How much revenue is that, and how do we fix it?

> We plan a web shop for our game in Germany and France with Stripe. What do we need to store from day one so that AppsFlyer gets the revenue for the right campaign?

**What to provide**

| | |
|---|---|
| **Required** | Web shop orders with player ID, value, and date, and a player file with install source |
| **Helpful** | Install date, first in-app purchase, in-app revenue, ad spend by source, who runs the checkout |
| **Can come from MCP** | Stripe or Shopify orders, AppsFlyer or Adjust installs and cost |
| **You get** | Web revenue by install source, corrected ROAS, broken links, and an event plan for the MMP |

Use player IDs only. Remove names and emails.

## mobile-signal-routing-planner

Plans which event goes to which platform, by which route, and tests the plan for double counting. [Open the skill](signal-engineering-for-mobile-apps-and-games/mobile-signal-routing-planner/SKILL.md)

**Example prompts**

> We use AppsFlyer, Firebase, Meta SDK, and our own backend. Purchases seem to go everywhere. Make a clean plan: which event, from where, to which platform.

> Should trial_converted go to Meta through AppsFlyer or directly through the Conversions API? We are on iOS and Android and sell mainly in the EU.

> Here is our current routing table as CSV. Check it for events that are counted twice and for missing permission checks.

**What to provide**

| | |
|---|---|
| **Required** | Your events, ad platforms, MMP, and analytics tools |
| **Helpful** | SDKs in the app, server senders, IDs stored per user, existing documentation |
| **Can come from MCP** | AppsFlyer, Adjust, Meta, Google Ads, and GA4 events that are live today |
| **You get** | A routing table as CSV, a flow diagram, conflicts, routes to switch off, and a build order |

## mobile-capi-readiness-check

Checks whether your app can start sending server-side conversions, and what is missing. [Open the skill](signal-engineering-for-mobile-apps-and-games/mobile-capi-readiness-check/SKILL.md)

**Example prompts**

> Can our app send purchases to Meta from the backend? We store the AppsFlyer ID and email, but not the advertising ID. iOS is 55% of our users. What is missing?

> Meta rejects our app events with an error about extinfo. A sample payload without the token is attached. What is wrong?

> We want to go server-side in January with two developers. Give me a go or no-go list for Google, Meta, and TikTok, and the smallest first step.

**What to provide**

| | |
|---|---|
| **Required** | The event you want to send, and to which platform |
| **Helpful** | Which IDs you store, consent and iOS permission handling, a sample payload without tokens, who will run it |
| **Can come from MCP** | Meta dataset quality, Google Ads conversion actions, AppsFlyer or Adjust events |
| **You get** | A clear go, partly, or not yet, gates with status, payload errors, and the shortest way to a first live event |

Remove access tokens and personal data from samples. The script prints problems only, not content.

## first-party-data-readiness

Lists the data you own and shows which fields can really improve your ads. [Open the skill](signal-engineering-for-mobile-apps-and-games/first-party-data-readiness/SKILL.md)

**Example prompts**

> We have a backend, RevenueCat, HubSpot, and Mixpanel. Which of our data could make Meta and Google campaigns better? Start with a list and ask me what you need.

> Attached is a player table with 30 columns and revenue after 90 days. Which columns could tell us early who will become a payer?

> Our investor wants to know how ready our first-party data is for ad optimisation. Write a one-page answer with the biggest gaps.

**What to provide**

| | |
|---|---|
| **Required** | Which systems hold user data, or one table with one row per user |
| **Helpful** | Later revenue per user, how often data updates, what users agreed to |
| **Can come from MCP** | HubSpot, Salesforce, Shopify, Stripe, RevenueCat, Amplitude, Mixpanel, or PostHog field lists |
| **You get** | Three groups (use now, repair first, not for ads), up to three uses to start with, and questions for your privacy owner |

Remove names, emails, and phone numbers, or run the script on your own computer.

# Measurement for Shopify Stores

Folder: [measurement-for-shopify-stores](measurement-for-shopify-stores/). For Shopify merchants who want to understand which orders, customers and products actually drive profitable growth.

## shopify-purchase-dedup-audit

Finds orders that pixel, Conversions API, and apps report more than once. [Open the skill](measurement-for-shopify-stores/shopify-purchase-dedup-audit/SKILL.md)

**Example prompts**

> Meta shows 1,480 purchases for November, Shopify has 1,190 orders. We use the Facebook & Instagram app, a server-side app, and an upsell app. The event log is attached. Who sends twice?

> ROAS went from 2.9 to 4.6 the week we installed a new tracking app. That is too good to be true. How do we check it?

> Here is a screenshot of our Customer events page with 7 pixels. Which ones could report the same purchase, and which would you switch off first?

**What to provide**

| | |
|---|---|
| **Required** | A list of tracking apps and pixels, and purchase events with order ID and sender |
| **Helpful** | Event ID, platform, time, and value per event, the Shopify orders export |
| **Can come from MCP** | Shopify orders, Meta received events, GA4 and Google Ads totals. Proof needs event rows |
| **You get** | Orders counted twice, the extra revenue, the cause, and one sender per platform |

Remove customer names and emails.

## shopify-checkout-coverage

Shows whether purchases from Shop Pay, PayPal, and other checkouts are tracked. [Open the skill](measurement-for-shopify-stores/shopify-checkout-coverage/SKILL.md)

**Example prompts**

> PayPal is 30% of our orders, but GA4 hardly shows any PayPal purchase. Both exports are attached. Is that a tracking problem?

> We turned on Shop Pay in October. Since then Meta shows fewer purchases, but Shopify revenue is up. Can you check this by payment method?

> We sell in Germany and the Netherlands with Klarna, iDEAL, PayPal, and cards. Which of them do we need to test, and how?

**What to provide**

| | |
|---|---|
| **Required** | Shopify orders export, and recorded purchases with order ID from GA4 or another tool |
| **Helpful** | Two to four weeks of data, list of payment methods, recent checkout changes |
| **Can come from MCP** | Shopify orders, GA4 transaction IDs, Meta event totals |
| **You get** | Coverage per payment method, orders no pixel can see, causes, and a test order plan |

Remove customer names and emails.

## shopify-catalog-id-check

Checks whether product IDs in your events match your ad catalogs. [Open the skill](measurement-for-shopify-stores/shopify-catalog-id-check/SKILL.md)

**Example prompts**

> Meta says only 40% of our events match the catalog. The IDs from our events and the feed are attached. What is wrong?

> Our Google feed uses shopify_DE_ IDs, but our pixel sends SKUs. What exactly should the developer send?

> Dynamic remarketing shows products people never looked at. Check these two files and tell me which side to change.

**What to provide**

| | |
|---|---|
| **Required** | Product IDs from view, cart, and purchase events, and the catalog or feed export |
| **Helpful** | Shopify product list with product ID, variant ID, and SKU; markets and feeds in use |
| **Can come from MCP** | Shopify products and variants, some Meta and Google data |
| **You get** | Match rate per event, the kind of mismatch, one rule for the developer, and IDs that remain unsolved |

Do not open files with long IDs in Excel first. It changes the numbers.

## shopify-refund-impact

Shows how returns change ROAS by campaign, product, or country. [Open the skill](measurement-for-shopify-stores/shopify-refund-impact/SKILL.md)

**Example prompts**

> We sell fashion with about 35% returns. Orders with campaign names and ad spend are attached. Which campaigns still make sense after returns?

> Can we tell Meta and Google that an order was refunded? Our return period is 30 days.

> Returns in Austria look much higher than in Germany. Check by country and tell me if we should set different ROAS targets.

**What to provide**

| | |
|---|---|
| **Required** | Shopify orders export with refunded amounts, at least three months |
| **Helpful** | Campaign per order, spend per campaign, return period, product type |
| **Can come from MCP** | Shopify orders and refunds, Google Ads and Meta spend, GA4 revenue |
| **You get** | Refund rate and ROAS before and after by group, a budget decision, and what each platform can accept |

Remove customer names and emails.

## shopify-new-customer-roas

Shows which campaigns bring first-time customers and which sell to people you already have. [Open the skill](measurement-for-shopify-stores/shopify-new-customer-roas/SKILL.md)

**Example prompts**

> Our retargeting campaign has a ROAS of 9 and prospecting has 1.8. My boss wants to stop prospecting. Orders since January 2025 and spend are attached. Is that a good idea?

> How much do we pay for a new customer on Google compared with Meta? Our average first order earns €22 after costs.

> ROAS is stable, but the number of new customers fell all year. Find out which campaigns now mostly reach existing customers.

**What to provide**

| | |
|---|---|
| **Required** | All orders for at least 12 months with customer ID, and the campaign for the period in question |
| **Helpful** | Ad spend per campaign, profit of the first order |
| **Can come from MCP** | Shopify order history and customer order number, Google Ads and Meta spend |
| **You get** | New and returning revenue per campaign, cost per new customer, and one budget decision |

Replace emails with a customer ID or a hash if you can.

## shopify-tracking-loss-audit

Shows how many real Shopify orders your tools see. [Open the skill](measurement-for-shopify-stores/shopify-tracking-loss-audit/SKILL.md)

**Example prompts**

> Shopify shows €84,000 for November, GA4 shows €61,000. Both exports are attached. What is missing, and what can we repair?

> Shopify and GA4 are connected. Compare the last 28 days order by order and split the gap by payment method and country.

> We are a small skincare store and never checked our tracking. Start with the most important check and tell me which files you need.

**What to provide**

| | |
|---|---|
| **Required** | Shopify orders export, and recorded purchases with order ID from at least one tool |
| **Helpful** | Two to four full weeks, payment methods, consent rate, recent theme or app changes |
| **Can come from MCP** | Shopify orders, GA4 purchases, Meta received events, Google Ads conversions |
| **You get** | Coverage per tool, missing revenue, reasons, the repairable part, and three next steps |

Remove customer names and emails.

## shopify-attribution-gap-audit

Shows how much revenue sits in Direct or Unknown, and which part can be repaired. [Open the skill](measurement-for-shopify-stores/shopify-attribution-gap-audit/SKILL.md)

**Example prompts**

> 47% of our Shopify revenue is direct. We run a lot of Instagram ads and send two newsletters a week. What is really behind it?

> Shopify is connected. Take the orders of the last 60 days, look at first and last visit, and tell me how many have no source and why.

> Many orders have no conversion summary in Shopify. Is that a bug, or is it our cookie banner?

**What to provide**

| | |
|---|---|
| **Required** | Orders with referrer, landing page, or UTM data |
| **Helpful** | Own domains, email and SMS tool, link habits, payment methods |
| **Can come from MCP** | Shopify customer journey data, GA4 purchases by source, Hardal acquisition |
| **You get** | Revenue by kind of source gap, causes with evidence, and fixes in order |

The normal Shopify orders export has no source data. Use the API, a connected MCP, or an app export.

## shopify-server-side-readiness

Checks whether your store is ready for server-side tracking, and whether it needs it. [Open the skill](measurement-for-shopify-stores/shopify-server-side-readiness/SKILL.md)

**Example prompts**

> We do 900 orders a month and spend €20,000 on Meta and Google. Everyone tells us to go server-side. Do we need it, and which way fits a team without a developer?

> We use the Facebook & Instagram app, the Google & YouTube app, and a GTM custom pixel. Are we ready for server-side, or do we have to clean up first?

> Compare server-side GTM with a tracking app for our Shopify store. We sell in five EU countries and use Cookiebot.

**What to provide**

| | |
|---|---|
| **Required** | Your ad platforms, tracking apps, orders per month, and the problem you want to solve |
| **Helpful** | Share of orders seen by GA4 and Meta, consent rate, cookie banner tool, who can do the technical work |
| **Can come from MCP** | Shopify order volume, Meta dataset quality, Google Ads conversion actions |
| **You get** | A verdict, eight gates with status, the way that fits, a four-week plan, and questions for vendors |

## shopify-ad-signal-coverage

Shows in one table what Meta, Google, and TikTok know about your shop. [Open the skill](measurement-for-shopify-stores/shopify-ad-signal-coverage/SKILL.md)

**Example prompts**

> We spend €15,000 on Meta, €12,000 on Google, and €5,000 on TikTok a month. Screenshots are attached. What does each platform see of our shop, and what is missing?

> TikTok has a ROAS of 0.6 and Meta 2.4 with the same creatives. Does TikTok get our purchases with a value?

> We take over a Shopify client from another agency. Make a table of all ad signals and tell us what to repair in the first week.

**What to provide**

| | |
|---|---|
| **Required** | Your ad platforms, and screenshots of Shopify Customer events and each platform's event page |
| **Helpful** | Spend per platform, campaign goals, orders per week |
| **Can come from MCP** | Meta datasets, Google Ads conversion actions, Shopify orders |
| **You get** | A matrix by journey step and platform, blind spots by spend, and the smallest fix for each |

## shopify-pixel-stack-audit

Finds duplicate, conflicting, and dead tracking in your store. [Open the skill](measurement-for-shopify-stores/shopify-pixel-stack-audit/SKILL.md)

**Example prompts**

> We changed agencies three times and nobody knows which pixels are still active. The theme file and a screenshot of Customer events are attached. What can go?

> After the new checkout our GTM purchase tag stopped working. GTM runs in a custom pixel. The container export is attached. What happened?

> We have GA4 in the theme, in GTM, and in the Google & YouTube app. Which one should stay?

**What to provide**

| | |
|---|---|
| **Required** | Theme file (ZIP) or custom pixel code, and a screenshot of Customer events |
| **Helpful** | GTM container export, app list, old checkout scripts, known pixel IDs |
| **Can come from MCP** | Theme files if the connector allows it, Meta datasets, GA4 events |
| **You get** | A list of all senders, conflicts, unknown IDs, and a clean-up order with tests |

Remove access tokens from copied code.

## shopify-payment-referral-audit

Finds payment providers and your own domains that take credit for sales. [Open the skill](measurement-for-shopify-stores/shopify-payment-referral-audit/SKILL.md)

**Example prompts**

> PayPal is our third best channel in GA4 with €18,000 last month. That makes no sense. What is happening, and how do I fix it?

> The GA4 traffic report is attached. Find all payment pages and own domains and give me the list for the unwanted referrals setting.

> We use Klarna. Klarna also sends us shoppers from its app. How do I separate that from returns after payment?

**What to provide**

| | |
|---|---|
| **Required** | GA4 traffic report by session source, with purchases and revenue |
| **Helpful** | Payment methods, all own domains, landing pages of these sessions |
| **Can come from MCP** | GA4 sessions and revenue by source, Shopify orders |
| **You get** | Revenue credited to payment pages, a domain list to copy, and a check after one week |

## shopify-consent-impact

Splits a fall after a banner change into real sales and lost measurement. [Open the skill](measurement-for-shopify-stores/shopify-consent-impact/SKILL.md)

**Example prompts**

> We installed a new cookie banner on 14 October. GA4 revenue fell by 45%. Did we lose sales? The daily numbers are attached.

> Our accept rate went from 78% to 52% after a banner redesign. How much of the drop in Google Ads conversions does that explain?

> Meta purchases fell in Germany and France but not in Spain after we changed the consent app. What should we test?

**What to provide**

| | |
|---|---|
| **Required** | Revenue or orders per day from Shopify and from GA4 or an ad platform, four weeks before and after, and the date of the change |
| **Helpful** | Banner views and accepts per day, country, other changes that week |
| **Can come from MCP** | Shopify sales, GA4 and Google Ads revenue per day, Hardal revenue by consent |
| **You get** | The real and the measured part of the fall, whether the banner is the cause, and repairs |

This is no legal advice.

## shopify-multi-currency-audit

Checks whether orders from other countries are reported with the right value. [Open the skill](measurement-for-shopify-stores/shopify-multi-currency-audit/SKILL.md)

**Example prompts**

> Sweden has a ROAS of 24 in Meta, all other countries are around 2. We charge in SEK. Is the currency wrong?

> We sell in EUR, SEK, DKK, and PLN with Shopify Markets. The files are attached. Check whether GA4 gets the right values.

> We open a UK market next month. What do we need to set so that orders in pounds arrive correctly in GA4, Google Ads, and Meta?

**What to provide**

| | |
|---|---|
| **Required** | Orders with the amount in shop currency and in the customer's currency, and tracked purchases with order ID and value |
| **Helpful** | The currency sent with each event, tax and shipping rules, markets |
| **Can come from MCP** | Shopify orders in both currencies, GA4 revenue, Google Ads action settings |
| **You get** | Orders with a wrong value by currency, the cause, one rule for all tools, and test orders |

The normal Shopify export has only the shop currency.

## shopify-product-funnel-analysis

Shows which products people look at but do not buy. [Open the skill](measurement-for-shopify-stores/shopify-product-funnel-analysis/SKILL.md)

**Example prompts**

> The GA4 item report for the last 60 days is attached. Which products get many views but few purchases, and what should I check on their pages?

> We have €3,000 extra for ads. Which products convert well but get little traffic?

> Many people add our office chair to the cart, and almost nobody buys it. What could be the reason, and how do we find out?

**What to provide**

| | |
|---|---|
| **Required** | One row per product with views, add to carts, and purchases, 28 to 90 days |
| **Helpful** | Category, revenue, stock, price changes, returns |
| **Can come from MCP** | GA4 item reports, Shopify products and stock, Hardal Commerce report |
| **You get** | Products to repair, products to show more often, and at most five actions |

## shopify-ai-revenue-report

Shows what visitors from ChatGPT, Gemini, and other assistants buy. [Open the skill](measurement-for-shopify-stores/shopify-ai-revenue-report/SKILL.md)

**Example prompts**

> How much did we sell through ChatGPT and other AI tools since September? GA4 and Shopify are connected.

> Which products do people from AI assistants buy, and is that different from our normal customers? The order file has UTM and referrer.

> Our CEO wants an AI search slide for the January meeting. Give me honest numbers and say what we cannot see.

**What to provide**

| | |
|---|---|
| **Required** | Orders with referrer or UTM source, or a GA4 report by source |
| **Helpful** | Product columns, Shopify Agentic report, answers to 'How did you hear about us?' |
| **Can come from MCP** | Shopify journey data, GA4 by source, Search Console, Hardal acquisition and Commerce |
| **You get** | Orders, revenue, and products by assistant, orders placed inside an assistant, and what is missing |

The result is a lower limit, because many AI visits arrive without a source.

# Pipeline Measurement for B2B Startups

Folder: [pipeline-measurement-for-b2b-startups](pipeline-measurement-for-b2b-startups/). For B2B startups that want to understand which marketing activities, acquisition channels and product experiences turn into paying customers.

## source-to-pipeline-report

Shows which channels bring opportunities and customers, not only leads. [Open the skill](pipeline-measurement-for-b2b-startups/source-to-pipeline-report/SKILL.md)

**Example prompts**

> HubSpot is connected. Which channels brought the customers we won this year, and what did an opportunity cost per channel? Spend is in the attached file.

> Google Ads brings 80 leads a month, LinkedIn only 15. Sales says LinkedIn is better. Is that true?

> I need one slide for our board: where does our pipeline come from? We closed 14 deals this year, so be honest about what we can say.

**What to provide**

| | |
|---|---|
| **Required** | One row per lead with source, created date, and a date per stage |
| **Helpful** | Deal value and deal ID, spend per source, usual sales cycle |
| **Can come from MCP** | HubSpot, Salesforce, Attio, or Pipedrive records, Google Ads and Meta spend |
| **You get** | Leads, qualified leads, opportunities, revenue, and cost per stage by channel, and one budget decision |

Use IDs instead of names and emails.

## account-journey-builder

Joins the contacts of several people from one company into one timeline. [Open the skill](pipeline-measurement-for-b2b-startups/account-journey-builder/SKILL.md)

**Example prompts**

> Three people from the same company often talk to us before a deal. HubSpot is connected. Show me the journeys of the last ten deals.

> The files have webinar guests, demo requests, and newsletter clicks with work emails, plus our deals. What usually happens before a deal?

> Do companies with two or more active people buy more often? We closed 23 deals this year.

**What to provide**

| | |
|---|---|
| **Required** | Touches with date, channel, and company domain or work email, and deals with company domain and date |
| **Helpful** | Won or lost, contact ID, accounts that did not become a deal |
| **Can come from MCP** | HubSpot, Salesforce, Attio, Pipedrive, Luma guests, Calendly meetings, Intercom |
| **You get** | Typical journeys, first and last touches, people involved, and what to store from now on |

Emails are only used to read the company domain.

## activation-to-paid-analysis

Shows what later customers do in their first days. [Open the skill](pipeline-measurement-for-b2b-startups/activation-to-paid-analysis/SKILL.md)

**Example prompts**

> We have a 14-day trial, and 9% pay. The file has 1,400 accounts with actions in the first 7 days. What do paying teams do differently?

> Everyone says our activation event is 'created first project'. Does the data support it?

> PostHog and Stripe are connected. Help me find our activation metric. We only have 38 paying customers so far.

**What to provide**

| | |
|---|---|
| **Required** | One row per sign-up or company with paid yes or no, and early actions as counts or yes/no in the same time window |
| **Helpful** | Sign-up date, trial length, source, plan |
| **Can come from MCP** | PostHog, Mixpanel, or Amplitude events, Stripe subscriptions |
| **You get** | Paid rate with and without each action, one or two activation candidates, and a test |

## demo-quality-audit

Shows which campaigns bring good demos and which waste sales time. [Open the skill](pipeline-measurement-for-b2b-startups/demo-quality-audit/SKILL.md)

**Example prompts**

> Sales says our Meta leads are junk. We had 210 demo requests since September. The CRM export and spend are attached. Who is right?

> Our LinkedIn lead forms cost €45 per lead, the website form €160. Which one brings demos that become opportunities?

> Only half of booked demos take place. Is that a campaign problem or our process?

**What to provide**

| | |
|---|---|
| **Required** | One row per demo request with campaign and outcome (held, qualified, opportunity) |
| **Helpful** | Rejection reason, company size, spend per campaign, response time |
| **Can come from MCP** | HubSpot, Salesforce, Attio, or Pipedrive outcomes, Calendly meetings, ad spend |
| **You get** | Cost per qualified demo by campaign, reasons for failure, and three changes for this month |

## event-to-pipeline-report

Shows what webinars, meetups, and fairs did for your pipeline. [Open the skill](pipeline-measurement-for-b2b-startups/event-to-pipeline-report/SKILL.md)

**Example prompts**

> We spent €14,000 on a trade fair in Berlin in October. The badge list and our deals are attached. Was it worth it?

> We ran six webinars this year. Luma and HubSpot are connected. Which ones led to new opportunities, and which only reached existing customers?

> Next year we have budget for three events. Which of this year's formats should we repeat?

**What to provide**

| | |
|---|---|
| **Required** | Registrations with event, date, and company domain or work email, and deals with company domain, date, and value |
| **Helpful** | Attended yes or no, closing date, costs per event |
| **Can come from MCP** | Luma or Zoom guests, HubSpot, Salesforce, Attio, or Pipedrive deals |
| **You get** | New and already open deals per event, cost per new deal, a comparison with absent guests, and a decision per event |

Emails are only used to read the company domain.

## b2b-tracking-loss-audit

Shows how many real sign-ups and demo requests your analytics sees. [Open the skill](pipeline-measurement-for-b2b-startups/b2b-tracking-loss-audit/SKILL.md)

**Example prompts**

> Our database has 100 sign-ups for last week, GA4 shows 61. We offer Google login and email. Where are the others?

> We sell a developer tool. How many of our sign-ups are invisible because of ad blockers? Both exports are attached.

> Demo requests in HubSpot and in Google Ads do not match. Check November and tell me what to repair first.

**What to provide**

| | |
|---|---|
| **Required** | One row per real sign-up or demo request with an ID, and the IDs recorded in at least one tool |
| **Helpful** | Sign-up method, form, browser, country, recent releases |
| **Can come from MCP** | GA4, PostHog, Mixpanel, or Amplitude event counts, HubSpot contacts, Google Ads conversions |
| **You get** | Coverage per tool, groups with missing records, likely causes, and repairs in order |

Use user IDs. If you must use emails, the script only compares hashes.

## crm-attribution-gap-audit

Finds out why leads in your CRM have no source. [Open the skill](pipeline-measurement-for-b2b-startups/crm-attribution-gap-audit/SKILL.md)

**Example prompts**

> 58% of our contacts in HubSpot have the source 'Offline Sources'. We hardly do anything offline. HubSpot is connected, find the reason.

> Our demo form is built with Typeform and sends leads to Salesforce. UTM fields are always empty. What do we need to change?

> Since our new website in October, many more leads are 'Direct'. The export is attached. What happened?

**What to provide**

| | |
|---|---|
| **Required** | CRM export with created date, all source fields, and how the record was made (form, import, integration) |
| **Helpful** | Owner, deal value, own domains, changes to forms or website |
| **Can come from MCP** | HubSpot, Salesforce, Attio, or Pipedrive contacts |
| **You get** | The gap by kind, the route that causes it, repairs in order, and field rules |

Remove names, emails, and phone numbers.

## qualified-lead-signal-audit

Checks whether your ad platforms know which leads became real opportunities. [Open the skill](pipeline-measurement-for-b2b-startups/qualified-lead-signal-audit/SKILL.md)

**Example prompts**

> We spend €8,000 a month on Google and LinkedIn. Both optimise for the demo form. Do they know which demos became opportunities? HubSpot is connected.

> Our offline conversion import to Google has run since summer. Does it really cover all qualified leads? CRM export and upload log are attached.

> We have about 12 qualified leads a month. Is it worth sending them back to Meta at all?

**What to provide**

| | |
|---|---|
| **Required** | Leads from ads with a date per stage, and a list or screenshot of conversion events per platform |
| **Helpful** | Which IDs are stored (gclid, li_fat_id, email yes/no), upload logs, spend per platform |
| **Can come from MCP** | HubSpot, Salesforce, Attio, or Pipedrive stages, Google Ads actions, Meta datasets |
| **You get** | The gap per platform, the stage that fits, the first step, and what to store from today |

Use yes or no instead of real emails.

## linkedin-capi-readiness

Checks whether you can optimise LinkedIn campaigns for qualified leads. [Open the skill](pipeline-measurement-for-b2b-startups/linkedin-capi-readiness/SKILL.md)

**Example prompts**

> We spend €6,000 a month on LinkedIn and get about 14 qualified leads. HubSpot is our CRM. Are we ready to optimise for qualified leads?

> Do we need the Conversions API, or is LinkedIn's HubSpot connection enough?

> LinkedIn shows 9 conversions for November, our CRM has 31 leads from LinkedIn. What is missing in our setup?

**What to provide**

| | |
|---|---|
| **Required** | LinkedIn leads with created date and qualified date, and which IDs you store |
| **Helpful** | CRM in use, campaign goal, monthly spend, conversion rules, ad account role |
| **Can come from MCP** | HubSpot, Salesforce, Attio, or Pipedrive leads. LinkedIn has no official MCP |
| **You get** | A verdict, seven gates, the best route, and a two-week plan |

Use yes or no instead of real emails.

## website-to-product-attribution

Checks whether the campaign source survives until sign-up in your product. [Open the skill](pipeline-measurement-for-b2b-startups/website-to-product-attribution/SKILL.md)

**Example prompts**

> Our website is on mysaas.eu, the app on app.mysaas.io. In PostHog most new users come from 'direct'. Where do we lose the source?

> 70% of our users sign up with Google. For them, UTM is always empty. How do we fix that?

> We want to know which campaign brought our paying users. What do we have to store at sign-up? We use Next.js, Clerk, and Stripe.

**What to provide**

| | |
|---|---|
| **Required** | Sign-ups with source fields and sign-up method, or a description of the path if no source is stored |
| **Helpful** | Domains, login providers, addresses from a test sign-up |
| **Can come from MCP** | PostHog, Mixpanel, or Amplitude user properties, Stripe metadata, GA4 |
| **You get** | The step where the source is lost, the gap by sign-up method, fields to store, and test cases |

Remove names and emails.

## pricing-to-demo-funnel

Shows where pricing page visitors stop before they request a demo. [Open the skill](pipeline-measurement-for-b2b-startups/pricing-to-demo-funnel/SKILL.md)

**Example prompts**

> About 900 people a month visit our pricing page, and 11 request a demo. PostHog is connected. Where do they stop?

> Our pricing page is mysaas.eu/pricing. On mobile hardly anyone books a demo. The events are attached. What should we change first?

> We want to hide prices and use only 'Talk to sales'. What does our funnel say about that idea?

**What to provide**

| | |
|---|---|
| **Required** | Events with visitor ID, page or event name, and time, or a connected analytics tool |
| **Helpful** | Device, source, number of real demo requests, link to the page |
| **Can come from MCP** | PostHog, Mixpanel, Amplitude, or GA4 funnels, Calendly bookings |
| **You get** | The funnel by step and device, tracking gaps, and one change to test first |

## trial-conversion-signal-planner

Decides which trial event your ad platforms should optimise for. [Open the skill](pipeline-measurement-for-b2b-startups/trial-conversion-signal-planner/SKILL.md)

**Example prompts**

> We get 220 sign-ups a month from Google Ads, 45 activate, 9 pay. Which event should we optimise for?

> Our trial lasts 30 days, so payments come late. What can we send to Meta that arrives earlier and still means something?

> We spend €3,000 a month and have 6 new customers. Is value-based bidding possible for us, or is it too early?

**What to provide**

| | |
|---|---|
| **Required** | One row per sign-up from ads with dates for trial, activation, and payment |
| **Helpful** | Stored IDs (gclid, li_fat_id, email yes/no), spend per platform, price and margin |
| **Can come from MCP** | Stripe subscriptions, PostHog, Mixpanel, or Amplitude events, Google Ads actions |
| **You get** | The event for bidding and for reporting per platform, its value, a build plan, and a rule for the switch |

Use yes or no instead of real emails.

## ai-to-pipeline-report

Shows whether visitors from ChatGPT and other assistants become customers. [Open the skill](pipeline-measurement-for-b2b-startups/ai-to-pipeline-report/SKILL.md)

**Example prompts**

> HubSpot shows some contacts from chatgpt.com. How many became opportunities, and are they better than leads from Google?

> Our investor asks about AI search. GA4 and Attio are connected. Give me honest numbers for the last six months.

> We wrote 20 comparison pages for AI search in summer. Did they bring any demos?

**What to provide**

| | |
|---|---|
| **Required** | CRM leads with source, UTM source, or referrer, and stage dates |
| **Helpful** | Visits by source, deal value, answers to 'How did you hear about us?' |
| **Can come from MCP** | HubSpot, Salesforce, Attio, or Pipedrive leads, GA4 or PostHog visits, Search Console, Hardal |
| **You get** | Leads, opportunities, and value per assistant, a fair comparison, landing pages, and blind spots |

The result is a lower limit.

## content-to-pipeline-report

Shows which content people read before they became customers. [Open the skill](pipeline-measurement-for-b2b-startups/content-to-pipeline-report/SKILL.md)

**Example prompts**

> We wrote 60 blog posts this year. Which ones did customers read before their demo? The page views and leads from HubSpot are attached.

> Our blog has 20,000 visits a month and nearly no demos. Should we stop? GA4 and Search Console are connected.

> Do people who read our docs before sign-up become paying customers more often?

**What to provide**

| | |
|---|---|
| **Required** | Page views with a contact or visitor ID, and leads with the same ID, date, and stage |
| **Helpful** | Deal value, list of content folders, views of people who did not become leads |
| **Can come from MCP** | HubSpot contacts, PostHog, Mixpanel, or Amplitude page views, GA4 landing pages, Search Console |
| **You get** | Pages that start or support deals, pages without effect, and three short lists for action |

Use contact IDs instead of emails.

## b2b-measurement-setup-builder

Builds a lean tracking plan for a new B2B product. [Open the skill](pipeline-measurement-for-b2b-startups/b2b-measurement-setup-builder/SKILL.md)

**Example prompts**

> We launch our SaaS in January. Next.js, Supabase, Stripe, and Attio. What should we track from day one? One developer has two days.

> We have 140 events in PostHog and nobody uses them. Make a plan with the ones that matter. We sell through demos.

> Which tools do we really need to know where our customers come from? We are three people and have €100 a month.

**What to provide**

| | |
|---|---|
| **Required** | How people buy (trial, demo, or both), your tools, and what you want to decide with the numbers |
| **Helpful** | Code repository, domains, channels, sign-ups or demos per month, who will build it |
| **Can come from MCP** | Existing events in PostHog, Mixpanel, or Amplitude, CRM fields, Stripe plans |
| **You get** | Eight to twelve events with their place, IDs and source fields, tool options, a three-week plan, and a CSV for the developer |

## demo-booking-attribution-audit

Checks whether you know the real source of booked meetings. [Open the skill](pipeline-measurement-for-b2b-startups/demo-booking-attribution-audit/SKILL.md)

**Example prompts**

> We use Calendly in a popup on every page. In HubSpot, all demo leads are 'Direct' or 'Offline'. How do we get the real source?

> We changed from Calendly to Cal.com. Since then UTM fields are empty in our CRM. What do we need to set?

> Google Ads shows no conversions, although we had 18 demos last month. They book through an embedded calendar.

**What to provide**

| | |
|---|---|
| **Required** | Which booking tool you use and how it is built into the site, and a bookings export with UTM fields |
| **Helpful** | Addresses from a test booking, event types, CRM connection, webhook data without personal details |
| **Can come from MCP** | Calendly or Cal.com bookings, HubSpot, Salesforce, or Attio leads, Google Ads conversions |
| **You get** | The gap by way of booking, the step where the source is lost, and a simple and a strong repair |

Remove names, emails, and answers from the export.

## b2b-conversion-lag-audit

Checks whether your sales cycle is longer than the ad platforms can see. [Open the skill](pipeline-measurement-for-b2b-startups/b2b-conversion-lag-audit/SKILL.md)

**Example prompts**

> Our deals take four to six months. Google Ads shows leads but no revenue. How much can it see at all? The CRM export is attached.

> Google rejected many of our offline conversions as too old. Which stage should we upload instead?

> Our CEO wants to stop LinkedIn after six weeks because no deal has closed. Is six weeks enough to decide?

**What to provide**

| | |
|---|---|
| **Required** | One row per lead with first contact or created date and dates for qualified, opportunity, and won |
| **Helpful** | Channel, deal value, open leads, window settings in the ad accounts |
| **Can come from MCP** | HubSpot, Salesforce, Attio, or Pipedrive dates, Google Ads days to conversion |
| **You get** | Days per stage, share inside each platform's window, the signal to use with a value, and when to judge campaigns |

Use lead IDs instead of names and emails.

# Hardal setup

For teams that use Hardal or want to start with it. This is the only skill here that needs a Hardal account.

## hardal-setup

Installs, checks, and troubleshoots Hardal for the website, app, or backend you choose. [Open the skill](hardal-setup/SKILL.md)

**Example prompts**

> Add Hardal Web Analytics to this Next.js app. Check the existing consent setup and tell me how to verify the first page view.

> Send a test event from our backend to Hardal, and show me how to confirm that it arrived in the right source.

> Our AI Visibility source is still waiting for data. Find out why.

**What to provide**

| | |
|---|---|
| **Required** | The project you want to connect, and the values for your source from **Manage → Configuration** in the [Hardal dashboard](https://app.hardal.ai) |
| **Helpful** | A screenshot of the setup page, the existing consent and tag setup, who manages your DNS |
| **You get** | The installation or fix, the evidence that it works, and any check that is still open |

Keep passwords and API keys out of the chat.

# Send a file or connect a tool

Both work. A skill goes in this order:

1. If you gave a file, it uses the file.
2. For missing data, it checks whether that tool's MCP is connected and reads from there.
3. If it is not connected, it tells you whether an official MCP exists. You connect it or send the file.

| Tool | Official MCP | Note |
|---|---|---|
| GA4 | [Yes](https://developers.google.com/analytics/devguides/MCP) | Runs on your own computer or server, needs technical setup |
| Google Ads | [Yes](https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server) | Runs on your own computer or server, needs technical setup |
| Meta Ads | [Yes](https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-overview) | Also reads the EMQ score |
| TikTok Ads | [Yes](https://ads.tiktok.com/resources/help/article/about-tiktok-for-business-mcp-server) | Hosted by TikTok |
| Shopify | Yes | In Claude's connector directory |
| WooCommerce | [Yes](https://developer.woocommerce.com/docs/features/mcp/) | Developer preview; needs a plugin on the store's WordPress |
| Stripe | [Yes](https://docs.stripe.com/mcp) | Payments and refunds |
| HubSpot | [Yes](https://developers.hubspot.com/mcp) | Deals |
| Salesforce | [Yes](https://developer.salesforce.com/docs/platform/hosted-mcp-servers/guide) | Enterprise and above; an admin must turn it on |
| AppsFlyer | [Yes, beta](https://support.appsflyer.com/hc/en-us/articles/36349070304785--Beta-AppsFlyer-MCP) | Totals |
| Adjust | [Yes](https://help.adjust.com/en/article/adjust-mcp) | Totals; Adjust must enable it for your account |
| RevenueCat | [Yes](https://www.revenuecat.com/docs/tools/mcp) | Subscription and revenue charts |
| Amplitude, Mixpanel, PostHog | Yes: [Amplitude](https://amplitude.com/docs/amplitude-ai/amplitude-mcp), [Mixpanel](https://docs.mixpanel.com/docs/mcp), [PostHog](https://posthog.com/docs/model-context-protocol) | Funnel and event reports. Amplitude: not on the Free and Growth plans |
| Attio, Pipedrive | Yes: [Attio](https://docs.attio.com/mcp/overview), [Pipedrive](https://www.pipedrive.com/en/features/mcp-server) | Contacts and deals |
| Calendly, Cal.com | Yes: [Calendly](https://developer.calendly.com/docs/mcp/supported-tools), [Cal.com](https://cal.com/docs/mcp-server) | Bookings |
| Luma, Zoom | Yes: [Luma](https://help.luma.com/p/mcp), [Zoom](https://developers.zoom.us/docs/mcp/zoom-mcp-server/) | Event guests, meetings |
| Intercom | [Yes](https://developers.intercom.com/docs/guides/mcp) | Contacts and conversations |
| LinkedIn Ads | No official MCP | Third-party connectors exist; the report export also works |
| Google Search Console | No official MCP | The export works |
| Hardal | [Yes](https://usehardal.com/mcp) | Totals, read-only |
| Google Tag Manager | No official MCP | Community versions exist; the container JSON file also works |

Checked in December 2026. Some of these MCPs can also change ads or records. The skills are written to read only.
