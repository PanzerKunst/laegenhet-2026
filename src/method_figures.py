# -*- coding: utf-8 -*-
"""The model's constants, read off the material at run time.

They used to stand as numbers in the source and as numbers in the report text,
estimated once and then never again. When the final prices were re-fetched both
drifted away from the material without anything breaking: the report claimed
n = 2 559 when the pools held 2 662 rows, the era level for 1990+ stood at
0.760 when the material's own median said 0.701, and the ground-floor deduction
was given as 6 % when it was 3.6 %. None of the figures was wrong when it was
written. All of them were wrong when they were read.

This module is therefore the only source of the numbers that describe the
material -- both those the model computes with and those the report prints.
Estimated in one place, they can no longer say different things in two.

The calculations are cached per process: build_report reads them a dozen times.

Run directly:  python method_figures.py
"""
import os, sys, json, statistics, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import pools
import normalise as N
import pool_regression as R

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_FILE = os.path.join(HERE, "raw", "slutpriser.json")
ENRICHMENT_FILE = os.path.join(HERE, "raw", "berikning.json")

# Epokgranser. Buckets: <1900, 1900-29, 1930-59, 1960-89, 1990+. Normeringsbasen
# is 1900-29, that is the bucket that takes level 1.000.
ERA_BOUNDS = (1900, 1930, 1960, 1990, 9999)
ERA_BASE = 1
ERA_POOL_MIN_N = 3     # sales in an era a pool needs to take part in that era's median, as for floors
ERA_POOL_BASE_N = 10   # ... and sales from 1900-29 to compare them with
ERA_MIN_POOLS = 5      # an era measured in fewer pools than this takes the neighbouring era's level

FLOOR_POOL_MIN_N = 3     # sales on floor 0 or 1 a pool needs to take part in that floor's median
FLOOR_POOL_BASE_N = 10   # ... and sales on floor 2 and up to compare them with
FITTING_KEYS = ("elevator", "balcony", "fireplace")

# The price index behind the time factor (common/time_index.py). Two months
# trailing: one month moved the level by 1.5 points from month to month for no
# market reason (July's thin, different mix of sales read -2.0 % and August
# +1.2 %), three registered barely half of a simulated fall after a quarter,
# and two took three quarters of it at a third of one month's noise
# (uppdragsgivarnas beslut 2026-12-05). A window with fewer than INDEX_MIN_N
# sales takes the level of the month before.
INDEX_WINDOW = 2
INDEX_MIN_N = 60
INDEX_POOL_MIN_N = 5     # rows a pool needs before its own median can anchor its sales

# The early warning that the market has turned (common/backtest.drift()). The
# latest DRIFT_MONTHS months, each needing DRIFT_MIN_N enriched sales; a month
# whose sales went on average more than one per cent under what the model had
# said from earlier sales is flagged. With some 300 sales in a month the mean
# moves by about half a point by chance, so -1 % is about twice that.
DRIFT_MONTHS = 3
DRIFT_MIN_N = 100
DRIFT_THRESHOLD = -0.01

_cache = {}


def _memo(key, gor):
    if key not in _cache:
        _cache[key] = gor()
    return _cache[key]


def rows():
    """Every pool row, with the enrichment's build year, fee and amenities added.

    Loaded here and not through valuation.read_pools(): valuation reads its
    constants from this module, so the import must not run both ways.
    """
    def gor():
        pd = N.read_pools(SOURCE_FILE)
        ber = {}
        if os.path.exists(ENRICHMENT_FILE):
            with open(ENRICHMENT_FILE, encoding="utf-8") as f:
                ber = json.load(f)
        ut = {}
        for k, v in pd.items():
            ut[k] = dict(v, rader=[
                dict(r,
                     # berikning.json is a stored format with Swedish spelling.
                     avgift=ber.get(r.get("url") or "", {}).get("avgift"),
                     byggar=ber.get(r.get("url") or "", {}).get("byggar"),
                     amenities=ber.get(r.get("url") or "", {}).get("amenities"),
                     utgangspris=ber.get(r.get("url") or "", {}).get("utgangspris"))
                for r in v["rader"]])
        return ut
    return _memo("pd", gor)


