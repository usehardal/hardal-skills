#!/usr/bin/env python3
"""Find payment pages and own domains that appear as traffic sources. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict

PROVIDERS = {
    "PayPal": r"paypal\.", "Klarna": r"klarna\.", "Stripe": r"stripe\.", "Shop Pay": r"^(.*\.)?shop\.app$|shopifycs\.com|^pay\.shopify|^checkout\.shopify", "Mollie": r"mollie\.", "Adyen": r"adyen\.",
    "Google Pay": r"^pay\.google|payments\.google", "Amazon Pay": r"payments\.amazon|amazonpay|^pay\.amazon", "Apple Pay": r"^applepay|apple-pay", "iDEAL or a Dutch bank": r"ideal\.|\babnamro\.|rabobank\.|betalen\.",
    "Bancontact": r"bancontact|girogate", "Sofort": r"sofort\.", "Scalapay": r"scalapay\.", "Satispay": r"satispay\.", "Alma": r"getalma\.|almapay\.", "Riverty or AfterPay": r"riverty\.|afterpay\.", "Twint": r"twint\.",
    "Vipps MobilePay": r"vipps\.|mobilepay\.", "Swish": r"swish\.", "Przelewy24": r"przelewy24\.", "PayU": r"payu\.", "Worldpay": r"worldpay\.", "Checkout.com": r"checkout\.com",
    "Bank check (3-D Secure)": r"3-?d-?s(ecure)?[.\-]|cardinalcommerce|arcot\.|securesuite|acs[.\-].*(bank|3ds)|threedsecure",
}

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


def numbers(rows, column, decimal):
    """Read a money column. Stops when the values do not fit the decimal sign, instead of misreading them."""
    texts = [clean(r[column]) for r in rows]
    mark, other = (".", ",") if decimal == "." else (",", ".")
    seen = [t for t in texts if mark in t]
    if seen and all(re.search(re.escape(mark) + r"\d{3}\D*$", t) for t in seen):
        raise ValueError(f"{column}: values such as '{seen[0]}' look like thousands. Use --decimal '{other}'")
    out = []
    for t in texts:
        s = re.sub(r"[^\d.,-]", "", t)
        if re.search(re.escape(other) + r"\d{1,2}$", s):
            raise ValueError(f"{column}: '{t}' does not fit --decimal '{decimal}'. Use --decimal '{other}'")
        try:
            out.append(float(s.replace(other, "").replace(mark, ".")) if s else None)
        except ValueError:
            out.append(None)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="GA4 traffic report with session source, purchases, and revenue")
    ap.add_argument("--source", default="Session source")
    ap.add_argument("--medium")
    ap.add_argument("--sessions", default="Sessions")
    ap.add_argument("--purchases")
    ap.add_argument("--revenue", required=True)
    ap.add_argument("--own-domains", default="", help="shop and checkout domains, separated by commas")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    header, rows = read_table(a.file, a.delimiter)
    need(header, [a.source, a.medium, a.sessions, a.purchases, a.revenue], a.file)
    own = [x.strip().lower() for x in a.own_domains.split(",") if x.strip()]
    ses, rev = numbers(rows, a.sessions, a.decimal), numbers(rows, a.revenue, a.decimal)
    buy = numbers(rows, a.purchases, a.decimal) if a.purchases else [0] * len(rows)
    total = [0.0, 0.0, 0.0]
    g, tagged, unsure = defaultdict(lambda: [set(), 0.0, 0.0, 0.0]), 0, []
    for r, s, p, m in zip(rows, ses, buy, rev):
        src = clean(r[a.source]).lower().split(" / ")[0]
        med = clean(r[a.medium]).lower() if a.medium else (clean(r[a.source]).lower().split(" / ") + [""])[1]
        if not src or src in ("total", "grand total", "totals"):
            continue
        x = (s or 0.0, p or 0.0, m or 0.0)
        total = [i + j for i, j in zip(total, x)]
        name = "Own domain" if any(src == d or src.endswith("." + d) for d in own) else next((n for n, pat in PROVIDERS.items() if "." in src and re.search(pat, src)), None)
        if name and med and med != "referral":
            tagged += 1
            continue
        if name:
            e = g[name]
            e[0].add(src)
            for i in range(3):
                e[i + 1] += x[i]
        elif med in ("referral", "") and "." in src and x[1] >= 5 and x[0] and x[1] / x[0] > 0.3:
            unsure.append({"source": src, "sessions": x[0], "purchases": x[1]})
    if not total[2]:
        raise ValueError("total revenue is 0. Check the revenue column")
    table = [{"provider": n, "sources": sorted(e[0]), "sessions": e[1], "purchases": e[2] if a.purchases else None, "revenue": round(e[3], 2), "revenue_pct": pct(e[3], total[2])}
             for n, e in sorted(g.items(), key=lambda x: -x[1][3])]
    warnings = ["The list is a starting point. Confirm that a domain is only used for payment before excluding it: amazon or klarna can also send real shoppers"]
    if tagged:
        warnings.append(f"{tagged} rows from payment providers have a campaign medium. They were left out, since they may be real campaigns")
    if a.purchases and unsure:
        warnings.append("Some unknown sites have more than 30% purchases per session. That is typical for payment or bank pages")
    print(json.dumps({"revenue": round(total[2], 2), "wrongly_credited_revenue": round(sum(t["revenue"] for t in table), 2), "wrongly_credited_pct": pct(sum(t["revenue"] for t in table), total[2]),
                      "providers": table, "domains_to_review": sorted({s for t in table for s in t["sources"]}), "unusual_sources": sorted(unsure, key=lambda x: -x["purchases"])[:10], "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
