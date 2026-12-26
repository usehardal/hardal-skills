# DNS and HTTPS

## 1. DNS & custom domain

- Compare the full hostname registered in Setup with the DNS record owner. After a rename, check for drift such as `analytics.example.com` in Setup and `collect.example.com` in DNS. Check the authoritative zone and whether the provider appended the zone twice.
- Compare the public CNAME for the exact **Host** with **Target**, ignoring letter case and a trailing DNS dot. Check all DNS records required by the selected setup in one list with type, hostname, expected value, observed value, and match status.
- If the CNAME is hidden behind address records, ask the DNS owner to confirm Cloudflare proxying or flattening and review **DNS only** for the collection record. If an existing record occupies the name, identify its service and owner before proposing a replacement hostname or migration.
- Check CAA on the root domain when reviewing certificate issuance. If CAA may conflict, have Hardal confirm the issuing CA and the DNS owner confirm which records apply before proposing a CAA change.
- A correct public CNAME with pending verification or **Check unavailable** in **Setup Status → Tracking domain** is a Hardal-side verification question. Record the DNS result independently and give Hardal support the Host, expected Target, observed answer, resolver, and time. A dashboard status alone does not establish a DNS fault.

## 2. HTTPS / TLS

- Check `https://<host>/tracker.js` with certificate validation enabled. Confirm the TLS handshake succeeds, the certificate is valid for the exact Host, and the URL returns HTTP `200` with the tracker script.
- Record the exact handshake or certificate error. If DNS is correct and either the dashboard shows “DNS is ready. HTTPS/TLS provisioning is still pending.” or Hardal confirms HTTPS/TLS provisioning is pending, report it as Hardal-side provisioning and explicitly tell the customer it is not their error. If provisioning is unconfirmed, ask Hardal support to check it using the Host, DNS result, TLS error, and time.
- Check the custom host response for Cloudflare error `1014` (**CNAME Cross-User Banned**) or HTTP `403`. Record the status and any visible error code. Ask Hardal support to check the custom hostname binding for `1014` and investigate the observed response for `403`.
