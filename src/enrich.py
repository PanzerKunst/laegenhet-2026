# -*- coding: utf-8 -*-
"""Hamtar de falt som soklistan inte ger for jamforelseobjekten.

Boolis soktraffar bar boarea, rum, vaning och slutpris. Avgift, driftkostnad,
byggar och utgangspris finns bara pa annonssidan, en hamtning per objekt. Det
ar darfor urvalet kapas till varde_lgh.CAP innan berikningen: utan tak ska 806
sidor hamtas, med tak drygt 240, och backtestet ar i praktiken lika bra.

Resultatet laggs i raw/berikning.json med Boolis url som nyckel. Korningen ar
atertagbar - redan hamtade objekt hoppas over - sa den gar att avbryta och
aterstarta utan att nagot arbete gar forlorat.

Kors direkt:  python berika.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, sold, valuation as V

UT = os.path.join(booli.RAW, "berikning.json")


def selection():
    """Unika annonser bland de jamforelseobjekt modellen faktiskt anvander."""
    pd = V.read_pools()
    urls = {}
    for slug in V.SUBJECTS:
        rows, _lo, _med, _hi, _meta = V.value_of(slug, pd)
        for r in rows:
            if r.get("url"):
                urls.setdefault(r["url"], r["adress"])
    return urls


def las():
    if os.path.exists(UT):
        with open(UT, encoding="utf-8") as f:
            return json.load(f)
    return {}


def skriv(d):
    with open(UT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True)


def main():
    urls = selection()
    klart = las()
    kvar = [u for u in urls if u not in klart]
    print("%d jamforelseobjekt, %d redan hamtade, %d kvar (~%d min)"
          % (len(urls), len(urls) - len(kvar), len(kvar),
             round(len(kvar) * booli.PAUSE / 60)))
    for i, u in enumerate(kvar, 1):
        fil = "jmf/%s.html" % u.strip("/").replace("/", "_")
        try:
            html = booli.fetch("https://www.booli.se" + u, fil)
            f = sold.from_html(html)
        except Exception as e:
            print("   MISS %s (%s)" % (u, type(e).__name__))
            continue
        if not f:
            print("   TOM  %s" % u)
            f = {}
        klart[u] = dict(avgift=f.get("avgift"), drift=f.get("drift"),
                        byggar=f.get("byggar"), utgangspris=f.get("utgangspris"),
                        boarea=f.get("boarea"), amenities=f.get("amenities") or [])
        skriv(klart)
        if i % 10 == 0 or i == len(kvar):
            har = sum(1 for v in klart.values() if v.get("avgift"))
            print("   %d/%d  (avgift pa %d, byggar pa %d)"
                  % (i, len(kvar), har,
                     sum(1 for v in klart.values() if v.get("byggar"))))
    print("klart: %d objekt berikade" % len(klart))


if __name__ == "__main__":
    main()
