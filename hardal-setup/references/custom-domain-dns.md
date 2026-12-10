# Connect the collection domain

Hardal uses the collection hostname to serve the tracker and receive events for the source. Hardal registers the host and provisions its HTTPS certificate after DNS verification. Explain CNAME and propagation briefly if the customer is doing this for the first time.

## Copy the dashboard record

In **Manage → Setup**, open the intended source. Expand **Installation → 1 Custom domain** and copy the **Type**, **Name**, **Host**, and **Target**.

| DNS field | What to enter |
|---|---|
| Type | `CNAME` |
| Host or Name | Use the dashboard's **Host** for a fully qualified field. For a relative field, enter the labels before the provider's active zone. |
| Target | Copy **Target** from this source's Setup. |

The tenant prefix may differ from `collect`. Preserve all labels from **Host**. For example, if the dashboard Host is `measure.www.example.com` and the provider appends `example.com`, the relative name is `measure.www`. If the active zone is `www.example.com`, it is `measure`. Check the record preview to avoid appending the zone twice.

## Add it in the active DNS zone

Find the authoritative DNS provider for the source's zone. Use its CNAME editor. For example, **DNS → Records** in Cloudflare, **Advanced DNS** in Namecheap, the hosted zone's **Create record** in Route 53, or **Settings → Domains → DNS settings** for a Shopify-managed domain. Use the provider's default TTL unless the DNS owner specifies otherwise.

Cloudflare can flatten a proxied CNAME into address records, making the configured target invisible in public CNAME queries. When this is relevant to verification of a new collection record, review **DNS only** for that record with the DNS owner. Current Hardal docs specify the dashboard CNAME, and the proxy requirement for the current platform is pending product confirmation. The website's proxy status is a separate setting.

If the hostname already serves another service or the provider reports a record conflict, identify the existing record and its owner. Coordinate a replacement hostname or explicit migration plan with the DNS owner and Hardal before replacing any live records.

## Verify and diagnose

1. Compare the observed CNAME with **Target**. A trailing DNS dot and letter case can differ without changing the match.
2. In **Setup Status → Tracking domain**, use **Check domain again**. Wait for **Connected** and the HTTPS check before verifying a sender.
3. Run the [shell helper](../scripts/check_setup.sh) with the dashboard values if shell access is available. For a browser setup, add `--check-tracker` to check the script response.

```bash
bash scripts/check_setup.sh measure.example.com --expected-cname target.example.net
```

| Symptom | Check |
|---|---|
| Host missing or unexpected CNAME | Confirm the active DNS zone, saved record, relative name, and dashboard target. Check authoritative DNS when public resolvers disagree. |
| Address records appear while CNAME is hidden | Check provider proxy or flattening settings. Review them with the DNS owner. |
| CNAME matches but HTTPS or verification fails | Review Hardal's tracking-domain status and the TLS error. Have the provider or Hardal confirm applicable CAA rules and the certificate authority before changing policy. |
| **Domain missing** | Use [Configure source domain](intake.md#dashboard-values), then reopen Setup. |

While DNS settles, prepare the requested sender. For escalation, include the hostname, expected target, observed answer, resolver or zone, collection status, and TLS error.

Sources: [Hardal Connect Your Tracking Domain](https://docs.usehardal.com/setup/first-party-url), [Cloudflare proxy status](https://developers.cloudflare.com/dns/proxy-status/).