def _once():
    """{pool: rows} with each sale in one pool only (normalise.each_sale_once()).

    For floors() and for the figures that describe the material. eras() is the
    exception, and says why.
    """
    return _memo("once", lambda: N.each_sale_once(rows()))


def _all_rows():
    """Every sale in the material, once."""
    return [r for v in _once().values() for r in v]


# ---------------------------------------------------------------- underlaget
def evidence():
    """The size, span and age of the material everything else rests on."""
    def gor():
        alla = _all_rows()
        date_of = sorted(r["datum"] for r in alla)
        horisont = datetime.date(*[int(x) for x in date_of[-1].split("-")])
        idag = datetime.date.today()
        return dict(
            n=len(alla), pooler=len(rows()),
            aldst=date_of[0], nyast=date_of[-1],
            horisont=horisont, varderingsdag=idag,
            alder_man=(idag.year - horisont.year) * 12 + (idag.month - horisont.month),
            berikade=sum(1 for r in alla if r.get("amenities") is not None))
    return _memo("underlag", gor)


# ---------------------------------------------------------------- k_boa
def regression():
    """Innerstadens poolade regression, med leave-one-out over de fina poolerna."""
    def gor():
        pd = {k: v for k, v in rows().items()}
        r = R.regression(R.INNER_CITY, pd)
        loo = []
        for drop in R.INNER_CITY:
            q = R.regression([k for k in R.INNER_CITY if k != drop], pd)
            if q:
                loo.append((pd[drop]["namn"], q["n"], q["k_boa"], q["r2"]))
        k = r["k_boa"]
        values = [x[2] for x in loo]
        return dict(r, loo=loo, loo_min=min(values), loo_max=max(values),
                    loo_spann_pct=100 * max(abs(v / k - 1) for v in values))
    return _memo("regr", gor)


# ---------------------------------------------------------------- prisindex
def price_index():
    """The market's level month by month: the time factor (common/time_index.py).

    Each sale's point is its price per square metre against its own pool's
    median, on a log scale, so that a month heavy with Ostermalm does not read
    as a rise. For flats that is enough: tested against the model's own
    residual as the point (2026-12-05), it was no more accurate and would have
    meant valuing every sale in the material on every build. Every pool row
    counts, not only the enriched ones, and a sold flat's own sale stays in --
    one sale among the hundreds of a two-month window.
    """
    def gor():
        from common import time_index
        index, n = index_of(rows())
        return dict(index=index, n=n, window=INDEX_WINDOW, latest=time_index.latest(index))
    return _memo("prisindex", gor)


def index_of(pooldata):
    """(index, number of sales) for any pool data -- price_index()'s rule, uncached.

    Split out so that backtest.py --downturn can build the index on a material
    with a simulated fall in it. A sale in several overlapping pools is one
    point (normalise.each_sale_once()), but each pool's own median is taken over
    all its rows: that is the level the pool trades at.
    """
    import math
    from common import time_index
    points = []
    anchored = [k for k, v in pooldata.items()
                if sum(1 for r in v["rader"] if r.get("boa") and r.get("pris")) >= INDEX_POOL_MIN_N]
    once = N.each_sale_once(pooldata, anchored)
    for k in anchored:
        v = pooldata[k]
        priced = [r for r in v["rader"] if r.get("boa") and r.get("pris")]
        anchor = statistics.median(math.log(r["pris"] / r["boa"]) for r in priced)
        points += [(time_index.month_of(r["datum"]), math.log(r["pris"] / r["boa"]) - anchor)
                   for r in once[k] if r.get("boa") and r.get("pris")]
    return time_index.build(points, INDEX_WINDOW, INDEX_MIN_N), len(points)


