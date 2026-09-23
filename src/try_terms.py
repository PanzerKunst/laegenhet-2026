# -*- coding: utf-8 -*-
"""Tests whether build year and fee improve the model, instead of assuming it.

Enrichment gives the build year and the fee for the comparables the model
uses. The question is whether they add anything: a term that does not improve
the estimate should not enter the formula merely because it sounds reasonable.

Two measures are reported. R2 says how much of the price spread the term
explains in the regression. The backtest against the seven sold objects says
whether the model's median comes closer to what was actually paid -- and it is
the latter that decides, because that is the figure the report prints.

Run directly:  python try_terms.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli, sold, valuation as V, pool_regression as R
from facts import ALL as OBJEKT

BER = os.path.join(booli.RAW, "berikning.json")


def enrichment():
    if not os.path.exists(BER):
        return {}
    with open(BER, encoding="utf-8") as f:
        return json.load(f)


def with_enrichment(pd, ber):
    """Adds the fee and the build year to the pool rows where we have them."""
    ut = {}
    for k, v in pd.items():
        rows = []
        for r in v["rader"]:
            b = ber.get(r.get("url") or "", {})
            rows.append(dict(r, avgift=b.get("avgift"), byggar=b.get("byggar")))
        ut[k] = dict(v, rader=rows)
    return ut


def regression_med(rows, with_build_year, with_fee):
    """OLS pa de berikade raderna: pris ~ boarea [+ byggar] [+ avgift]."""
    X, y = [], []
    for r in rows:
        if with_build_year and not r.get("byggar"):
            continue
        if with_fee and not r.get("avgift"):
            continue
        row = [1.0, r["boa"]]
        if with_build_year:
            row.append(float(r["byggar"]))
        if with_fee:
            row.append(float(r["avgift"]))
        X.append(row)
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
    ber = enrichment()
    print("berikade objekt: %d" % len(ber))
    if not ber:
        sys.exit("kor berika.py forst")
    pdb = with_enrichment(pd, ber)
    rows = [r for v in pdb.values() for r in v["rader"] if r.get("byggar")]
    print("pool rows with a build year: %d\n" % len(rows))

    print("REGRESSION pa de berikade raderna")
    for name, bg, av in (("boarea", False, False),
                         ("boarea + byggar", True, False),
                         ("boarea + avgift", False, True),
                         ("boarea + byggar + avgift", True, True)):
        q = regression_med(rows, bg, av)
        if not q:
            continue
        extra = ""
        if bg:
            extra += "  k_byggar=%+.0f kr/ar" % q["koef"][2]
        if av:
            extra += "  k_avgift=%+.0f kr/kr" % q["koef"][-1]
        print("  %-26s n=%4d  R2=%.3f  k_boa=%7.0f%s"
              % (name, q["n"], q["r2"], q["koef"][1], extra))

    # Antalet raknas fram och skrivs inte. Rubriken sade "de sju salda" langt
    # efter att de blivit tolv: ett tal som skrivs av aldras utan att nagot gar
    # sonder, och det galler inspektionsskripten lika mycket som rapporten.
    _salda = sum(1 for f in sold.all_of([o["slug"] for o in OBJEKT]).values() if f["sald"])
    print("\nBACKTEST (medelfel mot de %d salda)" % _salda)
    print("  utan berikning:  %.1f %%" % backtest(pd))
    print("  with a fee term: %.1f %%" % backtest(pdb))
