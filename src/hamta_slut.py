# -*- coding: utf-8 -*-
"""Hamtar slutpriser for finpoolerna och lagger dem i raw/slutpriser.json.

Sidorna hamtas i datumordning, nyast forst, och hamtningen slutar nar sidans
aldsta rad fallit utanfor fonstret - inte efter ett forutbestamt antal sidor.
Det ar samma princip som Task.md staller pa tidsfonstret: regeln ska ligga i
koden, inte tillampas for hand nar underlaget samlas in.

Fonstret ar sex manader som forval. Pooler som inte racker till far vidgas var
for sig med --vidga, och det ar billigt just for att de ar tunna: Sodra
Bergshamra tacker 272 dagar pa en enda sida, medan Katarina/Sofia behover
tjugotre sidor for sex manader.

Kors direkt:
    python hamta_slut.py                 sex manader for alla finpooler
    python hamta_slut.py --vidga 12 tule vidgar namnda pooler till 12 manader
"""
import os, sys, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, pooler, normalisera as N

# Hamtningens egen klocka. Har ar today() ratt ankare och inte underlagets
# datahorisont som i varde_lgh: fragan som stalls ar hur djupt bladdringen
# behover ga just nu, och den avgors med natverket oppet.
IDAG = datetime.date.today()
UT = os.path.join(booli.RAW, "slutpriser.json")
SIDSTORLEK = 35
TAK_SIDOR = 40          # sparr sa att en felstalld fraga inte kan skena


def manader(iso):
    y, m, _ = [int(x) for x in iso.split("-")]
    return (IDAG.year - y) * 12 + (IDAG.month - m)


def las():
    if os.path.exists(UT):
        return json.load(open(UT, encoding="utf-8"))
    return {}


def skriv(d):
    json.dump(d, open(UT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def hamta_pool(nyckel, namn, aid, fonster):
    """Sidor tills aldsta raden passerat fonstret. Returnerar normaliserade rader."""
    rader, sidor = {}, 0
    for sida in range(TAK_SIDOR):
        html = booli.hamta(pooler.url(aid, sida=sida + 1),
                           "slut/%s_p%d.html" % (nyckel, sida))
        sidor += 1
        nya = [N.rad(r) for r in booli.props(html)]
        nya = [r for r in nya if r]
        if not nya:
            break
        for r in nya:
            rader[(r["adress"], r["datum"], r["pris"])] = r
        aldst = min(r["datum"] for r in nya)
        if manader(aldst) > fonster:
            break
    ut = sorted(rader.values(), key=lambda r: r["datum"], reverse=True)
    return ut, sidor


def main(argv):
    fonster, bara = 6, None
    if "--vidga" in argv:
        i = argv.index("--vidga")
        fonster = int(argv[i + 1])
        bara = argv[i + 2:] or None

    data = las()
    for nyckel, (namn, aid) in pooler.FIN.items():
        if bara and nyckel not in bara:
            continue
        if not bara and nyckel in data and data[nyckel]["fonster"] >= fonster:
            continue
        rader, sidor = hamta_pool(nyckel, namn, aid, fonster)
        inom = [r for r in rader if manader(r["datum"]) <= fonster]
        data[nyckel] = dict(namn=namn, id=aid, fonster=fonster, sidor=sidor,
                            rader=rader)
        skriv(data)
        print("  %-22s %2d sidor  %4d rader varav %3d inom %d man  (aldst %s)"
              % (namn[:22], sidor, len(rader), len(inom), fonster,
                 rader[-1]["datum"] if rader else "-"))

    print()
    tot = sum(len(v["rader"]) for v in data.values())
    print("%d pooler, %d rader totalt" % (len(data), tot))


if __name__ == "__main__":
    main(sys.argv[1:])
