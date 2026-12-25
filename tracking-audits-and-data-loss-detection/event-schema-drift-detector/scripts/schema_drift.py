#!/usr/bin/env python3
"""Compare event parameters before and after a release. Prints names, types, and rates, never values. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import Counter, defaultdict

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


TIMES = re.compile(r"^\d{4}-\d\d-\d\d([T ]\d\d:\d\d.*)?$")


def kind(v):
    if isinstance(v, bool):
        return "true/false"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, list):
        return "list"
    if isinstance(v, dict):
        return "object"
    s = str(v).strip()
    if s.lower() in ("true", "false"):
        return "text: true/false"
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return "text: number"
    if re.fullmatch(r"-?[\d.]*\d,\d{1,2}", s) or re.fullmatch(r"[^\w\s]?\s?-?\d[\d.,]*\s?[^\w\s]?", s):
        return "text: formatted number"
    if TIMES.match(s):
        return "text: date"
    return "text"


def flat(d, prefix="", depth=0):
    """Lists of objects, such as items, are read as items[].price."""
    for k, v in d.items():
        name = prefix + str(k)
        if isinstance(v, dict) and depth < 4:
            yield from flat(v, name + ".", depth + 1)
        elif isinstance(v, list) and v and isinstance(v[0], dict) and depth < 4:
            yield name, v
            for x in v[:20]:
                if isinstance(x, dict):
                    yield from flat(x, name + "[].", depth + 1)
        else:
            yield name, v


def load(path, a):
    if path.lower().endswith((".json", ".jsonl", ".ndjson")):
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
        try:
            data = json.loads(text)
        except ValueError:
            data = [json.loads(x) for x in text.splitlines() if x.strip()]
        if isinstance(data, dict):
            data = data.get("events") or data.get("data") or [data]
        out = []
        for e in data:
            if not isinstance(e, dict) or a.event not in e:
                raise ValueError(f"{path}: every event needs the field '{a.event}'. Set --event")
            p = e.get(a.params) if a.params else {k: v for k, v in e.items() if k != a.event}
            out.append((str(e[a.event]), p if isinstance(p, dict) else {}))
        return out
    header, rows = read_table(path, a.delimiter)
    need(header, [a.event, a.params], path)
    out = []
    for r in rows:
        if a.params:
            try:
                p = json.loads(r[a.params] or "{}")
            except ValueError:
                raise ValueError(f"{path}: column '{a.params}' does not hold valid JSON")
        else:
            p = {k: v for k, v in r.items() if k and k != a.event}
        out.append((clean(r[a.event]), p if isinstance(p, dict) else {}))
    return out


def profile(events):
    n, fields = Counter(), defaultdict(lambda: defaultdict(lambda: {"n": 0, "types": Counter(), "different": set()}))
    for name, p in events:
        n[name] += 1
        once = set()
        for k, v in flat(p):
            if v is None or v == [] or (isinstance(v, str) and not clean(v)):
                continue
            f = fields[name][k]
            if k not in once:
                f["n"] += 1
                once.add(k)
            f["types"][kind(v)] += 1
            if len(f["different"]) < 50:
                f["different"].add(hash(str(v)))
    return n, fields


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("before", help="events from before the release (JSON, JSONL, or CSV)")
    ap.add_argument("after")
    ap.add_argument("--event", default="event", help="field with the event name")
    ap.add_argument("--params", help="field with the parameters, if they are not next to the name")
    ap.add_argument("--days-before", type=float, default=1, help="days covered by the first file, to compare volume")
    ap.add_argument("--days-after", type=float, default=1)
    ap.add_argument("--min-events", type=int, default=30)
    ap.add_argument("--drop", type=float, default=10, help="fall in fill rate, in points, that counts as a problem")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    if min(a.days_before, a.days_after) <= 0:
        ap.error("days must be above 0")
    (n0, f0), (n1, f1) = profile(load(a.before, a)), profile(load(a.after, a))
    out = {"events_gone": [{"event": e, "before": n0[e]} for e in n0 if e not in n1], "events_new": [{"event": e, "after": n1[e]} for e in n1 if e not in n0], "problems": [], "volume": [], "new_parameters": {}}
    few = [e for e in n0 if e in n1 and min(n0[e], n1[e]) < a.min_events]
    for e in n0:
        if e not in n1:
            continue
        d0, d1 = n0[e] / a.days_before, n1[e] / a.days_after
        out["volume"].append({"event": e, "per_day_before": round(d0, 1), "per_day_after": round(d1, 1), "change_pct": pct(d1 - d0, d0)})
        if e in few:
            continue
        for k, x in f0[e].items():
            y = f1[e].get(k)
            r0, r1 = 100 * x["n"] / n0[e], 100 * y["n"] / n1[e] if y else 0.0
            t0 = x["types"].most_common(1)[0][0]
            add = lambda what, more: out["problems"].append({"event": e, "parameter": k, "problem": what, "detail": more, "filled_before_pct": round(r0, 1), "filled_after_pct": round(r1, 1)})
            if not y:
                add("gone", f"was {t0}")
                continue
            t1 = y["types"].most_common(1)[0][0]
            if t0 != t1:
                add("type changed", f"{t0} to {t1}")
            else:
                other = [t for t in y["types"] if t not in x["types"] and y["types"][t] > 0.02 * sum(y["types"].values())]
                if other:
                    add("mixed types", f"{t1}, now also {', '.join(other)}")
            if r0 - r1 >= a.drop:
                add("filled less often", "")
            if len(x["different"]) >= 5 and len(y["different"]) == 1:
                add("always the same value now", "possibly a fixed or default value")
        new = sorted(set(f1[e]) - set(f0[e]))
        if new:
            out["new_parameters"][e] = new
    order = ["gone", "type changed", "always the same value now", "mixed types", "filled less often"]
    out["problems"].sort(key=lambda p: (order.index(p["problem"]), -n0[p["event"]]))
    # A parameter that vanished while a similar one appeared was probably renamed.
    plain = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    out["possibly_renamed"] = [{"event": p["event"], "from": p["parameter"], "to": q} for p in out["problems"] if p["problem"] == "gone" for q in out["new_parameters"].get(p["event"], [])
                               if plain(p["parameter"]) == plain(q) or plain(p["parameter"]) in plain(q) or plain(q) in plain(p["parameter"])]
    out["volume"].sort(key=lambda v: v["change_pct"])
    out["warnings"] = [f"Fewer than {a.min_events} events on one side, not judged: {few}"] if few else []
    if a.days_before == a.days_after == 1:
        out["warnings"].append("Volume assumes both files cover the same time. Set --days-before and --days-after if not")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
