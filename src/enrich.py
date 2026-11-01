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

When Booli blocks the scripts the pages left over are saved by hand instead
(the skill, "Nar Booli blockerar skripten"). The run then ends by listing them
per object with exact url, address and cache file, and --missing prints that
list without fetching anything. Before 2026-11-01 the list was put together
ad hoc each time.

Run directly:  python enrich.py [--missing]
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, sold, valuation as V
from facts import ALL

OUT_FILE = os.path.join(booli.RAW, "berikning.json")


def per_subject():
    """{slug: [(url, adress), ...]} for the comparables the model actually uses."""
    pd = V.read_pools()
    ut = {}
    for slug in V.SUBJECTS:
        rows, _lo, _med, _hi, _meta = V.value_of(slug, pd)
        ut[slug] = [(r["url"], r["adress"]) for r in rows if r.get("url")]
    return ut


def selection(subjects):
    """Unika annonser bland de jamforelseobjekt modellen faktiskt anvander."""
    urls = {}
    for rows in subjects.values():
        for u, adress in rows:
            urls.setdefault(u, adress)
    return urls


def cache_file(u):
    return "jmf/%s.html" % u.strip("/").replace("/", "_")


def print_missing(subjects, klart):
    """The comparables still without a listing page, per object, active ones first.

    The retired objects are listed too: their pages feed the backtest. A url
    shared by several objects is listed under each, since the count per object
    is what says how much its price rests on unadjusted comparables.
    """
    active = {o["slug"]: o.get("active", True) for o in ALL}
    namn = {o["slug"]: o.get("name", o["slug"]) for o in ALL}
    rest = {s: [(u, a) for u, a in rows if u not in klart] for s, rows in subjects.items()}
    rest = {s: r for s, r in rest.items() if r}
    if not rest:
        print("alla jamforelseobjekt har sin annonssida")
        return
    print("\nSAKNAS (%d sidor) -- spara dem i Chrome, Ctrl+S, \"Webpage, HTML only\":"
          % len({u for r in rest.values() for u, _a in r}))
    for s in sorted(rest, key=lambda s: (not active.get(s, True), s)):
        print("\n%s (%s), %d av %d%s" % (namn.get(s, s), s, len(rest[s]), len(subjects[s]),
                                        "" if active.get(s, True) else ", utgangen"))
        for u, adress in rest[s]:
            print("  https://www.booli.se%s  %s  -> raw/%s" % (u, adress, cache_file(u)))


def read():
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def write(d):
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True)


def main():
    subjects = per_subject()
    urls = selection(subjects)
    klart = read()
    if "--missing" in sys.argv:
        print_missing(subjects, klart)
        return
    kvar = [u for u in urls if u not in klart]
    print("%d jamforelseobjekt, %d redan hamtade, %d kvar (~%d min)"
          % (len(urls), len(urls) - len(kvar), len(kvar),
             round(len(kvar) * booli.PAUSE / 60)))
    for i, u in enumerate(kvar, 1):
        fil = cache_file(u)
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
    if any(u not in klart for u in urls):
        print_missing(subjects, klart)


if __name__ == "__main__":
    main()
