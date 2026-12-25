#!/usr/bin/env python3
"""Compare order, GA4, and ad platform exports from a JSON config. Standard library only."""
import csv, io, json, re, sys
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

ZERO = Decimal(0)
CENT = Decimal("0.01")


class Bad(Exception):
    pass


def read(path, needed):
    raw = Path(path).read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        text = raw.decode("utf-16")
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252", errors="replace")
    for delim in (",", ";", "\t"):
        rows = list(csv.reader(io.StringIO(text), delimiter=delim))
        for i, r in enumerate(rows[:40]):
            head = [c.strip() for c in r]
            if all(n in head for n in needed):
                return [dict(zip(head, x)) for x in rows[i + 1:] if any(c.strip() for c in x)]
    raise Bad(f"{path}: no header row with columns {needed}")


def num(s, decimal, where):
    t = re.sub(r"[^\d.,\-()]", "", str(s or ""))
    if t in ("", "-"):
        return ZERO
    neg = t.startswith("(") or t.startswith("-")
    t = t.strip("()-")
    other = "," if decimal == "." else "."
    # Thousands groups must have three digits; anything else means the wrong decimal setting.
    if other in t and not re.fullmatch(r"\d{1,3}(%s\d{3})+(%s\d+)?" % (re.escape(other), re.escape(decimal)), t):
        raise Bad(f"{where}: '{s}' does not fit decimal '{decimal}'")
    try:
        v = Decimal(t.replace(other, "").replace(decimal, "."))
    except InvalidOperation:
        raise Bad(f"{where}: cannot read number '{s}'")
    return -v if neg else v


def day(s, fmt=None):
    s = str(s or "").strip()
    if fmt:
        return datetime.strptime(s, fmt).date()
    if re.fullmatch(r"\d{8}", s):
        return datetime.strptime(s, "%Y%m%d").date()
    try:
        return date.fromisoformat(s[:10])
    except ValueError:
        raise Bad(f"cannot read date '{s}'. Set date_format, for example %d.%m.%Y")


def norm(s):
    return re.sub(r"\.0$", "", str(s or "").strip().lstrip("#")).lower()


def money(d):
    return float(Decimal(d).quantize(CENT))


