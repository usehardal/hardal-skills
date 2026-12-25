# Journey map

Journey: [A web to store / B web2app paywall / C existing user]

Split into three tables: shared web steps, iOS, Android. Status: Works, Partly, Broken, or Unknown.

| # | Step | Identifier that arrives | Identifier that leaves | Recorded by | Count | Status | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | Ad click | - | click ID, UTMs | Ad platform | | | |
| 2 | Landing page | click ID, UTMs | first-party ID, stored click ID | Web analytics | | | |
| 3 | Payment (B only) | first-party ID | order ID, email or user ID, redemption link | Payment system | | | |
| 4 | Store link | attribution link with campaign | Android: referrer. iOS: campaign token | Attribution tool | | | |
| 5 | Install and first open | | app instance ID, attribution tool ID | App SDK | | | |
| 6 | Login or redeem | user ID or redemption link | shared user ID | Backend | | | |
| 7 | Value event | shared user ID | event to ad platforms | Backend or SDK | | | |
