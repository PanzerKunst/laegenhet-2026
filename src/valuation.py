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

Hence two ladders per AGENTS.md step 3, and time before size: an older final
price can be brought forward with the time factor and costs only precision,
whereas a wider band takes in properties that are something other than the one
being valued.

Every comparable is read twice. Once restated onto the property, as above, and
once through the asking price: our asking price times what the comparable went
for over its own. J is the percentiles of both readings together. The second
reading is there because the first cannot see light, outlook or condition and
the broker can -- the backtest's largest misses were all underestimates of
bright top-floor flats. The two readings weigh half each, and a selection with
too few ratios of its own reads the overbid off every pool instead. The rules
are in common/asking.py, shared with the house analysis.

Run directly:  python valuation.py [slug]
"""
import os
import sys
import json
import re
import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.stats import median, percentiles
from common import asking, time_index
sys.stdout.reconfigure(encoding="utf-8")

import pools, sold, method_figures, association
import normalise as N
from facts import ALL as ALL_OBJECTS, ASSOCIATION_ADDRESSES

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
# factor of the day, a fixed monthly rate, could only push UP (+3.7 % over six
# months), so the whole movement was selection reshuffling. Seven objects
# escalated simultaneously from the 6- to the 12-month window, so the step flag
# would have lit and pointed at a thin submarket when the cause was in fact an
# old fetch. Staleness disguised as market movement is the worst failure mode
# available.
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
# impossible to tell from the noise (the price index moves about half a point a
# month for no market reason); over it, it is flagged, because the answer then
# is to re-fetch and not to choose a better formula. The age itself is
# method_figures' evidence()["alder_man"]; what lives here is only the limit it
# is measured against.
DATA_AGE_FLAG = 1

# The time factor is the material's own price index and not a fixed monthly
# rate (uppdragsgivarnas beslut 2026-12-05). Until then every comparable was
# brought forward by 0.6 % a month, read once off Svensk Maklarstatistik, and a
# fixed rate can only push up: the day prices turn it would keep J -- and the
# maximum bid -- above what the market pays. The index is measured at run time
# in method_figures.price_index(), falls when the market falls, and is never
# projected past the latest month the material shows. The rules are in
# common/time_index.py, shared with the house analysis.
TIME_INDEX = method_figures.price_index()["index"]
HORIZON_MONTH = time_index.month_of(HORIZON.isoformat())

# The asking-price reading's overbids come from the last three calendar months
# only -- the valuation month and the two before it, so an age of at most two by
# months_since() (uppdragsgivarnas beslut 2026-12-05). When a market turns the
# overbid falls before the prices do, and a reading that took its overbids from
# up to eighteen months back would go on lifting J with the market's old
# appetite. On the 204 sold flats, valued as of their sale, this and the price
# index together moved the bias from +4.5 to +3.9 % and the mean error from 7.6
# to 7.3 %; counting the window as the ladder does (age three) gave +4.2 and
# 7.5 %, and was not taken.
OVERBID_MAX_AGE = 2

# The ladders. Time before size -- see the module docstring.
WINDOW_LADDER = (6, 12, 18)
BAND_LADDER = (0.15, 0.25, 0.35)
ROOM_SPREAD = 1.0
# A cap on the number of comparables. A pool can give 250 hits inside the band,
# and those furthest away in size add more noise than information -- the
# backtest against the sold objects is in practice unchanged between a cap of 10
# and no cap at all. The cap also makes the enrichment feasible: without it 806
# listing pages must be fetched.
#
# Sales that tie for the last place all come in (uppdragsgivarens beslut
# 2026-12-18), so a selection can be a little over the cap. Before that the order
# in slutpriser.json decided between them, and for Malmgardsvagen 28 shuffling
# sales of the same day moved the median by 6.5 %.
CAP = 15

TARGET_COMPARABLES = 5          # the level at which P25/P75 start to mean anything
MIN_COMPARABLES = 3          # below this the percentile rule is abandoned entirely
THIN_SPREAD = 0.05

# Floor factor, read off the pools' own medians rather than assumed -- and read
# at run time rather than once: see method_figures. The levels therefore do not
# sit here as numbers but are taken from the material every time the model runs.
#
# What that material shows is a deduction for the ground and first floors, not a
# premium for going higher: above floor one the curve is flat within the noise. That contradicts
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
# and read at run time, see method_figures.eras(). Each level is the era's median
# against 1900-29 inside one pool, and the median of that over the pools.
#
# A straight line -- the first attempt gave -21 809 kr per year -- adds value for
# every year backwards even inside an era where the market makes no distinction
# at all: a building from 1840 got over a million more than one from 1889, though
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


def _fittings(o_am, r_am):
    """A krona adjustment for a difference in fittings.

    None when the material does not stretch to it.
    """
    if not o_am or not r_am:
        return 0.0
    d = 0.0
    for key, value_of in FITTINGS.items():
        d += ((1 if key in o_am else 0) - (1 if key in r_am else 0)) * value_of
    return d


# ------------------------------------------------------------------ height
# There is no premium for a high floor, neither in J nor beside it.
#
# One stood here until 2026-09-20: +2 % on the bid ceiling for the top and the
# next-to-top floor, a statement about the buyers rather than about the market.
# It was removed on the client's instruction, and with it the last thing that
# separated the bid ceiling from J_high -- the ceiling is now the upper bound of
# the reasonable price and nothing else, which is what AGENTS.md's bid-ceiling
# rule said before step 6 was added.
#
# What the material says about height stands unchanged and is worth keeping in
# view: the pools' medians show a deduction for the ground floor and then a flat
# curve (see FLOOR_LEVELS). The market does not pay for height, so a high floor
# costs nothing extra -- it is a reason to rank a property higher, not to bid
# more for it.
#
# location() stays: which floor a property sits on is a fact about it that the
# report still uses -- the comparison section groups the top and next-to-top
# ones -- and it was never the premium, only what the premium keyed off.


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


# ------------------------------------------------------------------ forening
# I en bostadsratt sitter de tunga posterna i foreningen, och fram till 2026-09-22
# sag modellen bara avgiften -- alltsa vad skulden kostar i manaden i dag, inte
# hur stor den ar. Tva bostader med samma yta, samma epok och samma avgift fick
# darmed samma prisbild fast den ena foreningen var skuldfri och den andra lag
# pa 16 946 kr/kvm.
#
# Termen ar ensidig och kan inte vara nagot annat: jamforelseobjektens
# foreningar ar okanda for oss. Den gar darfor fran typisk forening till den har
# foreningen, och "typisk" ar materialets egen median. Hela motiveringen,
# inklusive vad som medvetet inte ligger i den, star i association.py. Sedan
# 2026-09-24 dras den i justified_value() och inte i J.
#
# Den overlappar med avgiftsfaktorn med flit: avgiften bar vad skulden kostar
# nu, foreningstermen vad den kostar sedan -- omsattning till hogre ranta och
# amortering som dagens avgift inte tacker. Overlappet ar skalet till att bada
# ar kapade.
def _association_deduction(slug):
    if slug not in _ASSOCIATION:
        _ASSOCIATION[slug] = association.deduction(slug)
    return _ASSOCIATION[slug]


_ASSOCIATION = {}


def _rooms(v):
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
    pd = N.read_pools(SOURCE_FILE)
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
                           amenities=ber.get(r.get("url") or "", {}).get("amenities"),
                           utgangspris=ber.get(r.get("url") or "", {}).get("utgangspris"))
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


def _subjects():
    """The properties' own particulars, supplemented with Booli's where present.

    Over ALL and not only the active ones. An object that has fallen out of the
    listing list keeps its evidence (AGENTS.md), and the model must be able to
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
            rooms=_rooms(o["rooms"]), fee=float(o["fee"]),
            floor=van, plan=plan,
            pool=pools.OBJECT_POOL[o["slug"]][0],
            grov=pools.OBJECT_POOL[o["slug"]][1],
            # A flat on request that is not on Booli has no page to read its
            # fittings off, and carries them by hand in Booli's own keys -- see
            # facts.ON_REQUEST. Without them it would be valued as a flat with
            # neither lift nor balcony.
            amenities=f.get("amenities") or o.get("amenities") or [],
            sald=f.get("sald", False), slutpris=f.get("slutpris"),
            asking_price=f.get("utgangspris") or o.get("asking_price"),
            # Booli shows a developer's fixed price as utgangspris like any
            # other; only the fact base knows it is not one.
            fast_pris=bool(o.get("fast_pris")))
    return ut


