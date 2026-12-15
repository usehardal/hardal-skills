# Choose the source and collect the inputs

Start with the user's goal. Use any repo evidence, Setup screenshot, generated snippet, or previous answer already available. Ask for the next missing detail that changes the work.

## By request

| Request | Inputs to collect |
|---|---|
| CNAME or TLS | The dashboard's Custom domain **Host** and **Target**, the current status, and the DNS zone or provider if instructions depend on it. |
| Web installation | Source and environment, collection URL and both UUIDs, existing tracker/app/GTM setup, framework, and the approved consent and CSP configuration. |
| Mobile or backend | Source and environment, collection URL and both UUIDs, runtime, one event and its authoritative trigger, and available session/consent context. |
| AI Visibility | Source and environment, collection URL and both UUIDs, the CDN/server topology, public routes in scope, and any existing request forwarding. |
| Troubleshooting | Affected flow, source and environment, exact symptom, and the latest status or sanitized request details. |

## Dashboard values

Go to **Manage → Configuration**, then select **Setup** on the intended website or app source. Next to **Installation**, copy **Tenant ID** and **Source ID**. They are separate UUIDs with the `8-4-4-4-12` hex format. Verify both labels if they may have been swapped. Use the generated collection URL from the selected integration, or the **Host** under **Custom domain**.

The source domain is a bare hostname. When normalizing a URL to a hostname, preserve its labels, including `www`. The configured dashboard source and its displayed **Host** determine the installation values. Copy the full **Type**, **Name**, **Host**, and **Target** row when diagnosing the DNS record.

- If the source is missing its domain, use **Configure source domain**, enter a bare hostname, and reopen Setup. If the source or tenant is missing, follow [Add a source](https://docs.usehardal.com/user-guide/data/guides/add-source) and [Tenants](https://docs.usehardal.com/user-guide/organization/tenants).
- Owners and admins can manage and refresh Setup. Viewers can read verification status. For access-dependent work, give the owner or admin the step they need to perform.
- A platform-only hostname such as `*.myshopify.com` or `*.vercel.app` requires a source domain the customer can configure for the CNAME. For Shopify AI Visibility, confirm that an edge or server under the customer's control sees the storefront requests. The documented Shopify example is for headless storefronts.

## Handoff to the DNS or site owner

Include only the task the recipient owns and use the values from Setup.

> We're setting up Hardal for [source and environment]. Please create the CNAME from the **Custom domain** row: **Host [full hostname] → Target [dashboard target]**. If your DNS editor appends the zone, use the field value for that zone. Let us know once the record is saved so we can check **Tracking domain** in Hardal.
>
> For the website owner: add the supplied tracker snippet once through [chosen installation path], using the approved consent settings. Let us know which deployment includes the change so we can verify the event in Hardal.

If a DNS conflict is unresolved, ask the owner to identify the existing record and its active service before requesting a CNAME change. See [DNS conflict handling](custom-domain-dns.md#add-it-in-the-active-dns-zone).

Sources: [Connect Your Tracking Domain](https://docs.usehardal.com/setup/first-party-url), [Sources](https://docs.usehardal.com/user-guide/data/sources), [AI Visibility Installation Examples](https://docs.usehardal.com/setup/ai-visibility-cdn).