# ---------------------------------------------------------------- epok
def eras():
    """Price per m2 by building era, and the levels relative to 1900-29.

    Stepwise and not a straight line: a line adds value for every year backwards
    even inside an era where the market makes no distinction at all.

    Measured inside each pool and not across them, like floors(): one number per
    era for every pool, the median of the pool's era against its own 1900-29, and
    the median over the pools is the level (the client's decision 2026-11-05).
    Read across all pools at once the level also carried where each era's houses
    stand: 1930-59 came out 23 % under 1900-29, while the same step inside a pool
    is about 10 %, because the 1930-59 sales sit thicker in the cheap suburban
    pools. Norrtullsgatan 63 (1944) lost 1,3-2,5 Mkr on 11 of its 15 comparables
    from that, all of them from its own quarter.

    Each pool is read with all its rows, overlaps included, unlike floors() and
    fittings(). Counting each sale once (normalise.each_sale_once()) was tried on
    2026-12-18: 1990 onwards then rested on 10 pools instead of 13, single flats
    moved by up to 4.5 %, and the error on the 205 sold went from 6.82 to 6.90 %.

    median and n still describe the material as a whole, for the printout.
    """
    def gor():
        hinkar = {g: [] for g in ERA_BOUNDS}
        kvot = {g: [] for g in ERA_BOUNDS}
        bas_grans = ERA_BOUNDS[ERA_BASE]
        for pool in rows().values():
            egen = {}
            for r in pool["rader"]:
                b, boa = r.get("byggar"), r.get("boa")
                if not b or not boa:
                    continue
                for g in ERA_BOUNDS:
                    if b < g:
                        hinkar[g].append(r["pris"] / boa)
                        egen.setdefault(g, []).append(r["pris"] / boa)
                        break
            if len(egen.get(bas_grans, [])) < ERA_POOL_BASE_N:
                continue
            for g in ERA_BOUNDS:
                if len(egen.get(g, [])) >= ERA_POOL_MIN_N:
                    kvot[g].append(statistics.median(egen[g]) / statistics.median(egen[bas_grans]))
        med = {g: (statistics.median(v) if v else None) for g, v in hinkar.items()}
        levels, tunna, forra = [], [], 1.0
        for g in ERA_BOUNDS:
            if len(kvot[g]) >= ERA_MIN_POOLS:
                forra = statistics.median(kvot[g])
            elif hinkar[g]:
                tunna.append(g)
            levels.append((g, forra))
        return dict(tabell=tuple(levels), median=med,
                    n={g: len(v) for g, v in hinkar.items()},
                    pooler={g: len(k) for g, k in kvot.items()}, tunna=tunna)
    return _memo("epok", gor)


# ---------------------------------------------------------------- vaning
def floors():
    """Median price per m2 by floor, and the deductions relative to floor 2 and up.

    The material shows a deduction for the ground floor and the first floor and
    then a flat curve. There is no premium for height, so the model does not
    price height -- it deducts for the two lowest floors and leaves the rest flat.

    Both floors are measured inside each pool and not across them: one number
    per floor for every pool, the median of each pool's floor against its own
    floor 2 and up. Read across all pools at once the ground floor turned into a
    premium (+3.0 %, then +7.6 % when the suburban pools came in), because
    ground-floor sales sit thicker in the dear pools -- while nearly every pool
    on its own showed a deduction. The first floor moved the same way, if less.

    Two guards, both the client's decision 2026-10-21: a level is a deduction and
    never a premium, so an estimate above zero is cut to zero; and the ground
    floor is never worth more than the first, so its deduction is at least the
    first floor's. Neither binds on today's material; they keep a thin batch of
    sales from turning the term upside down.
    """
    def gor():
        per = {}
        kvot = {0: [], 1: []}
        for pool in _once().values():
            egen = {}
            for r in pool:
                v, boa = r.get("vaning"), r.get("boa")
                if v is None or not boa:
                    continue
                per.setdefault(int(v), []).append(r["pris"] / boa)
                egen.setdefault(int(v) if v < 2 else 2, []).append(r["pris"] / boa)
            if len(egen.get(2, [])) < FLOOR_POOL_BASE_N:
                continue
            for plan in kvot:
                if len(egen.get(plan, [])) >= FLOOR_POOL_MIN_N:
                    kvot[plan].append(statistics.median(egen[plan])
                                      / statistics.median(egen[2]) - 1)
        level = {plan: min(statistics.median(k), 0.0) if k else 0.0
                 for plan, k in kvot.items()}
        level[0] = min(level[0], level[1])
        ovan = [x for k, v in per.items() if k >= 2 for x in v]
        return dict(niva=level, bas=statistics.median(ovan),
                    pooler={plan: len(k) for plan, k in kvot.items()},
                    median={k: statistics.median(v) for k, v in per.items()},
                    n={k: len(v) for k, v in per.items()},
                    n_tot=sum(len(v) for v in per.values()))
    return _memo("vaning", gor)