SUBJECTS = _subjects()


def months_since(iso):
    y, m, _ = [int(x) for x in iso.split("-")]
    return (HORIZON.year - y) * 12 + (HORIZON.month - m)


def time_factor_to(month):
    """time_factor(iso) bringing a sale to the running month `month` with the price index."""
    return lambda iso: time_index.factor(TIME_INDEX, time_index.month_of(iso), month)


def to_horizon(iso):
    """The report's time factor: a sale brought to the material's latest month."""
    return time_index.factor(TIME_INDEX, time_index.month_of(iso), HORIZON_MONTH)


def _hits(comparable_rows, o, window, band, age=months_since):
    ut = []
    for r in comparable_rows:
        if age(r["datum"]) > window:
            continue
        if abs(r["boa"] - o["boa"]) > band * o["boa"]:
            continue
        if r["rum"] is not None and o["rooms"] is not None \
                and abs(r["rum"] - o["rooms"]) > ROOM_SPREAD:
            continue
        ut.append(r)
    return ut


def select(comparable_rows, o, age=months_since):
    """Two ladders per AGENTS.md. Time is widened before size.

    Returns (window, band, selection). If no step reaches TARGET_COMPARABLES,
    the first that at least reaches MIN_COMPARABLES is taken; if that fails too
    the widest step is returned and value_of() falls back on median +/- 5 %.

    age(iso) is a row's distance in months: its age at HORIZON in the report,
    the gap to the priced sale in backtest.py.
    """
    smallest_usable = None
    for band in BAND_LADDER:
        for window in WINDOW_LADDER:
            sub = _hits(comparable_rows, o, window, band, age)
            if len(sub) >= TARGET_COMPARABLES:
                return window, band, sub
            if len(sub) >= MIN_COMPARABLES and smallest_usable is None:
                smallest_usable = (window, band, sub)
    if smallest_usable:
        return smallest_usable
    f, b = WINDOW_LADDER[-1], BAND_LADDER[-1]
    return f, b, _hits(comparable_rows, o, f, b, age)


