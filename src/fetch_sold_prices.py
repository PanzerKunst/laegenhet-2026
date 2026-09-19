# -*- coding: utf-8 -*-
"""Fetches final prices for the fine pools into raw/slutpriser.json.

Pages are fetched in date order, newest first, and the fetch stops when the
page's oldest row has fallen outside the window -- not after a predetermined
number of pages. That is the same principle Task.md sets for the time window:
the rule belongs in the code, not applied by hand when the material is
collected.

The window is six months by default. Pools that do not reach far enough may be
widened individually with --vidga, and that is cheap precisely because they
are thin: Sodra Bergshamra covers 272 days on a single page, while
Katarina/Sofia needs twenty-three pages for six months.

Run directly:
    python fetch_sold_prices.py                  six months for all fine pools
    python fetch_sold_prices.py --vidga 12 tule  widen named pools to 12 months
"""
import os, sys, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, pools, normalise as N

# The fetch's own clock. Here today() is the right anchor and not the
# material's data horizon as in valuation.py: the question being asked is how
# deep the paging needs to go right now, and that is settled with the network
# open.
IDAG = datetime.date.today()
UT = os.path.join(booli.RAW, "slutpriser.json")
SIDSTORLEK = 35
MAX_PAGES = 40          # a stop so that a malformed query cannot run away


def manader(iso):
    y, m, _ = [int(x) for x in iso.split("-")]
    return (IDAG.year - y) * 12 + (IDAG.month - m)


def las():
    if os.path.exists(UT):
        return json.load(open(UT, encoding="utf-8"))
    return {}


def skriv(d):
    json.dump(d, open(UT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def fetch_pool(key, name, aid, fonster):
    """Sidor tills aldsta raden passerat fonstret. Returnerar normaliserade rader."""
    rows, pages = {}, 0
    for page in range(MAX_PAGES):
        html = booli.fetch(pools.url(aid, page=page + 1),
                           "slut/%s_p%d.html" % (key, page))
        pages += 1
        nya = [N.row(r) for r in booli.props(html)]
        nya = [r for r in nya if r]
        if not nya:
            break
        for r in nya:
            rows[(r["adress"], r["datum"], r["pris"])] = r
        aldst = min(r["datum"] for r in nya)
        if manader(aldst) > fonster:
            break
    ut = sorted(rows.values(), key=lambda r: r["datum"], reverse=True)
    return ut, pages


def main(argv):
    fonster, bara = 6, None
    if "--vidga" in argv:
        i = argv.index("--vidga")
        fonster = int(argv[i + 1])
        bara = argv[i + 2:] or None

    data = las()
    for key, (name, aid) in pools.FINE.items():
        if bara and key not in bara:
            continue
        if not bara and key in data and data[key]["fonster"] >= fonster:
            continue
        rows, pages = fetch_pool(key, name, aid, fonster)
        inom = [r for r in rows if manader(r["datum"]) <= fonster]
        data[key] = dict(namn=name, id=aid, fonster=fonster, sidor=pages,
                            rader=rows)
        skriv(data)
        print("  %-22s %2d sidor  %4d rader varav %3d inom %d man  (aldst %s)"
              % (name[:22], pages, len(rows), len(inom), fonster,
                 rows[-1]["datum"] if rows else "-"))

    print()
    tot = sum(len(v["rader"]) for v in data.values())
    print("%d pooler, %d rader totalt" % (len(data), tot))


if __name__ == "__main__":
    main(sys.argv[1:])
