#!/usr/bin/env python3
"""Check Meta CAPI payloads for match-key and deduplication faults. Never prints user values."""
import argparse, hashlib, ipaddress, json, re, sys
from collections import Counter, defaultdict
from datetime import datetime
from urllib.parse import parse_qs, urlparse

HEX = re.compile(r"^[0-9a-f]{64}$")
CLICK = re.compile(r"^fb\.\d+\.(\d+)\.(.+)$")
HASHED = ("em", "ph", "fn", "ln", "ct", "st", "zp", "country", "db", "ge")
KEYS = ("em", "ph", "external_id", "fbc", "fbp", "client_ip_address", "client_user_agent")
JUNK = {hashlib.sha256(s.encode()).hexdigest() for s in
        ("", " ", "null", "none", "undefined", "nan", "n/a", "0", "test@test.com", "test@example.com",
         "noreply@example.com", "0000000000")}


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    try:
        d = json.loads(text)
    except ValueError:
        d = [json.loads(x) for x in text.splitlines() if x.strip()]
    d = d if isinstance(d, list) else [d]
    out = []
    for x in d:
        out.extend(x["data"] if isinstance(x, dict) and isinstance(x.get("data"), list) else [x])
    if any(not isinstance(x, dict) for x in out):
        raise ValueError(f"{path}: every event must be an object")
    return out


def click(v):
    """Split fbc or fbp into time and ID. Meta's Parameter Builder may add a suffix of 2 or 8 characters, which is valid."""
    p = v.split(".")
    if len(p) == 5 and re.fullmatch(r"[A-Za-z0-9_-]{2}|[A-Za-z0-9_-]{8}", p[4]):
        v = ".".join(p[:4])
    return CLICK.match(v)


def vals(v):
    return [str(x) for x in (v if isinstance(v, list) else [v]) if x is not None and str(x) != ""]


