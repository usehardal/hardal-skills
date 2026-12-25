#!/usr/bin/env python3
"""Check a tracking plan (JSON) and write it as Markdown and CSV. Standard library only."""
import argparse, csv, json, re, sys
from pathlib import Path

RESERVED = set("""page_view click scroll form_start form_submit file_download video_start video_progress view_complete
view_search_results session_start first_visit first_open user_engagement error ad_impression ad_click ad_query ad_reward
ad_exposure adunit_exposure app_clear_data app_exception app_install app_remove app_update app_upgrade app_store_refund
app_store_subscription_cancel app_store_subscription_renew in_app_purchase os_update firebase_campaign""".split())
PREFIXES = ("_", "firebase_", "ga_", "google_", "gtag.")
META = set("""AddPaymentInfo AddToCart AddToWishlist CompleteRegistration Contact CustomizeProduct Donate FindLocation
InitiateCheckout Lead Purchase Schedule Search StartTrial SubmitApplication Subscribe ViewContent""".split())
TIKTOK = (META - {"Donate", "Lead"}) | {"ApplicationApproval", "Download", "SubmitForm"}
ITEM_EVENTS = {"purchase", "add_to_cart", "begin_checkout", "view_item", "add_payment_info"}
PERSONAL = re.compile(r"(^|_)(e_?mail|phone|mobile|first_name|last_name|full_name|surname|address|birth|national_id|tax_id|iban|card_number|password)(_|$)")
MANY_VALUES = re.compile(r"(_id|_time|timestamp|_url)$")
NAME = re.compile(r"^[a-z][a-z0-9_]*$")
TYPES = {"string": str, "number": (int, float), "integer": int, "boolean": bool, "array": list, "object": dict}


def check(plan):
    errors, warnings, seen, squashed, dims = [], [], set(), {}, set()
    events = plan.get("events") or []
    common = plan.get("common_parameters") or []
    if not events:
        errors.append("plan: no events")
    if len(events) > 25:
        warnings.append(f"plan: {len(events)} events. Check that each one answers a question someone will act on")
    types = {}
    for e in events:
        n = e.get("name") or "(no name)"
        if not NAME.match(n):
            errors.append(f"{n}: use lowercase letters, numbers, and underscores, starting with a letter")
        if len(n) > 40:
            errors.append(f"{n}: longer than 40 characters")
        if n in RESERVED:
            errors.append(f"{n}: collected automatically or reserved in GA4")
        if n.startswith(PREFIXES):
            errors.append(f"{n}: reserved prefix")
        if n in seen:
            errors.append(f"{n}: defined twice")
        seen.add(n)
        key = n.replace("_", "")
        if key in squashed and squashed[key] != n:
            warnings.append(f"{n}: almost the same as {squashed[key]}")
        squashed[key] = n
        for f in ("question", "trigger", "senders", "channels", "consent", "acceptance"):
            if not e.get(f):
                errors.append(f"{n}: '{f}' is missing")
        if re.search(r"\b(button|click|klick|clic)", str(e.get("trigger", "")), re.I):
            warnings.append(f"{n}: the trigger mentions a click. Use the confirmed success if this is an outcome")
        if len(e.get("senders") or []) > 1 and not e.get("dedup_key"):
            errors.append(f"{n}: more than one sender but no dedup_key")
        if e.get("status") == "rename" and not e.get("replaces"):
            errors.append(f"{n}: marked as rename, but 'replaces' is empty")
        params = common + (e.get("parameters") or [])
        names = [p.get("name") or "(no name)" for p in params]
        for d in sorted({x for x in names if names.count(x) > 1}):
            errors.append(f"{n}.{d}: parameter listed twice")
        if len(names) > 25:
            errors.append(f"{n}: {len(names)} parameters, GA4 accepts 25")
        for p in params:
            q = p.get("name") or "(no name)"
            where = f"{n}.{q}"
            if not NAME.match(q) or len(q) > 40 or q.startswith(PREFIXES):
                errors.append(f"{where}: invalid parameter name")
            if PERSONAL.search(q):
                errors.append(f"{where}: looks like personal data")
            t = p.get("type")
            if t not in TYPES:
                errors.append(f"{where}: type must be one of {', '.join(TYPES)}")
            elif "example" not in p:
                errors.append(f"{where}: example is missing")
            else:
                x = p["example"]
                if not isinstance(x, TYPES[t]) or (isinstance(x, bool) and t != "boolean"):
                    errors.append(f"{where}: the example is not a {t}")
                if isinstance(x, str) and len(x) > 100:
                    errors.append(f"{where}: the example is longer than 100 characters")
            if types.setdefault(q, t) != t:
                errors.append(f"{where}: type differs from another event ({types[q]} and {t})")
            if not p.get("source"):
                errors.append(f"{where}: 'source' is missing")
            if p.get("dimension"):
                dims.add(q)
                if MANY_VALUES.search(q):
                    warnings.append(f"{where}: too many distinct values for a custom dimension")
        if "value" in names and "currency" not in names:
            errors.append(f"{n}: value needs currency")
        if n in ("purchase", "refund") and "transaction_id" not in names:
            errors.append(f"{n}: transaction_id is missing")
        if n in ITEM_EVENTS and "items" not in names:
            errors.append(f"{n}: items is missing")
        dest = e.get("destinations") or {}
        for platform, allowed in (("meta", META), ("tiktok", TIKTOK)):
            v = dest.get(platform)
            if v and v not in allowed:
                warnings.append(f"{n}: '{v}' is not a {platform} standard event. Fine if a custom event is intended")
    if len(dims) > 50:
        errors.append(f"plan: {len(dims)} custom dimensions, standard GA4 allows 50")
    if events and not any(e.get("key_event") for e in events):
        warnings.append("plan: no key event marked")
    return errors, warnings


