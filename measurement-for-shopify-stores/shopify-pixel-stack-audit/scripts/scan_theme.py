#!/usr/bin/env python3
"""Find tracking code in a downloaded Shopify theme or in saved pixel code. Works offline. Standard library only."""
import argparse, json, re, sys, zipfile
from collections import defaultdict
from pathlib import Path

TOOLS = {
    "Google Tag Manager": [r"\bGTM-[A-Z0-9]{4,}\b", r"googletagmanager\.com/gtm"],
    "Google Analytics 4": [r"\bG-[A-Z0-9]{8,12}\b"], "Google Ads": [r"\bAW-\d{8,12}\b"], "Universal Analytics (switched off)": [r"\bUA-\d{5,}-\d+\b"],
    "Meta Pixel": [r"fbq\(\s*['\"]init['\"]\s*,\s*['\"](\d{10,})", r"connect\.facebook\.net"],
    "TikTok Pixel": [r"ttq\.load\(\s*['\"]([A-Z0-9]{15,})", r"analytics\.tiktok\.com"], "Pinterest Tag": [r"pintrk\(\s*['\"]load['\"]\s*,\s*['\"](\d+)", r"s\.pinimg\.com/ct"],
    "Snapchat Pixel": [r"snaptr\(\s*['\"]init['\"]", r"sc-static\.net/scevent"], "Microsoft Ads": [r"bat\.bing\.(?:com|net)"], "Microsoft Clarity": [r"clarity\.ms"],
    "LinkedIn Insight Tag": [r"_linkedin_partner_id", r"snap\.licdn\.com"], "Hotjar": [r"static\.hotjar\.com"], "Klaviyo": [r"static\.klaviyo\.com"], "Criteo": [r"static\.criteo\.net|dynamic\.criteo\.com"],
}
PURCHASE = re.compile(r"""fbq\(\s*['"]track['"]\s*,\s*['"]Purchase|['"]event['"]\s*,\s*['"]purchase['"]|event['"]?\s*:\s*['"]purchase['"]|ttq\.track\(\s*['"](CompletePayment|Purchase|PlaceAnOrder)|checkout_completed|send_to['"]?\s*:""")
CONSENT = re.compile(r"customerPrivacy|gtag\(\s*['\"]consent['\"]|Cookiebot|OneTrust|usercentrics|didomi|iubenda|axeptio|consentmanager", re.I)
SUFFIX = {".liquid", ".js", ".json", ".html", ".txt"}


def files(paths):
    for p in map(Path, paths):
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not f.is_symlink() and f.suffix.lower() in SUFFIX:
                    yield str(f.relative_to(p)), f.read_text("utf-8", "replace")
        elif p.suffix.lower() == ".zip":
            with zipfile.ZipFile(p) as z:
                for i in z.infolist():
                    if not i.is_dir() and Path(i.filename).suffix.lower() in SUFFIX and i.file_size < 5_000_000:
                        yield i.filename, z.read(i).decode("utf-8", "replace")
        else:
            yield p.name, p.read_text("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", help="theme folder, theme ZIP, or text files with custom pixel code")
    a = ap.parse_args()
    found, buys, consent, count = defaultdict(lambda: {"ids": defaultdict(set), "places": set()}), [], set(), 0
    for name, text in files(a.paths):
        count += 1
        for no, line in enumerate(text.split("\n"), 1):
            for tool, patterns in TOOLS.items():
                for p in patterns:
                    for m in re.finditer(p, line):
                        found[tool]["places"].add(f"{name}:{no}")
                        i = m[1] if m.re.groups else m[0] if re.match(r"(GTM|G|AW|UA)-", m[0]) else ""
                        if i:
                            found[tool]["ids"][i].add(name)
            if PURCHASE.search(line):
                buys.append(f"{name}:{no}")
            if CONSENT.search(line):
                consent.add(name)
    if not count:
        raise ValueError("no readable theme files")
    warnings = []
    for t, d in found.items():
        if len(d["ids"]) > 1:
            warnings.append(f"{t}: {len(d['ids'])} different IDs. An old account may still receive data")
        for i, where in d["ids"].items():
            if len(where) > 1:
                warnings.append(f"{t}: {i} appears in {len(where)} files. It may load twice")
    if "Google Tag Manager" in found and len(found) > 1:
        warnings.append("Tags are in the theme and possibly in Tag Manager too. Compare with the container")
    if found and not consent:
        warnings.append("No consent code found in these files. An app or Shopify's own banner may handle it, so test in the browser")
    warnings.append("Apps, app pixels, and Tag Manager content are not part of the theme. Check them in the Shopify admin")
    print(json.dumps({"files_read": count, "tools": {t: {"ids": sorted(d["ids"]), "places": sorted(d["places"])[:15], "place_count": len(d["places"])} for t, d in sorted(found.items())},
                      "purchase_code": buys[:20], "consent_code_in": sorted(consent)[:10], "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, zipfile.BadZipFile) as e:
        sys.exit(f"Error: {e}")
