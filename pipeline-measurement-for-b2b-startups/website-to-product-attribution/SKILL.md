---
name: website-to-product-attribution
description: Check whether the marketing source of a visitor survives the step from the marketing website to the app, sign-up, or login, and is stored with the user account. Use whenever sign-ups in the product have no source, website and app run on different domains or subdomains, Google login or email confirmation breaks attribution, or paying users cannot be traced to a campaign, even if they only say "we know the visitor, we know the user, but not that they are the same".
---

# Website to product attribution

The website knows the campaign. The product knows the user. Check whether anyone writes the first next to the second.

Reply in the user's language.

First check that this fits: for a mobile app install, use `web-to-app-funnel-mapper` when it is available.

## Workflow

### 1. Draw the path

Website > sign-up page > login provider or email confirmation > app > payment. For each: domain, tools with a tag, and where the source is stored. Ask the main question directly: **is there a source field in the users table?** If not, that is the main finding. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Measure the gap

Sign-ups with source fields and sign-up method:

```bash
python3 scripts/lead_source_gap.py users.csv --source "first_utm_source,referrer" --by "signup_method,plan" \
  --created created_at --own-domains "mysaas.eu,app.mysaas.eu"
```

Invited team members have no marketing source of their own. Give them the source of their account, or leave them out.

### 3. Test the path

One sign-up per method, with test parameters (`?utm_source=test&utm_campaign=signup_check`), noted in [journey-log.csv](assets/journey-log.csv):

```bash
python3 scripts/check_handoff.py journey-log.csv
```

Afterwards look at the new user in the database, the product analytics tool, and the CRM. Is the test source there? The user does the sign-ups.

### 4. Find the cause

| Pattern | Likely cause |
|---|---|
| Google or SSO sign-ups without source | Source was only in the address and is gone after the login page |
| Email sign-ups without source | Confirmation link opened on another device |
| All sign-ups show the own website | App is on another domain, or the app starts a new session |
| Source changes at every login | The latest visit overwrites the first |
| Website tool and product tool never agree | Visitor ID is not joined with the user ID at sign-up |

### 5. Repair

Save the first source in a first-party cookie or storage on the first visit, if consent allows. At sign-up, send it with the form or through the login step, and store it with the account: first source, latest source, landing page, time. Then join visitor ID and user ID **once**, at sign-up, in each tool. Later events such as activation and payment only need the user ID.

See [platform-rules.md](references/platform-rules.md) for cookies across subdomains and domains.

## Output

```markdown
# Website to product: [product]
**Short answer:** X% of sign-ups have no source. It is lost at [step].

| Step | Domain | Source kept? | Visitor ID kept? | Evidence |
## Gap by sign-up method
## Repair
[fields in the users table, where they are filled, who builds it]
## Test cases
| Sign-up method | Browser | Expected source in the users table |
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