# ---------------------------------------------------------------- utrustning
def fittings():
    """Lift, balcony and fireplace, estimated from the enriched comparables.

    A pooled regression over the inner city's fine pools: one constant per
    pool, living area, the era level as the age term, and a dummy per fitting.
    Age is controlled with the era level and not with the year outright, so
    that the estimate is made in the same form the model then computes in.

    The contrast is uneven -- a lift is present in nearly nine rows out of ten
    -- and that should be written out in the report rather than hidden: a term
    identified from a handful of counter-examples is not as well founded as the
    other two.
    """
    def gor():
        inner = N.each_sale_once(rows(), [k for k in rows() if k in R.INNER_CITY])
        obs = [(k, r) for k, v in inner.items() for r in v
               if r.get("amenities") is not None and r.get("byggar") and r.get("boa")]
        # Only pools that actually contribute enriched rows get a constant of their
        # own. A pool with no observations gives a dummy column that is zero all the
        # way down, and then the normal equations are singular -- the regression dies
        # with a division by zero instead of saying what is missing. That happens as
        # soon as a new fine pool is added before enrich.py has fetched its
        # jamforelseobjekt, alltsa varje gang annonslistan vaxer.
        med_obs = {k for k, _ in obs}
        nycklar = [k for k in R.INNER_CITY if k in med_obs]
        if not nycklar:
            raise SystemExit("Inga berikade jamforelseobjekt - kor berika.py forst.")
        e = eras()["tabell"]

        def level(ar):
            for grans, n in e:
                if ar < grans:
                    return n
            return e[-1][1]

        def passa(med_am):
            X, y = [], []
            for k, r in obs:
                d = [0] * len(nycklar)
                d[nycklar.index(k)] = 1
                row = d + [r["boa"], level(r["byggar"])]
                if med_am:
                    row += [1 if a in (r["amenities"] or []) else 0
                            for a in FITTING_KEYS]
                X.append(row)
                y.append(r["pris"])
            b = R.ols(X, y)
            yhat = [sum(X[i][j] * b[j] for j in range(len(b))) for i in range(len(y))]
            ybar = sum(y) / len(y)
            ss_tot = sum((v - ybar) ** 2 for v in y)
            r2 = 1 - sum((y[i] - yhat[i]) ** 2 for i in range(len(y))) / ss_tot
            return b, r2

        b0, r2_utan = passa(False)
        b1, r2_med = passa(True)
        bas = len(nycklar) + 2
        koef = {a: b1[bas + i] for i, a in enumerate(FITTING_KEYS)}
        finns = {a: sum(1 for _, r in obs if a in (r["amenities"] or []))
                 for a in FITTING_KEYS}
        return dict(koef=koef, n=len(obs), r2_utan=r2_utan, r2_med=r2_med,
                    k_boa=b1[len(nycklar)], finns=finns, pooler=len(nycklar),
                    utan_berikning=[k for k in R.INNER_CITY if k not in med_obs],
                    svagast=min(finns, key=lambda a: min(finns[a], len(obs) - finns[a])))
    return _memo("utrustning", gor)


