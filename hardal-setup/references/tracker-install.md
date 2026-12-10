# Install Web Analytics

Official guide: https://docs.usehardal.com/setup/web

## Explain it first

> "Now we add Hardal's small script, `tracker.js`, to your site. Once it's in, Hardal automatically records **page views** (including route changes in single-page apps), **scroll depth** (25/50/75/90/100%) and **outbound link clicks**, all sent to your own `collect.` domain. Purchases, sign-ups and form submits are *not* automatic; we'll add those in the next step. Add it **once**, on every page."

Prerequisites: **Tracking domain → Connected**, the approved [consent configuration](consent.md), and the applicable [CSP policy](csp.md). For Shopify, verify the app pixel in its own setup path.

## The canonical snippet

This is what the dashboard generates (**Installation → 2 Tracker → HTML**). Fill in the user's real values:

```html
<script
  async
  src="https://<COLLECT_HOST>/tracker.js"
  data-host-url="https://<COLLECT_HOST>"
  data-tenant-id="<TENANT_ID>"
  data-source-id="<SOURCE_ID>"
  data-auto-track="true"
  data-spa="true">
</script>
```

Use the exact collection Host shown for the source, such as `measure.example.com`.

| Attribute | Required | Meaning |
|---|---|---|
| `src` | yes | Tracker script on the first-party host |
| `data-tenant-id` | yes | Tenant ID |
| `data-source-id` | yes | Source ID |
| `data-host-url` | no | Where events go; defaults to the origin of `src`. Leave it equal to the collect host |
| `data-auto-track` | no (default `true`) | Initial page_view, scroll, and outbound_click. SPA page views are controlled separately. |
| `data-spa` | no (default `true`) | page_view on History API / hash route changes. `false` turns it off |
| `data-consent` | no | `granted` / `denied`, if you already know the visitor's saved choice before the script loads (see [consent.md](consent.md)) |

Prefer the dashboard's generated snippet for the source and platform. Redeploy with updated values when the hostname changes. For manual page views, disable both `data-auto-track` and `data-spa`; that also disables automatic scroll and outbound clicks.

## Pick the path

Ask (or detect) the platform, then open only that section. Sections marked **(Hardal docs)** follow Hardal's official instructions. Sections marked **(general practice)** aren't documented by Hardal; they're standard ways to add a `<head>` script on that platform. Say so to the user.

### Plain HTML / static site (Hardal docs)
Paste the snippet inside `<head>` on every page, or in the shared header template/include.

### Next.js, App Router (Hardal docs)
In `app/layout.tsx` (or `.jsx`):

```tsx
import Script from "next/script";

const HRD_URL = "https://<COLLECT_HOST>";
const HRD_TRACKER_SRC = HRD_URL + "/tracker.js";
const HRD_TENANT_ID = "<TENANT_ID>";
const HRD_SOURCE_ID = "<SOURCE_ID>";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        {children}
        <Script
          id="hrd-tracker"
          strategy="afterInteractive"
          src={HRD_TRACKER_SRC}
          data-tenant-id={HRD_TENANT_ID}
          data-source-id={HRD_SOURCE_ID}
        />
      </body>
    </html>
  );
}
```

If the layout already exists, **merge** (keep their own `<html lang=…>`, fonts, providers): add the import and the `<Script>` element, and keep everything else. Optionally move the IDs to `NEXT_PUBLIC_HRD_*` env vars; they're public anyway. SPA navigation is handled by `data-spa` (default on), so you don't need a route-change hook.

### Next.js, Pages Router (general practice)
In `pages/_app.tsx`, render the same `<Script id="hrd-tracker" strategy="afterInteractive" … />` next to `<Component {...pageProps} />`. Don't put `next/script` with `afterInteractive` inside `_document`.

### React (CRA) / Vite / Vue (Hardal docs)
Paste the snippet into the `<head>` of the HTML template: `public/index.html` (CRA, Vue CLI) or the root `index.html` (Vite, including Vite + React/Vue/Svelte).

