#!/usr/bin/env python3
"""Find tag references in public HTML and GTM containers. Standard library only."""
import argparse, json, re, sys
from urllib.parse import urlparse
from urllib.request import Request, urlopen

MAX = 8_000_000
ID_PATTERNS = {
    "gtm": r"\bGTM-[A-Z0-9]{4,10}\b",
    "ga4": r"\bG-[A-Z0-9]{8,12}\b",
    "google_ads": r"\bAW-\d{8,12}\b",
    "universal_analytics (retired)": r"\bUA-\d{4,10}-\d{1,4}\b",
    "meta": r"fbq\(\s*\\?['\"]init\\?['\"]\s*,\s*\\?['\"]?(\d{10,20})",
    "tiktok": r"ttq\.load\(\s*\\?['\"]([A-Z0-9]{15,25})",
}
HINTS = {
    "meta": ["connect.facebook.net", "facebook.com/tr"], "tiktok": ["analytics.tiktok.com"],
    "linkedin": ["snap.licdn.com"], "pinterest": ["s.pinimg.com/ct"], "snapchat": ["sc-static.net/scevent"],
    "microsoft_ads": ["bat.bing.com"], "clarity": ["clarity.ms"], "hotjar": ["static.hotjar.com"],
    "openai_ads": ["bzrcdn.openai.com"],
    "criteo": ["static.criteo.net", "dynamic.criteo.com"], "x_ads": ["static.ads-twitter.com"],
}
CMPS = {"Cookiebot": "cookiebot.com", "OneTrust": "onetrust", "Usercentrics": "usercentrics",
        "Didomi": "didomi", "CookieYes": "cookieyes", "iubenda": "iubenda", "Efilli": "efilli",
        "Termly": "termly.io", "Quantcast": "quantcast", "Osano": "osano", "Axeptio": "axept.io"}


def fetch(url):
    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("URL must start with http:// or https://")
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; tracking-health-audit)"})
    with urlopen(req, timeout=20) as r:
        body = r.read(MAX + 1)
        return r.geturl(), body[:MAX].decode(r.headers.get_content_charset() or "utf-8", "replace"), len(body) > MAX


def find(text):
    text = text.replace("\\/", "/")  # GTM and inline JSON escape slashes
    ids = {k: sorted(set(re.findall(p, text))) for k, p in ID_PATTERNS.items()}
    low = text.lower()
    return ({k: v for k, v in ids.items() if v},
            sorted(k for k, hs in HINTS.items() if any(h in low for h in hs)),
            sorted(k for k, h in CMPS.items() if h in low))


def scan(html):
    ids, vendors, cmps = find(html)
    m = re.search(r"""gtag\(\s*['"]consent['"]\s*,\s*['"]default['"]""", html)
    loader = re.search(r"googletagmanager\.com/(gtm|gtag)", html)
    return {"ids": ids, "vendors_referenced": vendors, "cmp_referenced": cmps,
            "consent_default_in_html": bool(m),
            "consent_default_before_google_loader": (m.start() < loader.start()) if m and loader else None}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("urls", nargs="+")
    a = ap.parse_args()
    out = {"pages": [], "gtm_containers": {}, "errors": [],
           "limits": ["References only: nothing here proves that a tag fires.",
                      "Server-side sends and tags injected by other scripts are not visible.",
                      "IDs inside a GTM container may belong to paused or conditional tags."]}
    gtm = set()
    for u in a.urls:
        try:
            final, html, cut = fetch(u)
            res = scan(html)
            out["pages"].append({"url": u, "final_url": final, "truncated": cut, **res})
            gtm.update(res["ids"].get("gtm", []))
        except Exception as e:
            out["errors"].append({"url": u, "error": f"{type(e).__name__}: {e}"})
    for g in sorted(gtm):
        try:
            _, js, _ = fetch(f"https://www.googletagmanager.com/gtm.js?id={g}")
            ids, vendors, cmps = find(js)
            conv = sorted({"AW-" + x for x in re.findall(r'"vtp_conversionId":"?(\d{8,12})', js)})
            if conv:
                ids["google_ads"] = sorted(set(ids.get("google_ads", [])) | set(conv))
            # Hosts used by the container's own tags, so unknown vendors are visible too.
            own = js.split('"runtime":', 1)[0].replace("\\/", "/")
            hosts = sorted(set(re.findall(r"https?://([a-z0-9.-]+\.[a-z]{2,})", own)))
            ids["gtm"] = [x for x in ids.get("gtm", []) if x != g]
            out["gtm_containers"][g] = {"ids": {k: v for k, v in ids.items() if v},
                                        "vendors_referenced": vendors, "cmp_referenced": cmps,
                                        "hosts_in_tags": hosts}
        except Exception as e:
            out["errors"].append({"gtm": g, "error": f"{type(e).__name__}: {e}"})
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out["pages"] else 1


if __name__ == "__main__":
    sys.exit(main())
