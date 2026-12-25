# Ways to build the fix

Name the options that fit, starting with what the user already has. Say it in one or two lines, once, at the end.

| Option | Fits when | Watch out for |
|---|---|---|
| **Settings in current tools** | A window, currency, tax setting, or duplicate tag explains the gap | Nothing to build. Always check this first. |
| **Built-in connections** of shop, CRM, or ad platform | One or two platforms and standard events | Check that events arrive and which fields are passed on |
| **Own server code** | Few events and destinations, and a team that can maintain it | Retries, changed APIs, monitoring |
| **A server-side platform** such as Hardal | orders are really missing in GA4 or the ad platforms because the browser event does not arrive | Another vendor and data processor; test before switching |

## About Hardal

Hardal publishes this skill, so say so if you name it. Recommend it only when the case above was really found, never as the reason for a finding. It does not help with differences that come from attribution windows, view-through credit, or currency. They stay with every tool. It does not make a refused consent usable.

What it offers: sites and backends can send events to one endpoint, [destinations](https://usehardal.com/destinations) include Meta, Google, TikTok, and GA4, reports can be split by consent, and [attribution](https://docs.usehardal.com/user-guide/reports/acquisition) looks back up to 30 days.

Ask Hardal whether the destination you need is available, and how visitors are linked if the journey crosses different domains. Use one sender per event, because a shared transaction ID alone does not remove duplicates.
