# -*- coding: utf-8 -*-
"""Comparable-sales valuation of the flats.

The same idea as the house analysis's valuation.py: every comparable is
restated onto the property being valued, and the percentiles of the adjusted
amounts give the range. The difference lies in the selection. The house
analysis's submarkets hold 6-17 sales and there one can take everything; here a
pool holds 34-677, and then the selection has to be limited to properties that
are genuinely comparable -- otherwise a one-room flat of 45 m2 is restated into
a four-room of 112 with a linear marginal value, which says more about the
formula than about the market.

Hence two ladders per Task.md step 3, and time before size: an older final
price can be brought forward with the time factor and costs only precision,
whereas a wider band takes in properties that are something other than the one
being valued.

Run directly:  python valuation.py [slug]
"""
import os
import sys
import json
import re
import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.stats import percentiles
sys.stdout.reconfigure(encoding="utf-8")

import pools, sold, method_figures
import normalise as N
from facts import ALL as ALL_OBJECTS

SOURCE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "slutpriser.json")


# ---------------------------------------------------------------- data horizon
# The selection window is measured against the material's latest final price and
# never against the clock.
#
# The reason is not tidiness but a failure mode. If the anchor follows the clock
# the window starves as the fetch ages: six months counted from a future date
# keeps only the last month's rows, the comparable selection is reshuffled to
# that slice, and the median of it becomes a different number. Tried on this
# material six months forward, Folkungagatan 118 moved -28 % -- and the time
# factor can only push UP (+3.7 % over six months), so the whole movement was
# selection reshuffling. Seven objects escalated simultaneously from the 6- to
# the 12-month window, so the step flag would have lit and pointed at a thin
# submarket when the cause was in fact an old fetch. Staleness disguised as
# market movement is the worst failure mode available.
#
# Against the data horizon, staleness cannot move J at all: the same dataset
# gives the same J whenever the report is built. What remains is a documentation
# problem -- the kind one can see -- and that is handled by DATA_AGE_FLAG
# below.
#
# A global max and not per pool: a pool whose fetch failed should show as thin,
# not quietly get a wider effective window.
def data_horizon(pooldata=None):
    """The latest final-sale date in the material."""
    if pooldata is None:
        with open(SOURCE_FILE, encoding="utf-8") as f:
            pooldata = json.load(f)
    date_of = max(r["datum"] for v in pooldata.values() for r in v["rader"])
    return datetime.date(*[int(x) for x in date_of.split("-")])


HORIZON = data_horizon()
# The gap between the material and the build date. Under a month it is
# impossible to tell from the noise (0.6 %/month); over it, it is flagged,
# because the answer then is to re-fetch and not to choose a better formula.
# The age itself is method_figures' evidence()["alder_man"]; what lives here
# is only the limit it is measured against.
DATA_AGE_FLAG = 1

# Svensk Maklarstatistik, flats in Greater Stockholm: +8.6 % over twelve months
# for Sodermalm, +10.3 % for Vasastan/Norrmalm. 0.6 %/month is mid-range.
TREND = 0.006

# The ladders. Time before size -- see the module docstring.
WINDOW_LADDER = (6, 12, 18)
BAND_LADDER = (0.15, 0.25, 0.35)
ROOM_SPREAD = 1.0
# A cap on the number of comparables. A pool can give 250 hits inside the band,
# and those furthest away in size add more noise than information -- the
# backtest against the sold objects is in practice unchanged between a cap of 10
# and no cap at all. The cap also makes the enrichment feasible: without it 806
# listing pages must be fetched.
CAP = 15

TARGET_COMPARABLES = 5          # the level at which P25/P75 start to mean anything
MIN_COMPARABLES = 3          # below this the percentile rule is abandoned entirely
THIN_SPREAD = 0.05

