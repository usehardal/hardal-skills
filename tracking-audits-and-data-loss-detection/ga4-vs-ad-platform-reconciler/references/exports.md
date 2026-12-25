# Export guide

Use the same dates everywhere, and end the period at least three days ago. GA4 processing can take 24 to 48 hours, and attribution credit can change for up to 12 days.

| Source | What to export |
|---|---|
| Shop, payment, or CRM | One row per order: order ID, created date, total, currency, status, refunded amount, payment method. Leave out names, emails, and addresses. |
| GA4 | An exploration with the dimension **Transaction ID** and the metrics **Purchase revenue** and **Ecommerce purchases**. Add **Date** in a second export if needed. |
| Meta Ads | Campaign or account totals with **Amount spent**, **Purchases**, **Purchases conversion value**, and the attribution setting. Add the breakdown by attribution window if available. |
| Google Ads | **Cost**, **Conversions**, **Conv. value**, plus **Conv. value (by conv. time)**. |

Standard GA4 reports may show an "(other)" row or leave out rows for privacy, so totals can be larger than the listed IDs. The script compares the listed rows only. Compare its GA4 total with the total shown in the interface.

Save Excel files as CSV first. The script accepts comma, semicolon, and tab files, UTF-8 or UTF-16, title lines above the header, and total rows without an order ID. Remove subtotal rows from platform files, otherwise spend is counted twice.
