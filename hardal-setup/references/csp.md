# Content Security Policy for web tracking

Check the deployed page before the first tracker test. Look at the final document's CSP headers and any `<meta http-equiv="Content-Security-Policy">` in the page. Policies may come from application code, a reverse proxy, or a CDN. Use the browser's Console and Network on the route the customer will verify. The [shell helper](../scripts/check_setup.sh) can list CSP headers for a given HTTPS URL.

- If no policy applies, proceed to the browser test.
- A report-only policy logs violations. Use the findings to prepare a planned enforcement change when relevant.
- When multiple enforced policies apply, the script and connection must satisfy all of them.

## Change the effective policy

Allow the exact HTTPS collection origin from Setup in the existing directives that govern script elements and connections. Preserve the site's other rules. A simple host-based policy may look like this after the update.

```text
script-src 'self' https://<COLLECTION_HOST>;
connect-src 'self' https://<COLLECTION_HOST>;
```

Check `script-src-elem` when defined. Otherwise script elements fall back to `script-src`, then `default-src`. `connect-src` falls back to `default-src`. If introducing a directive, preserve the relevant inherited sources while adding the collection origin. For nonce-based policies or `strict-dynamic`, integrate with the application's per-request nonce or approved script-loading pattern.

## Verify in the browser

Reload the affected route. Check that the tracker loads, that the Console shows no CSP block for the Hardal script or connection, and that the request reaches the expected collection host. Verify the event in Hardal for the matching source. CSP on the website document applies to browser collection. The server-to-server AI Visibility sender follows its environment's own network rules.

Sources: [Hardal Web Setup](https://docs.usehardal.com/setup/web#content-security-policy), [Content Security Policy Level 3](https://w3c.github.io/webappsec-csp/).