# ------------------------------------------------------------ same association
# A sale in the same association is a better verdict than one in the same
# district: association and accounts are identical, and location and era nearly
# always are, so little but the flat differs. The model used to weight such a row
# exactly like any other, so the neighbour's sale disappeared into an average of
# fifteen.
#
# It first looked at the flat's own street number only, and an association on a
# corner has several. Rastavagen 8B showed what that cost (2026-11-05): three
# sales in its association, on two other streets, went unseen. The addresses are
# read off the association's documents, see facts.ASSOCIATION_ADDRESSES.
#
# The full weight is used only when there are at least two sales in the association.
# A single sale may equally reflect an unusually fine flat or an unusually eager
# buyer, and there is no way to see which, so it gets a smaller weight, and only
# when it is close in size. Further away it is reported alongside J instead, so the
# deviation is visible without steering the figure.
#
# A lone sale steered nothing at all until 2026-11-05, on the argument above. Priced
# over the material, the argument did not hold: the double weight lowered the error
# on the sales with exactly one such sale, in every random half of the associations.
# The sold flats could not tell the two rules apart, so the weight is the cautious
# one -- four times gained more and moved the flats further on the same evidence.
SAME_ASSOCIATION_WEIGHT = 4       # one row in the same association weighs as four in the pool
SAME_ASSOCIATION_MIN = 2        # at least this many before that weight may be used
SAME_ASSOCIATION_BAND = 0.50    # a larger size difference than this becomes pure extrapolation
SAME_ASSOCIATION_SINGLE_WEIGHT = 2      # a lone sale, when it is close in size
SAME_ASSOCIATION_SINGLE_BAND = 0.15     # what close in size means for a lone sale

_HOUSE_NUMBER = __import__("re").compile(r"^(.+?)\s*(\d+)")


def _address_key(adress):
    m = _HOUSE_NUMBER.match(adress or "")
    return (m.group(1).strip().lower(), m.group(2)) if m else ((adress or "").lower(), "")


def _association_keys(o):
    """The address keys of o's association: its own, and those its documents name.

    A row in backtest.py has no slug and no documents, so it has only its own
    address -- the test weights a narrower set of sales than the report does.
    """
    keys = {_address_key(o["name"].split(",")[0])}
    for street, numbers in ASSOCIATION_ADDRESSES.get(o.get("slug"), {}).items():
        keys.update((street.lower(), str(n)) for n in numbers)
    return keys