def show(v):
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def cell(v):
    if isinstance(v, list) and all(isinstance(x, str) for x in v):
        v = ", ".join(v)
    return show(v).replace("|", "\\|").replace("\n", " ")


def table(params):
    lines = ["| Parameter | Type | Required | Example | Source | Description |", "|---|---|---|---|---|---|"]
    for p in params:
        lines.append(f"| `{p.get('name', '')}` | {p.get('type', '')} | {'yes' if p.get('required') else 'no'} | "
                     f"`{cell(p.get('example', ''))}` | {cell(p.get('source', ''))} | {cell(p.get('description', ''))} |")
    return lines


def markdown(plan):
    ev, common = plan.get("events") or [], plan.get("common_parameters") or []
    out = [f"# Tracking plan: {plan.get('company', '')}", "",
           f"Version {plan.get('version', '')} · {plan.get('updated', '')} · Owner: {plan.get('owner', '')}", "",
           "## Overview", "", "| Event | Status | Channels | Sender | Key event |", "|---|---|---|---|---|"]
    out += [f"| `{e.get('name', '')}` | {e.get('status', 'new')} | {cell(e.get('channels') or [])} | "
            f"{cell(e.get('senders') or [])} | {'yes' if e.get('key_event') else ''} |" for e in ev]
    if common:
        out += ["", "## Parameters on every event", "", *table(common)]
    for e in ev:
        out += ["", f"## `{e.get('name', '')}`", ""]
        for label, k in (("Question", "question"), ("Trigger", "trigger"), ("Sender", "senders"), ("Deduplication", "dedup_key"),
                         ("Consent", "consent"), ("Replaces", "replaces"), ("Accept when", "acceptance")):
            if e.get(k):
                out.append(f"- **{label}:** {cell(e[k])}")
        if e.get("destinations"):
            out.append("- **Platform names:** " + ", ".join(f"{k}: `{v}`" for k, v in e["destinations"].items()))
        if e.get("parameters"):
            out += ["", *table(e["parameters"])]
    old = [(r, e.get("name", "")) for e in ev for r in e.get("replaces") or []]
    if old:
        out += ["", "## Old names", "", "| Old | New |", "|---|---|", *[f"| `{a}` | `{b}` |" for a, b in old]]
    if plan.get("assumptions"):
        out += ["", "## Assumptions", "", *[f"- {a}" for a in plan["assumptions"]]]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("plan")
    ap.add_argument("--out", help="base name for the .md and .csv files")
    a = ap.parse_args()
    try:
        plan = json.loads(Path(a.plan).read_text(encoding="utf-8-sig"))
        if not isinstance(plan, dict):
            raise ValueError("the plan must be a JSON object")
    except (OSError, ValueError) as e:
        sys.exit(f"Error: {e}")
    errors, warnings = check(plan)
    print(json.dumps({"events": len(plan.get("events") or []), "errors": errors, "warnings": warnings}, indent=2, ensure_ascii=False))
    if a.out:
        Path(a.out + ".md").write_text(markdown(plan), encoding="utf-8")
        with open(a.out + ".csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["event", "status", "trigger", "sender", "parameter", "type", "required", "example", "source", "description"])
            for e in plan.get("events") or []:
                for p in (plan.get("common_parameters") or []) + (e.get("parameters") or []):
                    w.writerow([e.get("name", ""), e.get("status", "new"), e.get("trigger", ""), ", ".join(e.get("senders") or []),
                                p.get("name", ""), p.get("type", ""), "yes" if p.get("required") else "no",
                                show(p.get("example", "")), p.get("source", ""), p.get("description", "")])
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
