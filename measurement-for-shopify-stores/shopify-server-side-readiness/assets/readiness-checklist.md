# Server-side readiness checklist for Shopify

Status: ready, repair first, or unknown. Write down the evidence, not only the status.

| Gate | Ready when | Status | Evidence |
|---|---|---|---|
| 1. Reason | A measured problem exists, such as orders missing in GA4 or Meta | | |
| 2. Order data | A confirmed order can start the event: channel app, order webhook, or server-side tool | | |
| 3. IDs | Order ID, event ID, and click or browser IDs can be stored with the order | | |
| 4. Consent | The visitor's choice reaches the server and is checked for each platform | | |
| 5. Senders | Every app, pixel, and tag that sends a purchase is listed, with one owner per platform | | |
| 6. Product IDs | The IDs in events match the catalog | | |
| 7. People | One person owns the setup and checks it every week | | |
| 8. Test plan | Test orders per payment method, a comparison with Shopify orders, and a way back | | |

## Questions for a vendor

1. Which events come from the confirmed Shopify order, and which from the browser?
2. How are browser and server events joined, per platform?
3. How is the consent choice read, stored, and passed on?
4. What happens with refunds, cancelled orders, drafts, POS, and subscription renewals?
5. Which value is sent: with or without tax, shipping, and discounts, and in which currency?
6. What happens when a platform rejects an event? Can we see it?
7. Where is the data stored, and is there a data processing agreement?
8. What must be switched off when we start, and what remains after we uninstall?
