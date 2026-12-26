# Mobile/Backend

- Inspect the deployed app build or backend worker and an existing `/collect` request. Compare its endpoint and `payload.sourceId` with Setup. Check the application or original client `User-Agent`, original occurrence timestamp in Unix milliseconds, and `x-hrd-consent` against the approved choice.
- Match the observed `202` and acceptance result with a recent app or server event in **Engagement → Events**. Compare occurrence time, expected parameters, and available session context. Ask the app or backend owner for a sanitized response and reason if the sender evidence is missing.
- For business events, check which sender owns the confirmed action and whether a browser sender or backend retry also sent it. Use the shared commerce checks for purchases.
