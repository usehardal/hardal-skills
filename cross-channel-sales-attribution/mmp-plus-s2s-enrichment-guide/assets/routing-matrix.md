# Event routing matrix

One row per event and destination. A destination may have only one active route per event.

| Event | Source of truth | Sent by | Destination | Route (MMP postback / direct) | Shared ID | Value and currency | Permission needed | Other route switched off? | Status |
|---|---|---|---|---|---|---|---|---|---|
| `purchase` | Validated store receipt | Server | MMP | - | order ID | net or gross, stated | | - | |
| `purchase` | Validated store receipt | MMP | Meta | MMP postback | | | | Direct CAPI off | |
| `subscription_renewed` | Store server notification | Server | MMP | - | renewal transaction ID | | | - | |
| `refund` | Store server notification | Server | MMP | - | original transaction ID | negative value if supported | | - | |