# Floor factor, read off the pools' own medians rather than assumed -- and read
# at run time rather than once: see method_figures. The levels therefore do not
# sit here as numbers but are taken from the material every time the model runs.
#
# What that material shows is a ground-floor deduction, not a premium for going
# higher: above floor one the curve is flat within the noise. That contradicts
# both the previous model's linear step and the report's recurring argument that
# the top floor commands extra -- the market in this material pays to avoid the
# ground floor, not to get closer to the roof.
#
# A high floor therefore has a value to you without having a price. It belongs
# then in the ranking and in OBJECT_FACTOR, not in a term pretending to read the
# market.
FLOOR_LEVELS = method_figures.floors()["niva"]   # relative to floor 2 and up


def floor_level(v):
    if v is None:
        return None
    return FLOOR_LEVELS.get(int(v), 0.0) if v >= 0 else FLOOR_LEVELS[0]


# Building era, read off the pools' medians rather than as a straight line --
# and read at run time, see method_figures.eras(). The levels are the medians
# normalised to 1900-29.
#
# The fall is monotonic but anything but even. Between 1900 and 1960 the curve
# is almost flat, and between 1930 and 1990 it falls steeply. A straight line --
# the first attempt gave -21 809 kr per year -- therefore adds value for every
# year backwards even inside an era where the market makes no distinction at
# all: a building from 1840 got over a million more than one from 1889, though
# both trade the same.
ERAS = method_figures.eras()["tabell"]
ERA_CAP = 0.40          # cap on the combined era adjustment


def era_level(ar):
    if not ar:
        return None
    for grans, level in ERAS:
        if ar < grans:
            return level
    return ERAS[-1][1]


# Fee factor: a low fee is capitalised into the price, roughly 200 kr of price
# per krona of monthly fee. The figure is ASSUMED and not estimated, and it is
# to stay that way even when the estimate happens to point the right way.
#
# The reason is that the regression's fee coefficient is not the effect we want
# to adjust for. It carries the covariance -- larger and better flats have
# higher fees -- and not the fee's own influence on what a buyer pays. How
# unreliable it is shows in its changing sign with the material: on the previous
# material it gave +237 kr/kr, that is, a high fee going with a HIGH price, and
# on the current one -238 kr/kr. Had the model followed the estimate the
# adjustment would have pointed the wrong way in the previous run and the right
# way in this one, for reasons having nothing to do with fees. The same kind of
# carve-out as the plot coefficient in the house analysis: try_terms.py reports
# the estimate, the model does not use it.
FEE_CAPITALISATION = 200.0   # kr of price per krona of monthly fee
FEE_CAP = 0.08

# Fittings, estimated from the enriched comparables at run time -- see
# method_figures.fittings() for the specification.
#
# The signs are what one would expect and the amounts reasonable against a price
# level around 9-10 MSEK, but the three terms are not equally well founded. A
# lift is present in nearly nine of ten enriched rows, so it is estimated from a
# handful of counter-examples and moves sharply between runs. That should be
# written out in the report rather than hidden.
#
# Note that Booli lists what is present, not what is absent: an empty list means
# "don't know" and not "none of these". The adjustment is therefore made only
# when both sides have a list to compare.
FITTINGS = method_figures.fittings()["koef"]


def _utrustning(o_am, r_am):
    """A krona adjustment for a difference in fittings.

    None when the material does not stretch to it.
    """
    if not o_am or not r_am:
        return 0.0
    d = 0.0
    for key, value_of in FITTINGS.items():
        d += ((1 if key in o_am else 0) - (1 if key in r_am else 0)) * value_of
    return d