# ---------------------------------------------------------------- budpremie
def overbid():
    """How far the material's sales went over their asking price.

    Over every enriched comparable that carries both prices. The model does not
    compute with this figure -- each property reads the ratios of its own
    comparables, see common/asking.py -- but the report calls the asking price a
    lure and should say by how much, from the material and not from a figure
    written down once.
    """
    def gor():
        from common.stats import percentiles
        q = [r["pris"] / r["utgangspris"] for r in _all_rows()
             if r.get("utgangspris") and r.get("pris")]
        lo, med, hi = percentiles(q)
        return dict(n=len(q), p25=lo, median=med, p75=hi,
                    over=sum(1 for x in q if x > 1) / len(q))
    return _memo("budpremie", gor)


# ---------------------------------------------------------------- backtest
def backtest():
    """Mean error against the sold objects, computed without their own sale.

    The valuation import is deliberately deferred: valuation reads its
    constants from this module, so an import at the top would be circular.

    Both the median and the error are included per object, and not only the
    mean error. The reason is that the report used to compute the table's error
    column itself, on the object's own median -- that is, with the property's
    own sale still in the pool. The same sentence, "the model's median is on
    average X % from what was actually paid", therefore stood at 8 % beside the
    table and 9.3 % in the method box, and the reader had no way of seeing that
    these were two different yardsticks. A model allowed to see the answer
    before it guesses is not a test besides, so it was the lower figure that
    was wrong.
    """
    def gor():
        import valuation as VL
        import sold
        from facts import ALL
        pd = VL.read_pools()
        # ALL and not ACTIVE: the sold objects are for the most part ones that have
        # fallen out of the listing list, and those are precisely the verdict.
        sd = sold.all_of([o["slug"] for o in ALL])
        per = {}
        for slug, f in sd.items():
            if not f["sald"]:
                continue
            # Filtreringen ligger i varde_lgh.utan_egen(): rapporten behover
            # now the same thing when a sold property has to print a price assessment in
            # the ranking, and two copies would sooner or later have given two different
            # figures for the same property without anything breaking.
            ren = VL.without_own(slug, f["slutpris"], pd)
            # Valued as of the day it sold, from sales made up to then
            # (uppdragsgivarnas beslut 2026-12-05): valued as of today the test
            # also saw comparables sold after it, at a later price level.
            _rows, lo, med, hi, meta = VL.value_of(slug, ren, as_of=f["borttagen"])
            # Medianen med foreningsavdraget draget, som det dras i motiverat
            # varde. Termen lag i J fram till 2026-09-24 och flyttades darfor att
            # de tva felen ar lika; det ska rapporten kunna visa med tal som
            # raknas fram, inte med ett som skrivits av den dagen.
            med_f = med - VL.justified_value(slug, lo, hi, med, meta["jmf"])["d_forening_med"]
            # The two readings J is taken over, each on its own as well. The
            # asking-price reading enters J by an assumed weight and not by one
            # fitted here (common/asking.py), and the report must be able to show
            # with figures computed at run time how each reading fares.
            u = meta["utg"]
            med_utg = u["asking"][1] if u["used"] else None
            per[slug] = dict(median=med, lag=lo, hog=hi, jmf=meta["jmf"], slutpris=f["slutpris"], datum=f["borttagen"],
                             fel=(med - f["slutpris"]) / f["slutpris"] * 100,
                             fel_forening=(med_f - f["slutpris"]) / f["slutpris"] * 100,
                             median_jmf=meta["jmf"][1],
                             fel_jmf=(meta["jmf"][1] - f["slutpris"]) / f["slutpris"] * 100,
                             median_utg=med_utg, utg=u["used"],
                             fel_utg=((med_utg - f["slutpris"]) / f["slutpris"] * 100
                                      if med_utg else None))

        def mean_abs(key, which=None):
            v = [abs(x[key]) for s_, x in per.items() if which is None or s_ in which]
            return (sum(v) / len(v)) if v else None
        with_asking = {s_ for s_, x in per.items() if x["utg"]}
        return dict(n=len(per), medelfel=mean_abs("fel"),
                    medelfel_forening=mean_abs("fel_forening"),
                    medelfel_jmf=mean_abs("fel_jmf"),
                    # The subset with an asking-price reading, where all three can
                    # be compared on the same sales.
                    n_utg=len(with_asking),
                    delmangd=dict(kombinerat=mean_abs("fel", with_asking),
                                  jmf=mean_abs("fel_jmf", with_asking),
                                  utg=mean_abs("fel_utg", with_asking)),
                    inom=sum(1 for x in per.values() if x["lag"] <= x["slutpris"] <= x["hog"]),
                    over=sum(1 for x in per.values() if x["slutpris"] > x["hog"]),
                    under=sum(1 for x in per.values() if x["slutpris"] < x["lag"]),
                    per=per)
    return _memo("backtest", gor)


