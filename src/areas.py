# -*- coding: utf-8 -*-
"""Resolves Booli's area ids for each object from its own listing page.

Booli reports the whole hierarchy on the listing page, but as a flat list in
which district, parish, informal neighbourhood names, street and postcode sit
jumbled together. This module fetches that list per object and saves it, so
the choice of level can be made against actual ids instead of against guesses.

Run directly:  python areas.py
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli
from facts import ACTIVE as OBJECTS     # a departed object is never fetched again

OUT_FILE = os.path.join(booli.RAW, "omraden.json")

# Ids that are never a submarket: country, region, county, municipality
# cluster and statistical codes. Filtered out so the list is readable.
TOO_BROAD = {"Sverige", "Stockholms län", "Storstockholm", "Stockholms innerstad",
             "Innanför tullarna", "Stockholm", "SE3"}
_CODE = re.compile(r"^[0-9]{3,}$|^[0-9A-Z]{6,}$")


def interesting(par):
    """Rensar bort rikstackande niva, postnummer och interna koder."""
    return [(n, i) for n, i in par if n not in TOO_BROAD and not _CODE.match(n)]


def main():
    ut = {}
    if os.path.exists(OUT_FILE):
        ut = json.load(open(OUT_FILE, encoding="utf-8"))
    for o in OBJECTS:
        if o["slug"] in ut:
            continue
        if not o.get("url_booli"):
            # A flat on request known only from its agency: Booli has no
            # page to read an area hierarchy off. Its pools are chosen by hand.
            print("  %-24s inte på Booli - inga områden att läsa" % o["slug"])
            continue
        html = booli.fetch(o["url_booli"], "obj/%s.html" % o["slug"])
        ut[o["slug"]] = booli.areas(html)
        print("  %-24s %d omraden" % (o["slug"], len(ut[o["slug"]])))
        json.dump(ut, open(OUT_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print()
    for o in OBJECTS:
        if o["slug"] not in ut:
            continue
        rows = interesting(ut[o["slug"]])
        print("%-24s %s" % (o["slug"],
                            "  |  ".join("%s (%s)" % (n, i) for n, i in rows)))


if __name__ == "__main__":
    main()
