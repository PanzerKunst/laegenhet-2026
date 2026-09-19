# -*- coding: utf-8 -*-
"""Marginalvardet k_boa, skattat ur slutpriserna sjalva.

Poolad regression med gemensam lutning och en konstant per fin pool, precis som
husanalysens varde.regression(). Konstanten later varje kvarter ha sin egen
prisniva - det ar den som bar skillnaden mellan Mariatorget och Sodra Bergshamra
- medan lutningen delas, eftersom en enskild pool sallan bar en egen stabil
skattning.

Innerstaden poolas till en grupp. Pooler vars bestand och prisniva inte ar
jamforbara med innerstadens star utanfor och skattas var for sig; att lana
innerstadens lutning till Bergshamra vore att pasta att en kvadratmeter ar lika
mycket vard dar, vilket den inte ar.

Kors direkt:  python regression_lgh.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.regression import ols, r2
sys.stdout.reconfigure(encoding="utf-8")

import pools

SOURCE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "slutpriser.json")

# Innerstadens fina pooler delar lutning.
INNER_CITY = ["katarina_sofia", "tullgarden", "mariatorget", "zinkensdamm",
             "sabbatsberg", "birkastan", "sibirien", "tule", "city",
             "ovre_ostermalm", "nedre_ostermalm", "nedre_kungsholmen",
             # Tillkomna med den nya annonslistan. Samma bestand och prisniva
             # som ovriga innerstaden, alltsa samma lutning.
             "hornstull", "katarina_mosebacke", "medborgarplatsen",
             "ovre_kungsholmen", "larkstaden", "karlaplan", "nedre_gardet",
             # Tillkommen 2026-09-18 med Hornsbergs Strand 21. Hornsberg ligger
             # innanfor tullarna och pa Kungsholmen, sa gruppen hade anda blivit
             # innerstad via GRUPP nedan - men da utan att poolens egna 133 rader
             # bidrog till skattningen. Att skriva in den har gor placeringen till
             # ett beslut i stallet for ett bifang av vilken annan pool som rakar
             # dela grov niva. Prisnivan ar lagre an ovriga innerstadens, och den
             # skillnaden bars av poolens egen konstant, inte av lutningen.
             "hornsberg",
             # Tillkomna 2026-09-19. Bada ligger innanfor tullarna och skulle na
             # innerstadens lutning via GRUPP anda - sofo genom Sodermalm,
             # ostra_kungsholmen genom Kungsholmen - men da utan att deras egna
             # rader bidrog till skattningen. Samma skal som for hornsberg ovan:
             # placeringen ska vara ett beslut och inte ett bifang.
             "sofo", "ostra_kungsholmen"]
# Utanfor: annan prisniva, egen skattning. Stora Essingen och Ekhagen ligger
# liksom Lilla Essingen och Kvarnholmen utanfor tullarna i prisbildningen, och
# att lana innerstadens lutning dit vore att pasta att en kvadratmeter ar lika
# mycket vard dar.
OWN = ["lilla_essingen", "kvarnholmen", "sodra_bergshamra",
        "stora_essingen", "ekhagen",
        # Tillkommen 2026-09-19 med Nybodaringen 89, urvalets forsta bostad i
        # Soderort. Arstaberg ligger inte bara utanfor tullarna utan utanfor hela
        # det bestand ovriga pooler bar: prisnivan ar ungefar halva innerstadens
        # och husen ar i huvudsak efterkrigstid. Innerstadens lutning hor inte hit.
        "arstaberg"]

# grov pool -> vilken skattning den hamtar k fran
GROUP = {g: ("innerstad" if any(pools.OBJECT_POOL[s][0] in INNER_CITY
                                for s in pools.OBJECT_POOL
                                if pools.OBJECT_POOL[s][1] == g) else g)
         for g in pools.COARSE}


def regression(pooler_nycklar, pooldata=None):
    """Gemensam lutning, en konstant per pool."""
    pd = pooldata if pooldata is not None else json.load(open(SOURCE_FILE, encoding="utf-8"))
    nycklar = [k for k in pooler_nycklar if k in pd]
    X, y = [], []
    for i, k in enumerate(nycklar):
        for r in pd[k]["rader"]:
            d = [0] * len(nycklar)
            d[i] = 1
            X.append(d + [r["boa"]])
            y.append(r["pris"])
    if len(y) < len(nycklar) + 2:
        return None
    b = ols(X, y)
    return dict(n=len(y), pooler=len(nycklar), k_boa=b[-1],
                konst={k: b[i] for i, k in enumerate(nycklar)},
                r2=r2(X, y, b))


_cache = {}


def k_for_group(grov):
    """k_boa for en grov pool."""
    if not _cache:
        pd = json.load(open(SOURCE_FILE, encoding="utf-8"))
        _cache["innerstad"] = regression(INNER_CITY, pd)
        for e in OWN:
            _cache[e] = regression([e], pd)
        _cache["_pd"] = pd
    grupp = GROUP.get(grov, grov)
    if grupp == "innerstad":
        return _cache["innerstad"]["k_boa"]
    fin = [pools.OBJECT_POOL[s][0] for s in pools.OBJECT_POOL
           if pools.OBJECT_POOL[s][1] == grov]
    r = _cache.get(fin[0]) if fin else None
    return (r or _cache["innerstad"])["k_boa"]


if __name__ == "__main__":
    pd = json.load(open(SOURCE_FILE, encoding="utf-8"))
    r = regression(INNER_CITY, pd)
    print("INNERSTAD  n=%d  %d pooler  k_boa=%.0f  R2=%.3f"
          % (r["n"], r["pooler"], r["k_boa"], r["r2"]))
    print("\n  leave-one-out:")
    for drop in INNER_CITY:
        q = regression([k for k in INNER_CITY if k != drop], pd)
        print("    utan %-20s n=%4d  k_boa=%7.0f  R2=%.3f"
              % (pd[drop]["namn"][:20], q["n"], q["k_boa"], q["r2"]))
    print("\n  konstant per pool (prisniva vid 0 kvm):")
    for k, v in sorted(r["konst"].items(), key=lambda t: -t[1]):
        print("    %-24s %10.0f" % (pd[k]["namn"][:24], v))
    print("\nEGNA SKATTNINGAR:")
    for e in OWN:
        q = regression([e], pd)
        if q:
            print("  %-24s n=%4d  k_boa=%7.0f  R2=%.3f"
                  % (pd[e]["namn"][:24], q["n"], q["k_boa"], q["r2"]))