def same_association(o, comparable_rows):
    """Salda i samma forening, inom en rimlig storleksskillnad."""
    keys = _association_keys(o)
    return [r for r in comparable_rows
            if _address_key(r["adress"]) in keys
            and abs(r["boa"] - o["boa"]) <= SAME_ASSOCIATION_BAND * o["boa"]]


def association_weight(o, hits):
    """How many rows each of the association's sales counts as; 0 when it steers nothing."""
    if len(hits) >= SAME_ASSOCIATION_MIN:
        return SAME_ASSOCIATION_WEIGHT
    if hits and abs(hits[0]["boa"] - o["boa"]) <= SAME_ASSOCIATION_SINGLE_BAND * o["boa"]:
        return SAME_ASSOCIATION_SINGLE_WEIGHT
    return 0


def _sale_key(r):
    return N.sale_key(r)


def _with_known_year(hits, comparable_rows):
    """An association's sales, each with its building's year where any sale there has it.

    The enrichment reaches some rows and not others, and a row without a year gets
    no era term. In an association with buildings of two eras that split one
    building's sales in two: Renstiernas gata 28 (2026-11-05) has buildings from 1884
    and 1981, and Asogatan 164 was restated with a large era term on two sales and
    none on the third, which alone set J_low. Only the association's sales take the
    year this way: they are the rows where one building's sales are read together.
    """
    years = {}
    for r in comparable_rows:
        if r.get("byggar"):
            years.setdefault(_address_key(r["adress"]), []).append(r["byggar"])
    out = []
    for r in hits:
        known = years.get(_address_key(r["adress"]))
        out.append(dict(r, byggar=int(median(known))) if known and not r.get("byggar") else r)
    return out


def cap_to(selection, o, cap=None, age=months_since):
    """De narmaste jamforelseobjekten, i forsta hand i storlek och sedan i tid.

    Alla som delar sista platsen kommer med, se CAP.
    """
    cap = CAP if cap is None else cap
    if not cap or len(selection) <= cap:
        return selection
    def nearness(r):
        # Newest first within the same month of age. No stable-sort remainder:
        # two rows alike in all three are a tie, and both stay or both go.
        return (abs(r["boa"] - o["boa"]), age(r["datum"]),
                -int(r["datum"].replace("-", "")))
    ordered = sorted(selection, key=nearness)
    last = nearness(ordered[cap - 1])
    return [r for r in ordered if nearness(r) <= last]


def adjust(r, o, k_boa, time_factor=to_horizon):
    """One comparable restated onto the property's characteristics.

    time_factor(iso) is what the price index says a sale from that date is worth
    in the valuation month -- the material's latest month in the report, the
    priced sale's own month in backtest.py and in the test against the sold
    flats. Below 1 for a sale made when prices were higher.
    """
    d_boa = (o["boa"] - r["boa"]) * k_boa
    d_build_year = 0.0
    e_o, e_r = era_level(o.get("build_year")), era_level(r.get("byggar"))
    if e_o and e_r:
        kvot = max(1 - ERA_CAP, min(1 + ERA_CAP, e_o / e_r))
        d_build_year = r["pris"] * (kvot - 1)
    d_utr = _fittings(o.get("amenities"), r.get("amenities"))
    bas = r["pris"] + d_boa + d_build_year + d_utr
    f_tid = time_factor(r["datum"])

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

    # Foreningstermen drogs har fram till 2026-09-24, pa varje rad. Den ligger nu
    # i justified_value() och inte i bedomt slutpris -- se dar varfor.
    return dict(r, d_boa=d_boa, d_byggar=d_build_year, d_utr=d_utr, f_tid=f_tid, f_van=f_van,
                f_avg=f_avg, just=just)


def _range(values):
    """(P25, median, P75, fallback) -- the percentile rule and its thin fallback."""
    if len(values) >= MIN_COMPARABLES:
        return percentiles(values) + (False,)
    med = percentiles(values)[1] if values else 0.0
    return med * (1 - THIN_SPREAD), med, med * (1 + THIN_SPREAD), True


