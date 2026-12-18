# -*- coding: utf-8 -*-
"""Every enriched pool row priced from the rest of its pool, the answer left out.

The standing test bed for the valuation rule. method_figures.backtest() reads
the model against the flats that actually sold, and that is the test that
matters -- but it is a dozen flats, and a dozen sales cannot choose between two
rules. Here each sale in raw/slutpriser.json that the enrichment reaches is
treated as if it were one of our own flats: its pool without it is the
material, the two ladders pick the selection, the same-address weight applies,
and the J that comes out is compared with what it actually sold for. The
scoring, and the alternative ways of forming J out of the two readings, are
common/backtest.py -- shared with the house analysis, whose backtest.py does
the same over its comparable tables.

What is the model's own here and what is not:

- Selection, cap, same-address weight and adjustment are
  valuation.value_from(), called, not copied. A change to the formula changes
  this test the same day.
- Only enriched rows are priced -- the ones berikning.json carries fee, build
  year and asking price for. An unenriched row has none of the three, so it
  would be valued on area and floor alone and could never take the
  asking-price reading. It still serves as a comparable, as in the report.
- The window is measured from the sale's own date, in both directions -- a
  sale four months later counts as well as one four months earlier. The report
  can only look back. Looking both ways keeps the early sales of each pool in
  the test; the price index then brings the later rows back to the sale's
  month, which is the same adjustment. Because the later rows see where the
  market went, this test cannot tell when the market turns; that is
  method_figures.market_drift(), which looks back only.
- The sale is removed the way without_own() removes a sold flat of ours: by
  address and price, so that a sale Booli lists twice cannot price itself.
- k_boa is estimated with the sale itself in the regression. One row in
  several hundred moves it by less than its standard error; it is named here
  so that nobody mistakes it for a clean holdout.
- The pooled ratios for the fallback variant are every enriched sale in every
  pool within OVERBID_MAX_AGE months, the sale left out.

    python backtest.py                         all pools
    python backtest.py hornstull tullgarden    only these pools
    python backtest.py --downturn [--turn 2026-08] [--fall 1.5]
                                               the model in a simulated fall

--downturn is the test every change to J or the maximum bid also takes
(MODELL.md): the material holds no falling market, so one is made -- every
sale after the turn month marked down by --fall per cent a month, the asking
prices left as set -- the price index is rebuilt on it, and the sales after the
turn are valued looking back only (method_figures.look_back()). It prints the
same sales on the real material beside it, and the bias month by month, which
is what the report's early warning reads. A negative bias is J above what
buyers pay. The turn defaults to four months before the data horizon.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import normalise as N
import valuation as V
import pools
from pool_regression import k_for_group
from common import asking
from common import backtest


def month_index(iso):
    y, m, _ = [int(x) for x in iso.split("-")]
    return y * 12 + m


def _same_sale(r, t):
    """without_own()'s test: the first twelve characters of the address, and the price."""
    return (r["adress"].lower()[:12] == t["adress"].lower()[:12]
            and abs(r["pris"] - t["pris"]) < 1000)


def coarse_of():
    """{fine pool: coarse pool}, for every pool a flat of ours is valued from."""
    return {fine: coarse for fine, coarse in pools.OBJECT_POOL.values()}


def subject(r, pool, coarse):
    """A pool row in the shape of valuation.SUBJECTS."""
    return dict(slug=None, name=r["adress"], boa=float(r["boa"]), build_year=r.get("byggar"),
                rooms=r.get("rum"), fee=float(r["avgift"]), floor=r.get("vaning"),
                plan=r.get("plan"), pool=pool, grov=coarse,
                amenities=r.get("amenities") or [], asking_price=r.get("utgangspris"))


def cases(pooldata, wanted=None):
    """One case per enriched pool row the ladders can price."""
    coarse = coarse_of()
    every = N.unique([r for v in pooldata.values() for r in v["rader"]
                      if r.get("utgangspris") and r.get("avgift") is not None])
    out = []
    for pool, v in pooldata.items():
        if pool not in coarse or (wanted and pool not in wanted):
            continue
        k_boa = k_for_group(coarse[pool])
        rows = v["rader"]
        for t in rows:
            if t.get("avgift") is None:
                continue
            ct = month_index(t["datum"])
            others = [r for r in rows if not _same_sale(r, t)]
            o = subject(t, pool, coarse[pool])
            restated, _lo, _med, _hi, meta = V.value_from(
                o, others, k_boa,
                age=lambda iso: abs(ct - month_index(iso)),
                time_factor=V.time_factor_to(ct))
            if not restated:
                continue
            pooled = [asking.ratio(r["pris"], r["utgangspris"]) for r in every
                      if not _same_sale(r, t)
                      and abs(ct - month_index(r["datum"])) <= V.OVERBID_MAX_AGE]
            out.append(dict(label="%s, %s" % (t["adress"], pool), table=pool,
                            actual=t["pris"], values=meta["just"],
                            asking_price=t.get("utgangspris"),
                            ratios=[r["kvot_ny"] for r in restated],
                            pooled_ratios=[q for q in pooled if q]))
    return out


def range_of(values):
    """The report's own percentile rule, thin fallback included."""
    return V._range(values)[:3]


def _option(name, default):
    """The value after --name on the command line, or default."""
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def downturn(turn, fall):
    """The model on the real material and on one with a simulated fall after `turn`."""
    import method_figures as M
    from common import time_index
    pd = V.read_pools()
    shocked = {k: dict(v, rader=[dict(r, pris=r["pris"] * backtest.shock(
                   time_index.month_of(r["datum"]), turn, fall)) for r in v["rader"]])
               for k, v in pd.items()}
    real = M.look_back(pd, turn + 1)
    kept = V.TIME_INDEX
    try:
        V.TIME_INDEX = M.index_of(shocked)[0]
        simulated = M.look_back(shocked, turn + 1)
    finally:
        V.TIME_INDEX = kept
    print("Downturn: prices fall %.1f %% a month after %s, asking prices as set; "
          "sales after the turn valued from earlier sales only"
          % (100 * fall, time_index.month_text(turn)))
    print(backtest.outcome_line("real material", [r[1:] for r in real]))
    print(backtest.outcome_line("simulated fall", [r[1:] for r in simulated]))
    for label, rows in (("real", real), ("simulated", simulated)):
        print("  bias by month, %-10s " % (label + ":") + "  ".join(
            "%s %+.1f %% (n=%d)" % (time_index.month_text(m), 100 * b, n)
            for m, n, b in backtest.drift([(r[0], r[1], r[3]) for r in rows],
                                          lambda m: m, M.DRIFT_MIN_N)))


if __name__ == "__main__":
    if "--downturn" in sys.argv:
        from common import time_index as _ti
        _turn = _option("--turn", None)
        downturn(_ti.month_of(_turn + "-01") if _turn else V.HORIZON_MONTH - 4,
                 float(_option("--fall", "1.5")) / 100)
        sys.exit(0)
    pd = V.read_pools()
    wanted = sys.argv[1:] or None
    unknown = [p for p in (wanted or []) if p not in pd]
    if unknown:
        sys.exit("no such pool: %s" % ", ".join(unknown))
    skipped = [p for p in pd if p not in coarse_of()]
    cs = cases(pd, wanted)
    print("Backtest: each enriched sale priced from the rest of its pool")
    print("  %d sales priced, %d with an asking price of their own; data horizon %s"
          % (len(cs), sum(1 for c in cs if c["asking_price"]), V.HORIZON))
    if skipped and not wanted:
        print("  pools with no flat of ours, not priced: %s" % ", ".join(skipped))
    backtest.report(cs, range_of)