### Nuxt (general practice)
`nuxt.config.ts`:
```ts
export default defineNuxtConfig({
  app: { head: { script: [{
    src: "https://<COLLECT_HOST>/tracker.js", async: true,
    "data-tenant-id": "<TENANT_ID>", "data-source-id": "<SOURCE_ID>"
  }] } }
})
```

### Angular / SvelteKit / Astro / Remix (general practice)
Put the snippet in the root HTML shell: `src/index.html` (Angular), `src/app.html` (SvelteKit), the base layout's `<head>` (Astro; add `is:inline` so Astro doesn't bundle it), `app/root.tsx` `<head>` (Remix).

### Google Tag Manager (Hardal docs)
New tag → **Custom HTML** → paste the snippet → trigger **All Pages** → Submit/Publish. Two notes:
- Any `hrd.track()` tags must run **after** the tracker has loaded; starting the base tag only begins the download.
- Verify on the live site **outside** GTM Preview.

### Shopify (Hardal docs: use the app, not a theme snippet)
1. Install the Hardal app: https://apps.shopify.com/hardal (or **Shopify → Install on Shopify** in the Tracker tab).
2. Shopify Admin → **Apps → Hardal → Configure Analytics** → choose **Hardal AI**. (If the form asks for *Signal URL / Signal ID*, the **Legacy** option is selected. Switch it.)
3. Paste **Tenant ID**, **Source ID**, and the collection host into **Hardal AI endpoint**. Click **Save and Start Tracking**. (Use the format shown by the app field or generated setup. If the format is unclear, confirm it with Hardal support.)
4. Open a storefront page and look for `page_view` (and `view_item` on a product page) in **Engagement → Events**.
The app installs its own web pixel, so don't *also* paste the script into `theme.liquid` (that would duplicate events).

### WordPress (general practice)
Use a header-scripts plugin (e.g. WPCode "Insert Headers and Footers" → **Header**), or the theme's custom-code/header setting if it has one. Editing `header.php` directly works but is lost on theme updates unless it's a child theme. Don't install it twice (plugin + theme).

### Webflow / Wix / Squarespace / Framer (general practice)
- Webflow: **Site settings → Custom code → Head code**, then publish.
- Wix: **Settings → Custom code → Add custom code**, place in **Head**, all pages (needs a premium plan with a connected domain).
- Squarespace: **Settings → Advanced → Code injection → Header**.
- Framer: **Site settings → General → Custom code → start of `<head>`**.

### Mobile app or backend only
Use [backend and mobile HTTP collection](server-mobile.md) as the sender.

## Pitfalls to warn about

- **Install once.** Duplicates (theme + GTM + plugin) double-count page views.
- **Don't add separate scroll / outbound-click tags.** The tracker already does that.
- **Staging / preview sites:** if the same snippet runs on staging or on Vercel/Netlify preview deployments, those events land in the production source. Use a separate source for staging, or only render the script in production (e.g. in Next.js: `process.env.VERCEL_ENV === "production"`).
- **CSP:** if a script or request is blocked, check the effective policy on that page using [CSP](csp.md).

## Verify the selected web installation

- **Website tracker or GTM:** open the intended deployed page in a clean browser profile, outside GTM Preview. Check that `tracker.js` loads from the collection host and the next `POST /collect/` contains the matching tenant, source, and `page_view`. Check `data.accepted` or `data.skipped` when the response body is available.
- **Shopify app:** open the storefront and a product page. Check `page_view` and `view_item` in the intended source. Review the events actually received from a test cart or order before adding commerce tracking.
- In **Setup Status → Web Analytics**, use **Check Web Analytics data**. Confirm the event and timestamp in **Engagement → Events** for the same source and environment.

See [verification and troubleshooting](verify-troubleshoot.md) for symptoms and browser checks.
