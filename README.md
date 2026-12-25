<p align="center">
  <a href="https://usehardal.com/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://imge.usehardal.com/cdn/logo/new/svg/hnav0hronsb1fttdnmph.svg?raw=1">
      <source media="(prefers-color-scheme: light)" srcset="https://imge.usehardal.com/cdn/logo/new/svg/ptlior6hfvknmblekenh.svg?raw=1">
      <img src="https://imge.usehardal.com/cdn/logo/new/svg/ptlior6hfvknmblekenh.svg?raw=1" alt="Hardal" width="180">
    </picture>
  </a>
</p>

# Hardal Skill Library

Agent skills for marketing, growth, and startup teams who want to trust their numbers. Maintained by [Hardal](https://usehardal.com).

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

![Hardal Skill Library: 67 marketing skills and hardal-setup, for teams who want to trust their numbers](assets/hardal-skills.png)

Give your AI agent an export, a screenshot, or a connected tool, and it finds what your tracking misses, which channels bring customers, and what to fix first. The 67 marketing skills work without a Hardal account. If you use Hardal, [`hardal-setup`](#hardal-setup) installs and checks it for you.

**[See example prompts for every skill →](PROMPTS.md)**

## Categories

| Category | For | Skills |
|---|---|---|
| [Tracking Audits & Data Loss Detection for Marketers](#tracking-audits--data-loss-detection-for-marketers) | Marketers who see different numbers in every tool | 8 |
| [Cross-Channel Sales Attribution for Growth Teams](#cross-channel-sales-attribution-for-growth-teams) | Growth teams whose sales end in an app, a store, or a call | 9 |
| [Ad Performance & Conversion Signal Optimization for Paid Media Teams](#ad-performance--conversion-signal-optimization-for-paid-media-teams) | Paid media teams that want better customers from the same budget | 7 |
| [Signal Engineering for Mobile Apps & Game Studios](#signal-engineering-for-mobile-apps--game-studios) | App and game teams that buy users with ads | 11 |
| [Measurement for Shopify Stores](#measurement-for-shopify-stores) | Shopify merchants | 15 |
| [Pipeline Measurement for B2B Startups](#pipeline-measurement-for-b2b-startups) | B2B startups that sell through trials, demos, or a sales team | 17 |
| [Hardal setup](#hardal-setup) | Teams that install or troubleshoot Hardal | 1 |

## Install

Give Claude the link to this library and it installs the skills for you. No terminal needed.

1. Open the Claude desktop app and go to the **Code** tab.
2. Paste one of these prompts:

**One skill**

> Install the shopify-tracking-loss-audit skill from https://github.com/usehardal/hardal-skills for all my projects.

**A whole category**

> Install all skills in the measurement-for-shopify-stores folder of https://github.com/usehardal/hardal-skills for all my projects.

**Not sure which one you need**

> Look at the skills in https://github.com/usehardal/hardal-skills. We run a Shopify store, and Meta shows more sales than we have orders. Tell me which skills fit, and install them when I say yes.

3. Attach your data and paste a prompt from [PROMPTS.md](PROMPTS.md). If Claude does not find the new skill, start a new session.

The same prompts work in Claude Code in the terminal and in Codex. They do not work in a normal Claude chat or in Cowork, because skills installed this way are saved on your computer for Claude Code. To add a skill there, follow [Claude's help page](https://support.claude.com/en/articles/12512180-using-skills-in-claude).

<details>
<summary>Install by hand with the terminal</summary>

```bash
git clone https://github.com/usehardal/hardal-skills.git
cd hardal-skills
mkdir -p ~/.claude/skills

# One skill
cp -R tracking-audits-and-data-loss-detection/tracking-health-audit ~/.claude/skills/

# A whole category
cp -R measurement-for-shopify-stores/* ~/.claude/skills/
```

For Codex, use `~/.agents/skills` instead of `~/.claude/skills`. To use a skill in one project only, copy it to `.claude/skills/` or `.agents/skills/` in that project. Copy the skill folders themselves, not the category folder around them.

</details>

## Use

Describe your problem and attach your data. The agent picks the matching skill:

> Our CFO asks: Meta says 3x ROAS, but that money is not in the bank. Shopify orders, GA4, Meta, and Google Ads exports for November are attached. Write a one-page report that explains the gap.

You can also name the skill: `/ga4-vs-ad-platform-reconciler` in Claude, `$ga4-vs-ad-platform-reconciler` in Codex. [PROMPTS.md](PROMPTS.md) has three prompts per skill and lists the data each one needs.

Remove access tokens and personal data that the skill does not need before you share a file. [PROMPTS.md](PROMPTS.md) says what to remove for each skill.

The scripts in the marketing skills need Python 3.9 or newer and no extra packages. Of these, only `scan_site.py` and `audit_utms.py --check-links` use the network, and only to open the addresses given to them plus Google's public GTM container files.

## Skills

### Tracking Audits & Data Loss Detection for Marketers

Folder: [tracking-audits-and-data-loss-detection](tracking-audits-and-data-loss-detection/). Find out how much conversion data you're losing, why GA4, Meta and Google Ads report different numbers, and what to fix to make better marketing decisions.

| Skill | Give it | Get back |
|---|---|---|
| [tracking-health-audit](tracking-audits-and-data-loss-detection/tracking-health-audit/SKILL.md) | A URL, optionally browser captures and order counts | What fires under each consent choice, the measured data gap, a fix list |
| [meta-emq-diagnostics](tracking-audits-and-data-loss-detection/meta-emq-diagnostics/SKILL.md) | CAPI payloads, a Dataset Quality response, or Events Manager screenshots | Missing or invalid match keys, deduplication faults, a developer note |
| [ga4-vs-ad-platform-reconciler](tracking-audits-and-data-loss-detection/ga4-vs-ad-platform-reconciler/SKILL.md) | Order, GA4, and ad platform exports | A one-page variance report |
| [utm-taxonomy-enforcer](tracking-audits-and-data-loss-detection/utm-taxonomy-enforcer/SKILL.md) | Campaign links or a GA4 source/medium export | Corrected links, an old-to-new mapping, a team standard |
| [event-naming-spec-builder](tracking-audits-and-data-loss-detection/event-naming-spec-builder/SKILL.md) | Business goals, channels, and the current event list if there is one | A tracking plan for the developer, as a document and a CSV |
| [event-schema-drift-detector](tracking-audits-and-data-loss-detection/event-schema-drift-detector/SKILL.md) | Event samples from before and after a release | Parameters that vanished, changed type, or became constant, ranked by damage |
| [signal-delivery-audit](tracking-audits-and-data-loss-detection/signal-delivery-audit/SKILL.md) | A log of sent server events with response codes | Accepted, rejected, late, and never sent events per platform, with reasons |
| [consent-loss-breakdown](tracking-audits-and-data-loss-detection/consent-loss-breakdown/SKILL.md) | Orders with consent choice and tracked IDs, or only totals | The gap split into refusals and technical loss, and what can be repaired |

### Cross-Channel Sales Attribution for Growth Teams

Folder: [cross-channel-sales-attribution](cross-channel-sales-attribution/). Understand which marketing channels bring paying customers, even when the journey starts with an online ad and ends in a mobile app, a physical store or a sales call.

| Skill | Give it | Get back |
|---|---|---|
| [web-to-app-funnel-mapper](cross-channel-sales-attribution/web-to-app-funnel-mapper/SKILL.md) | The ad-to-app journey, links, and tools | A handover map, the broken steps, a phone test script |
| [offline-to-ad-signal-mapper](cross-channel-sales-attribution/offline-to-ad-signal-mapper/SKILL.md) | A CRM, call centre, or store sales export | A match readiness check and a feed design for ad platforms |
| [mmp-plus-s2s-enrichment-guide](cross-channel-sales-attribution/mmp-plus-s2s-enrichment-guide/SKILL.md) | The MMP, app events, and ad platforms in use | An event routing matrix without double counting |
| [multi-touch-sanity-check](cross-channel-sales-attribution/multi-touch-sanity-check/SKILL.md) | Sales, new customers, and ad spend for two periods | A one-page growth verdict with a confidence level |
| [funnel-dropoff-investigator](cross-channel-sales-attribution/funnel-dropoff-investigator/SKILL.md) | Funnel counts before and after the drop, plus backend counts | Tracking fault or real problem, with evidence |
| [lead-scoring-to-capi-bridge](cross-channel-sales-attribution/lead-scoring-to-capi-bridge/SKILL.md) | A lead export with stage dates | The stage to optimise for, its value, and the sending rule |
| [cross-domain-handoff-audit](cross-channel-sales-attribution/cross-domain-handoff-audit/SKILL.md) | The route across domains, and addresses from a test visit | The first step where the source is lost, the cause, and the repair |
| [conversion-lag-profiler](cross-channel-sales-attribution/conversion-lag-profiler/SKILL.md) | Customers with first contact, conversion date, and channel | Days to convert by channel, the right window, and when to judge campaigns |
| [self-reported-attribution-check](cross-channel-sales-attribution/self-reported-attribution-check/SKILL.md) | Survey answers and tracked source per customer | Channels that tracking misses or overrates, and what to test next |

### Ad Performance & Conversion Signal Optimization for Paid Media Teams

Folder: [ad-performance-and-conversion-signal-optimization](ad-performance-and-conversion-signal-optimization/). Get better results from your advertising budget by helping ad platforms optimize for qualified leads, profitable orders and high-value customers.

| Skill | Give it | Get back |
|---|---|---|
| [capi-signal-enrichment-planner](ad-performance-and-conversion-signal-optimization/capi-signal-enrichment-planner/SKILL.md) | The current pixel or CAPI setup and where margin, returns, and customer data live | At most three signals to add, in order, with fields and rollout |
| [value-based-bidding-calculator](ad-performance-and-conversion-signal-optimization/value-based-bidding-calculator/SKILL.md) | An order export with cost or margin | Value factors, converted ROAS targets, and whether to switch |
| [google-enhanced-conversions-prep](ad-performance-and-conversion-signal-optimization/google-enhanced-conversions-prep/SKILL.md) | The conversion setup and, if available, a lead or order file | A readiness checklist, data quality counts, and a test plan |
| [incrementality-test-designer](ad-performance-and-conversion-signal-optimization/incrementality-test-designer/SKILL.md) | Sales by region and week, or a user list size | Test and control regions, duration, minimum budget, and a decision rule |
| [primary-conversion-audit](ad-performance-and-conversion-signal-optimization/primary-conversion-audit/SKILL.md) | The list of conversion actions and the campaigns that use them | What campaigns really optimise for, conflicts, and a clean target setup |
| [signal-value-backtest](ad-performance-and-conversion-signal-optimization/signal-value-backtest/SKILL.md) | Past customers with candidate values and the real later value | Which value model finds the best customers, and how to go live |
| [incrementality-test-readout](ad-performance-and-conversion-signal-optimization/incrementality-test-readout/SKILL.md) | Sales by region and week, or group totals from a finished test | Extra sales with a range, incremental ROAS, validity check, and a budget decision |

### Signal Engineering for Mobile Apps & Game Studios

Folder: [signal-engineering-for-mobile-apps-and-games](signal-engineering-for-mobile-apps-and-games/). For teams that want ad platforms to understand what their users and players are really worth.

| Skill | Give it | Get back |
|---|---|---|
| [mobile-revenue-gap-audit](signal-engineering-for-mobile-apps-and-games/mobile-revenue-gap-audit/SKILL.md) | Transactions from the store or backend, and MMP revenue events | A bridge from store to MMP revenue: lost sales, duplicates, net or gross, refunds |
| [iap-duplicate-detector](signal-engineering-for-mobile-apps-and-games/iap-duplicate-detector/SKILL.md) | Raw purchase events with time, value, user, and transaction ID | How much revenue is counted twice, by which senders, and who should own the event |
| [subscription-lifecycle-audit](signal-engineering-for-mobile-apps-and-games/subscription-lifecycle-audit/SKILL.md) | Subscription events from billing, and what the MMP or ad platform received | Coverage, delay, and value for each stage from trial to refund |
| [skan-revenue-schema-review](signal-engineering-for-mobile-apps-and-games/skan-revenue-schema-review/SKILL.md) | The conversion value schema and early revenue per iOS user | A tested schema with better revenue buckets and a change plan |
| [mmp-signal-enrichment-audit](signal-engineering-for-mobile-apps-and-games/mmp-signal-enrichment-audit/SKILL.md) | The MMP event list and what the backend knows | At most five valuable events to add or repair |
| [sdk-vs-server-event-audit](signal-engineering-for-mobile-apps-and-games/sdk-vs-server-event-audit/SKILL.md) | SDK events and backend counts | Which events the backend can confirm, and which should move |
| [ad-network-signal-coverage](signal-engineering-for-mobile-apps-and-games/ad-network-signal-coverage/SKILL.md) | Network event screens and MMP partner settings | A matrix of what Meta, Google, and TikTok see, and the blind spots |
| [webshop-to-game-attribution](signal-engineering-for-mobile-apps-and-games/webshop-to-game-attribution/SKILL.md) | Web shop orders and players with install source | Web revenue by campaign, broken links, and corrected ROAS |
| [mobile-signal-routing-planner](signal-engineering-for-mobile-apps-and-games/mobile-signal-routing-planner/SKILL.md) | Events, platforms, and tools in use | A tested routing table: one route per event and platform |
| [mobile-capi-readiness-check](signal-engineering-for-mobile-apps-and-games/mobile-capi-readiness-check/SKILL.md) | The event, target platform, and stored IDs | Go or no-go, with the shortest way to a first live event |
| [first-party-data-readiness](signal-engineering-for-mobile-apps-and-games/first-party-data-readiness/SKILL.md) | A list of data sources, or one user table | Fields that can improve ads now, after repair, or not at all |

Not sure where to start? Revenue does not match: `mobile-revenue-gap-audit`. Campaigns find the wrong users: `mmp-signal-enrichment-audit`. Planning server-side: `mobile-capi-readiness-check`.

### Measurement for Shopify Stores

Folder: [measurement-for-shopify-stores](measurement-for-shopify-stores/). For Shopify merchants who want to understand which orders, customers and products actually drive profitable growth.

| Skill | Give it | Get back |
|---|---|---|
| [shopify-purchase-dedup-audit](measurement-for-shopify-stores/shopify-purchase-dedup-audit/SKILL.md) | Purchase events with sender and order ID, and the list of tracking apps | Orders counted twice, by which apps, and one sender per platform |
| [shopify-checkout-coverage](measurement-for-shopify-stores/shopify-checkout-coverage/SKILL.md) | Orders export, and recorded purchases with order ID | Coverage by payment method and order type, causes, and a test plan |
| [shopify-catalog-id-check](measurement-for-shopify-stores/shopify-catalog-id-check/SKILL.md) | Product IDs from events, and the catalog or feed export | The match rate, the reason, and one rule that repairs the IDs |
| [shopify-refund-impact](measurement-for-shopify-stores/shopify-refund-impact/SKILL.md) | Orders export with refunds, and spend by campaign | ROAS after returns by campaign, and whether the ad platforms should know |
| [shopify-new-customer-roas](measurement-for-shopify-stores/shopify-new-customer-roas/SKILL.md) | Order history with campaign, and spend | New customers, new customer ROAS, and cost per new customer by campaign |
| [shopify-tracking-loss-audit](measurement-for-shopify-stores/shopify-tracking-loss-audit/SKILL.md) | Orders export, and recorded purchases from each tool | Coverage per tool, where orders are missing, and what can be repaired |
| [shopify-attribution-gap-audit](measurement-for-shopify-stores/shopify-attribution-gap-audit/SKILL.md) | Orders with referrer, landing page, or UTM | Orders without a usable source, by cause, and what can be repaired |
| [shopify-server-side-readiness](measurement-for-shopify-stores/shopify-server-side-readiness/SKILL.md) | Tracking setup, order volume, and ad platforms | Go, partly, or not yet, the way that fits, and a four-week plan |
| [shopify-ad-signal-coverage](measurement-for-shopify-stores/shopify-ad-signal-coverage/SKILL.md) | Screenshots of Customer events and each ad platform | A matrix of what Meta, Google, and TikTok see, and the smallest fix per gap |
| [shopify-pixel-stack-audit](measurement-for-shopify-stores/shopify-pixel-stack-audit/SKILL.md) | Theme file, custom pixel code, GTM export, and app list | All tracking senders, conflicts, dead code, and a safe clean-up order |
| [shopify-payment-referral-audit](measurement-for-shopify-stores/shopify-payment-referral-audit/SKILL.md) | GA4 traffic report by source with revenue | Revenue credited to payment pages, and the exact domains to exclude |
| [shopify-consent-impact](measurement-for-shopify-stores/shopify-consent-impact/SKILL.md) | Daily Shopify and tracked revenue around the change, and the accept rate | How much of the fall is real, how much is measurement, and what to repair |
| [shopify-multi-currency-audit](measurement-for-shopify-stores/shopify-multi-currency-audit/SKILL.md) | Orders with both currencies, and tracked purchases | Orders with a wrong value or currency, the cause, and one rule |
| [shopify-product-funnel-analysis](measurement-for-shopify-stores/shopify-product-funnel-analysis/SKILL.md) | Product report with views, carts, and purchases | Products that lose shoppers, products that deserve more traffic, and five actions |
| [shopify-ai-revenue-report](measurement-for-shopify-stores/shopify-ai-revenue-report/SKILL.md) | Orders or GA4 report with source | Orders, revenue, and products from AI assistants, and what the number leaves out |

Not sure where to start? Use `shopify-tracking-loss-audit`. More purchases than orders: `shopify-purchase-dedup-audit`. Good ROAS, no growth: `shopify-new-customer-roas`.

### Pipeline Measurement for B2B Startups

Folder: [pipeline-measurement-for-b2b-startups](pipeline-measurement-for-b2b-startups/). For B2B startups that want to understand which marketing activities, acquisition channels and product experiences turn into paying customers.

| Skill | Give it | Get back |
|---|---|---|
| [source-to-pipeline-report](pipeline-measurement-for-b2b-startups/source-to-pipeline-report/SKILL.md) | CRM leads with source and stage dates, and spend | Leads, opportunities, revenue, and cost per stage by channel |
| [account-journey-builder](pipeline-measurement-for-b2b-startups/account-journey-builder/SKILL.md) | Touches with company or work email, and deals | Journeys per company: touches, people, days, and channels before the deal |
| [activation-to-paid-analysis](pipeline-measurement-for-b2b-startups/activation-to-paid-analysis/SKILL.md) | Sign-ups with early actions and paid status | Which early actions go with payment, a candidate for activation, and a test |
| [demo-quality-audit](pipeline-measurement-for-b2b-startups/demo-quality-audit/SKILL.md) | Demo requests with campaign and outcome, and spend | Cost per qualified demo by campaign, reasons for bad demos, and changes to try |
| [event-to-pipeline-report](pipeline-measurement-for-b2b-startups/event-to-pipeline-report/SKILL.md) | Registrations with company, deals, and costs | New and already open deals per event, cost per new deal, and repeat or stop |
| [b2b-tracking-loss-audit](pipeline-measurement-for-b2b-startups/b2b-tracking-loss-audit/SKILL.md) | Real sign-ups or demo requests, and recorded ones from each tool | Coverage per tool, where records are missing, and repairs |
| [crm-attribution-gap-audit](pipeline-measurement-for-b2b-startups/crm-attribution-gap-audit/SKILL.md) | CRM leads with source fields and how each record was made | The form, import, or integration that loses the source, and repairs in order |
| [qualified-lead-signal-audit](pipeline-measurement-for-b2b-startups/qualified-lead-signal-audit/SKILL.md) | Leads with stage dates and stored IDs, and what platforms received | Which platforms know the qualified leads, the gap, and the first signal to send |
| [linkedin-capi-readiness](pipeline-measurement-for-b2b-startups/linkedin-capi-readiness/SKILL.md) | LinkedIn leads with stage dates and stored IDs | Go, partly, or not yet, the route, and the way to a first live event |
| [website-to-product-attribution](pipeline-measurement-for-b2b-startups/website-to-product-attribution/SKILL.md) | Sign-ups with source fields, and one test path | Where the source is lost before the product, and what to store with the account |
| [pricing-to-demo-funnel](pipeline-measurement-for-b2b-startups/pricing-to-demo-funnel/SKILL.md) | Events from the pricing page to the demo request | The step with the largest loss, by device or source, and one change to test |
| [trial-conversion-signal-planner](pipeline-measurement-for-b2b-startups/trial-conversion-signal-planner/SKILL.md) | Sign-ups from ads with trial, activation, and paid dates | The event to bid on per platform, its value, and a safe switch |
| [ai-to-pipeline-report](pipeline-measurement-for-b2b-startups/ai-to-pipeline-report/SKILL.md) | CRM leads with source, referrer, and stage dates | Leads, opportunities, and revenue from AI assistants compared with other sources |
| [content-to-pipeline-report](pipeline-measurement-for-b2b-startups/content-to-pipeline-report/SKILL.md) | Page views and leads with a shared ID | Pages that open and support deals, and what to strengthen, repair, or stop |
| [b2b-measurement-setup-builder](pipeline-measurement-for-b2b-startups/b2b-measurement-setup-builder/SKILL.md) | How you sell, your tools, and three decisions the numbers should support | A two-page plan: events, IDs, source fields, tools, and three weeks of work |
| [demo-booking-attribution-audit](pipeline-measurement-for-b2b-startups/demo-booking-attribution-audit/SKILL.md) | Bookings with UTM fields, and how the calendar is built in | Bookings without a source, where it gets lost, and a simple and a strong repair |
| [b2b-conversion-lag-audit](pipeline-measurement-for-b2b-startups/b2b-conversion-lag-audit/SKILL.md) | Leads with first contact, stage dates, and channel | How much falls outside the platform windows, and the earlier signal to use |

Not sure where to start? Nothing is set up yet: `b2b-measurement-setup-builder`. Leads have no source: `crm-attribution-gap-audit`. Leads are bad: `demo-quality-audit`.

## Hardal setup

![hardal-setup: Set up and verify Hardal analytics with your AI agent](assets/hardal-setup.png)

[hardal-setup](hardal-setup/SKILL.md) guides your agent through installing, verifying, and troubleshooting Hardal. It needs a Hardal account.

| Workflow | What the skill covers |
|---|---|
| Web Analytics | Collection domain, tracker or Shopify app, consent, business events, and a verified `page_view` |
| Mobile and backend | App or server events over HTTP, confirmed in the intended source |
| AI Visibility | Page requests forwarded from your CDN or server, and a recognized crawler visit |
| Troubleshooting | DNS, HTTPS, Content Security Policy, missing events, and Setup Status |

[Install it](#install) like any other skill, open your project in Claude Code or Codex, and ask:

> Use hardal-setup to add Hardal Web Analytics to this Next.js app. Check the existing consent setup and tell me how to verify the first page view.

Have the values from **Manage → Configuration** in the [Hardal dashboard](https://app.hardal.ai) ready, and keep credentials out of prompts and Git. To check an existing installation from the command line, see the [verification guide](hardal-setup/references/verify-troubleshoot.md).

## Links

- [Hardal website](https://usehardal.com)
- [Hardal documentation](https://docs.usehardal.com)
- [How skills are published to the Hardal catalog](catalog/README.md)
- [Report an issue](https://github.com/usehardal/hardal-skills/issues)
- [MIT license](LICENSE)
