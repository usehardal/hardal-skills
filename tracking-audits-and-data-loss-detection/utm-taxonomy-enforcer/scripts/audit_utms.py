#!/usr/bin/env python3
"""Audit UTM links or source/medium exports and write safe corrections. Standard library only."""
import argparse, csv, io, json, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen

COST_WORDS = ["kosten", "coût", "coste", "costo"]
COLS = {
    "url": ["url", "link", "final url", "landing page", "website url", "destination url", "ziel-url"],
    "source": ["utm_source", "source", "session source", "quelle", "fuente", "origine", "bron"],
    "medium": ["utm_medium", "medium", "session medium", "support", "medio", "mezzo"],
    "campaign": ["utm_campaign", "campaign", "session campaign", "kampagne", "campagne", "campaña", "campagna"],
    "source_medium": ["session source / medium", "source / medium", "session source/medium", "quelle / medium", "quelle/medium", "source / support", "fuente / medio", "origine / mezzo", "bron / medium"],
    "weight": ["sessions", "clicks", "cost", "spend", "amount spent", "sitzungen", "sesiones", "sessioni", "sessies",
               "klicks", "clics", "clic", "klikken", *COST_WORDS],
}
PAID = re.compile(r"^(.*cp.*|ppc|retargeting|paid.*)$")
SEARCH = {"google", "bing", "yahoo", "yandex", "duckduckgo", "baidu", "ecosia"}
SOCIAL = {"facebook", "instagram", "fb", "ig", "linkedin", "twitter", "twitter.com", "t.co", "tiktok", "pinterest", "reddit", "snapchat"}  # GA4 does not list x, x.com, or threads
VIDEO = {"youtube", "vimeo", "twitch", "dailymotion"}
EMAILS = {"email", "e-mail", "e_mail", "e mail"}
SENTINEL = {"(none)", "(not set)", "(direct)", "(organic)", "(referral)", "organic", "referral", "(data not available)"}
# Letters that do not split into a base letter plus an accent.
LETTERS = str.maketrans({"ß": "ss", "ø": "o", "Ø": "O", "æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D"})


def channel(s, m, c):
    s, m, c = s.lower(), m.lower(), c.lower()
    if s == "(direct)" and m in ("(none)", "(not set)"): return "Direct"
    if "cross-network" in c: return "Cross-network"
    if PAID.match(m):
        if re.match(r"^(.*(([^a-df-z]|^)shop|shopping).*)$", c): return "Paid Shopping"
        if s in SEARCH: return "Paid Search"
        if s in SOCIAL: return "Paid Social"
        if s in VIDEO: return "Paid Video"
        return "Display" if m == "cpm" else "Paid Other"
    if m in ("display", "banner", "expandable", "interstitial"): return "Display"
    if s in SOCIAL or m in ("social", "social-network", "social-media", "sm", "social network", "social media"): return "Organic Social"
    if s in VIDEO or "video" in m: return "Organic Video"
    if s in EMAILS or m in EMAILS: return "Email"
    if s in SEARCH or m == "organic": return "Organic Search"
    if m in ("referral", "app", "link"): return "Referral"
    if m == "affiliate": return "Affiliates"
    if s == "sms" or m == "sms": return "SMS"
    if m.endswith("push") or "mobile" in m or "notification" in m or s == "firebase": return "Mobile Push"
    return "Unassigned"


def read(path):
    raw = Path(path).read_bytes()
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig")
    lines = [x for x in text.splitlines() if x.strip() and not x.startswith("#")]
    if not lines:
        raise ValueError("the file is empty")
    if re.match(r"^\s*(https?://|www\.)", lines[0]):  # plain list of links
        return ["url"], [{"url": x.strip()} for x in lines]
    delim = max((",", ";", "\t"), key=lines[0].count)
    r = csv.DictReader(io.StringIO("\n".join(lines)), delimiter=delim)
    return [h.strip() for h in r.fieldnames], [{(k or "").strip(): (v or "").strip() if not isinstance(v, list) else ""
                                               for k, v in x.items()} for x in r]


def weight(s):
    t = re.sub(r"[^\d.,]", "", s or "")
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", t):
        return float(re.sub(r"[.,]", "", t))
    if "," in t and "." in t:
        t = t.replace(",", "") if t.rfind(".") > t.rfind(",") else t.replace(".", "").replace(",", ".")
    try:
        return float(t.replace(",", "."))
    except ValueError:
        return 0.0


def slug(v):
    plain = unicodedata.normalize("NFKD", v.strip().translate(LETTERS))
    return re.sub(r"[\s+]+", "-", "".join(c for c in plain if not unicodedata.combining(c)).lower())


