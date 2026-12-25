#!/usr/bin/env python3
"""Compare a funnel between two periods and show which step and segment changed. Standard library only."""
import argparse, csv, io, json, math, sys
from collections import defaultdict


def pct(x):
    return None if x is None else round(100 * x, 2)


def rate(num, den):
    return num / den if den else None


def z_score(n0, d0, n1, d1):
    """Two-proportion z. None when a step can happen more than once per entry or there is no data."""
    if not d0 or not d1 or n0 > d0 or n1 > d1:
        return None
    p = (n0 + n1) / (d0 + d1)
    se = math.sqrt(p * (1 - p) * (1 / d0 + 1 / d1))
    return (n1 / d1 - n0 / d0) / se if se else None


def explain(data, seg, prev, step):
    """Split the change of one step's rate into behaviour and traffic mix. The parts add up to the total change."""
    values = sorted({k[seg] for k in data})
    get = lambda per, v, s: sum(c[per, s] for k, c in data.items() if k[seg] == v)
    d0, d1 = (sum(get(p, v, prev) for v in values) for p in (0, 1))
    if not d0 or not d1:
        return []
    r0_all = sum(get(0, v, step) for v in values) / d0
    out = []
    for v in values:
        a0, b0, a1, b1 = get(0, v, prev), get(0, v, step), get(1, v, prev), get(1, v, step)
        r0 = b0 / a0 if a0 else r0_all
        r1 = b1 / a1 if a1 else r0
        w0, w1 = a0 / d0, a1 / d1
        # Mix is measured against the average rate, so only a shift to better or worse segments counts.
        behaviour, mix = w1 * (r1 - r0), (w1 - w0) * (r0 - r0_all)
        out.append({"value": v, "entered_before": a0, "entered_after": a1,
                    "rate_before_pct": pct(rate(b0, a0)), "rate_after_pct": pct(rate(b1, a1)),
                    "behaviour_effect_points": pct(behaviour), "mix_effect_points": pct(mix)})
    out.sort(key=lambda x: -abs(x["behaviour_effect_points"] + x["mix_effect_points"]))
    return out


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


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="CSV with period, step, count, and segment columns")
    ap.add_argument("--steps", required=True, help="step names in order, separated by commas")
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    ap.add_argument("--segments", default="", help="segment columns, separated by commas")
    ap.add_argument("--backend", help="backend count of the last step: before,after")
    ap.add_argument("--delimiter", help="found automatically if left out")
    a = ap.parse_args()

    steps = [s.strip() for s in a.steps.split(",") if s.strip()]
    segs = [s.strip() for s in a.segments.split(",") if s.strip()]
    if len(steps) < 2 or len(set(steps)) != len(steps):
        sys.exit("Error: give at least two different steps")
    if a.before == a.after:
        sys.exit("Error: --before and --after must differ")
    try:
        backend = [float(x) for x in a.backend.split(",")] if a.backend else None
        if backend and (len(backend) != 2 or min(backend) < 0):
            raise ValueError
    except ValueError:
        sys.exit("Error: write --backend as two numbers without thousand separators, for example 1240,1225")
    try:
        header, rows = read_table(a.file, a.delimiter)
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        sys.exit(f"Error: {e}")
    missing = [c for c in ["period", "step", "count", *segs] if c not in header]
    if missing:
        sys.exit(f"Error: columns not found: {missing}. Columns in the file: {header}")

    data, warnings, other = defaultdict(lambda: defaultdict(float)), [], 0
    for line, r in enumerate(rows, 2):
        period, step = (r["period"] or "").strip(), (r["step"] or "").strip()
        if period not in (a.before, a.after) or step not in steps:
            other += 1
            continue
        try:
            n = float((r["count"] or "").strip())
            if not (n >= 0 and math.isfinite(n)):
                raise ValueError
        except ValueError:
            sys.exit(f"Error: line {line}: count '{r['count']}' is not a plain number")
        key = {s: (r[s] or "").strip() or "(empty)" for s in segs}
        data[tuple(key[s] for s in segs)][int(period == a.after), step] += n
    if other:
        warnings.append(f"{other} rows have another period or step and were left out")
    total = lambda per, s: sum(c[per, s] for c in data.values())
    for i, p in enumerate((a.before, a.after)):
        if not any(total(i, s) for s in steps):
            sys.exit(f"Error: no rows for period '{p}'")

    changes = []
    for prev, step in zip(steps, steps[1:]):
        d0, n0, d1, n1 = total(0, prev), total(0, step), total(1, prev), total(1, step)
        r0, r1, z = rate(n0, d0), rate(n1, d1), z_score(n0, d0, n1, d1)
        changes.append({"from": prev, "to": step, "rate_before_pct": pct(r0), "rate_after_pct": pct(r1),
                        "relative_change_pct": pct((r1 - r0) / r0) if r0 and r1 is not None else None,
                        "larger_than_chance": None if z is None else abs(z) > 2.58})
        if (r0 or 0) > 1 or (r1 or 0) > 1:
            warnings.append(f"'{step}' is larger than '{prev}': repeated events, another entry path, or missing '{prev}' events")
    known = [c for c in changes if c["relative_change_pct"] is not None]
    worst = min(known, key=lambda c: c["relative_change_pct"]) if known else None
    if worst and worst["relative_change_pct"] >= 0:
        worst = None
    out = {"counts": [{"step": s, "before": total(0, s), "after": total(1, s)} for s in steps],
           "step_rates": changes, "largest_drop": worst}
    if worst and segs:
        out["segments_behind_the_drop"] = {s: explain(data, i, worst["from"], worst["to"])[:12] for i, s in enumerate(segs)}
        warnings.append("Segment figures need event counts, or users that appear in one segment only")
    if backend:
        last = steps[-1]
        c0, c1 = rate(total(0, last), backend[0]), rate(total(1, last), backend[1])
        out["backend_check"] = {"backend_before": backend[0], "backend_after": backend[1],
                                "backend_change_pct": pct((backend[1] - backend[0]) / backend[0]) if backend[0] else None,
                                "analytics_change_pct": pct((total(1, last) - total(0, last)) / total(0, last)) if total(0, last) else None,
                                "analytics_share_of_backend_before_pct": pct(c0), "analytics_share_of_backend_after_pct": pct(c1)}
    else:
        warnings.append("No backend count: this comparison alone cannot tell a tracking fault from a real drop")
    warnings.append("The chance test assumes independent users. Compare several earlier weeks before trusting a small change")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