def value_of(slug, pooldata=None, k_boa=None, as_of=None):
    """The property's J from its own pool.

    as_of (an ISO date) values it as of that day instead of as of the
    material's latest month: only sales made up to that day, their ages counted
    from it, the price index brought to its month, and the pooled overbids of
    the months before it. That is how the test against the sold flats values
    them (method_figures.backtest(), uppdragsgivarnas beslut 2026-12-05). Valued
    as of today, a flat sold in September was read against comparables sold
    after it and at December's price level, and the test looked better than it
    was: 7.2 against 7.6 % mean error on the 204 sold.
    """
    o = SUBJECTS[slug]
    pd = pooldata if pooldata is not None else read_pools()
    if k_boa is None:
        from pool_regression import k_for_group
        k_boa = k_for_group(o["grov"])
    if as_of is None:
        return value_from(o, pd[o["pool"]]["rader"], k_boa, pooled_ratios=pooled_ratios(pd))
    month = time_index.month_of(as_of)
    rows = [r for r in pd[o["pool"]]["rader"] if r["datum"] <= as_of]
    return value_from(o, rows, k_boa, age=lambda iso: month - time_index.month_of(iso),
                      time_factor=time_factor_to(month), pooled_ratios=pooled_ratios(pd, as_of))


def pooled_ratios(pooldata, as_of=None):
    """Final over asking for every enriched sale in every pool, within OVERBID_MAX_AGE.

    What a flat reads its overbid off when fewer than asking.MIN_RATIOS of
    its own comparables carry an asking price -- see common/asking.py. Every
    pool and not the flat's own district: the point is to have enough sales,
    and a selection short of ratios is usually a thin one. Taken from the
    pooldata the caller passes, so that without_own() removes a sold flat's
    own sale here too. Counted back from the material's latest month, or from
    as_of (an ISO date) and with nothing after it.
    """
    month = HORIZON_MONTH if as_of is None else time_index.month_of(as_of)
    within = [r for v in pooldata.values() for r in v["rader"]
              if (as_of is None or r["datum"] <= as_of)
              and month - time_index.month_of(r["datum"]) <= OVERBID_MAX_AGE
              and r.get("utgangspris")]
    # Booli's areas overlap: a sale in three pools is one overbid (N.each_sale_once).
    return [q for r in N.unique(within)
            for q in [asking.ratio(r["pris"], r.get("utgangspris"))] if q]


def value_from(o, comparable_rows, k_boa, age=months_since, time_factor=to_horizon,
               pooled_ratios=None):
    """value_of() for any property o against any pool rows.

    Split out so that backtest.py prices a pool row from the rest of its pool
    with the report's own selection, weighting and adjustment. age is as in
    select() -- months_since() in the report -- and time_factor as in adjust().
    pooled_ratios is the overbid material for a selection with too few ratios
    of its own. Only comparables no older than OVERBID_MAX_AGE by age() give the
    asking-price reading its overbids.
    """
    window, band, selection = select(comparable_rows, o, age)
    selection = cap_to(selection, o, age=age)

    # Salda i samma forening, aven de som faller utanfor storleksbandet.
    association_rows = _with_known_year(same_association(o, comparable_rows), comparable_rows)
    with_year = {_sale_key(r): r for r in association_rows}
    rows = [adjust(with_year.get(_sale_key(r), r), o, k_boa, time_factor) for r in selection]
    association_hits = [adjust(r, o, k_boa, time_factor) for r in association_rows]
    association_median = percentiles([h["just"] for h in association_hits])[1] if association_hits else None

    # See SAME_ASSOCIATION_MIN and SAME_ASSOCIATION_SINGLE_BAND for when the weight applies.
    just = [r["just"] for r in rows]
    weight = association_weight(o, association_hits)
    if weight:
        in_selection = {_sale_key(h) for h in association_hits}
        just = [r["just"] for r in rows if _sale_key(r) not in in_selection]
        just += [h["just"] for h in association_hits] * weight
    # The asking-price reading: every comparable with both an asking and a final
    # price reads the property a second time, as our asking price times what that
    # comparable went for over its own -- see common/asking.py. It takes no
    # adjustment, OBJECT_FACTOR included: the broker has priced the leasehold and
    # the sloping ceilings into the asking price already. A developer's fixed
    # price (fast_pris in the fact base) is never read this way; see
    # common/asking.py for why. Only the comparables sold within OVERBID_MAX_AGE
    # give an overbid; an older one still counts as a restated comparable.
    for r in rows:
        r["kvot"] = asking.ratio(r["pris"], r.get("utgangspris"))
        r["kvot_ny"] = r["kvot"] if age(r["datum"]) <= OVERBID_MAX_AGE else None
    utg = asking.combine(just, o.get("asking_price"), [r["kvot_ny"] for r in rows],
                         pooled_ratios=pooled_ratios, fixed_price=bool(o.get("fast_pris")))
    for r in rows:
        r["via_utg"] = (o["asking_price"] * r["kvot_ny"]
                        if utg["used"] and not utg["pooled"] and r["kvot_ny"] else None)
    jmf_lo, jmf_med, jmf_hi, _ = _range(just)
    lo, med, hi, fallback = _range(utg["values"])
    meta = dict(window=window, band=band, n=len(rows), fallback=fallback,
                utg=utg, jmf=(jmf_lo, jmf_med, jmf_hi), just=just,
                hus=association_hits, hus_n=len(association_hits), hus_med=association_median, hus_viktat=bool(weight), hus_vikt=weight,
                capped=len(_hits(comparable_rows, o, window, band, age)) > len(rows),
                n_within=len(_hits(comparable_rows, o, window, band, age)),
                widened_time=window > WINDOW_LADDER[0],
                widened_band=band > BAND_LADDER[0],
                tunt=fallback or window > WINDOW_LADDER[0]
                or band > BAND_LADDER[0] or len(rows) < TARGET_COMPARABLES,
                k_boa=k_boa)
    return rows, lo, med, hi, meta


