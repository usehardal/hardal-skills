#!/usr/bin/env python3
"""Connect web shop orders to players and their install source. Prints totals, never player IDs. Standard library only."""
import argparse, csv, io, json, re, sys
from collections import defaultdict
from datetime import datetime, timezone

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


def parse_time(text, fmt):
    text = clean(text)
    if not text:
        return None
    try:
        if fmt:
            d = datetime.strptime(text, fmt)
        elif re.fullmatch(r"\d{10}|\d{13}", text):
            d = datetime.fromtimestamp(int(text[:10]), timezone.utc)
        else:
            d = datetime.fromisoformat(re.sub(r" ?([+-]\d\d):?(\d\d)$", r"\1:\2", re.sub(r" ?(UTC|Z)$", "+00:00", text)))
    except ValueError:
        return None
    return d.astimezone(timezone.utc).replace(tzinfo=None) if d.tzinfo else d


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("orders", help="web shop orders; refunds as negative values")
    ap.add_argument("players", help="one row per player with install source")
    ap.add_argument("--order-player", required=True)
    ap.add_argument("--order-value", required=True)
    ap.add_argument("--order-time", required=True)
    ap.add_argument("--player-id", required=True)
    ap.add_argument("--source", required=True, help="media source or campaign of the install")
    ap.add_argument("--install-time")
    ap.add_argument("--first-app-purchase", help="date of the first in-app purchase, empty if none")
    ap.add_argument("--app-revenue", help="in-app revenue per player for the same period")
    ap.add_argument("--date-format")
    ap.add_argument("--decimal", choices=[".", ","], default=".")
    ap.add_argument("--delimiter")
    a = ap.parse_args()
    oh, orders = read_table(a.orders, a.delimiter)
    ph, players = read_table(a.players, a.delimiter)
    need(oh, [a.order_player, a.order_value, a.order_time], a.orders)
    need(ph, [a.player_id, a.source, a.install_time, a.first_app_purchase, a.app_revenue], a.players)
    warnings, base, loose, repeated = [], {}, {}, 0
    for r in players:
        k = clean(r[a.player_id])
        if not k:
            continue
        repeated += k in base
        base.setdefault(k, r)
        loose.setdefault(k.lower(), []).append(k)
    if repeated:
        warnings.append(f"{repeated} player rows repeat an ID. The first row was used, so the source may be wrong for players who installed again")
    val = numbers(orders, a.order_value, a.decimal)
    app = defaultdict(float)
    if a.app_revenue:
        done = set()
        for r, v in zip(players, numbers(players, a.app_revenue, a.decimal)):
            k = clean(r[a.player_id])
            if k and k not in done:
                done.add(k)
                app[clean(r[a.source]) or "(empty)"] += v or 0
    total = matched = noid = unknown = fixable = 0.0
    counts = {"orders": 0, "matched": 0, "without_player_id": 0, "unknown_player_id": 0}
    src, before, first, seen, bad = defaultdict(lambda: [0.0, set()]), 0, defaultdict(float), set(), 0
    age = {"first 7 days": 0.0, "day 8 to 30": 0.0, "after day 30": 0.0}
    for r, v in zip(orders, val):
        if not v:
            continue
        counts["orders"] += v > 0
        total += v
        k = clean(r[a.order_player])
        if not k:
            noid += v
            counts["without_player_id"] += v > 0
            continue
        if k not in base:
            unknown += v
            counts["unknown_player_id"] += v > 0
            if len(loose.get(k.lower(), [])) == 1:
                fixable += v
            continue
        p = base[k]
        matched += v
        counts["matched"] += v > 0
        s = src[clean(p[a.source]) or "(empty)"]
        s[0] += v
        s[1].add(k)
        t = parse_time(r[a.order_time], a.date_format)
        bad += t is None
        if a.install_time and t:
            i = parse_time(p[a.install_time], a.date_format)
            if i:
                d = (t - i).total_seconds() / 86400
                before += d < 0
                age["first 7 days" if d < 7 else "day 8 to 30" if d < 30 else "after day 30"] += v
        if a.first_app_purchase and t:
            raw = clean(p[a.first_app_purchase])
            f = parse_time(raw, a.date_format)
            if raw and not f:
                bad += 1
            else:
                first["bought in the app before" if f and f <= t else "web shop first"] += v
    if not counts["orders"]:
        raise ValueError("no orders with a positive value")
    if bad:
        warnings.append(f"{bad} dates could not be read. Set --date-format")
    if fixable:
        warnings.append(f"{round(fixable, 2)} of unknown revenue would match if upper and lower case were ignored. IDs are changed on the way")
    if before:
        warnings.append(f"{before} orders are older than the install. The player installed again or the install date is a re-install")
    if pct(counts["matched"], counts["orders"]) < 80:
        warnings.append("Fewer than 80% of orders match a player. Fix the ID before using the split by source")
    table = []
    for name in sorted(set(src) | set(app), key=lambda n: -src[n][0] if n in src else 0):
        v, who = src[name] if name in src else (0.0, set())
        row = {"source": name, "web_shop_revenue": round(v, 2), "web_shop_buyers": len(who)}
        if a.app_revenue:
            row["in_app_revenue"] = round(app[name], 2)
            row["web_shop_added_pct"] = pct(v, app[name])
        table.append(row)
    out = {"orders": counts, "matched_orders_pct": pct(counts["matched"], counts["orders"]),
           "revenue": {"total": round(total, 2), "matched": round(matched, 2), "without_player_id": round(noid, 2), "unknown_player_id": round(unknown, 2)},
           "by_install_source": table[:25]}
    if a.install_time:
        out["revenue_by_player_age"] = {k: round(v, 2) for k, v in age.items()}
    if a.first_app_purchase:
        out["revenue_by_history"] = {k: round(v, 2) for k, v in first.items()}
        warnings.append("Revenue from players who already paid in the app may have moved from the app to the web. It is not automatically extra revenue")
    out["warnings"] = warnings
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(f"Error: {e}")
