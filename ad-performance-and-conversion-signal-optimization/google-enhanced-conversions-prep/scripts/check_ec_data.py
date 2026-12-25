#!/usr/bin/env python3
"""Check contact data, click IDs, and times for Google enhanced conversions. Prints counts only, never values. Standard library only."""
import argparse, csv, hashlib, io, json, re, sys
from collections import Counter
from datetime import datetime

EMPTY = {"", "-", "null", "none", "n/a", "nan", "undefined"}
HEX = re.compile(r"^[0-9a-fA-F]{64}$")
EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@.]{2,}$")
E164 = re.compile(r"^\+[1-9]\d{6,14}$")
CLICK = re.compile(r"^[A-Za-z0-9_-]{20,}$")
JUNK_HASH = {hashlib.sha256(x.encode()).hexdigest() for x in ("", " ", "null", "none", "undefined", "n/a", "test@test.com", "test@example.com")}
JUNK_LOCAL = re.compile(r"^(no-?reply|test|example|unknown|none|noemail|no-?email|dummy)\d*@|@(example\.(com|org|net)|test\.[a-z]+)$")
YES = {"yes", "true", "1", "granted", "y", "ja", "oui", "si", "sí", "accepted", "opt-in"}


def read_table(path, delimiter):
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
    delimiter = delimiter or max(",;\t", key=first.count)
    reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=delimiter)
    return reader.fieldnames or [], list(reader)


def clean(v):
    v = (v or "").strip()
    return "" if v.lower() in EMPTY else v


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def email_state(v):
    if HEX.match(v):
        return "hash of an empty or test value" if v.lower() in JUNK_HASH else "hashed"
    if v.lower().startswith("mailto:") or not EMAIL.match(v):
        return "invalid"
    if JUNK_LOCAL.search(v.lower()):
        return "placeholder"
    return "ok" if v == v.lower() else "ok after lowercase"


def phone_state(v, prefix):
    if HEX.match(v):
        return "hash of an empty or test value" if v.lower() in JUNK_HASH else "hashed"
    digits = re.sub(r"\D", "", v)
    if len(set(digits)) <= 1:
        return "invalid"
    if E164.match(v):
        return "ok"
    if v.startswith("+"):
        # "+49 (0)151" keeps a trunk zero that must go.
        digits = re.sub(r"\D", "", re.sub(r"\(0\)", "", v))
        return "ok after clean-up" if E164.match("+" + digits) else "invalid"
    if digits.startswith("00"):
        return "ok after clean-up" if E164.match("+" + digits[2:]) else "invalid"
    if prefix:
        return "ok after adding the country code" if E164.match("+" + prefix + digits.lstrip("0")) else "invalid"
    return "no country code"