# ---------------------------------------------------------------- preference
# This is NOT part of J and must never be counted into it.
#
# The market does not pay for height: the pools' medians show a deduction for
# the ground floor and then a flat curve (see FLOOR_LEVELS). The buyers want a
# high floor all the same and are prepared to pay for it. Both things are true
# at once, and they must stand separately -- J says what the market pays, the
# premium below what you are willing to bid beyond it for something you value
# more highly than others do.
#
# That the market does not price height is itself worth knowing: you are not
# competing with a field of bidders chasing the same thing, so the premium is a
# readiness you will seldom need to use -- not a cost you expect to incur.
#
# Both levels carry the same figure. The top floor was once worth twice the
# next-to-top one here, but the buyers do not separate them, and neither does
# the material -- the curve is flat from floor two and up.
PREFERENCE = {"overst": 0.02, "nast": 0.02}


def location(o):
    """Top, next-to-top, ground floor or middle -- relative to the building's
    height where that is known.
    """
    v, p = o.get("floor"), o.get("plan")
    if v is None:
        return None
    if v == 0:
        return "gatuplan"
    if p and v == p:
        return "overst"
    if p and v == p - 1:
        return "nast"
    return "mitt"


def preference_premium(o):
    """(andel, motivering). Laggs pa budtaket, aldrig pa J."""
    lg = location(o)
    if lg == "overst":
        return PREFERENCE["overst"], "overst i huset"
    if lg == "nast":
        return PREFERENCE["nast"], "nast oversta vaningen"
    return 0.0, ""


# Permanent characteristics the model cannot see: one percentage and one reason
# per object. This is not a general condition adjustment: the model already sees
# size, rooms, ground floor, era, lift, balcony, fireplace, location and time,
# and what fits there must not be counted again here. The entry is reserved for
# named, permanent characteristics -- which is why only three of seventeen
# objects appear.
#
# Two things are deliberately NOT here:
#
# Nybrogatan 73A is a bostadsforening and not a bostadsratt, which limits
# borrowing and places it outside the tenant-ownership act. That is a real
# objection and is reported as a Critical risk -- but the property went for
# 12.0 MSEK, 9.1 % over the asking price, so the market evidently did not
# charge for it. Applying a deduction would have been to overrule the only
# outcome we have.
#
# Torstenssonsgatan 8's ground floor already sits in the floor term and must
# not be deducted twice. The size of that deduction stood here as -6 % until
# the material said 3.6 %: a number transcribed out of one run ages without
# anything breaking. It now lives only in method_figures.floors(), which
# computes it from the pools' medians.
#
# The reasons are Swedish -- the report prints them.
OBJECT_FACTOR = {
 "kvarngatan22": (-0.12,
                  "2 rok på 91 kvm med stor del under snedtak, och direktverkande "
                  "el med självdrag i ett hus från 1840 – uppvärmningen ligger på "
                  "ägaren. Modellen räknar 91 kvm som 91 kvm och ser varken "
                  "rumsantalet mot ytan eller värmeslaget"),
 "frejgatan37": (-0.04,
                 "tomträtt, avgälden omförhandlas 2028"),
 "katarinabangata33": (-0.04,
                       "tomträtt, avgälden omförhandlas 2028"),
 "hornsbergsstrand21": (-0.04,
                        "tomträtt, avgälden räknas om 2030-01-01 – enligt den ekonomiska "
                        "planen från 2 536 till ca 2 868 tkr per år. Samma procentsats som de "
                        "två övriga tomträtterna: upplåtelseformen är densamma och beloppet "
                        "ligger i samma storleksordning per kvadratmeter"),
}


def _rum(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


ENRICHMENT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "raw", "berikning.json")