def to_seconds(t):
    try:
        n = float(t)
        return n / 1000 if n > 1e11 else n
    except (TypeError, ValueError):
        try:
            return datetime.fromisoformat(str(t).replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None


def check_key(key, v):
    """Return None if usable, otherwise the fault."""
    if key in HASHED:
        if HEX.match(v):
            return f"{key}: hash of an empty or placeholder value" if v in JUNK else None
        if HEX.match(v.lower()):
            return f"{key}: hash is not lowercase hex"
        return f"{key}: not a SHA-256 hash (possible raw personal data)"
    if key in ("fbc", "fbp"):
        if HEX.match(v.lower()):
            return f"{key}: hashed, but must be sent as is"
        m = click(v)
        if not m:
            return f"{key}: wrong format"
        if len(m.group(1)) != 13:
            return f"{key}: creation time is not in milliseconds"
        if key == "fbp" and not m.group(2).isdigit():
            return "fbp: last part is not a number"
    if key == "client_ip_address":
        try:
            ip = ipaddress.ip_address(v)
        except ValueError:
            return "client_ip_address: invalid or hashed"
        if ip.is_private or ip.is_loopback:
            return "client_ip_address: private address, not the visitor's"
    if key == "client_user_agent":
        if HEX.match(v.lower()):
            return "client_user_agent: hashed, but must be sent as is"
        if re.match(r"(?i)^(python|node|axios|curl|java|go-http|okhttp|guzzle|php)", v):
            return "client_user_agent: server library, not the visitor's browser"
    return None


def check(events, as_of=None):
    faults, per = defaultdict(list), defaultdict(lambda: {"n": 0, "present": Counter(), "usable": Counter()})
    ips, ems = Counter(), Counter()

    def add(msg, name, i):
        faults[(name, msg)].append(i)

    for i, e in enumerate(events, 1):
        name = str(e.get("event_name") or "(missing name)")
        ud = e.get("user_data") if isinstance(e.get("user_data"), dict) else {}
        p = per[name]
        p["n"] += 1
        for k in ("event_name", "event_time", "user_data", "action_source"):
            if not e.get(k):
                add(f"{k}: required field missing", name, i)
        if not e.get("event_id"):
            add("event_id: missing, so ID deduplication cannot work", name, i)
        web = e.get("action_source") == "website"
        if web and not e.get("event_source_url"):
            add("event_source_url: required for website events", name, i)
        if web and not vals(ud.get("client_user_agent")):
            add("client_user_agent: required for website events", name, i)
        t = e.get("event_time")
        if t:
            try:
                t = float(t)
                if t > 1e11:
                    add("event_time: in milliseconds, must be seconds", name, i)
                elif as_of and as_of - t > 7 * 86400:
                    add("event_time: older than 7 days at the given send time", name, i)
            except (TypeError, ValueError):
                add("event_time: not a Unix timestamp", name, i)
        for k in dict.fromkeys(KEYS + HASHED):
            v = vals(ud.get(k))
            if not v:
                continue
            p["present"][k] += 1
            errs = [check_key(k, x) for x in v]
            if not all(errs):
                p["usable"][k] += 1
            for m in {x for x in errs if x}:
                add(m, name, i)
        ips.update(vals(ud.get("client_ip_address"))[:1])
        ems.update(vals(ud.get("em"))[:1])
        q = parse_qs(urlparse(str(e.get("event_source_url") or "")).query)
        if q.get("fbclid"):
            fbc = vals(ud.get("fbc"))
            if not fbc:
                add("fbc: missing although fbclid is in the event URL", name, i)
            else:
                m = click(fbc[0])
                if m and m.group(2) != q["fbclid"][0]:
                    low = m.group(2).lower() == q["fbclid"][0].lower()
                    add("fbc: click ID changed case" if low else
                        "fbc: click ID differs from the URL (may be an older click)", name, i)
        if name == "Purchase":
            cd = e.get("custom_data") if isinstance(e.get("custom_data"), dict) else {}
            if cd.get("value") in (None, "") or not cd.get("currency"):
                add("custom_data: Purchase without value or currency", name, i)

    n, shared = len(events), []
    for label, c in (("client_ip_address", ips), ("em", ems)):
        total = sum(c.values())
        if total >= 10 and c.most_common(1)[0][1] / total >= 0.5:
            shared.append(f"{label}: one value covers {c.most_common(1)[0][1]} of {total} events that carry it. "
                          "Likely a server, proxy, or placeholder value.")
    return {
        "events_checked": n,
        "faults": [{"event": k[0], "problem": k[1], "affected": len(v), "of": per[k[0]]["n"], "example_records": v[:5]}
                   for k, v in sorted(faults.items(), key=lambda x: -len(x[1]))],
        "suspicious_shared_values": shared,
        "match_keys_percent": {name: {k: {"present": round(100 * p["present"][k] / p["n"]),
                                          "valid_format": round(100 * p["usable"][k] / p["n"])} for k in KEYS}
                               for name, p in per.items()}}


def dedup(server, browser):
    def index(evs):
        d, repeats = {}, Counter()
        for e in evs:
            k = (str(e.get("event_name", "")), str(e.get("event_id") or e.get("eventID") or ""))
            if k[1]:
                repeats[k] += 1
                d.setdefault(k, e)
        return d, sum(v - 1 for v in repeats.values())
    s, srep = index(server)
    b, brep = index(browser)
    pairs, late = s.keys() & b.keys(), 0
    for k in pairs:
        t1, t2 = to_seconds(s[k].get("event_time")), to_seconds(b[k].get("event_time"))
        late += bool(t1 and t2 and abs(t1 - t2) > 48 * 3600)
    s_ids, b_ids = {i: n for n, i in s}, {i: n for n, i in b}
    out = {"by_event": {}, "same_id_different_event_name": sum(b_ids[i] != s_ids[i] for i in s_ids.keys() & b_ids.keys()),
           "pairs_more_than_48h_apart": late, "repeated_ids_in_server_file": srep, "repeated_ids_in_browser_file": brep,
           "note": "Unmatched events are a fault only if both files cover the same visits. "
                   "Browser loss alone also leaves server events unmatched."}
    for name in sorted({k[0] for k in s} | {k[0] for k in b}):
        out["by_event"][name] = {"matched": sum(k[0] == name for k in pairs),
                                 "server_only": sum(k[0] == name for k in s.keys() - pairs),
                                 "browser_only": sum(k[0] == name for k in b.keys() - pairs),
                                 "server_without_id": sum(e.get("event_name") == name and not e.get("event_id") for e in server),
                                 "browser_without_id": sum(e.get("event_name") == name and not (e.get("event_id") or e.get("eventID"))
                                                           for e in browser)}
    return out


def quality(path):
    with open(path, encoding="utf-8-sig") as f:
        d = json.load(f)
    if not isinstance(d, dict) or not isinstance(d.get("web"), list):
        raise ValueError("no 'web' list in the Dataset Quality response")
    pct = lambda x: x.get("percentage") if isinstance(x, dict) else None
    out = []
    for e in d["web"]:
        q = e.get("event_match_quality") or {}
        cov = e.get("event_coverage") or {}
        out.append({"event": e.get("event_name"), "emq": q.get("composite_score"),
                    "match_key_coverage": {k.get("identifier"): pct(k.get("coverage")) for k in q.get("match_key_feedback") or []},
                    "emq_diagnostics": q.get("diagnostics"),
                    "event_coverage": cov.get("percentage"), "event_coverage_goal": cov.get("goal_percentage"),
                    "dedup_keys": [{"key": k.get("dedupe_key"), "browser": pct(k.get("browser_events_with_dedupe_key")),
                                    "server": pct(k.get("server_events_with_dedupe_key")),
                                    "overlap": pct(k.get("overall_browser_coverage_from_dedupe_key"))}
                                   for k in e.get("dedupe_key_feedback") or e.get("dedup_key_feedback") or []]})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("server", nargs="?")
    ap.add_argument("--browser")
    ap.add_argument("--quality")
    ap.add_argument("--as-of", type=float, help="Unix seconds when the events were sent, enables the 7-day check")
    a = ap.parse_args()
    if not a.server and not a.quality:
        ap.error("give a server event file, --quality, or both")
    out = {}
    try:
        if a.server:
            ev = load(a.server)
            if not ev:
                raise ValueError("no events in the server file")
            out["server"] = check(ev, a.as_of)
            out["deduplication"] = dedup(ev, load(a.browser)) if a.browser else "not tested: no browser events supplied"
        if a.quality:
            out["dataset_quality"] = quality(a.quality)
    except (ValueError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    out["limits"] = ["A valid hash can still come from a badly formatted value.",
                     "Coverage here is for the supplied sample, not Meta's EMQ score."]
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
