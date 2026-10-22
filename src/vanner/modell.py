# -*- coding: utf-8 -*-
"""Huvudprojektets vardering, applicerad pa en bostad utanfor listan.

Ingenting i modellen skrivs om har. valuation.value_of() ar samma funktion som
huvudrapporten anropar, med samma stegar, samma tak, samma samma-hus-regel och
samma foreningsterm. Det enda som skiljer ar vad den far att rakna pa:

  - poolen ar Groendal, hamtad till vanner/raw/ och inte till huvudmaterialet;
  - datahorisonten ar den poolens egen senaste affar, av samma skal som i
    valuation.data_horizon -- fonstret ankras mot underlaget, aldrig klockan;
  - k_boa skattas pa Groendals egna rader, som de pooler pool_regression lagger
    i OWN: Soderorts bestand och prisniva ar inte innerstadens, och att lana
    innerstadens lutning hit vore att pasta att en kvadratmeter ar lika mycket
    vard har.

Konstanter som beskriver marknaden och inte kvarteret -- vaningsavdrag, epoker,
utrustning, trend, avgifts- och foreningskapitalisering, foreningstermens
referensmedian -- lases ur huvudmaterialet som de ar. Groendals trettio-fyrtio
rader skulle inte bara dem, och huvudmaterialets skattningar ar de som
backtestet har provat.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import valuation as V
import association as FO
import pool_regression as R
import sold
import normalise as N
import objekt as O

POOLFIL = os.path.join(HERE, "raw", "slutpriser.json")
BERIKNING = os.path.join(HERE, "raw", "berikning.json")
ANNONS = os.path.join(HERE, "raw", "obj", "%s.html" % O.SLUG)


def las_pooler():
    with open(POOLFIL, encoding="utf-8") as f:
        pd = json.load(f)
    ber = {}
    if os.path.exists(BERIKNING):
        with open(BERIKNING, encoding="utf-8") as f:
            ber = json.load(f)
    for v in pd.values():
        v["rader"] = [dict(r, avgift=ber.get(r.get("url") or "", {}).get("avgift"),
                           byggar=ber.get(r.get("url") or "", {}).get("byggar"),
                           amenities=ber.get(r.get("url") or "", {}).get("amenities"))
                      for r in v["rader"]]
    return pd


def annons():
    with open(ANNONS, encoding="utf-8", errors="replace") as f:
        return sold.from_html(f.read(), O.SLUG) or {}


def subjekt():
    """Samma form som valuation._subjects() bygger for facts.ALL."""
    o, f = O.OBJECTS, annons()
    van, plan = N.floor(o["floor"])
    return dict(slug=O.SLUG, name=o["name"], boa=float(o["living_area"]),
                build_year=f.get("byggar") or int(o["build_year"]),
                rooms=float(o["rooms"]), fee=float(o["fee"]),
                floor=van if van is not None else f.get("vaning"),
                plan=plan or f.get("vaningar"),
                pool=O.FIN, grov=O.GROV, amenities=f.get("amenities") or [],
                sald=f.get("sald", False), slutpris=f.get("slutpris"),
                asking_price=f.get("utgangspris") or o["asking_price"])


def forening_avdrag():
    """association.deduction() for bostaden, mot huvudmaterialets referensmedian.

    Referensen raknas forst, over facts.ALL, och forst darefter laggs bostaden
    in i modulens uppslag -- annars skulle den flytta medianen den mats mot.
    """
    FO.reference()
    FO._objects()[O.SLUG] = O.OBJECTS
    FO.MAINTENANCE[O.SLUG] = O.UNDERHALL
    return FO.deduction(O.SLUG)


_k = {}


def regression(pd):
    if "r" not in _k:
        _k["r"] = R.regression([O.FIN], pd)
    return _k["r"]


def forbered(pd):
    V.SUBJECTS[O.SLUG] = subjekt()
    V.HORIZON = V.data_horizon(pd)
    V._ASSOCIATION[O.SLUG] = forening_avdrag()


def varde(pd=None):
    pd = pd if pd is not None else las_pooler()
    forbered(pd)
    return V.value_of(O.SLUG, pd, k_boa=regression(pd)["k_boa"])


def valda_rader(pd):
    """Jamforelseobjekten modellen valjer -- det enrich-steget hamtar."""
    forbered(pd)
    rows = V.value_of(O.SLUG, pd, k_boa=regression(pd)["k_boa"])[0]
    hus = V.same_building(V.SUBJECTS[O.SLUG], pd[O.FIN]["rader"])
    return rows + hus


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pd = las_pooler()
    rows, lo, med, hi, meta = varde(pd)
    r = regression(pd)
    print("horisont %s  k_boa %.0f (n=%d, R2=%.3f)" % (V.HORIZON, r["k_boa"], r["n"], r["r2"]))
    print("n=%d fonster %d band %.2f  P25 %s  median %s  P75 %s"
          % (meta["n"], meta["window"], meta["band"], V.sek(lo), V.sek(med), V.sek(hi)))
    print("forening", meta["forening"])
    for x in rows:
        print("  %-28s %s %6.1f %s -> %s  byggar %s avg %s" % (x["adress"][:28], x["datum"], x["boa"],
              V.sek(x["pris"]), V.sek(x["just"]), x.get("byggar"), x.get("avgift")))
    print("samma hus:", [(h["adress"], h["datum"], h["pris"]) for h in meta["hus"]])