def read_pools(with_enrichment=True):
    """The pools, with fee and build year added where the enrichment reaches.

    The enrichment covers the comparables the model actually uses (see
    enrich.py). Rows outside it get a build year of None and fall out of the
    age term rather than being guessed at a year.

    The row keys stay Swedish: slutpriser.json and berikning.json are stored
    formats, and their consumers read r["avgift"].
    """
    with open(SOURCE_FILE, encoding="utf-8") as f:
        pd = json.load(f)
    if not with_enrichment or not os.path.exists(ENRICHMENT_FILE):
        return pd
    with open(ENRICHMENT_FILE, encoding="utf-8") as f:
        ber = json.load(f)
    for v in pd.values():
        # The keys here are the pool rows' and berikning.json's, not the fact
        # base's. Both are stored formats with Swedish spelling, and the consumers
        # read r["avgift"] -- see common/sources.py for the same rule about the
        # manifest.
        v["rader"] = [dict(r, avgift=ber.get(r.get("url") or "", {}).get("avgift"),
                           byggar=ber.get(r.get("url") or "", {}).get("byggar"),
                           amenities=ber.get(r.get("url") or "", {}).get("amenities"))
                      for r in v["rader"]]
    return pd


def without_own(slug, final_price, pooldata):
    """The pool with the property's own sale removed.

    A property that has sold ends up sooner or later in the final-price
    material for its own neighbourhood, and then the model values it partly
    against itself. That is harmless as long as it is not printed: the price
    picture is then used only as a comparison figure for the others. But the
    moment the sold property stands in the ranking with a price assessment of
    its own it becomes circular -- the model is allowed to see the answer before
    it guesses -- and that assessment is precisely the one the reader uses to
    judge how the remaining ones stand.

    The match is made on the first twelve characters of the address plus the
    price to the nearest thousand. Address alone would have taken out a
    neighbour's sale in the same building, which is a genuine comparison and
    should stay; price alone would have removed an unrelated property that
    happened to go for the same sum.

    The function used to live in method_figures.backtest(). It moved here when
    the report began to need the same filtering: two copies would sooner or
    later have given two different figures for the same property, and the
    difference would have been invisible.
    """
    stam = SUBJECTS[slug]["name"].split(",")[0].lower()[:12]
    return {k: dict(v, rader=[r for r in v["rader"]
                              if not (r["adress"].lower().startswith(stam)
                                      and abs(r["pris"] - final_price) < 1000)])
            for k, v in pooldata.items()}


def _subjekt():
    """The properties' own particulars, supplemented with Booli's where present.

    Over ALL and not only the active ones. An object that has fallen out of the
    listing list keeps its evidence (Task.md), and the model must be able to
    value it: the backtest in method_figures is run against the sold ones, and
    most of those have by now departed the list. Were SUBJECTS built only over
    the active objects the test would shrink every time the list changes,
    without anything breaking.
    """
    facts_of = sold.all_of([o["slug"] for o in ALL_OBJECTS])
    ut = {}
    for o in ALL_OBJECTS:
        f = facts_of.get(o["slug"]) or {}
        # The same parsing as for the comparables. The brokers' free text is messy
        # ("4 tr (av minst 5 + vind)", "Gatuplan", "1 (av okant antal)") and must not
        # be parsed one way here and another way in the pool.
        van, plan = N.floor(o.get("floor"))
        if van is None and f.get("vaning") is not None:
            van = f["vaning"]
        if plan is None and f.get("vaningar"):
            plan = f["vaningar"]
        build_year = f.get("byggar")
        if not build_year:
            m = re.search(r"(1[6-9]\d\d|20\d\d)", str(o.get("build_year") or ""))
            build_year = int(m.group(1)) if m else None
        ut[o["slug"]] = dict(
            slug=o["slug"], name=o["name"], boa=float(o["living_area"]), build_year=build_year,
            rooms=_rum(o["rooms"]), fee=float(o["fee"]),
            floor=van, plan=plan,
            pool=pools.OBJECT_POOL[o["slug"]][0],
            grov=pools.OBJECT_POOL[o["slug"]][1],
            amenities=f.get("amenities") or [],
            sald=f.get("sald", False), slutpris=f.get("slutpris"),
            asking_price=f.get("utgangspris") or o.get("asking_price"))
    return ut


SUBJECTS = _subjekt()


def months_since(iso):
    y, m, _ = [int(x) for x in iso.split("-")]
    return (HORIZON.year - y) * 12 + (HORIZON.month - m)


