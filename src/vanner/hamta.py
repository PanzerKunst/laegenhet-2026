# -*- coding: utf-8 -*-
"""Hamtar jamforelsematerialet for en enskild bostad utanfor den sparade listan.

Uppdraget ar en analys at nagon annan an uppdragsgivarna, av en bostad som inte
star i deras lista pa Booli. Den far darfor inte ga in i facts.ALL eller i
raw/slutpriser.json: vakten stoppar huvudbygget nar urvalet glider ifran listan,
och en ny pool i huvudmaterialet skulle flytta de konstanter method_figures
skattar over hela materialet -- huvudrapportens tal skulle andras av en bostad
den aldrig redovisar.

Allt som hamtas har hamnar i vanner/raw/. Samma hamtare, samma paus och samma
cache utan utgangstid som huvudprojektet: booli.RAW pekas om medan skriptet kor.

Kor direkt:  python vanner/hamta.py
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.stdout.reconfigure(encoding="utf-8")

import booli, sold, fetch_sold_prices as F
import valuation as V
import objekt as O

booli.RAW = os.path.join(HERE, "raw")
POOLFIL = os.path.join(booli.RAW, "slutpriser.json")
BERIKNING = os.path.join(booli.RAW, "berikning.json")


def las(p):
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def skriv(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True)


def main():
    o = O.OBJECTS
    booli.fetch(o["url_booli"], "obj/%s.html" % o["slug"])

    # Hela stegen hamtas pa en gang: urvalet far vidga tiden till
    # WINDOW_LADDER[-1], och en pool som inte hamtats sa langt skulle se tunn ut
    # i stallet for att vidgas.
    fonster = V.WINDOW_LADDER[-1]
    data = las(POOLFIL)
    key, (namn, aid) = O.FIN, O.POOL
    if key not in data or data[key]["fonster"] < fonster:
        rows, pages = F.fetch_pool(key, namn, aid, fonster)
        data[key] = dict(namn=namn, id=aid, fonster=fonster, sidor=pages, rader=rows)
        skriv(POOLFIL, data)
    print("%s: %d rader, %d sidor" % (namn, len(data[key]["rader"]), data[key]["sidor"]))

    # Berikning av de jamforelseobjekt modellen faktiskt valjer, samma tak som
    # huvudprojektet (se enrich.py).
    import modell
    rows = modell.valda_rader(data)
    ber = las(BERIKNING)
    for r in rows:
        u = r.get("url")
        if not u or u in ber:
            continue
        html = booli.fetch("https://www.booli.se" + u,
                           "jmf/%s.html" % u.strip("/").replace("/", "_"))
        f = sold.from_html(html) or {}
        ber[u] = dict(avgift=f.get("avgift"), drift=f.get("drift"),
                      byggar=f.get("byggar"), utgangspris=f.get("utgangspris"),
                      boarea=f.get("boarea"), amenities=f.get("amenities") or [])
        skriv(BERIKNING, ber)
        print("   berikad %s" % r["adress"])
    print("berikade: %d" % len(ber))


if __name__ == "__main__":
    main()