def parse(url):
    issues = []
    u = url.strip()
    if " " in u:
        issues.append("space in URL")
        u = u.replace(" ", "%20")
    if not re.match(r"^https?://", u):
        if re.match(r"^[a-z]+:", u, re.I):
            return None, None, ["not a web link"], False
        issues.append("missing https://")
        u = "https://" + u
    p = urlsplit(u)
    path, query, frag = p.path, p.query, p.fragment
    review = False
    if "utm_" in frag.lower():
        issues.append("UTMs after #")
        head, sep, tail = frag.partition("?")
        if sep:
            frag, moved = head, tail
        elif "&" in frag and not frag.lower().startswith("utm_"):
            frag, moved = frag.split("&", 1)
        else:
            frag, moved = "", frag
        query = "&".join(x for x in (query, moved) if x)
    if not query and re.search(r"&utm_", path, re.I):
        issues.append("missing ? before UTMs")
        path, query = re.split(r"&(?=utm_)", path, maxsplit=1, flags=re.I)
    if "?" in query:
        issues.append("more than one ?")
        query = query.replace("?", "&")
    if "&amp;" in query:
        issues.append("&amp; in URL")
        query = query.replace("&amp;", "&")
    pairs, seen = [], {}
    for k, v in parse_qsl(query, keep_blank_values=True):
        low = k.lower()
        if low.startswith("utm_"):
            if k != low:
                issues.append("uppercase parameter name")
            if low in seen:
                same = seen[low] == v
                issues.append(f"{low} repeated" + ("" if same else " with different values"))
                review |= not same
                continue
            seen[low] = v
            k = low
        elif low in ("gclid", "fbclid", "ttclid", "msclkid", "gbraid", "wbraid"):
            issues.append(f"{low} pasted into link")
            continue
        pairs.append((k, v))
    return p._replace(path=path, query="", fragment=frag), pairs, issues, review


def build(p, pairs):
    return urlunsplit(p._replace(query=urlencode(pairs, quote_via=quote, safe="{}._-~|:/,")))


