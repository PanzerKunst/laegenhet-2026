# -*- coding: utf-8 -*-
"""Loser ut Boolis omrades-id for varje objekt ur objektets egen annonssida.

Booli redovisar hela hierarkin pa annonssidan, men som en platt lista dar
stadsdel, forsamling, informella kvartersnamn, gata och postnummer ligger om
vartannat. Den har modulen hamtar listan per objekt och sparar den, sa att
nivavalet kan goras mot faktiska id:n i stallet for mot gissningar.

Kors direkt:  python omraden.py
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli
from data_objekt import ALLA as OBJEKT

UT = os.path.join(booli.RAW, "omraden.json")

# Id:n som aldrig ar en delmarknad: rike, region, lan, kommunklump och
# statistiska koder. Filtreras bort sa att listan blir lasbar.
FOR_STORT = {"Sverige", "Stockholms län", "Storstockholm", "Stockholms innerstad",
             "Innanför tullarna", "Stockholm", "SE3"}
_KOD = re.compile(r"^[0-9]{3,}$|^[0-9A-Z]{6,}$")


def intressanta(par):
    """Rensar bort rikstackande niva, postnummer och interna koder."""
    return [(n, i) for n, i in par if n not in FOR_STORT and not _KOD.match(n)]


def main():
    ut = {}
    if os.path.exists(UT):
        ut = json.load(open(UT, encoding="utf-8"))
    for o in OBJEKT:
        if o["slug"] in ut:
            continue
        html = booli.hamta(o["url_booli"], "obj/%s.html" % o["slug"])
        ut[o["slug"]] = booli.areas(html)
        print("  %-24s %d omraden" % (o["slug"], len(ut[o["slug"]])))
        json.dump(ut, open(UT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print()
    for o in OBJEKT:
        rader = intressanta(ut[o["slug"]])
        print("%-24s %s" % (o["slug"],
                            "  |  ".join("%s (%s)" % (n, i) for n, i in rader)))


if __name__ == "__main__":
    main()