def _hits(comparable_rows, o, window, band):
    ut = []
    for r in comparable_rows:
        if months_since(r["datum"]) > window:
            continue
        if abs(r["boa"] - o["boa"]) > band * o["boa"]:
            continue
        if r["rum"] is not None and o["rooms"] is not None \
                and abs(r["rum"] - o["rooms"]) > ROOM_SPREAD:
            continue
        ut.append(r)
    return ut


def select(comparable_rows, o):
    """Two ladders per Task.md. Time is widened before size.

    Returns (window, band, selection). If no step reaches TARGET_COMPARABLES,
    the first that at least reaches MIN_COMPARABLES is taken; if that fails too
    the widest step is returned and value_of() falls back on median +/- 5 %.
    """
    smallest_usable = None
    for band in BAND_LADDER:
        for window in WINDOW_LADDER:
            sub = _hits(comparable_rows, o, window, band)
            if len(sub) >= TARGET_COMPARABLES:
                return window, band, sub
            if len(sub) >= MIN_COMPARABLES and smallest_usable is None:
                smallest_usable = (window, band, sub)
    if smallest_usable:
        return smallest_usable
    f, b = WINDOW_LADDER[-1], BAND_LADDER[-1]
    return f, b, _hits(comparable_rows, o, f, b)


# ---------------------------------------------------------------- same building
# A sale in the same stairwell is a better verdict than one in the same
# district: location, building, association, era, lift and stairwell are
# identical, and only the flat differs. The model used to weight such a row
# exactly like any other, so the neighbour's sale disappeared into an average of
# fifteen.
#
# The weight is used only when there are at least two sales in the building. On
# a single row it is too brittle: it may equally reflect an unusually fine flat
# or an unusually eager buyer, and there is no way to see which. It is then
# reported alongside J instead, so the deviation is visible without steering the
# figure.
SAME_BUILDING_WEIGHT = 4       # one row in the same building weighs as four in the pool
SAME_BUILDING_MIN = 2        # at least this many before the weight may be used
SAME_BUILDING_BAND = 0.50    # a larger size difference than this becomes pure extrapolation

_NR = __import__("re").compile(r"^(.+?)\s*(\d+)")


def _address_key(adress):
    m = _NR.match(adress or "")
    return (m.group(1).strip().lower(), m.group(2)) if m else ((adress or "").lower(), "")


def same_building(o, comparable_rows):
    """Salda i samma hus, inom en rimlig storleksskillnad."""
    key = _address_key(o["name"].split(",")[0])
    return [r for r in comparable_rows
            if _address_key(r["adress"]) == key
            and abs(r["boa"] - o["boa"]) <= SAME_BUILDING_BAND * o["boa"]]


def cap_to(selection, o, cap=None):
    """De narmaste jamforelseobjekten, i forsta hand i storlek och sedan i tid."""
    cap = CAP if cap is None else cap
    if not cap or len(selection) <= cap:
        return selection
    return sorted(selection,
                  key=lambda r: (abs(r["boa"] - o["boa"]), months_since(r["datum"])))[:cap]


