# -*- coding: utf-8 -*-
"""Matdjup per delmarknad: hur manga sidor kravs for att tacka sexmanadersfonstret?

Hamtar forsta sidan for varje pool och laser av hur langt bak i tiden 35 rader
racker. Darifran gar det att rakna ut hur djupt hela hamtningen behover ga, utan
att forst hamta den. Poangen ar att veta vad notan blir innan den dras.

Kors direkt:  python djup.py
"""
import os, sys, json, datetime, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, pools

# Hamtningens egen klocka. Har ar today() ratt ankare och inte underlagets
# datahorisont som i varde_lgh: fragan som stalls ar hur djupt bladdringen
# behover ga just nu, och den avgors med natverket oppet.
IDAG = datetime.date.today()
FONSTER_MAN = 6
UT = os.path.join(booli.RAW, "pooldjup.json")


def dat(s):
    try:
        return datetime.date(*[int(x) for x in s.split("-")])
    except Exception:
        return None


def manader(d):
    return (IDAG.year - d.year) * 12 + (IDAG.month - d.month)


def probe(nyckel, namn, aid):
    html = booli.fetch(pools.url(aid), "slut/%s_p0.html" % nyckel)
    rader = booli.props(html)
    datum = sorted([d for d in (dat(r.get("datum") or "") for r in rader) if d])
    if not datum:
        return dict(namn=namn, id=aid, n=len(rader), dagar=None, sidor=None,
                    inom=0, aldst=None)
    spann = (datum[-1] - datum[0]).days or 1
    inom = sum(1 for d in datum if manader(d) <= FONSTER_MAN)
    # 35 rader tacker `spann` dagar -> sa manga sidor behovs for ~182 dagar
    sidor = max(1, math.ceil(182.0 / spann)) if spann else 1
    return dict(namn=namn, id=aid, n=len(rader), dagar=spann, sidor=sidor,
                inom=inom, aldst=datum[0].isoformat(), nyast=datum[-1].isoformat())


def main():
    res = {}
    if os.path.exists(UT):
        res = json.load(open(UT, encoding="utf-8"))
    for niva, d in (("grov", pools.COARSE), ("fin", pools.FINE)):
        for nyckel, (namn, aid) in d.items():
            if nyckel in res:
                continue
            res[nyckel] = dict(probe(nyckel, namn, aid), niva=niva)
            print("  %-20s %-24s %2d rader, %3s dagar" % (
                nyckel, namn, res[nyckel]["n"], res[nyckel]["dagar"]))
            json.dump(res, open(UT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print()
    print("%-22s %-6s %5s %7s %9s %10s  %s" % (
        "pool", "niva", "sid1", "dagar", "est.sidor", "est.rader", "aldsta pa sida 1"))
    tot = 0
    for niva in ("grov", "fin"):
        for nyckel, r in sorted(res.items(), key=lambda t: -(t[1]["sidor"] or 0)):
            if r["niva"] != niva:
                continue
            tot += r["sidor"] or 1
            print("%-22s %-6s %5d %7s %9s %10s  %s" % (
                r["namn"][:22], niva, r["n"], r["dagar"], r["sidor"],
                (r["sidor"] or 1) * 35, r["aldst"]))
    print()
    print("summa sidor att hamta: %d  (~%d min vid %.0f s/sida)"
          % (tot, round(tot * booli.PAUSE / 60.0), booli.PAUSE))


if __name__ == "__main__":
    main()
