# -*- coding: utf-8 -*-
"""Fetches the fields the search listing does not give for the comparables.

Booli's search hits carry living area, rooms, floor and final price. The fee,
the running cost, the build year and the asking price exist only on the
listing page, one fetch per object. That is why the selection is capped at
valuation.CAP before enrichment: without a cap 806 pages must be fetched, with
one a little over 240, and the backtest is in practice just as good.

The result goes into raw/berikning.json keyed by Booli's url. The run is
resumable -- already fetched objects are skipped -- so it can be interrupted
and restarted without losing work.

Run directly:  python enrich.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, sold, valuation as V

OUT_FILE = os.path.join(booli.RAW, "berikning.json")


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


def read():
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def write(d):
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True)


def main():
    urls = selection()
    klart = read()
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
        write(klart)
        if i % 10 == 0 or i == len(kvar):
            har = sum(1 for v in klart.values() if v.get("avgift"))
            print("   %d/%d  (avgift pa %d, byggar pa %d)"
                  % (i, len(kvar), har,
                     sum(1 for v in klart.values() if v.get("byggar"))))
    print("klart: %d objekt berikade" % len(klart))


if __name__ == "__main__":
    main()
