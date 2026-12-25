#!/usr/bin/env python3
"""Show which share of real sign-ups or demo requests each tool recorded, and where the missing ones cluster. Prints totals only. Standard library only."""
import argparse, csv, hashlib, io, json, re, sys
from collections import defaultdict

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


def key(v):
    v = clean(v).lower()
    # Emails are compared as hashes, so a hashed list from a tool also works.
    return hashlib.sha256(v.encode()).hexdigest() if "@" in v else re.sub(r"\.0$", "", v)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("backend", help="one row per real sign-up or demo request")
    ap.add_argument("--id", required=True, help="user ID, lead ID, or email")
    ap.add_argument("--tool", action="append", required=True, metavar="NAME=FILE:COLUMN", help="recorded IDs, such as GA4=ga4.csv:user_id. Repeat for more tools")
    ap.add_argument("--by", default="", help="columns to split by, such as 'signup_method,browser,country'")
    ap.add_argument("--exclude", action="append", default=[], metavar="COLUMN=VALUE|VALUE", help="records no website tool can see, such as method=import|sales")
    ap.add_argument("--min-rows", type=int, default=30)
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    by = [x.strip() for x in a.by.split(",") if x.strip()]
    drop = {}
    for x in a.exclude:
        c, s, v = x.partition("=")
        if not s:
            ap.error("--exclude needs COLUMN=VALUE|VALUE")
        drop.setdefault(c.strip(), set()).update(y.strip().lower() for y in v.split("|"))
    header, rows = read_table(a.backend, a.delimiter)
    need(header, [a.id, *by, *drop], a.backend)
    real, out_, repeat, noid = {}, 0, 0, 0
    for r in rows:
        k = key(r[a.id])
        if not k:
            noid += 1
        elif k in real:
            repeat += 1
        elif any(clean(r[c]).lower() in v for c, v in drop.items()):
            out_ += 1
        else:
            real[k] = r
    if not real:
        raise ValueError("no records left to compare")
    res, warnings = {}, []
    seen_any = set()
    for t in a.tool:
        name, s, rest = t.partition("=")
        path, s2, col = rest.rpartition(":")
        if not s or not s2:
            ap.error("--tool needs NAME=FILE:COLUMN")
        h, tr = read_table(path, a.delimiter)
        need(h, [col], path)
        ids = [key(r[col]) for r in tr]
        got = set(ids) - {""}
        hit = got & set(real)
        seen_any |= hit
        o = res[name] = {"recorded": len(hit), "coverage_pct": pct(len(hit), len(real)), "only_in_tool": len(got - set(real)), "empty_ids": ids.count(""), "repeated_ids": len([i for i in ids if i]) - len(got)}
        if not hit:
            warnings.append(f"{name}: no ID matches. The tool probably stores another ID, so this is not a loss of 100%")
            continue
        groups = {}
        for c in by:
            n = defaultdict(lambda: [0, 0])
            for k, r in real.items():
                g = n[clean(r[c]) or "(empty)"]
                g[0] += 1
                g[1] += k not in hit
            groups[c] = [{"group": g, "records": x, "missing": y, "missing_pct": pct(y, x), "small": x < a.min_rows} for g, (x, y) in sorted(n.items(), key=lambda z: -z[1][1])[:12]]
        o["missing_by"] = groups
        big = [(c, g) for c, gs in groups.items() for g in gs if not g["small"]]
        rate = pct(len(real) - len(hit), len(real))
        o["stands_out"] = [f"{c}={g['group']}: {g['missing_pct']}% missing against {rate}% overall" for c, g in big if g["missing_pct"] >= max(1.5 * rate, rate + 10)]
    if repeat or noid:
        warnings.append(f"Backend rows not used: {repeat} repeated IDs, {noid} without ID")
    if out_:
        warnings.append(f"{out_} records were excluded because no website tool can see them")
    if len(real) < 100:
        warnings.append("Fewer than 100 records. Use a longer period for the splits")
    print(json.dumps({"real_records": len(real), "seen_by_no_tool": len(real) - len(seen_any), "seen_by_no_tool_pct": pct(len(real) - len(seen_any), len(real)), "tools": res, "warnings": warnings}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
