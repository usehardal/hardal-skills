# Plan and verify business events

Docs: [Events overview](https://docs.usehardal.com/setup/events/overview) · [Standard events](https://docs.usehardal.com/setup/events/standard-events) · [Custom events](https://docs.usehardal.com/setup/events/custom-events) · [Plan events](https://docs.usehardal.com/setup/events/guides/plan-events)

Use this for standard and custom events. Configure [web consent](consent.md) before collection and use [backend or mobile collection](server-mobile.md) for HTTP senders.

## Explain it first

> "The tracker now sees *visits*. It doesn't know what counts as *success* on your site: a purchase, a demo request, a sign-up. Those you send as **events**. Without them, Hardal's Funnels, Commerce/revenue, conversion attribution and any ad-platform forwarding have nothing to work with. Let's pick the few actions that matter most and wire those first."

**Shopify stores using the Hardal app:** verify the app pixel's `page_view` and check `view_item` on a product page. Open **Engagement → Events** after a test cart and test order to see which commerce events the installed app sends. Keep one sender per action. For missing purchases, verify the app's supported events with Hardal support before choosing another sender.

## Plan the events

Ask: "What are the 1–3 actions that mean a visitor was valuable?" Then map each to a **standard event** where one fits. Use a custom event only when nothing fits.

| Their goal | Standard events to propose |
|---|---|
| E-commerce | `view_item`, `add_to_cart`, `begin_checkout`, `purchase` (+ `refund` later) |
| Lead gen / B2B | `generate_lead` (form success), `sign_up`, `trial_start` |
| Content / newsletter | `subscribe`, `share`, `search` |
| Product-specific | custom, e.g. `quote_requested`, `demo_booked`, `calculator_used` |

For each event, agree: **name**, **trigger** (the moment the action *succeeded*, e.g. after the form's success response, not on button click), **parameters**, and **who sends it** (browser or backend). Each action should be sent once, by one sender.

Naming rules (Hardal docs): `snake_case`; name the action, not the page (`video_played`, not `video_page`); keep names stable, since renaming splits history; keep parameter keys and types consistent (strings, numbers, booleans).

## Send events from the browser

General shape. Run it **after tracker.js has loaded**:

```javascript
hrd.track("event_name", { key: "value", amount: 10, flag: true });
```

Use the application's tracker-ready callback to enable the sender. For GTM, fire the event tag after the tracker script has loaded. If a critical action can succeed before the tracker is ready, keep it in an existing policy-aware event queue or use the backend as the authoritative sender. A readiness guard that returns early drops the event. Recheck the current collection policy before forwarding a queued action.

### Most-used standard events (from Hardal docs)

**`generate_lead`** (`lead_id` required):
```javascript
hrd.track("generate_lead", { lead_id: "LEAD-12345", currency: "USD", value: 500, lead_source: "Website demo form" });
```
Where `lead_id` comes from: best is the ID your backend/CRM returns after the form is saved (it lets you match the lead later). If the form gives no ID (e.g. a third-party embed), generate one in the browser with `crypto.randomUUID()` and, if possible, submit the same value in a hidden form field. Ask what kind of form it is: your own form or server action, or a HubSpot / Typeform / Calendly embed. Embeds usually expose a "submitted" callback or `postMessage` event, which is where the call goes.

**`sign_up`**: `hrd.track("sign_up", { method: "Google" });` · **`login`**: `hrd.track("login", { method: "Google" });`

**`trial_start`**: `hrd.track("trial_start", { plan: "business", trial_days: 30, value: 79.00, currency: "USD" });`

**`purchase`** (`transaction_id`, `value`, `currency`, `items` required; value excludes shipping and tax):
```javascript
hrd.track("purchase", {
  transaction_id: "ORD-20260615-7891",
  value: 79.99,
  currency: "USD",
  tax: 6.40,
  shipping: 5.99,
  items: [
    { item_id: "JKT-WIND-M", item_name: "StormShield Windbreaker", item_brand: "TrailForce", item_category: "Apparel", price: 79.99, quantity: 1 }
  ]
});
```

**`add_to_cart`** / **`view_item`** / **`begin_checkout`**: `currency`, `value`, `items` (same item shape).

**Item object.** Keep the same stable item ID and name across `view_item`, `add_to_cart`, and `purchase`. The Standard Events catalog lists `item_brand` and `item_category` as required, and the server-confirmed example omits them. Include them when available and verify the actual payload in the test source before relying on those reports. See [Standard Events](https://docs.usehardal.com/setup/events/standard-events) and [Server-Confirmed Purchases](https://docs.usehardal.com/setup/events/guides/server-confirmed-purchases).

Full catalog (`view_item_list`, `select_item`, promotions, `search`, `remove_from_cart`, `add_to_wishlist`, `view_cart`, `add_shipping_info`, `add_payment_info`, `refund`, `share`, `subscribe`): link to [Standard events](https://docs.usehardal.com/setup/events/standard-events) rather than pasting it all.

### Custom event example (Hardal docs)
```javascript
hrd.track("quote_requested", { plan: "enterprise", seats: 250, region: "EMEA" });
```

### Where to put the call (if you're editing their code)
Find the success path: the `then`/`onSuccess` of the form submit, the order-confirmation page with the real order ID (guard against reloads sending it twice), the auth callback for `sign_up`. Show the user the diff and explain the trigger choice.

### After sending, tell them about two dashboard settings
- Custom parameters **don't** automatically become report dimensions.
- To count an event as a conversion, choose it in **Key Events** (engagement) and/or Acquisition's conversion settings (campaign credit). These are separate settings. ([Key Events guide](https://docs.usehardal.com/user-guide/reports/guides/choose-key-events))

### Verify
Trigger the real action once → Network panel: next `/collect` batch contains the event name and params, response **202** → **Engagement → Events** shows it with the right parameters. A 202 alone is not proof; check the report.

## Destinations (if asked)

Confirm the requested destination in the customer's workspace or with Hardal support. The [Destinations overview](https://docs.usehardal.com/user-guide/destinations/overview) uses Legacy Signal terminology. Verify incoming events, forwarding permissions, and delivery in the intended destination as separate checks.