# ------------------------------------------------------------ motiverat varde
# Tre lager: bedomt slutpris ar vad marknaden sannolikt betalar, motiverat
# varde vad bostaden ar vard for oss, och maxbudet ar det hogre av J_hog och
# det motiverade vardets ovre grans (uppdragsgivarens beslut 2026-11-16; galler
# lagenhetsanalysen, inte husanalysen). Ingen budgetarm.
#
#     Bedomt slutpris = J_lag ... J_hog                    (value_of ovan)
#     Motiverat varde = J_x - premie - foreningsavdrag
#     Maxbud          = max(J_hog, motiverat varde_hog)    (max_bid nedan)
#
# Foreningsavdraget lag fram till 2026-09-24 i J, dragit pa varje
# jamforelserad. Det flyttades hit darfor att provet mot de salda inte markte
# det: medelfelet var detsamma med och utan termen, med en hundradels
# procentenhets skillnad. Marknaden i materialet betalar alltsa inte
# synbart for foreningens skuld, och en term som inte forutsager slutpriset
# hor inte hemma i ett tal som kallas bedomt slutpris. Den ar en utsaga om vad
# skulden ar vard for den som tar over den -- och darmed precis vad motiverat
# varde ar till for. Det ar ocksa skalet till att backtestet inte langre har
# nagot veto over den: provet mater det forsta lagret och inte det andra.
#
# Kapningen sker mot det belopp termen dras ifran, som nar den lag pa raderna,
# men nu mot J_lag och J_hog var for sig i stallet for mot varje rad.
#
# Bostadens egen renovering ar ingen term (uppdragsgivarens beslut 2026-12-02).
# Fran 2026-09-24 drogs R = 0,7 x akut + 0,2 x vardehojande har, ur tabellen
# facts.RENOVATION. Uppdragsgivarna ar handiga och renoveringsbehov ska inte
# raknas emot en bostad; skicket nar J bara genom utgangsprislasningen, och
# kostnaden star som prosa i bostadens avsnitt. Husanalysen har kvar sin R.


PREMIUM_SHARE = 0.5     # how much of J above the comparables we pay for; chosen, not estimated


def _premium(j, comparable):
    """What we do not pay for of J above the comparables, in kronor; 0 at or below them.

    J takes half its weight from the asking price, and that half is usually right
    about the market: J stays close to the final price where the asking price lies
    well above the comparables. But what the market pays for a buyer who wants the
    flat now is not what it is worth to someone who may sell it again, and a high
    asking price lifted the maximum bid krona for krona. So only part of what J adds
    above the comparables counts here (client's decision 2026-11-05). J is untouched,
    so the test against the sold flats cannot judge the share: it is a choice about
    how much to pay, like the weights in the ranking.
    """
    return (1 - PREMIUM_SHARE) * (j - comparable) if j > comparable else 0.0


