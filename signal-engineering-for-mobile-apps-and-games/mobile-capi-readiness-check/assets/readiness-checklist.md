# Readiness checklist

Status: ready / missing / unknown

| Gate | Item | Status | Evidence |
|---|---|---|---|
| 1 Event | The backend confirms the event, not a tap in the app | | |
| 1 Event | Time in UTC, value, currency, gross or net decided | | |
| 1 Event | Own ID per event, the same on retries | | |
| 1 Event | Sandbox, test, and restored purchases left out | | |
| 2 Identity | MMP ID stored with the user account | | |
| 2 Identity | Advertising ID or install ID stored where permitted | | |
| 2 Identity | Share of recent buyers with each ID: | | |
| 2 Identity | IDs updated after a new install or device | | |
| 3 Permission | iOS tracking permission stored and updated | | |
| 3 Permission | Consent for ad use stored (Europe) | | |
| 3 Permission | Server checks both before each send | | |
| 3 Permission | Children and restricted users left out | | |
| 4 Route | One route per event and platform, or one shared ID | | |
| 4 Route | MMP postback decided: on or off | | |
| 5 Access | App linked to dataset or account | | |
| 5 Access | API access granted, special access requested if needed | | |
| 5 Access | Secrets on the server only | | |
| 6 Operation | Queue and retries, limit for late events | | |
| 6 Operation | Daily comparison with the backend, alert | | |
| 6 Operation | Named owner | | |