def parse_time(v, fmt):
    try:
        return datetime.strptime(v, fmt) if fmt else datetime.fromisoformat(re.sub(r" ?([+-]\d\d):?(\d\d)$", r"\1:\2", re.sub(r" ?(UTC|Z)$", "+00:00", v)))
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    for c in ("email", "phone", "first-name", "last-name", "postal-code", "country", "gclid", "gbraid", "wbraid",
              "time", "click-time", "transaction-id", "consent"):
        ap.add_argument("--" + c, help="column name")
    ap.add_argument("--default-prefix", help="country code for all phones without one, such as 49")
    ap.add_argument("--date-format", help='for example "%%d.%%m.%%Y %%H:%%M"')
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if a.default_prefix and not re.fullmatch(r"[1-9]\d{0,2}", a.default_prefix):
        ap.error("--default-prefix must be digits only, such as 49")
    names = ("email", "phone", "first_name", "last_name", "postal_code", "country", "gclid", "gbraid", "wbraid",
             "time", "click_time", "transaction_id", "consent")
    col = {k: getattr(a, k) for k in names if getattr(a, k)}
    header, rows = read_table(a.file, a.delimiter)
    missing = [c for c in col.values() if c not in header]
    if missing:
        raise ValueError(f"columns not found: {missing}. Columns in the file: {header}")
    if not rows:
        raise ValueError("the file has no rows")
    if not set(col) & {"email", "phone", "gclid", "gbraid", "wbraid", "last_name"}:
        raise ValueError("name at least one contact or click ID column")

    n, out, warnings = len(rows), {"rows": len(rows)}, []
    get = lambda r, k: clean(r[col[k]]) if k in col else ""
    good_contact, good_click = [False] * n, [False] * n
    for key, state in (("email", email_state), ("phone", lambda v: phone_state(v, a.default_prefix))):
        if key not in col:
            continue
        c = Counter()
        for i, r in enumerate(rows):
            v = get(r, key)
            s = state(v) if v else "empty"
            c[s] += 1
            good_contact[i] |= s.startswith("ok") or s == "hashed"
        out[key] = dict(c.most_common())
        if c["hashed"]:
            warnings.append(f"{key}: {c['hashed']} values are already hashed. The format before hashing cannot be checked, so review the code")
        if c["hashed"] and any(k.startswith("ok") for k in c):
            warnings.append(f"{key}: the file mixes hashed and plain values")
        if c["hash of an empty or test value"]:
            warnings.append(f"{key}: empty or test values were hashed. Leave the field out instead")
        if key == "phone" and c["no country code"]:
            warnings.append("phone: numbers without a country code cannot be matched")
    if {"first_name", "last_name", "postal_code", "country"} <= set(col):
        full = [all(get(r, k) for k in ("first_name", "last_name", "postal_code", "country")) for r in rows]
        out["name_and_address_complete"] = sum(full)
        good_contact = [x or y for x, y in zip(good_contact, full)]
    if "country" in col:
        bad = sum(1 for r in rows if get(r, "country") and not re.fullmatch(r"[A-Za-z]{2}", get(r, "country")))
        if bad:
            warnings.append(f"country: {bad} values are not two-letter codes such as DE")

    for key in ("gclid", "gbraid", "wbraid"):
        if key not in col:
            continue
        v = [get(r, key) for r in rows]
        filled = [x for x in v if x]
        broken = sum(not CLICK.match(x) for x in filled)
        out[key] = {"filled": len(filled), "wrong_format": broken}
        for i, x in enumerate(v):
            good_click[i] |= bool(CLICK.match(x))
        if len(filled) >= 5 and any(re.search("[a-zA-Z]", x) for x in filled) and (
                all(x == x.lower() for x in filled) or all(x == x.upper() for x in filled)):
            warnings.append(f"{key}: all letters have the same case. The IDs were probably changed on the way and will not match")
        if len(filled) - len(set(filled)) > 0.2 * max(len(filled), 1):
            warnings.append(f"{key}: many repeated values. Check for a fixed or test ID")

    if "time" in col:
        t = [parse_time(get(r, "time"), a.date_format) if get(r, "time") else None for r in rows]
        empty = sum(not get(r, "time") for r in rows)
        bad = sum(x is None for x in t) - empty
        zone = sum(1 for x in t if x is not None and x.tzinfo is None)
        out["time"] = {"empty": empty, "unreadable": bad, "without_time_zone": zone}
        if bad:
            warnings.append("time: some values could not be read. Set --date-format")
        if zone:
            warnings.append("time: values have no time zone. Add it in the upload")
        if "click_time" in col:
            lag = []
            for r, x in zip(rows, t):
                c = parse_time(get(r, "click_time"), a.date_format) if get(r, "click_time") else None
                lag.append(None if x is None or c is None else (x.replace(tzinfo=None) - c.replace(tzinfo=None)).total_seconds() / 86400)
            known = [i for i, x in enumerate(lag) if x is not None]
            out["time_limits"] = {
                "rows_with_both_times": len(known), "conversion_before_click": sum(lag[i] < 0 for i in known),
                "click_id_and_within_90_days": sum(good_click[i] and 0 <= lag[i] <= 90 for i in known),
                "contact_data_and_within_63_days": sum(good_contact[i] and 0 <= lag[i] <= 63 for i in known)}
            warnings.append("Time limits assume an upload on the day of conversion")
    if "transaction_id" in col:
        ids = [get(r, "transaction_id") for r in rows]
        real = [x for x in ids if x]
        out["transaction_id"] = {"missing": n - len(real), "repeated": len(real) - len(set(real))}
    allowed = [True] * n
    if "consent" in col:
        allowed = [get(r, "consent").lower() in YES for r in rows]
        out["consent"] = {"yes": sum(allowed), "no_empty_or_unknown": n - sum(allowed),
                          "different_values_in_column": len({get(r, "consent").lower() for r in rows})}
    else:
        warnings.append("No consent column checked. Uploads need to leave out people who refused")
    ok = [c or k for c, k in zip(good_contact, good_click)]
    out["usable"] = {"contact_data_pct": pct(sum(good_contact), n), "click_id_pct": pct(sum(good_click), n), "either_pct": pct(sum(ok), n),
                     "either_and_consent_pct": pct(sum(x and y for x, y in zip(ok, allowed)), n) if "consent" in col else None}
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