def max_bid(j_hog, v_hog):
    """Maxbudet: det hogre av det bedomda slutprisets och det motiverade vardets
    ovre granser (uppdragsgivarens beslut 2026-11-16).

    Fram till dess var maxbudet det motiverade vardets ovre grans och inget
    annat, och lag det under det forvantade slutpriset flaggades bostaden som
    sannolikt overbjuden. Nu ar maxbudet aldrig lagre an J_hog: premien och
    foreningsavdraget sanker det motiverade vardet men inte budet, och
    lyfter det bara dar motiverat varde gar over J_hog -- en forening battre
    an materialets median med mer an premien. Flaggan togs bort i
    samma beslut, eftersom maxbudet inte langre kan hamna under det
    forvantade slutpriset. Galler lagenhetsanalysen; husanalysen har kvar den
    gamla regeln. Vid fast pris finns inget maxbud alls.
    """
    return max(j_hog, v_hog)


def justified_value(slug, lo, hi, med, comparables):
    """Motiverat varde ur J_lag och J_hog, mittvardet ur det forvantade
    slutpriset, och maxbudet (max_bid) ur J_hog och den ovre gransen.

    Mittvardet ar intervallets motsvarighet till medianen, som i husanalysen:
    samma avdrag dragna fran J_med, med termen kapad mot J_med. Det ar det tal
    rangordningstabellen trycker, och det styr inte maxbudet, som laser
    intervallets ovre granser.

    comparables ar (P25, median, P75) ur jamforelserna ensamma, meta["jmf"]. Det ar
    inget valfritt argument: ett anrop som glomde det skulle tyst raknas utan
    premieregeln. Saknas utgangsprislasning ar J jamforelserna, och premien ar noll.
    """
    p_lag, p_med, p_hog = _premium(lo, comparables[0]), _premium(med, comparables[1]), _premium(hi, comparables[2])
    f = _association_deduction(slug)

    def _f(j):
        return min(association.CAP * j, max(-association.CAP * j, f["kr"]))

    f_lag, f_med, f_hog = _f(lo), _f(med), _f(hi)
    v_hog = hi - p_hog - f_hog
    return dict(v_lag=lo - p_lag - f_lag, v_med=med - p_med - f_med,
                v_hog=v_hog, maxbud=max_bid(hi, v_hog),
                d_premie_lag=p_lag, d_premie_med=p_med, d_premie_hog=p_hog,
                d_forening_lag=f_lag, d_forening_med=f_med, d_forening_hog=f_hog,
                # Termen redovisas rat och inte kapad: det rata ar bostadens eget
                # tal. Att taket band ar en egen upplysning och ska synas.
                forening=f, forening_kapat=abs(f_lag - f["kr"]) > 1 or abs(f_hog - f["kr"]) > 1)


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
        mv = justified_value(slug, lo, hi, med, meta["jmf"])
        u = meta["utg"]
        if u["pooled"]:
            flags.append("poolad kvot (%d lokala)" % u["n_ratios"])
        elif not u["used"]:
            flags.append({asking.NO_ASKING_PRICE: "utan utgangspris",
                          asking.FIXED_PRICE: "fast pris"}.get(u["reason"],
                                                               "%d kvoter" % u["n_ratios"]))
        print("%-24s n=%-4d %s  P25 %s   median %s   P75 %s   V %s / %s / %s   maxbud %s   %s"
              % (o["name"][:24], meta["n"],
                 "k=%s" % sek(meta["k_boa"]), sek(lo), sek(med), sek(hi),
                 sek(mv["v_lag"]), sek(mv["v_med"]), sek(mv["v_hog"]),
                 "-" if o.get("fast_pris") else sek(mv["maxbud"]),
                 ("← " + ", ".join(flags)) if flags else ""))
        print("%-24s          jamforelser %s   utgangspris %s   (kvot %s, n=%d)"
              % ("", sek(meta["jmf"][1]), sek(u["asking"][1]) if u["used"] else "-",
                 ("%.3f" % u["ratio_median"]) if u["ratio_median"] else "-", u["n_ratios"]))
