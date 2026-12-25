#!/usr/bin/env python3
"""Follow recorded test journeys across domains and find the step where the traffic source or visitor ID is lost. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict
from urllib.parse import parse_qs, urlsplit

CLICK = ("gclid", "gbraid", "wbraid", "fbclid", "ttclid", "msclkid", "li_fat_id")
UTM = ("utm_source", "utm_medium", "utm_campaign", "utm_id", "utm_content", "utm_term")

EMPTY = {"", "-", "null", "none", "n/a", "nan", "undefined"}


def read_table(path, delimiter=None):
    """Read a CSV in UTF-8, UTF-16, or Western European Windows encoding. Finds the separator if none is given."""
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = raw.decode("utf-16")
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252", errors="replace")
    first = text.split("\n", 1)[0]
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter or max(",;\t", key=first.count))
    rows = list(reader)
    if not rows:
        raise ValueError(f"{path} has no rows")
    return reader.fieldnames or [], rows


def need(header, columns, name):
    missing = [c for c in columns if c and c not in header]
    if missing:
        raise ValueError(f"{name}: columns not found: {missing}. Columns in the file: {header}")


def clean(v):
    v = (v or "").strip()
    return "" if v.lower() in EMPTY else v


def pct(a, b):
    return round(100 * a / b, 1) if b else None


# Second-level labels such as co.uk, and services where every customer has an own subdomain.
SECOND = {"co", "com", "net", "org", "gov", "edu", "ac", "or", "ne", "gen", "web"}
SHARED = {"myshopify.com", "vercel.app", "netlify.app", "webflow.io", "herokuapp.com", "github.io", "pages.dev", "web.app", "firebaseapp.com", "framer.app", "framer.website", "lovable.app", "wixsite.com", "hs-sites.com", "hubspotpagebuilder.com", "azurewebsites.net", "cloudfront.net"}


def host_of(u):
    return re.sub(r"^www\.", "", (u.hostname or u.scheme or "").lower())


def site(host):
    """Main domain of a host: app.shop.co.uk becomes shop.co.uk."""
    p = host.split(".")
    if len(p) < 3 or re.fullmatch(r"[\d.]+", host):
        return host
    two = ".".join(p[-2:])
    return ".".join(p[-3:]) if two in SHARED or (len(p[-1]) == 2 and p[-2] in SECOND) else two


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="filled copy of assets/journey-log.csv: journey, step, url, and if known client_id, session_id, source")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    header, rows = read_table(a.file, a.delimiter)
    need(header, ["journey", "step", "url"], a.file)
    journeys = defaultdict(list)
    for no, r in enumerate(rows, 2):
        if clean(r["url"]):
            u = urlsplit(clean(r["url"]))
            if not u.hostname and u.scheme in ("", "http", "https"):
                raise ValueError(f"line {no}: the address needs https:// in front")
            journeys[clean(r["journey"]) or "1"].append((clean(r["step"]) or str(no), u, r))
    if not journeys:
        raise ValueError("no addresses in the file")
    out = []
    for name, steps in journeys.items():
        start = parse_qs(steps[0][1].query)
        carried = {k for k in (*UTM, *CLICK) if k in start}
        problems, path, silent = [], [], False
        # First value of each parameter, last known value of each ID, and the hosts visited so far.
        seen, last, visited = {k: start[k] for k in carried}, {}, {host_of(steps[0][1])}
        add = lambda step, level, text: problems.append({"step": step, "level": level, "problem": text})
        if not carried:
            add(steps[0][0], "check", "the first address has no campaign parameter or click ID, so the test cannot show a loss")
        for i, (step, u, r) in enumerate(steps):
            q, host = parse_qs(u.query), host_of(u)
            path.append(u.hostname or u.scheme)
            ids = {c: clean(r.get(c)) for c in ("client_id", "session_id", "source")}
            if not i:
                last.update({c: (step, v) for c, v in ids.items() if v})
                continue
            u0, r0 = steps[i - 1][1:]
            q0, host0 = parse_qs(u0.query), host_of(u0)
            crossed, same_site = host0 != host, site(host0) == site(host)
            changed = [k for k in UTM + CLICK if k in q and k in seen and q[k] != seen[k]]
            for k in changed:
                add(step, "break", f"{k} changed on the way" + (" (upper or lower case)" if q[k][0].lower() == seen[k][0].lower() else ""))
            added = [k for k in UTM if k in q and k not in seen]
            if not any(k in q0 for k in UTM) and (added and not any(k in UTM for k in carried) or any(k in UTM for k in changed)):
                add(step, "break" if same_site or changed else "check", "new campaign parameters appear in the middle of the journey. GA4 keeps the source of the session, but a CRM, booking form, or other tool that reads the address stores the wrong one")
            known = False
            for c, y in ids.items():
                if y and c in last:
                    known = True
                    if last[c][1] != y:
                        add(step, "break", f"{c} changed between '{last[c][0]}' and '{step}'")
                elif not y and clean(r0.get(c)):
                    add(step, "check", f"{c} was not recorded on this step")
                if y:
                    last[c] = (step, y)
            lost = sorted(k for k in seen if k not in q)
            if crossed and not known:
                if host in visited:
                    add(step, "check", f"back on {host}. The cookies of the first visit should still be there. Compare the client ID with the first step")
                elif any(site(host) == site(h) for h in visited):
                    if lost:
                        add(step, "check", f"{', '.join(lost)} is not passed on to {host}. Fine if the cookie is set for the main domain. Compare the client ID on both sides")
                elif "_gl" in q:
                    if lost:
                        add(step, "check", f"{', '.join(lost)} is not passed on. Fine if the visitor ID stays the same")
                elif lost:
                    add(step, "break", f"new domain {host} without _gl, and {', '.join(lost)} is gone. Compare the client ID on both sides")
                elif not carried:
                    add(step, "check", f"new domain {host} without _gl. Compare the client ID on both sides")
            elif lost and not known and not silent and any(k in q0 for k in lost):
                silent = True
                add(step, "check", f"{', '.join(lost)} is no longer in the address, and no visitor ID or source was recorded. The address alone cannot show whether the source was kept")
            visited.add(host)
            seen.update({k: q[k] for k in (*UTM, *CLICK) if k in q and k not in seen})
        first = next((p for p in problems if p["level"] == "break"), None)
        out.append({"journey": name, "path": path, "first_break": first, "problems": problems, "result": "broken" if first else "unclear" if problems else "works in this test"})
    print(json.dumps({"journeys": out, "warnings": ["One test shows one browser, one consent choice, and one route. Repeat on iPhone Safari and with each payment or booking type",
                                                   "Parameters in the address are only one way to carry the source. A same visitor ID on both domains is the real proof"]}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