def check_link(url):
    want = {k: v for k, v in parse_qsl(urlsplit(url).query) if k.startswith("utm_")}
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; utm-link-check)"})
    try:
        with urlopen(req, timeout=15) as r:
            final, status = r.geturl(), r.status
    except HTTPError as e:
        return f"check by hand ({e.code})" if e.code in (401, 403, 429) else f"error {e.code}"
    except Exception as e:
        return f"failed: {type(e).__name__}"
    got = dict(parse_qsl(urlsplit(final).query))
    lost = [k for k in want if got.get(k) != want[k]]
    return f"ok {status}" if not lost else f"redirect loses {', '.join(lost)}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    for c in COLS:
        ap.add_argument("--" + c.replace("_", "-"), help="column name")
    ap.add_argument("--taxonomy", default=str(Path(__file__).resolve().parent.parent / "assets/default-taxonomy.json"))
    ap.add_argument("--out", help="write corrected rows to this CSV")
    ap.add_argument("--check-links", action="store_true")
    a = ap.parse_args()
    tax = json.loads(Path(a.taxonomy).read_text(encoding="utf-8"))
    head, rows = read(a.file)
    low = {h.lower(): h for h in head}
    col = {}
    for c, names in COLS.items():
        given = getattr(a, c)
        if given and given not in head:
            ap.error(f"no column '{given}'. Found: {', '.join(head)}")
        col[c] = given or next((low[n] for n in names if n in low), None)
    if not (col["url"] or col["source_medium"] or (col["source"] and col["medium"])):
        ap.error(f"need a URL column or source and medium. Found: {', '.join(head)}")

    alias = {f: {x: canon for canon, al in tax[key].items() for x in [canon, *al]}
             for f, key in (("utm_source", "sources"), ("utm_medium", "mediums"))}
    ambiguous = set(tax.get("ambiguous_mediums", []))
    stats, out, variants = defaultdict(lambda: [0, 0.0, None]), [], {f: defaultdict(set) for f in ("utm_source", "utm_medium", "utm_campaign")}
    bad_rows, bad_w, total_w, checked = 0, 0.0, 0.0, 0

    for r in rows:
        w = weight(r.get(col["weight"], "")) if col["weight"] else 0.0
        total_w += w
        issues, review, p, pairs, utm = [], [], None, [], {}
        raw = r.get(col["url"], "") if col["url"] else ""
        if raw:
            p, pairs, issues, rv = parse(raw)
            if rv:
                review.append("conflicting repeated parameter")
            utm = {k: v for k, v in pairs or [] if k.startswith("utm_")}
        else:
            if col["source_medium"]:
                s, _, m = r.get(col["source_medium"], "").partition(" / ")
            else:
                s, m = r.get(col["source"], ""), r.get(col["medium"], "")
            utm = {"utm_source": s, "utm_medium": m}
            if col["campaign"]:
                utm["utm_campaign"] = r.get(col["campaign"], "")
        old = dict(utm)
        # Direct, organic and referral rows in an analytics export are not tagged links.
        untagged = not raw and utm.get("utm_medium", "").lower() in SENTINEL
        if p is None and raw:
            review.append("not a web link")
        elif not untagged:
            for k in tax["required"]:
                if not utm.get(k) and (raw or k in utm):
                    issues.append(f"{k} missing")
                    review.append(f"add {k}")
            for k, v in list(utm.items()):
                if not v or v.lower() in SENTINEL:
                    continue
                if re.search(r"[^\s@=]+@[^\s@]+\.[a-z]{2,}", v, re.I) or re.fullmatch(r"\+?\d{10,14}", v) and k != "utm_id":
                    issues.append("possible personal data")
                    review.append(f"remove personal data from {k}")
                    old[k] = "[hidden]"
                    continue
                if re.search(r"\{\{.*?\}\}|\{[a-z_]+\}|\[[A-Z_]+\]", v):
                    if not raw:
                        issues.append("dynamic value was not replaced")
                        review.append("fix the template in the ad platform")
                    continue
                if k not in variants:
                    continue
                new = slug(v)
                if new != v:
                    issues.append(f"{k}: uppercase, spaces or special letters")
                if k in alias:
                    if new in alias[k]:
                        if alias[k][new] != new:
                            issues.append(f"{k}: non-standard alias")
                        new = alias[k][new]
                    elif k == "utm_medium":
                        issues.append("utm_medium: not in the standard")
                        review.append(f"medium '{new}': " + ("paid or organic?" if new in ambiguous else "add to the standard or replace"))
                elif not re.match(tax["campaign_pattern"], new):
                    issues.append("utm_campaign: does not fit the naming pattern")
                variants[k][re.sub(r"[-_.\s]", "", new)].add(v)
                utm[k] = new
            if utm.get("utm_source") in SOCIAL | {"x", "x.com", "threads"} and utm.get("utm_medium") == "social" and (
                    re.search(r"cpc|paid|ads|anzeige|publicit|retarget|remarketing", utm.get("utm_campaign", "")) or
                    col["weight"] and col["weight"].lower() in ("cost", "spend", "amount spent", *COST_WORDS) and w > 0):
                issues.append("looks paid but medium is social")
                review.append("medium 'social': paid or organic?")
        before = channel(*(old.get(k, "") for k in ("utm_source", "utm_medium", "utm_campaign")))
        after = channel(*(utm.get(k, "") for k in ("utm_source", "utm_medium", "utm_campaign")))
        if not untagged and after == "Unassigned" and utm.get("utm_medium"):
            issues.append("expected GA4 channel: Unassigned")
        cleaned = build(p, [(k, utm.get(k, v)) for k, v in pairs]) if p else ""
        link = ""
        if a.check_links and cleaned and checked < 50 and "{" not in cleaned and "possible personal data" not in issues:
            checked += 1
            link = check_link(cleaned)
            if not link.startswith("ok"):
                issues.append("link: " + link)
        issues = list(dict.fromkeys(issues))
        if issues:
            bad_rows, bad_w = bad_rows + 1, bad_w + w
        ident = " / ".join(old.get(k) or "(empty)" for k in ("utm_source", "utm_medium", "utm_campaign"))
        for i in issues:
            s = stats[i]
            s[0], s[1], s[2] = s[0] + 1, s[1] + w, s[2] or ident
        hide = "possible personal data" in issues
        out.append({"original_url": "[hidden: personal data]" if hide else raw, "cleaned_url": "" if hide else cleaned,
                    **{f"old_{k[4:]}": old.get(k, "") for k in variants},
                    **{f"new_{k[4:]}": "[remove]" if old.get(k) == "[hidden]" else utm.get(k, "") for k in variants},
                    "expected_channel_before": before, "expected_channel_after": after,
                    "issues": "; ".join(issues), "needs_review": "; ".join(dict.fromkeys(review)), "link_check": link})
    if a.out and out:
        with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
            wr = csv.DictWriter(f, fieldnames=list(out[0]))
            wr.writeheader()
            # A leading = + - @ would run as a formula when opened in a spreadsheet.
            wr.writerows({k: "'" + v if v[:1] in "=+-@" and v else v for k, v in o.items()} for o in out)
    campaigns = [{slug(x) for x in v} for v in variants["utm_campaign"].values()]
    print(json.dumps({
        "rows": len(rows), "rows_with_issues": bad_rows, "weight_column": col["weight"],
        "weight_with_issues_percent": round(100 * bad_w / total_w, 1) if total_w else None,
        "issues": [{"issue": k, "rows": n, "weight": round(w, 2), "example": ex}
                   for k, (n, w, ex) in sorted(stats.items(), key=lambda x: (-x[1][1], -x[1][0]))],
        "spelling_groups": {f: [sorted(v) for v in g.values() if len(v) > 1] for f, g in variants.items()},
        "channel_changes": sorted({f"{o['expected_channel_before']} -> {o['expected_channel_after']}: {o['old_source']} / {o['old_medium']}"
                                   for o in out if o["expected_channel_before"] != o["expected_channel_after"]}),
        "needs_review": sorted({o["needs_review"] for o in out if o["needs_review"]}
                               | {"same campaign? " + " / ".join(sorted(v)) for v in campaigns if len(v) > 1}),
        "links_checked": checked if a.check_links else "not tested", "output": a.out,
        "note": "Channels are expected values based on Google's medium rules and a short source list."},
        indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        sys.exit(f"Error: {e}")