# ---------------------------------------------------------------- marknadens drift
def market_drift():
    """The early warning: the latest months' sales against what the model said before them.

    Every enriched sale in the latest DRIFT_MONTHS months with at least
    DRIFT_MIN_N of them, in every pool a flat of ours is valued from, priced as
    the report prices a flat today but from the sales made before it only: its
    pool's earlier rows, ages and the price index counted to its month, the
    pooled overbids of the months before it.
    The mean of actual / median - 1 per month is common/backtest.drift();
    turned() says whether the latest month is below DRIFT_THRESHOLD.

    backtest.py prices the same sales looking both ways in time, which is right
    for choosing between rules and blind to this: on a turning market the
    sales after the priced one pull J down to where the market already is. The
    price index includes the priced month's own sales, one in several hundred.
    """
    def gor():
        import valuation as VL
        from common import time_index
        from common import backtest as CB
        # One month more than DRIFT_MONTHS is priced: the material's latest month
        # is usually only begun, and one with too few enriched sales drops out.
        pairs = [(m, actual, med) for m, actual, _lo, med, _hi
                 in look_back(VL.read_pools(), VL.HORIZON_MONTH - DRIFT_MONTHS)]
        months = [(time_index.month_text(m), n, b)
                  for m, n, b in CB.drift(pairs, lambda m: m, DRIFT_MIN_N)][-DRIFT_MONTHS:]
        return dict(months=months, turned=CB.turned(months, DRIFT_THRESHOLD))
    return _memo("drift", gor)


def look_back(pd, first):
    """[(month, final price, J_low, median, J_high)] for every enriched sale from month `first`.

    Each sale priced as the report prices a flat today but from the sales made
    before it only: its pool's earlier rows, ages and the price index counted
    to its month, the pooled overbids of the months before it. Used by
    market_drift() and by backtest.py --downturn, which passes a material with
    a simulated fall in it.
    """
    import valuation as VL
    import backtest as BT
    from pool_regression import k_for_group
    from common import asking, time_index
    coarse = BT.coarse_of()
    recent = N.unique([r for v in pd.values() for r in v["rader"]
                       if r.get("utgangspris")
                       and time_index.month_of(r["datum"]) >= first - VL.OVERBID_MAX_AGE])
    out = []
    for pool, v in pd.items():
        if pool not in coarse:
            continue
        k_boa = k_for_group(coarse[pool])
        for t in v["rader"]:
            ct = time_index.month_of(t["datum"])
            if t.get("avgift") is None or ct < first:
                continue
            earlier = [r for r in v["rader"] if r["datum"] < t["datum"]]
            if not earlier:
                continue
            pooled = [asking.ratio(r["pris"], r["utgangspris"]) for r in recent
                      if r["datum"] < t["datum"]
                      and ct - time_index.month_of(r["datum"]) <= VL.OVERBID_MAX_AGE]
            selection, lo, med, hi, _meta = VL.value_from(
                BT.subject(t, pool, coarse[pool]), earlier, k_boa,
                age=lambda iso, ct=ct: ct - time_index.month_of(iso),
                time_factor=VL.time_factor_to(ct), pooled_ratios=[q for q in pooled if q])
            if selection and med:
                out.append((ct, t["pris"], lo, med, hi))
    return out


