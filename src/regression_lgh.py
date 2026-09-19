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
sys.stdout.reconfigure(encoding="utf-8")

import pooler

KALLA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "slutpriser.json")

# Innerstadens fina pooler delar lutning.
INNERSTAD = ["katarina_sofia", "tullgarden", "mariatorget", "zinkensdamm",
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
EGNA = ["lilla_essingen", "kvarnholmen", "sodra_bergshamra",
        "stora_essingen", "ekhagen",
        # Tillkommen 2026-09-19 med Nybodaringen 89, urvalets forsta bostad i
        # Soderort. Arstaberg ligger inte bara utanfor tullarna utan utanfor hela
        # det bestand ovriga pooler bar: prisnivan ar ungefar halva innerstadens
        # och husen ar i huvudsak efterkrigstid. Innerstadens lutning hor inte hit.
        "arstaberg"]

# grov pool -> vilken skattning den hamtar k fran
GRUPP = {g: ("innerstad" if any(pooler.OBJEKT_POOL[s][0] in INNERSTAD
                                for s in pooler.OBJEKT_POOL
                                if pooler.OBJEKT_POOL[s][1] == g) else g)
         for g in pooler.GROV}


def ols(X, y):
    n, k = len(y), len(X[0])
    XtX = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    Xty = [sum(X[i][a] * y[i] for i in range(n)) for a in range(k)]
    M = [row[:] + [Xty[i]] for i, row in enumerate(XtX)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(k):
            if r == c:
                continue
            f = M[r][c] / M[c][c]
            for j in range(c, k + 1):
                M[r][j] -= f * M[c][j]
    return [M[i][k] / M[i][i] for i in range(k)]


def regression(pooler_nycklar, pooldata=None):
    """Gemensam lutning, en konstant per pool."""
    pd = pooldata if pooldata is not None else json.load(open(KALLA, encoding="utf-8"))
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
    yhat = [sum(X[i][j] * b[j] for j in range(len(b))) for i in range(len(y))]
    ybar = sum(y) / len(y)
    ss_res = sum((y[i] - yhat[i]) ** 2 for i in range(len(y)))
    ss_tot = sum((v - ybar) ** 2 for v in y)
    return dict(n=len(y), pooler=len(nycklar), k_boa=b[-1],
                konst={k: b[i] for i, k in enumerate(nycklar)},
                r2=1 - ss_res / ss_tot if ss_tot else 0.0)


_cache = {}


def k_for(grov):
    """k_boa for en grov pool."""
    if not _cache:
        pd = json.load(open(KALLA, encoding="utf-8"))
        _cache["innerstad"] = regression(INNERSTAD, pd)
        for e in EGNA:
            _cache[e] = regression([e], pd)
        _cache["_pd"] = pd
    grupp = GRUPP.get(grov, grov)
    if grupp == "innerstad":
        return _cache["innerstad"]["k_boa"]
    fin = [pooler.OBJEKT_POOL[s][0] for s in pooler.OBJEKT_POOL
           if pooler.OBJEKT_POOL[s][1] == grov]
    r = _cache.get(fin[0]) if fin else None
    return (r or _cache["innerstad"])["k_boa"]


if __name__ == "__main__":
    pd = json.load(open(KALLA, encoding="utf-8"))
    r = regression(INNERSTAD, pd)
    print("INNERSTAD  n=%d  %d pooler  k_boa=%.0f  R2=%.3f"
          % (r["n"], r["pooler"], r["k_boa"], r["r2"]))
    print("\n  leave-one-out:")
    for drop in INNERSTAD:
        q = regression([k for k in INNERSTAD if k != drop], pd)
        print("    utan %-20s n=%4d  k_boa=%7.0f  R2=%.3f"
              % (pd[drop]["namn"][:20], q["n"], q["k_boa"], q["r2"]))
    print("\n  konstant per pool (prisniva vid 0 kvm):")
    for k, v in sorted(r["konst"].items(), key=lambda t: -t[1]):
        print("    %-24s %10.0f" % (pd[k]["namn"][:24], v))
    print("\nEGNA SKATTNINGAR:")
    for e in EGNA:
        q = regression([e], pd)
        if q:
            print("  %-24s n=%4d  k_boa=%7.0f  R2=%.3f"
                  % (pd[e]["namn"][:24], q["n"], q["k_boa"], q["r2"]))
