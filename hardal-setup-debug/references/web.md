# Web/GTM

- Check the live deployment for one Hardal base sender. Compare the published GTM version and deployed routes with the symptom window. After a platform switch, check which sender now owns each event and whether the old sender is still active.
- For a GTM template using `injectScript`, check the tracker element for `data-source-id`. `injectScript` cannot set `data-*` attributes, so the tracker can stop at initialization if the source ID is missing. Check whether `window.__hardalConfig` was set with the intended configuration before the tracker loaded.
- Check the GTM Init/base tag's **Once per page** firing option and whether event tags run after the tracker is ready. An Init tag starting the download is only the first step. Give the GTM owner the observed firing order or configuration mismatch.
- For GTM commerce, check whether the separate e-commerce bridge tag fired on the order confirmation page, whether order fields were available at that point, and whether the matching `purchase` reached collection and storage.
