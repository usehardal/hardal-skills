#!/usr/bin/env python3
"""Check an event routing table for double counting, missing IDs, and missing permission. Standard library only."""
import argparse, csv, io, json, sys
from collections import defaultdict

COLUMNS = ["event", "os", "sender", "route", "destination", "shared_id", "identifiers", "permission_checked", "value", "status"]
SENDERS, ROUTES, OS = {"sdk", "server"}, {"mmp", "direct"}, {"ios", "android", "both"}
MMPS = {"appsflyer", "adjust", "branch", "singular", "kochava", "airbridge", "mmp"}
OWN = {"ga4", "firebase", "amplitude", "mixpanel", "posthog", "warehouse", "bigquery", "crm"}
PERSONAL = {"idfa", "gaid", "advertising_id", "madid", "email", "phone", "hashed_email", "hashed_phone"}
MONEY = ("purchase", "renew", "subscri", "order", "converted", "ad_revenue", "ad_impression")
INSTALL = ("install", "first_open", "session")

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
    ap.add_argument("file", help="filled copy of assets/routing.csv")
    a = ap.parse_args()
    header, rows = read_table(a.file)
    need(header, COLUMNS, a.file)
    problems, routes, active = [], defaultdict(list), 0
    def add(level, line, text):
        problems.append({"level": level, "line": line, "problem": text})
    for line, raw in enumerate(rows, 2):
        r = {c: clean(raw[c]).lower() for c in COLUMNS}
        if not any(r.values()):
            continue
        for c, allowed in (("sender", SENDERS), ("route", ROUTES), ("os", OS), ("status", {"live", "planned", "off"})):
            if r[c] not in allowed:
                add("fix", line, f"{c} must be one of {sorted(allowed)}")
        if not r["event"] or not r["destination"]:
            add("fix", line, "event and destination are required")
            continue
        if r["status"] == "off":
            continue
        active += 1
        ids = {x.strip() for x in r["identifiers"].replace("|", ";").split(";") if x.strip()}
        name = f"{r['event']} to {r['destination']}"
        for o in ("ios", "android") if r["os"] == "both" else (r["os"],):
            routes[r["event"], o, r["destination"]].append((line, r))
        if r["sender"] == "server" and not ids:
            add("fix", line, f"{name}: a server event needs at least one identifier")
        ad = r["destination"] not in MMPS | OWN
        # Events through an MMP also reach ad networks, so the same question applies there.
        if r["os"] in ("ios", "both") and ids & PERSONAL and r["destination"] not in OWN and r["permission_checked"] != "yes":
            add("fix", line, f"{name}: iOS identifiers {sorted(ids & PERSONAL)} go to an ad platform or MMP without a tracking permission check")
        if ad and r["permission_checked"] != "yes" and not (r["os"] in ("ios", "both") and ids & PERSONAL):
            add("check", line, f"{name}: state how consent is checked before sending to an ad platform")
        if any(m in r["event"] for m in MONEY) and not r["value"]:
            add("check", line, f"{name}: no value field")
        if r["sender"] == "server" and any(m in r["event"] for m in INSTALL):
            add("check", line, f"{name}: installs and sessions normally belong to the MMP SDK")
    for (event, o, dest), items in routes.items():
        if len(items) < 2:
            continue
        lines = [x[0] for x in items]
        shared = {x[1]["shared_id"] for x in items}
        kinds = sorted({f"{x[1]['sender']} via {x[1]['route']}" for x in items})
        if "" in shared or len(shared) > 1:
            add("fix", lines, f"{event} reaches {dest} on {o} by {len(items)} routes ({', '.join(kinds)}) without one shared ID: it will be counted twice")
        elif any(x[1]["route"] == "mmp" for x in items) or dest in MMPS:
            add("check", lines, f"{event} to {dest} on {o}: confirm that the MMP really passes on or uses the shared ID")
    problems.sort(key=lambda p: p["level"] != "fix")
    unique = []
    for p in problems:
        if p not in unique:
            unique.append(p)
    print(json.dumps({"active_routes": active, "fix": sum(p["level"] == "fix" for p in unique), "check": sum(p["level"] == "check" for p in unique),
                      "problems": unique}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
