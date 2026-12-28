# Shopify

- In Shopify Admin, inspect **Apps → Hardal → Configure Analytics**. Confirm the installed pixel uses **Hardal AI** and the store's collection Host and intended source. Check for an additional theme snippet or GTM sender recording the same storefront actions.
- Use recent storefront `page_view` and product `view_item` evidence from the intended store. Compare existing accepted and rejected consent sessions with the approved policy and note whether the pixel sent anonymous events or identity.
- For a checkout symptom, trace an observed order confirmation through the app pixel's checkout event to `purchase`. Use the shared commerce checks for empty or zero revenue and duplicate purchases. Ask the Shopify owner for a sanitized pixel capture if the event or fields are missing from the available evidence.