def adjust(r, o, k_boa):
    """One comparable restated onto the property's characteristics."""
    d_boa = (o["boa"] - r["boa"]) * k_boa
    d_build_year = 0.0
    e_o, e_r = era_level(o.get("build_year")), era_level(r.get("byggar"))
    if e_o and e_r:
        kvot = max(1 - ERA_CAP, min(1 + ERA_CAP, e_o / e_r))
        d_build_year = r["pris"] * (kvot - 1)
    d_utr = _utrustning(o.get("amenities"), r.get("amenities"))
    bas = r["pris"] + d_boa + d_build_year + d_utr
    f_tid = (1 + TREND) ** months_since(r["datum"])

    f_van = 1.0
    nv_o, nv_r = floor_level(o.get("floor")), floor_level(r.get("vaning"))
    if nv_o is not None and nv_r is not None:
        f_van += nv_o - nv_r

    f_avg = 1.0
    if r.get("avgift") and o.get("fee"):
        d = (r["avgift"] - o["fee"]) * FEE_CAPITALISATION
        f_avg += max(-FEE_CAP, min(FEE_CAP, d / bas if bas else 0))

    f_obj = 1 + OBJECT_FACTOR.get(o["slug"], (0.0, ""))[0]
    just = bas * f_tid * f_van * f_avg * f_obj
    return dict(r, d_boa=d_boa, d_byggar=d_build_year, d_utr=d_utr, f_tid=f_tid, f_van=f_van,
                f_avg=f_avg, just=just)


def value_of(slug, pooldata=None, k_boa=None):
    o = SUBJECTS[slug]
    pd = pooldata if pooldata is not None else read_pools()
    comparable_rows = pd[o["pool"]]["rader"]
    if k_boa is None:
        from pool_regression import k_for_group
        k_boa = k_for_group(o["grov"])
    window, band, selection = select(comparable_rows, o)
    selection = cap_to(selection, o)
    rows = [adjust(r, o, k_boa) for r in selection]

    # Salda i samma hus, aven de som faller utanfor storleksbandet.
    same_building_hits = [adjust(r, o, k_boa) for r in same_building(o, comparable_rows)]
    same_building_median = percentiles([h["just"] for h in same_building_hits])[1] if same_building_hits else None

    # Weight only when there are enough -- see SAME_BUILDING_MIN.
    just = [r["just"] for r in rows]
    weighted = len(same_building_hits) >= SAME_BUILDING_MIN
    if weighted:
        in_selection = {(h["adress"], h["datum"], h["pris"]) for h in same_building_hits}
        just = [r["just"] for r in rows
                if (r["adress"], r["datum"], r["pris"]) not in in_selection]
        just += [h["just"] for h in same_building_hits] * SAME_BUILDING_WEIGHT
    if len(just) >= MIN_COMPARABLES:
        lo, med, hi = percentiles(just)
        fallback = False
    else:
        med = percentiles(just)[1] if just else 0.0
        lo, hi = med * (1 - THIN_SPREAD), med * (1 + THIN_SPREAD)
        fallback = True
    meta = dict(window=window, band=band, n=len(rows), fallback=fallback,
                hus=same_building_hits, hus_n=len(same_building_hits), hus_med=same_building_median, hus_viktat=weighted,
                capped=len(_hits(comparable_rows, o, window, band)) > len(rows),
                n_within=len(_hits(comparable_rows, o, window, band)),
                widened_time=window > WINDOW_LADDER[0],
                widened_band=band > BAND_LADDER[0],
                tunt=fallback or window > WINDOW_LADDER[0]
                or band > BAND_LADDER[0] or len(rows) < TARGET_COMPARABLES,
                k_boa=k_boa)
    return rows, lo, med, hi, meta


def sek(x):
    return "{:,}".format(int(round(x))).replace(",", " ")


if __name__ == "__main__":
    pd = read_pools()
    valda = sys.argv[1:] or list(SUBJECTS)
    for slug in valda:
        rows, lo, med, hi, meta = value_of(slug, pd)
        o = SUBJECTS[slug]
        flags = []
        if meta["widened_time"]:
            flags.append("window %d mo" % meta["window"])
        if meta["widened_band"]:
            flags.append("band +/-%d %%" % round(meta["band"] * 100))
        if meta["fallback"]:
            flags.append("median ±5 %")
        print("%-24s n=%-4d %s  P25 %s   median %s   P75 %s   %s"
              % (o["name"][:24], meta["n"],
                 "k=%s" % sek(meta["k_boa"]), sek(lo), sek(med), sek(hi),
                 ("← " + ", ".join(flags)) if flags else ""))
