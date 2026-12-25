---
name: cross-domain-handoff-audit
description: Find where the traffic source or visitor ID gets lost when people move between a website, landing page tool, checkout, booking tool, help centre, or app on different domains. Use whenever self-referrals appear, sessions double, conversions on another domain show as direct or referral, _gl or gclid disappears, or a booking, payment, or shop system runs on its own domain, even if they only say "we lose the source when they go to checkout".
---

# Cross-domain hand-off audit

Every change of domain is a hand-off. Follow the visitor through each one and find the first place where the source or the visitor ID is dropped. Faults after that point are only consequences.

Reply in the user's language.

First check that this fits: for an app install in between, use `web-to-app-funnel-mapper` when it is available.

## Workflow

### 1. Draw the route

List each step with its domain: ad, landing page, website, shop, checkout, payment, booking, thank-you page, app login. Note who can change each system and whether your tag can run there. Some hosted checkouts and booking tools do not allow it. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Record a test

Ask the user to open the first page with test parameters, `?utm_source=test&utm_medium=test&utm_campaign=handoff&gclid=TEST123`, accept the banner, and walk through to the end. Fill [journey-log.csv](assets/journey-log.csv) with the full address at each step and, if possible, the client ID and session ID from the browser's analytics cookies or debug view. With a connected browser tool you can do the reading steps yourself, but do not submit forms or orders.

Repeat on iPhone Safari and with each payment or booking type.

```bash
python3 scripts/check_handoff.py journey-log.csv
```

`first_break` is what matters. "Unclear" means the address alone does not prove it: compare the visitor ID on both sides.

### 3. Find the cause

| What you see | Likely cause |
|---|---|
| No `_gl` in the address on the next domain | Domain missing in the cross-domain setting, or a button built with JavaScript |
| `_gl` is there, but a new visitor ID appears | Redirect removed it, more than two minutes passed, or another measurement ID on the other side |
| UTMs appear on an internal link | Someone tagged an internal banner. GA4 keeps the source of the session, but tools that read the address store the wrong one |
| Everything breaks inside a frame | The embedded page has its own cookies |
| Only Safari breaks | Short cookie life or a tracking protection rule |
| Only payment returns break | Provider page counts as referral |

Limits and settings are in [platform-rules.md](references/platform-rules.md).

### 4. Choose the repair

1. **Same tool on both domains:** cross-domain setting
2. **Other domain does not allow your tag:** pass the source as a hidden field or parameter, store it there, and return it with the confirmed booking or order from the backend
3. **Frame:** read the tool's messages on the parent page, and send the conversion there
4. **Login or app:** store the first source with the user record at sign-up

Never put emails or names into addresses to carry them over.

## Output

```markdown
# Hand-off check: [business]
**Short answer:** the source is lost between [step] and [step], because [cause].

| From | To | Source kept? | Visitor ID kept? | Evidence |
## First break
## Repair
| Repair | Who | How to check |
## Size of the problem
[conversions on the later domain credited to direct or own domains, if reports are available]
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
