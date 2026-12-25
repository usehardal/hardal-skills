#!/usr/bin/env python3
"""Summarise tracking requests in HAR files. Prints names and IDs, never cookie or personal values.

Usage: analyze_har.py no_choice=a.har reject=b.har accept=c.har
"""
import json, re, sys
from collections import Counter, defaultdict
from datetime import datetime
from urllib.parse import parse_qsl, urlparse

COOKIES = re.compile(r"^(_ga|_gid|_gcl_|_fbp$|_fbc$|_ttp$|_tt_|_uet|_pin_|_scid|li_|_clck|_clsk|_hj|cto_|FPID$|FPLC$|IDE$)")


def host_is(host, *domains):
    return any(host == d or host.endswith("." + d) for d in domains)


def vendor(host, path):
    if re.search(r"/g/collect/?$", path):
        return "ga4"
    if host_is(host, "googleadservices.com", "doubleclick.net", "google.com") and (
            "conversion" in path or "/ccm/collect" in path or "/pagead/" in path):
        return "google_ads"
    if host_is(host, "facebook.com") and re.match(r"^/(tr|privacy_sandbox/pixel)", path):
        return "meta"
    if host == "analytics.tiktok.com" and "/api/" in path:
        return "tiktok"
    for name, d in (("snapchat", "tr.snapchat.com"), ("pinterest", "ct.pinterest.com"),
                    ("linkedin", "px.ads.linkedin.com"), ("microsoft_ads", "bat.bing.com")):
        if host == d:
            return name
    return None


def body_params(req):
    """Return a list of dicts: GA4 may batch one event per line."""
    post = req.get("postData") or {}
    if post.get("params"):
        return [{p.get("name", ""): p.get("value", "") for p in post["params"]}]
    text = post.get("text") or ""
    if not text:
        return [{}]
    if text.lstrip().startswith("{"):
        try:
            d = json.loads(text)
            ctx = d.get("context") or {}
            return [{"ev": str(d.get("event", "")), "eid": str(d.get("event_id", "")),
                     "id": str((ctx.get("pixel") or {}).get("code", ""))}]
        except (ValueError, AttributeError):
            return [{}]
    multi = re.findall(r'name="([^"]+)"\r?\n\r?\n(.*?)\r?\n--', text, re.S)
    if multi:
        return [dict(multi)]
    return [dict(parse_qsl(line)) for line in text.splitlines() if line.strip()] or [{}]


def events(entry):
    req = entry["request"]
    u = urlparse(req["url"])
    v = vendor((u.hostname or "").lower(), u.path)
    if not v:
        return
    q = dict(parse_qsl(u.query))
    for b in body_params(req):
        p = {**q, **b}
        tag = p.get("tid") or p.get("id") or p.get("pid") or p.get("ti") or ""
        if v == "google_ads":
            m = re.search(r"/(?:viewthrough|1p-)?conversion/(\d+)", u.path)
            tag = "AW-" + m.group(1) if m else tag
        if v == "microsoft_ads":
            name = p.get("evt", "")
        else:
            name = p.get("en") or p.get("ev") or p.get("event") or p.get("label") or ""
        yield {"vendor": v, "host": u.hostname, "tag_id": tag, "event": name or "(unnamed)",
               "event_id": p.get("eid") or p.get("ep.event_id") or "",
               "transaction_id": p.get("ep.transaction_id") or p.get("oid") or "",
               "gcs": p.get("gcs", ""), "status": (entry.get("response") or {}).get("status", 0),
               "at": entry.get("startedDateTime", ""), "page": entry.get("pageref", "")}


def seconds(a, b):
    try:
        f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
        return abs((f(a) - f(b)).total_seconds())
    except ValueError:
        return None


def duplicates(evs):
    out, groups = [], defaultdict(list)
    for e in evs:
        if e["vendor"] in ("ga4", "meta", "tiktok") and e["event"] != "(unnamed)":
            groups[(e["vendor"], e["tag_id"], e["event"])].append(e)
    for (v, t, n), es in groups.items():
        for i, a in enumerate(es):
            for b in es[i + 1:]:
                gap = seconds(a["at"], b["at"])
                tx = a["transaction_id"] and a["transaction_id"] == b["transaction_id"]
                same = a["event_id"] and a["event_id"] == b["event_id"]
                if tx or same or (gap is not None and gap <= 2 and a["page"] == b["page"]):
                    out.append({"vendor": v, "tag_id": t, "event": n, "seconds_apart": gap,
                                "reason": "same transaction ID" if tx else "same event ID" if same
                                else "same event within 2 seconds, different or missing event ID"})
    return out


def analyze(path):
    with open(path, encoding="utf-8-sig") as f:
        entries = json.load(f)["log"]["entries"]
    evs, cookies = [], set()
    for e in entries:
        evs.extend(events(e))
        resp = e.get("response") or {}
        names = [c.get("name", "") for part in (e["request"], resp) for c in part.get("cookies") or []]
        names += [h["value"].split("=", 1)[0] for h in resp.get("headers") or []
                  if h.get("name", "").lower() == "set-cookie"]
        cookies.update(n for n in names if COOKIES.match(n))
    c = Counter((e["vendor"], e["host"], e["tag_id"], e["event"], e["gcs"]) for e in evs)
    return {"requests_in_file": len(entries), "tracking_events": len(evs),
            "events": [dict(zip(("vendor", "host", "tag_id", "event", "gcs"), k), count=n) for k, n in sorted(c.items())],
            "meta_events_without_event_id": sum(e["vendor"] == "meta" and not e["event_id"] for e in evs),
            "purchases_without_transaction_id": sum(e["vendor"] == "ga4" and e["event"] == "purchase"
                                                    and not e["transaction_id"] for e in evs),
            "blocked_or_failed": dict(Counter(e["vendor"] for e in evs if e["status"] == 0 or e["status"] >= 400)),
            "possible_duplicates": duplicates(evs), "tracking_cookies_seen": sorted(cookies)}


def main(argv):
    if not argv or any("=" not in a for a in argv):
        print(__doc__, file=sys.stderr)
        return 2
    out = {"scenarios": {}, "observations": []}
    for a in argv:
        label, path = a.split("=", 1)
        out["scenarios"][label] = r = analyze(path)
        if not r["requests_in_file"]:
            out["observations"].append(f"{label}: empty capture, nothing can be concluded")
        if label in ("no_choice", "reject"):
            other = sorted({e["vendor"] for e in r["events"]} - {"ga4", "google_ads"})
            if other:
                out["observations"].append(f"{label}: {', '.join(other)} sent events without an accepted choice")
            state = sorted({e["gcs"] or "no gcs" for e in r["events"] if e["vendor"] in ("ga4", "google_ads")})
            if state:
                out["observations"].append(f"{label}: Google requests seen with consent state {', '.join(state)}")
            if r["tracking_cookies_seen"]:
                out["observations"].append(f"{label}: tracking cookies seen: {', '.join(r['tracking_cookies_seen'])}")
    out["limits"] = ["One browser and one visit per file.", "Server-side sends are not visible.",
                     "Exports may omit cookies, so an empty cookie list is not proof."]
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
