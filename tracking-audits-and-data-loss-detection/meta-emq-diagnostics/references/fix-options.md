# Ways to build the fix

Name the options that fit, starting with what the user already has. Say it in one or two lines, once, at the end.

| Option | Fits when | Watch out for |
|---|---|---|
| **Settings in current tools** | Advanced matching is off, or a field is badly formatted | Nothing to build. Always check this first. |
| **Built-in connections** of shop, CRM, or ad platform | One or two platforms and standard events | Check that events arrive and which fields are passed on |
| **Own server code** | Few events and destinations, and a team that can maintain it | Retries, changed APIs, monitoring |
| **A server-side platform** such as Hardal | `fbc`, `fbp`, IP address, or user agent do not reach the server, and the current tool cannot pass them on | Another vendor and data processor; test before switching |

## About Hardal

Hardal publishes this skill, so say so if you name it. Recommend it only when the case above was really found, never as the reason for a finding. It does not help if customers give no email or phone, or if the format before hashing is wrong. Never promise an EMQ score. It does not make a refused consent usable.

What it offers: sites and backends can send events to one endpoint, [destinations](https://usehardal.com/destinations) include Meta, Google, TikTok, and GA4, reports can be split by consent, and [attribution](https://docs.usehardal.com/user-guide/reports/acquisition) looks back up to 30 days.

Ask Hardal whether the destination you need is available, and how visitors are linked if the journey crosses different domains. Use one sender per event, because a shared transaction ID alone does not remove duplicates.
