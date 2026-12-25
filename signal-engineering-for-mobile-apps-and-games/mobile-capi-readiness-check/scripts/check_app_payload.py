#!/usr/bin/env python3
"""Check Meta Conversions API payloads for app events. Prints problems and counts, never user data. Standard library only."""
import argparse, json, re, sys
import time as clock
from collections import Counter

HEX = re.compile(r"^[0-9a-f]{64}$")
UUID = re.compile(r"^[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$")
HASHED = ("em", "ph", "fn", "ln", "ge", "db", "ct", "st", "zp", "country", "external_id")
MONEY = {"purchase", "subscribe", "fb_mobile_purchase"}


def values(x):
    return [str(v) for v in (x if isinstance(x, list) else [x]) if v not in (None, "")]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help='JSON: {"data": [...]}, a list of events, or one event')
    ap.add_argument("--now", type=int, help="time of the export in Unix seconds, for older files")
    a = ap.parse_args()
    with open(a.file, encoding="utf-8-sig") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("data", [data])
    if isinstance(data, str):
        data = json.loads(data)
    if not isinstance(data, list) or not data or not all(isinstance(e, dict) for e in data):
        raise ValueError("no events found. Expected a list of events or an object with 'data'")
    now, must, should, ids, names, matched = a.now or int(clock.time()), Counter(), Counter(), Counter(), Counter(), 0
    for e in data:
        name = str(e.get("event_name") or "")
        names[name or "(empty)"] += 1
        user, app, custom = (e.get(k) if isinstance(e.get(k), dict) else {} for k in ("user_data", "app_data", "custom_data"))
        if not name:
            must["event_name is missing"] += 1
        if e.get("action_source") != "app":
            must["action_source is not 'app'"] += 1
        t = e.get("event_time")
        if not isinstance(t, int):
            must["event_time is missing or not a whole number"] += 1
        elif t > 10 ** 11:
            must["event_time is in milliseconds, seconds are needed"] += 1
        elif t > now + 300:
            must["event_time is in the future"] += 1
        elif now - t > 7 * 86400:
            must["event_time is older than 7 days"] += 1
        if not e.get("event_id"):
            should["event_id is missing, so the SDK and server copies cannot be joined"] += 1
        else:
            ids[name, str(e["event_id"])] += 1
        att = app.get("advertiser_tracking_enabled")
        if str(att).lower() not in ("0", "1", "true", "false"):
            must["app_data.advertiser_tracking_enabled is missing or not 0/1"] += 1
        ext = app.get("extinfo")
        if not isinstance(ext, list) or not ext:
            must["app_data.extinfo is missing"] += 1
        else:
            if ext[0] not in ("a2", "i2"):
                must["extinfo position 0 is not 'a2' or 'i2'"] += 1
            if len(ext) < 5 or not str(ext[4]):
                must["extinfo position 4 (system version) is empty"] += 1
            if len(ext) != 16:
                should["extinfo does not have 16 positions; keep empty ones as empty text"] += 1
            if ext[0] == "i2" and str(att).lower() in ("0", "false"):
                if any(values(user.get(k)) for k in ("madid", "em", "ph")):
                    must["iOS event without tracking permission still carries an advertising ID, email, or phone"] += 1
        for v in values(user.get("madid")):
            if HEX.match(v):
                must["madid is hashed; it must be plain"] += 1
            elif not UUID.match(v):
                must["madid is not a valid advertising ID"] += 1
            elif set(v) <= {"0", "-"}:
                must["madid is all zeros; leave it out"] += 1
        for k in ("anon_id", "client_ip_address"):
            if any(HEX.match(v) for v in values(user.get(k))):
                must[f"{k} is hashed; it must be plain"] += 1
        for k in HASHED[:-1]:
            if any(not HEX.match(v) for v in values(user.get(k))):
                must[f"{k} is not a SHA-256 hash"] += 1
        if any(values(user.get(k)) for k in ("madid", "anon_id", "em", "ph", "external_id")):
            matched += 1
        else:
            must["no usable identifier in user_data"] += 1
        if name.lower() in MONEY:
            v = custom.get("value")
            if not isinstance(v, (int, float)) or isinstance(v, bool):
                must["purchase value is missing or sent as text"] += 1
            elif v <= 0:
                should["purchase value is 0 or negative"] += 1
            if not re.fullmatch(r"[A-Z]{3}", str(custom.get("currency") or "")):
                must["currency is missing or not a three-letter code"] += 1
            if not custom.get("order_id"):
                should["order_id (transaction ID) is missing"] += 1
    repeated = sum(n - 1 for n in ids.values() if n > 1)
    if repeated:
        should["event_id repeats inside this file"] = repeated
    print(json.dumps({"events": len(data), "event_names": dict(names.most_common(20)), "events_with_an_identifier": matched,
                      "must_fix": dict(must.most_common()), "should_check": dict(should.most_common()),
                      "note": "This checks the format only. Meta's Test Events tool shows whether events are accepted and matched"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        sys.exit(f"Error: {e}")
