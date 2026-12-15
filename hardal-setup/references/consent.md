# Web consent and identity

Use this when configuring the web tracker, integrating a consent management platform (CMP), or identifying signed-in visitors. Establish the source's collection policy before the tracker runs. Confirm when anonymous measurement is allowed, when identity can be sent, and which destinations may receive data. Use the customer's approved policy for these decisions.

## Initialize the tracker with the current choice

- If the saved analytics choice is known before loading `tracker.js`, set `data-consent="granted"` or `data-consent="denied"` on the tracker element before inserting it. This lets the first automatic event use the saved choice.
- If the choice is unknown, follow the approved policy for whether the tracker may load and collect anonymously. An omitted signal can reuse a valid identity cache for the same tenant and source. An explicit `denied` signal clears an existing identity cookie and keeps collection anonymous when collection is allowed.
- If the CMP blocks the tracker until consent, preserve that behavior unless the customer changes its approved policy. Apply the latest choice when the tracker first becomes available and when the CMP reports a decision or later change.

## Synchronize one current decision

Read the **current** CMP state at the point of delivery. Map the approved analytics category to `granted`, `denied`, or `unknown`. Call the same function from the CMP's ready and choice-change callbacks and the tracker's script `load` callback. Invoke it once during setup in case the tracker is already available.

```javascript
// Implement this adapter against the application's CMP or saved preference.
function syncHardalConsent() {
  const choice = readCurrentAnalyticsChoice();
  const tracker = window.hrd;
  if ((choice === "granted" || choice === "denied") &&
      typeof tracker?.consent === "function") {
    return tracker.consent(choice);
  }
}
```

Register the script load handler before inserting a dynamic tracker script. With Next.js, use `onReady` in a Client Component. With GTM, fire the consent call on actual tracker readiness and on CMP changes. Keep one tracker and one CMP subscription for the lifetime of the integration. A delayed script load reads the latest choice, so an earlier grant cannot overwrite a more recent denial through an old retry timer.

## Identify when the policy allows it

Use a stable internal customer ID once the tracker is ready, the visitor is signed in, and identity consent is granted. Start with the ID alone. Add approved traits only when the use case needs them, and leave personal values out of URLs, generic event properties, and support logs.

```javascript
hrd.identify("TEST_USER_8827");
```

For server/mobile events, send the current choice in `x-hrd-consent`. Use `denied` for a declined or unknown choice when anonymous collection is allowed. [Backend and mobile collection](server-mobile.md) covers this request contract.

## Verify

On a test source, check a fresh visit, acceptance, denial, revocation after acceptance, and return with a saved choice. Also delay tracker loading while changing the CMP choice and confirm the last decision wins. Compare `hrd.consentStatus().data.consent`, the collection request, the identity cookie behavior, and the subsequent event in Engagement → Events. Verify destination delivery separately when it is in scope.

Sources: [Consent Signals](https://docs.usehardal.com/setup/events/consent), [Consent & Privacy](https://docs.usehardal.com/user-guide/concepts/consent), [Identify Visitors](https://docs.usehardal.com/setup/events/identify), [Next.js Script onReady](https://nextjs.org/docs/app/api-reference/components/script#onready).
