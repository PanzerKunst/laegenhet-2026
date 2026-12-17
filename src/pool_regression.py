# -*- coding: utf-8 -*-
"""The marginal value per square metre, estimated from the final prices.

A pooled regression with a common slope and one constant per fine pool,
exactly as the house analysis's valuation.regression(). The constant lets each
neighbourhood have its own price level -- that is what carries the difference
between Mariatorget and Sodra Bergshamra -- while the slope is shared, since a
single pool rarely supports a stable estimate of its own.

The inner city is pooled into one group. Pools whose housing stock and price
level are not comparable with the inner city stand outside and are estimated
separately; lending the inner city's slope to Bergshamra would assert that a
square metre is worth as much there, which it is not.

Run directly:  python pool_regression.py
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
             # Added with the new listing list. The same stock and price level
             # som ovriga innerstaden, alltsa samma lutning.
             "hornstull", "katarina_mosebacke", "medborgarplatsen",
             "ovre_kungsholmen", "larkstaden", "karlaplan", "nedre_gardet",
             # Tillkommen 2026-09-18 med Hornsbergs Strand 21. Hornsberg ligger
             # inside the tolls and on Kungsholmen, so the group would have become inner
             # city via GROUP below anyway -- but without the pool's own 133 rows
             # contributing to the estimate. Writing it in here makes the placement a
             # decision rather than a by-product of which other pool happens to share a
             # coarse level. The price level is lower than the rest of the inner city, and
             # that difference is carried by the pool's own constant, not by the slope.
             "hornsberg",
             # Tillkomna 2026-09-19. Bada ligger innanfor tullarna och skulle na
             # innerstadens lutning via GRUPP anda - sofo genom Sodermalm,
             # ostra_kungsholmen through Kungsholmen -- but without their own rows
             # contributing to the estimate. The same reason as for hornsberg above: the
             # placement should be a decision and not a by-product.
             "sofo", "ostra_kungsholmen",
             # Tillkomna 2026-09-20. hagamalm ar innerstad i varje mening --
             # sekelskifteskvarteren norr om Odenplan -- och hor hemma har utan
             # reservation. hagastaden ar ett medvetet gransfall: kvarteret
             # ligger innanfor tullarna och i Vasastan, men bestandet ar
             # nyproduktion fran 2019-2023 och inte sekelskifte. Prisnivan
             # skiljer sig, och den skillnaden bar poolens egen konstant.
             # Lutningen -- vad en kvadratmeter till ar vard -- ar daremot
             # rimligen densamma innanfor tullarna oavsett byggar, och med
             # 34 egna affarer bidrar poolen till skattningen i stallet for
             # att bara lana den.
             "hagamalm", "hagastaden",
             # Tillkommen 2026-09-22 med Sandhamnsgatan 75C. Ovre Gardet ligger
             # innanfor tullarna och skulle na innerstadens lutning via GRUPP
             # anda, genom att nedre_gardet delar grov pool med den -- men da
             # utan att dess egna rader bidrog till skattningen. Samma skal som
             # for hornsberg och sofo ovan: placeringen ska vara ett beslut.
             "ovre_gardet",
             # Tillkommen 2026-09-24 med Ekedalsgatan 10. Stadshagen ligger
             # innanfor tullarna och granspoolen hornsberg star redan har; att
             # lata den nya poolen lana lutningen via GRUPP utan att bidra med
             # sina egna rader vore samma bifang som kommentaren ovan varnar for.
             "stadshagen",
             # Tillkomna 2026-09-25 med Lilla Vasterbron 10 och Skoldgatan 5.
             # Bada ligger innanfor tullarna, i Kungsholmens och Sodermalms
             # bestand, och skulle na innerstadens lutning via GRUPP anda --
             # samma skal som ovan: placeringen ska vara ett beslut.
             "fredhall", "sodra_station",
             # Tillkommen 2026-10-16 med Tjurbergsgatan 34: Sodermalm innanfor
             # tullarna, samma bestand och samma lutning som tullgarden intill.
             "helgalunden",
             # Tillkommen 2026-10-21 med Olof Dalins vag 16, grannkvarteret till stadshagen.
             "kristineberg",
             # Tillkommen 2026-12-12 med Sockerbruksgrand 10: Sodermalm innanfor
             # tullarna, mellan hornstull och helgalunden, som bada star har.
             "tantolunden"]
# Utanfor: annan prisniva, egen skattning. Stora Essingen och Ekhagen ligger
# like Lilla Essingen and Kvarnholmen, outside the tolls in how prices form,
# and lending the inner city's slope there would assert that a square metre is
# worth as
# mycket vard dar.
OWN = ["lilla_essingen", "kvarnholmen", "sodra_bergshamra",
        "stora_essingen", "ekhagen",
        # Tillkommen 2026-09-19 med Nybodaringen 89, urvalets forsta bostad i
        # Southern suburbs. Arstaberg lies not merely outside the tolls but outside
        # the whole stock the other pools carry: the price level is roughly half the
        # inner city's and the buildings are mainly post-war. The inner city's slope
        # does not belong here.
        "arstaberg",
        # Tillkommen 2026-09-23 med Formansvagen 21. Liljeholmskajen ar
        # sodra forortens nyproduktion fran 2000-talet vid Arstaviken: utanfor
        # tullarna, med en egen prisniva, och av samma skal som arstaberg ska
        # den inte lana innerstadens lutning.
        "liljeholmskajen",
        # Tillkommen 2026-09-24 med Fabrikorvagen 20. Nacka Strand ar Nacka,
        # utanfor tullarna och med egen prisbildning, av samma skal som
        # kvarnholmen alldeles intill.
        "nacka_strand",
        # Tillkommen 2026-09-28 med Sjobjornsvagen 12. Grondal ar sodra
        # forortens funkis fran 1940-talet vid Arstaviken, utanfor tullarna
        # och med en egen prisniva; samma skal som arstaberg.
        "grondal",
        # Tillkommen 2026-10-01 med Rorgangargatan 11. Hammarby Sjostad ar
        # nyproduktion fran 2000-talet utanfor tullarna, med en egen
        # prisbildning; samma skal som liljeholmskajen.
        "hammarby_sjostad",
        # Tillkommen 2026-10-08 med Gronviksvagen 191. Nockeby ar Brommas
        # villastad vid Malaren, med en egen prisbildning langt fran
        # innerstadens; samma skal som arstaberg.
        "nockeby",
        # Tillkommen 2026-10-12 med Havsfruvagen 4. Smedslatten ar
        # funkis och villor vid Malaren intill Nockeby, med samma slags
        # prisbildning; samma skal som nockeby.
        "smedslatten",
        # Tillkomna 2026-10-21: Solna, Aspudden, Midsommarkransen och Enskede ligger
        # utanfor tullarna med egna bestand och prisnivaer.
        "rasunda", "aspudden", "midsommarkransen", "enskede",
        # Tillkommen 2026-10-24 med Skanorvagen 3 och 7 och Pelargatan 11. Hammarbyhojden
        # ar sodra forortens funkis fran 1940-talet utanfor tullarna, med en egen
        # prisniva; samma skal som aspudden.
        "hammarbyhojden",
        # Tillkommen 2026-10-25 med Anders Reimers vag 15. Reimersholme hor till
        # Sodermalm men ar en o med HSB:s funkis fran 1940-talet och en egen
        # prisniva under Sodermalms; samma skal som lilla_essingen.
        "reimersholme",
        # Tillkommen 2026-10-27 med Riksdalervagen 16. Hagerstensasen ar sodra
        # forortens funkis fran 1940-talet utanfor tullarna, med en egen prisniva;
        # samma skal som aspudden.
        "hagerstensasen",
        # Tillkomna 2026-11-26: Vastertorp, Arsta och Hagersten (Malarhojden) ar sodra
        # forortens bestand utanfor tullarna, av samma skal som arstaberg och aspudden.
        "vastertorp", "arsta", "hagersten",
        # Tillkommen 2026-12-04 med Atlasvagen 31. Sickla ar Nacka, utanfor
        # tullarna och med egen prisbildning; samma skal som nacka_strand.
        "sickla",
        # Tillkommen 2026-12-16 med Katrinebergsbacken 36. Liljeholmen ar sodra
        # forortens knutpunkt vid Arstaviken, utanfor tullarna, med 1990-talets hus
        # pa Liljeholmsberget och 2000-talets nyproduktion och en egen prisniva;
        # samma skal som liljeholmskajen.
        "liljeholmen"]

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
