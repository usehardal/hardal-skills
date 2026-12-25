#!/usr/bin/env python3
"""Compare 'How did you hear about us?' answers with the tracked source. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict

GROUPS = {
    "Podcast": r"podcast|spotify", "Friend or colleague": r"friend|colleague|word of mouth|recommend|referr|freund|bekannt|kolleg|empfehl|\bamis?\b|bouche|coll[eè]gue|amig[oa]|amic[oi]|vriend|collega",
    "Event": r"\bevents?\b|conference|trade ?show|\bfair\b|\bmesse\b|meetup|webinar|salon|feria|fiera|beurs", "AI assistant": r"chat ?gpt|perplexity|gemini|copilot|claude|deepseek|\bki\b|^ai$|\bai (assistants?|chat|chatbot|search|tools?|bots?|overviews?|referrals?)\b|\b(an|the|by|via|from|using|with|asked|through) ai\b",
    "TikTok": r"tik ?tok|\btt\b", "Instagram or Facebook": r"\binsta\b|instagram|\big\b|facebook|\bfb\b|\bmeta\b", "YouTube": r"you ?tube|\byt\b", "LinkedIn": r"linked ?in", "Influencer": r"influencer|creator|blogger",
    "Search": r"google|\bbing\b|\bsearch|\bsuche|\brecherche|b[uú]squeda|ricerca|zoeken|\bseo\b|organic|cpc|ppc|adwords", "TV or radio": r"\btv\b|television|radio|fernseh|\bt[eé]l[eé]\b|t[eé]l[eé]vis", "Print or outdoor": r"magazine|newspaper|zeitung|poster|billboard|plakat|flyer",
    "Email": r"e-?mail|newsletter|klaviyo", "Marketplace or review site": r"amazon|trustpilot|\bg2\b|capterra|app ?store|google play", "Direct": r"^\(?direct\)?$|^\(none\)$",
}
# Tools write sources in their own way: "(direct) / (none)", DIRECT_TRAFFIC, "facebook.com / referral". There, referral means a website, not a friend.
TRACKED_DIRECT = re.compile(r"^\(?direct\)?( traffic)?( ?/ ?.*)?$|^\(none\)$", re.I)
TRACKED_REFERRAL = re.compile(r"referr", re.I)
VAGUE = re.compile(r"^(internet|online|web|website|social( media)?|ad|ads|advert\w*|werbung|other|others|sonstiges|autre|n\.?a\.?|don'?t (know|remember)|\?+|\.+|x+|test|no|none)$", re.I)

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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="one row per customer or lead with the answer and the tracked source")
    ap.add_argument("--answer", required=True)
    ap.add_argument("--tracked", required=True, help="source column from analytics or CRM")
    ap.add_argument("--by", help="column to split response by, such as country")
    ap.add_argument("--map", action="append", default=[], metavar="GROUP=WORD|WORD", help="own words, such as 'Podcast=morning show|acme talk'")
    ap.add_argument("--min-answers", type=int, default=30)
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    rules = []
    for m in a.map:
        g, sep, w = m.partition("=")
        words = [re.escape(x.strip()) for x in w.split("|") if x.strip()]
        if not sep or not words:
            ap.error("--map needs GROUP=WORD|WORD")
        rules.append((g.strip(), re.compile("|".join(words), re.I)))
    rules += [(g, re.compile(p, re.I)) for g, p in GROUPS.items()]
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.answer, a.tracked, a.by], a.file)
    def group(t):
        t = clean(t)
        if not t or t.lower() in ("(not set)", "unassigned", "unknown"):
            return None
        if VAGUE.match(t):
            return "Too vague"
        return next((g for g, p in rules if p.search(t)), "Other")
    def tool_group(t):
        t = re.sub(r"[_\s]+", " ", clean(t))
        if TRACKED_DIRECT.match(t):
            return "Direct"
        found = group(re.sub(r"\b(ai )?referr\w*", r"\1", t, flags=re.I).strip(" /") or "referral")
        return "Referral from a website" if TRACKED_REFERRAL.search(t) and found in ("Other", "Friend or colleague", "Too vague", None) else found
    table, said, tracked, tracked_all, other, split, n = defaultdict(Counter), Counter(), Counter(), Counter(), Counter(), defaultdict(lambda: [0, 0]), 0
    for r in rows:
        s, t = group(r[a.answer]), tool_group(r[a.tracked]) or "Unknown"
        t = "Unknown" if t == "Too vague" else t
        tracked_all[t] += 1
        if a.by:
            split[clean(r[a.by]) or "(empty)"][0] += 1
            split[clean(r[a.by]) or "(empty)"][1] += s is not None
        if s is None:
            continue
        n += 1
        said[s] += 1
        tracked[t] += 1
        table[s][t] += 1
        if s == "Other":
            other[clean(r[a.answer]).lower()[:40]] += 1
    if not n:
        raise ValueError("no answers in the file")
    clear = [s for s in said if s not in ("Too vague", "Other")]
    both = sum(v for s in clear for t, v in table[s].items() if t not in ("Unknown", "Direct", "Other"))
    same = sum(table[s][s] for s in clear)
    hidden = {s: sum(v for t, v in table[s].items() if t in ("Unknown", "Direct")) for s in clear}
    names = sorted(set(said) | set(tracked), key=lambda x: -(said[x] + tracked[x]))
    warnings = []
    if n < a.min_answers:
        warnings.append(f"Only {n} answers. Read them one by one instead of using percentages")
    rate = pct(n, len(rows))
    if rate < 40:
        warnings.append(f"Only {rate}% answered. People who answer may differ from the rest")
    miss = pct(abs(tracked["Direct"] + tracked["Unknown"] - (tracked_all["Direct"] + tracked_all["Unknown"]) * n / len(rows)), n)
    if miss and miss > 10:
        warnings.append("People who answered have a clearly different tracked source mix from all customers")
    if said["Other"] > 0.15 * n:
        warnings.append("More than 15% of answers fit no group. Add words with --map")
    warnings.append("People often name the last thing they remember or the best-known brand, such as Google. An answer is a hint, not a click record")
    out = {"rows": len(rows), "answers": n, "response_pct": rate, "same_source_pct_where_both_known": pct(same, both),
           "compare": [{"group": g, "said_pct": pct(said[g], n), "tracked_pct": pct(tracked[g], n), "difference_points": round(100 * (said[g] - tracked[g]) / n, 1)} for g in names],
           "said_a_channel_but_tracked_as_direct_or_unknown": {"answers": sum(hidden.values()), "pct": pct(sum(hidden.values()), n), "channels": {k: v for k, v in sorted(hidden.items(), key=lambda x: -x[1]) if v}},
           "said_and_tracked": {s: dict(c.most_common(6)) for s, c in sorted(table.items(), key=lambda x: -said[x[0]])},
           # Single answers are not shown, because free text can hold names.
           "frequent_answers_without_group": {k: v for k, v in other.most_common(15) if v >= 3}}
    if a.by:
        out["response_by"] = [{"group": g, "customers": x, "response_pct": pct(y, x)} for g, (x, y) in sorted(split.items(), key=lambda z: -z[1][0])[:15]]
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
