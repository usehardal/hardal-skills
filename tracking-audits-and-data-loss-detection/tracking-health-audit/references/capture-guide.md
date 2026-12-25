# Capture guide

Send this to a user who has to record the session. It takes a few minutes per file.

1. Turn off ad blockers for the baseline capture. Open a **new private window** for every file, because an old consent choice changes the result.
2. Open DevTools (`F12`, or `Cmd+Option+I` on Mac), then **Network**.
3. Tick **Preserve log** and **Disable cache**.
4. Load the page, preferably through a test link such as `https://example.com/?utm_source=test&utm_medium=cpc&utm_campaign=audit`.
5. Do one scenario only: leave the banner, refuse, or accept. Then visit a product and add it to the cart.
6. Wait five seconds. Use the download icon in Network to export the HAR.
7. Name the files `no_choice.har`, `reject.har`, and `accept.har`.

A HAR can contain session cookies and personal data. Record while logged out, use no real customer details, share it only with people who need it, and delete it afterwards. Chrome's default export removes some sensitive headers, so cookie results may be incomplete. That is fine for this audit.

## With a browser tool

Use a fresh profile or cleared site data per scenario. Read the network log before touching the banner, note the time of the choice, then read it again. Record request host, tag ID, event name, event ID, and consent parameter. If state cannot be reset, say which scenarios were not tested.

## Optional comparison

Repeat `accept` in Safari, or with the ad blocker on. The difference shows what that one setup blocks. It does not show how many visitors use such a setup.