if __name__ == "__main__":
    u = evidence()
    print("MATERIAL   %d rows in %d pools, %s .. %s" % (u["n"], u["pooler"], u["aldst"], u["nyast"]))
    print("           horizon %s, valuation day %s, age %d mo, %d enriched"
          % (u["horisont"], u["varderingsdag"], u["alder_man"], u["berikade"]))

    r = regression()
    print("\nK_BOA      %.0f kr/kvm  (n=%d, %d pooler, R2=%.3f)"
          % (r["k_boa"], r["n"], r["pooler"], r["r2"]))
    print("           leave-one-out %.0f - %.0f, i.e. +/-%.1f %%"
          % (r["loo_min"], r["loo_max"], r["loo_spann_pct"]))

    e = eras()
    print("\nEPOK")
    for g, level in e["tabell"]:
        name = "<%d" % g if g < 9999 else "1990+"
        print("  %-8s n=%-4d median %8.0f kr/kvm   level %.3f  (within %d pools)"
              % (name, e["n"][g], e["median"][g] or 0, level, e["pooler"][g]))
    if e["tunna"]:
        print("  thin buckets (carry neighbour): %s" % e["tunna"])

    v = floors()
    print('\nFLOOR      (base: floor 2 and up, %.0f kr/m2; floor 0 within %d pools, floor 1 within %d)'
          % (v["bas"], v["pooler"][0], v["pooler"][1]))
    for plan in sorted(v["median"]):
        if plan > 6:
            continue
        extra = "   deduction %+.1f %%" % (100 * v["niva"][plan]) if plan in v["niva"] else ""
        print("  floor %-2d n=%-4d median %8.0f%s" % (plan, v["n"][plan], v["median"][plan], extra))

    t = fittings()
    print('\nFITTINGS   n=%d  R2 %.3f -> %.3f' % (t["n"], t["r2_utan"], t["r2_med"]))
    for a, kr in t["koef"].items():
        print("  %-10s %+10.0f kr   (present in %d of %d)" % (a, kr, t["finns"][a], t["n"]))
    print("  weakest identified: %s" % t["svagast"])

    b = backtest()
    print('\nBACKTEST   %.2f %% mean error against %d sold; %d inside J_low..J_high, %d above, %d below'
          % (b["medelfel"], b["n"], b["inom"], b["over"], b["under"]))
    print('           %.2f %% from the comparables alone' % b["medelfel_jmf"])
    print('           %.2f %% with the association term drawn, as it was in J until 2026-09-24'
          % b["medelfel_forening"])
    d = b["delmangd"]
    print('           on the %d with an asking-price reading: combined %.2f %%, comparables '
          '%.2f %%, asking price %.2f %%' % (b["n_utg"], d["kombinerat"], d["jmf"], d["utg"]))
    pi = price_index()
    from common import time_index as _ti
    print('\nINDEX      %d-month trailing, %d sales; level against the latest month (%s):'
          % (pi["window"], pi["n"], _ti.month_text(pi["latest"])))
    print('           ' + '  '.join(
        '%s %+.1f%%' % (_ti.month_text(m)[2:], 100 * (_ti.factor(pi["index"], pi["latest"], m) - 1))
        for m in sorted(pi["index"]) if m > pi["latest"] - 12))
    dr = market_drift()
    print('\nDRIFT      the latest sales against the model, from earlier sales only '
          '(warning below %+.0f %%):' % (100 * DRIFT_THRESHOLD))
    print('           ' + '  '.join('%s %+.1f%% (n=%d)' % (m, 100 * b, n) for m, n, b in dr["months"]))
    if dr["turned"]:
        print('           WARNING: %s went %.1f %% under the model -- the market may have turned'
              % (dr["turned"][0], -100 * dr["turned"][2]))
    ob = overbid()
    print('\nOVERBID    median %.3f x asking (P25 %.3f, P75 %.3f), n=%d, %.0f %% over asking'
          % (ob["median"], ob["p25"], ob["p75"], ob["n"], 100 * ob["over"]))