def main(path):
    cfg = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    base, warn = Path(path).resolve().parent, []
    per = cfg.get("period") or {}
    start, end = (date.fromisoformat(per[k]) if per.get(k) else None for k in ("start", "end"))
    dec = lambda c: c.get("decimal", ".")

    def rows(c, *keys):
        return read(base / c["file"], [c[k] for k in keys if c.get(k)])

    def in_period(r, c, name):
        if not c.get("date"):
            return True
        d = day(r[c["date"]], c.get("date_format"))
        return not ((start and d < start) or (end and d > end))

    for name, c in [("orders", cfg["orders"]), ("ga4", cfg.get("ga4") or {})] + \
                   [(p["name"], p) for p in cfg.get("platforms", [])]:
        cur = c.get("currency")
        if cur and cfg.get("currency") and cur != cfg["currency"]:
            raise Bad(f"{name} is in {cur}, the report is in {cfg['currency']}. Convert first at one documented rate.")
        if c.get("file") and not c.get("date"):
            warn.append(f"{name}: no date column given, so the period was not checked")

    # Orders: one entry per ID. Repeated IDs are usually line items, so do not guess: stop.
    oc, orders, cancelled_ids, seg = cfg["orders"], {}, set(), {}
    cancel = {x.lower() for x in oc.get("cancelled", [])}
    skipped = 0
    for i, r in enumerate(rows(oc, "id", "value", "date", "status", "refund"), 1):
        k = norm(r[oc["id"]])
        if not k:
            continue
        if not in_period(r, oc, "orders"):
            skipped += 1
            continue
        if k in orders:
            raise Bad(f"orders: ID '{k}' appears twice. Export one row per order, or aggregate line items first.")
        orders[k] = (num(r[oc["value"]], dec(oc), f"orders row {i}"),
                     abs(num(r[oc["refund"]], dec(oc), f"orders row {i}")) if oc.get("refund") else ZERO)
        seg[k] = {c: (r.get(c) or "").strip() or "(empty)" for c in oc.get("segments", [])}
        if oc.get("date"):
            seg[k]["date"] = str(day(r[oc["date"]], oc.get("date_format")))
        if oc.get("status") and r[oc["status"]].strip().lower() in cancel:
            cancelled_ids.add(k)
    absent = [c for c in oc.get("segments", []) if all(x[c] == "(empty)" for x in seg.values())]
    if absent:
        warn.append(f"orders: segment column(s) empty or not found: {', '.join(absent)}")
    if not orders:
        raise Bad("orders: no rows in the period")
    if skipped:
        warn.append(f"orders: {skipped} rows outside the period were left out")
    if not oc.get("status"):
        warn.append("orders: no status column, so cancelled orders may be included")

    gross = sum(v for v, _ in orders.values())
    canc = sum(orders[k][0] for k in cancelled_ids)
    refunds = sum(rf for k, (_, rf) in orders.items() if k not in cancelled_ids)
    net = gross - canc - refunds
    out = {"currency": cfg.get("currency"), "period": per,
           "orders": {"count": len(orders), "gross": money(gross), "cancelled_count": len(cancelled_ids),
                      "cancelled": money(canc), "refunds": money(refunds), "net": money(net)}}

    gc = cfg.get("ga4")
    if gc and gc.get("id"):
        g = defaultdict(lambda: [0, ZERO])
        noid, blank = [0, ZERO], []
        for i, r in enumerate(rows(gc, "id", "value", "date", "count"), 1):
            if not in_period(r, gc, "ga4"):
                continue
            k, label = norm(r[gc["id"]]), r[gc["id"]].strip().lower()
            v = num(r[gc["value"]], dec(gc), f"ga4 row {i}")
            totals = ("grand total", "total", "totals", "toplam", "genel toplam", "gesamtsumme", "total général", "total general")
            if label in totals or not label and any(str(x or "").strip().lower() in totals for x in r.values()):
                continue
            n = int(num(r[gc["count"]], dec(gc), f"ga4 row {i}")) if gc.get("count") else 1
            if not label:
                blank.append((n, v))
                continue
            tgt = noid if k in ("", "(not set)", "(other)") else g[k]
            tgt[0] += n
            tgt[1] += v
        # GA4 explorations put the total in a row without an ID and without a label.
        listed = sum(v for _, v in g.values()) + noid[1]
        for n, v in blank:
            if len(blank) == 1 and len(g) > 1 and abs(v - listed) <= max(CENT, abs(listed) / 1000):
                warn.append(f"ga4: a row without an ID equals the sum of all other rows ({money(v)}). It was read as the total row and left out")
                continue
            if len(blank) == 1 and len(g) > 1 and v > listed / 2:
                warn.append(f"ga4: one row without an ID holds {money(v)}, next to {money(listed)} in all other rows. If it is the total row, delete it and run again")
            noid[0] += n
            noid[1] += v
        miss = [k for k in orders if k not in g]
        extra = [k for k in g if k not in orders]
        both = [k for k in orders if k in g]
        dup = val = ZERO
        dups, vals, ratios = [], [], []
        for k in both:
            n, tv = g[k]
            one = tv / n if n else tv
            if n > 1:
                dups.append(k)
                dup += tv - one
            if abs(one - orders[k][0]) >= CENT:
                vals.append(k)
                val += one - orders[k][0]
                if orders[k][0]:
                    ratios.append(one / orders[k][0])
        gtotal = sum(v for _, v in g.values()) + noid[1]
        steps = [("Order revenue, gross", len(orders), gross),
                 ("Orders missing in GA4", len(miss), -sum(orders[k][0] for k in miss)),
                 ("Repeated transaction IDs in GA4", len(dups), dup),
                 ("Different value for the same order", len(vals), val),
                 ("IDs only in GA4", len(extra), sum((g[k][1] for k in extra), ZERO)),
                 ("GA4 rows without an ID", noid[0], noid[1])]
        out["ga4"] = {"revenue_in_file": money(gtotal), "unique_ids": len(g),
                      "bridge": [{"step": a, "orders": b, "amount": money(c)} for a, b, c in steps],
                      "bridge_difference": money(sum(c for *_, c in steps) - gtotal),
                      "missing_of_which_cancelled": len(cancelled_ids & set(miss)),
                      "order_tracking_rate_percent": round(100 * len(both) / len(orders), 1),
                      "examples": {"missing": miss[:10], "repeated": dups[:10], "only_in_ga4": extra[:10], "value": vals[:10]}}
        # Where the missing orders cluster. The worst groups come first.
        split = {}
        for c in dict.fromkeys(x for s in seg.values() for x in s):
            t = defaultdict(lambda: [0, 0])
            for k in orders:
                t[seg[k][c]][0] += 1
                t[seg[k][c]][1] += k not in g
            split[c] = [{"value": v, "orders": n, "missing": m, "missing_percent": round(100 * m / n, 1)}
                        for v, (n, m) in sorted(t.items(), key=lambda x: -x[1][1]) if m][:8]
        out["ga4"]["missing_by"] = split
        if len(ratios) >= 5:
            ratios.sort()
            mid = ratios[len(ratios) // 2]
            near = sum(abs(x - mid) < Decimal("0.005") for x in ratios) / len(ratios)
            if near >= 0.8:
                out["ga4"]["value_pattern"] = f"GA4 value is about {float(mid):.3f}x the order value in {near:.0%} of differing orders"
        if not both:
            warn.append("ga4: no ID matches any order. The ID formats probably differ, so do not read this as 100% loss")
        if extra and (start or end):
            warn.append("ga4: IDs only in GA4 may be orders just outside the period")
    elif gc:
        t = gc.get("totals", {}).get("value")
        t = Decimal(str(t)) if t is not None else sum(num(r[gc["value"]], dec(gc), "ga4") for r in rows(gc, "value", "date")
                                                      if in_period(r, gc, "ga4"))
        out["ga4"] = {"revenue": money(t), "difference_to_gross": money(t - gross),
                      "note": "No transaction IDs, so the difference cannot be split into causes"}

    plats, spend_all = [], ZERO
    for p in cfg.get("platforms", []):
        tot = {}
        if p.get("file"):
            rs = [r for r in rows(p, "value", "conversions", "spend", "date") if in_period(r, p, p["name"])]
            firsts = [next(iter(r.values()), "").strip().lower() for r in rs]
            keep = [r for r, f in zip(rs, firsts) if not re.match(r"^(grand )?totals?\b|^(genel )?toplam", f)]
            if len(keep) < len(rs):
                warn.append(f"{p['name']}: {len(rs) - len(keep)} total row(s) ignored")
            for k in ("value", "conversions", "spend"):
                if p.get(k):
                    tot[k] = sum((num(r[p[k]], dec(p), f"{p['name']} {k}") for r in keep), ZERO)
        else:
            tot = {k: Decimal(str(v)) for k, v in p.get("totals", {}).items()}
        e = {"name": p["name"], "window": p.get("window", "unknown"), "date_basis": p.get("date_basis", "unknown")}
        if "value" in tot:
            e["claimed_revenue"] = money(tot["value"])
            e["claimed_share_of_gross_percent"] = round(float(100 * tot["value"] / gross), 1) if gross else None
        if "conversions" in tot:
            e["claimed_conversions"] = float(tot["conversions"])
            if tot["conversions"] > len(orders):
                warn.append(f"{p['name']}: claims more purchases than there are orders. Check duplicates and the purchase event")
        if "spend" in tot:
            e["spend"] = money(tot["spend"])
            spend_all += tot["spend"]
            if tot["spend"] and "value" in tot:
                e["platform_roas"] = round(float(tot["value"] / tot["spend"]), 2)
        if e["window"] == "unknown":
            warn.append(f"{p['name']}: attribution window unknown")
        plats.append(e)
    if plats:
        claims = sum(Decimal(str(e.get("claimed_revenue", 0))) for e in plats)
        out["platforms"] = plats
        out["claims_check"] = {"all_claims": money(claims), "percent_of_gross": round(float(100 * claims / gross), 1) if gross else None,
                               "minimum_overclaim": money(max(ZERO, claims - gross)),
                               "note": "Claims overlap. Above 100% proves overlap or over-claiming; below 100% does not rule it out."}
        if spend_all:
            out["mer"] = {"spend": money(spend_all), "on_gross": round(float(gross / spend_all), 2), "on_net": round(float(net / spend_all), 2)}
    out["warnings"] = warn
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: reconcile.py config.json")
    try:
        main(sys.argv[1])
    except (Bad, KeyError, ValueError, OSError) as e:
        sys.exit(f"Error: {type(e).__name__ + ' ' if isinstance(e, KeyError) else ''}{e}")
