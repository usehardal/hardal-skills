# Browser loading and consent

Use the deployed page outside GTM Preview. Inspect the deployed markup and sanitized Network or Console evidence. For Shopify, check the installed app pixel using the Shopify module.

- Confirm `tracker.js` loads from the Setup Host where the tracker is used. Check the observed collection request and compare its host and source configuration with Setup in place.
- For `ERR_BLOCKED_BY_CLIENT`, compare with evidence from a clean browser profile. A successful request there helps isolate browser-side blocking.
- Compare the approved consent behavior with the CMP's current choice, `hrd.consentStatus().data.consent` where available, and the signal on the request. If consent is denied by default, events may stay anonymous. If a grant never reaches the tracker or a denied visit sends identity, ask the consent integration owner to check the mapping and timing. Preserve the customer's policy.
- The console line “Hardal tracking is not loaded” alone does not establish a failure when the tracker loaded and sent requests. Use the script and collection results to assess the stage.
