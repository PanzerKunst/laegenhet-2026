# -*- coding: utf-8 -*-
"""Provar om byggar och avgift forbattrar modellen, i stallet for att anta det.

Berikningen ger byggar och avgift for de jamforelseobjekt modellen anvander.
Fragan ar om de tillfor nagot: en term som inte forbattrar skattningen ska inte
in i formeln bara for att den later rimlig.

Tva matt redovisas. R2 sager hur mycket av prisspridningen termen forklarar i
regressionen. Backtestet mot de sju salda objekten sager om modellens median
kommer narmare det som faktiskt betalades - och det ar det senare som avgor,
eftersom det ar den siffran rapporten trycker.

Kors direkt:  python prova_termer.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, sold, valuation as V, pool_regression as R
from facts import ALL as OBJEKT

BER = os.path.join(booli.RAW, "berikning.json")


def berikning():
    if not os.path.exists(BER):
        return {}
    with open(BER, encoding="utf-8") as f:
        return json.load(f)


def med_berikning(pd, ber):
    """Lagger avgift och byggar pa poolraderna dar vi har dem."""
    ut = {}
    for k, v in pd.items():
        rader = []
        for r in v["rader"]:
            b = ber.get(r.get("url") or "", {})
            rader.append(dict(r, avgift=b.get("avgift"), byggar=b.get("byggar")))
        ut[k] = dict(v, rader=rader)
    return ut


def regression_med(rader, med_byggar, med_avgift):
    """OLS pa de berikade raderna: pris ~ boarea [+ byggar] [+ avgift]."""
    X, y = [], []
    for r in rader:
        if med_byggar and not r.get("byggar"):
            continue
        if med_avgift and not r.get("avgift"):
            continue
        rad = [1.0, r["boa"]]
        if med_byggar:
            rad.append(float(r["byggar"]))
        if med_avgift:
            rad.append(float(r["avgift"]))
        X.append(rad)
        y.append(r["pris"])
    if len(y) < len(X[0]) + 2:
        return None
    b = R.ols(X, y)
    yhat = [sum(X[i][j] * b[j] for j in range(len(b))) for i in range(len(y))]
    ybar = sum(y) / len(y)
    ss_res = sum((y[i] - yhat[i]) ** 2 for i in range(len(y)))
    ss_tot = sum((v - ybar) ** 2 for v in y)
    return dict(n=len(y), koef=b, r2=1 - ss_res / ss_tot if ss_tot else 0.0)


def backtest(pd, kapa_till=None):
    sd = sold.all_of([o["slug"] for o in OBJEKT])
    fel = []
    for slug, f in sd.items():
        if not f["sald"]:
            continue
        o = V.SUBJECTS[slug]
        ren = {k: dict(v, rader=[r for r in v["rader"]
               if not (r["adress"].lower().startswith(o["name"].split(",")[0].lower()[:12])
                       and abs(r["pris"] - f["slutpris"]) < 1000)])
               for k, v in pd.items()}
        _rows, _lo, med, _hi, _meta = V.value_of(slug, ren)
        fel.append(abs((med - f["slutpris"]) / f["slutpris"] * 100))
    return sum(fel) / len(fel) if fel else None


if __name__ == "__main__":
    pd = V.read_pools()
    ber = berikning()
    print("berikade objekt: %d" % len(ber))
    if not ber:
        sys.exit("kor berika.py forst")
    pdb = med_berikning(pd, ber)
    rader = [r for v in pdb.values() for r in v["rader"] if r.get("byggar")]
    print("poolrader med byggar: %d\n" % len(rader))

    print("REGRESSION pa de berikade raderna")
    for namn, bg, av in (("boarea", False, False),
                         ("boarea + byggar", True, False),
                         ("boarea + avgift", False, True),
                         ("boarea + byggar + avgift", True, True)):
        q = regression_med(rader, bg, av)
        if not q:
            continue
        extra = ""
        if bg:
            extra += "  k_byggar=%+.0f kr/ar" % q["koef"][2]
        if av:
            extra += "  k_avgift=%+.0f kr/kr" % q["koef"][-1]
        print("  %-26s n=%4d  R2=%.3f  k_boa=%7.0f%s"
              % (namn, q["n"], q["r2"], q["koef"][1], extra))

    print("\nBACKTEST (medelfel mot de sju salda)")
    print("  utan berikning:  %.1f %%" % backtest(pd))
    print("  med avgiftsterm: %.1f %%" % backtest(pdb))
