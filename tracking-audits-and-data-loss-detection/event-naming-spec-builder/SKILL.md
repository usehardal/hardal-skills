---
name: event-naming-spec-builder
description: Write a clean tracking plan - event names, triggers, parameters, senders, and ad platform mapping - for web, app, and offline sales, ready to hand to a developer in one go. Use whenever someone asks what events to track, how to name events, for a tracking plan, measurement plan, event taxonomy, data layer spec, or GA4 event list, wants to clean up messy or duplicate event names, or has to brief a developer or agency on tracking, even if they only say "we need to measure sign-ups".
---

# Event naming spec builder

Produce one tracking plan that a marketer can approve and a developer can build without a follow-up meeting. Most plans fail by being too long or by leaving the trigger vague, so keep events few and describe the exact moment each one fires.

Reply in the user's language. Keep event and parameter names in English unless the team already uses another convention.

## Workflow

### 1. Learn the business and what exists

Use what the user gave: site, app, business model, current event list, code. Then ask only for what is missing, in one message:

- the one to three outcomes that mean money, such as an order, a qualified lead, or a subscription
- the channels: web, iOS or Android, store, phone, CRM
- where the data goes: GA4, Meta, Google Ads, TikTok, an app measurement partner
- whether a server or another tool already sends any of these events

Files are fine. For the current event list, check whether GA4 has an MCP connected in this session, then whether an official one exists. [data-sources.md](references/data-sources.md) has the order and what each source can return.

If the user cannot answer everything, draft with stated assumptions. A concrete draft gets better corrections than a questionnaire.

### 2. Choose events

Start from decisions: for each event, name the question it answers. If nobody would act on the answer, leave it out. A first version usually needs 8 to 15 events.

- Use GA4's recommended name where one fits (`purchase`, `generate_lead`), because reports depend on it. Create a custom name only when none fits.
- Reuse working names. A rename splits history and can break key events, audiences, and ad conversions, so propose one only when the benefit is clear, with a changeover date.
- Put variation into parameters: `generate_lead` with `form_name`, not `contact_form_lead` and `demo_form_lead`.
- Use the same name for the same action on web, app, and offline. Tell them apart with a parameter such as `channel`.

Naming limits, reserved names, and platform names are in [naming-rules.md](references/naming-rules.md). Read it before writing names.

### 3. Specify each event

- **Trigger:** the moment the action succeeded, stated so it can be tested. "After the server confirms the form was saved", not "on form submit" or "on button click".
- **Sender:** one owner per action: browser, app, backend, or CRM. Where browser and server both send to the same platform, give the shared ID that removes the duplicate.
- **Parameters:** type, a realistic fake example, whether required, and where the value comes from. Specify value, currency, tax, and shipping treatment once and use it everywhere.
- **Consent and privacy:** which consent it needs. No emails, phone numbers, or names in event parameters. Match data for ad platforms travels in their dedicated hashed fields.

For store, phone, CRM, or app events, read [offline-and-app.md](references/offline-and-app.md). Those events need an identifier captured early, and it cannot be recovered later.

### 4. Write and check the plan

Copy [plan-template.json](assets/plan-template.json), replace its contents, and keep it as the single source.

```bash
python3 scripts/build_plan.py plan.json --out tracking-plan
```

This checks the plan and writes `tracking-plan.md` for people and `tracking-plan.csv` for a sheet or ticket import. Fix every error. Fix warnings or explain in the plan why they stay. If scripts cannot run, use the same structure and go through the checklist in [naming-rules.md](references/naming-rules.md).

### 5. Hand over

Give the user the files and a short message with:

1. the events in one line each, most important first
2. decisions they still have to make, with your recommendation
3. a build order: the money event first, then the steps before it
4. how to accept the work: do each action once, see exactly one event with the right values, then compare a few days of purchases with the backend

If they use Linear, Jira, or a similar tool, offer to turn the plan into tickets. Create them only when asked.

State what the plan does not solve. Clean events do not recover visits lost to consent or blockers, and past data keeps its old names.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
