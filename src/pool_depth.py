# -*- coding: utf-8 -*-
"""Sounding depth per submarket: how many pages cover the six-month window?

Fetches the first page for each pool and reads off how far back in time 35
rows reach. From there it is possible to work out how deep the whole fetch
needs to go, without fetching it first. The point is to know what the bill
will be before it is run up.

Run directly:  python pool_depth.py
"""
import os, sys, json, datetime, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, pools

# The fetch's own clock. Here today() is the right anchor and not the
# material's data horizon as in valuation.py: the question being asked is how
# deep the paging needs to go right now, and that is settled with the network
# open.
TODAY = datetime.date.today()
WINDOW_MONTHS = 6
OUT_FILE = os.path.join(booli.RAW, "pooldjup.json")


def parse_date(s):
    try:
        return datetime.date(*[int(x) for x in s.split("-")])
    except Exception:
        return None


def months_ago(d):
    return (TODAY.year - d.year) * 12 + (TODAY.month - d.month)


def probe(key, name, aid):
    html = booli.fetch(pools.url(aid), "slut/%s_p0.html" % key)
    rows = booli.props(html)
    date_of = sorted([d for d in (parse_date(r.get("datum") or "") for r in rows) if d])
    if not date_of:
        return dict(namn=name, id=aid, n=len(rows), dagar=None, sidor=None,
                    inom=0, aldst=None)
    spann = (date_of[-1] - date_of[0]).days or 1
    inom = sum(1 for d in date_of if months_ago(d) <= WINDOW_MONTHS)
    # 35 rader tacker `spann` dagar -> sa manga sidor behovs for ~182 dagar
    pages = max(1, math.ceil(182.0 / spann)) if spann else 1
    return dict(namn=name, id=aid, n=len(rows), dagar=spann, sidor=pages,
                inom=inom, aldst=date_of[0].isoformat(), nyast=date_of[-1].isoformat())


def main():
    res = {}
    if os.path.exists(OUT_FILE):
        res = json.load(open(OUT_FILE, encoding="utf-8"))
    for level, d in (("grov", pools.COARSE), ("fin", pools.FINE)):
        for key, (name, aid) in d.items():
            if key in res:
                continue
            res[key] = dict(probe(key, name, aid), niva=level)
            print("  %-20s %-24s %2d rader, %3s dagar" % (
                key, name, res[key]["n"], res[key]["dagar"]))
            json.dump(res, open(OUT_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print()
    print("%-22s %-6s %5s %7s %9s %10s  %s" % (
        "pool", "niva", "sid1", "dagar", "est.sidor", "est.rader", "aldsta pa sida 1"))
    tot = 0
    for level in ("grov", "fin"):
        for key, r in sorted(res.items(), key=lambda t: -(t[1]["sidor"] or 0)):
            if r["niva"] != level:
                continue
            tot += r["sidor"] or 1
            print("%-22s %-6s %5d %7s %9s %10s  %s" % (
                r["namn"][:22], level, r["n"], r["dagar"], r["sidor"],
                (r["sidor"] or 1) * 35, r["aldst"]))
    print()
    print("total pages to fetch: %d  (~%d min at %.0f s/page)"
          % (tot, round(tot * booli.PAUSE / 60.0), booli.PAUSE))


if __name__ == "__main__":
    main()
