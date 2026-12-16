# -*- coding: utf-8 -*-
"""Builds Analys lägenheter från <datum>.pdf.

The report covers the flats in the saved list (booli_list.py) that have a viewing on or after
the start date stored by showings.py, or have never been shown -- with none
planned yet -- and the flats asked for by name, and nothing else
(uppdragsgivarens beslut 2026-10-11, the start without an end since
2026-10-16, any viewing from the start and not only the first since
2026-10-20). Of those, the ones that pass SELECTION
below are ranked and get a section each; the rest are named in a short list
saying they were analysed and why they did not make it.

The report carries no history (the client's decision 2026-09-25): it describes
the situation as it stands and never what differs from a previous run -- no
added or departed objects, no per-object status, no changes of method, no
"sedan förra versionen". The statuses below are printed to the terminal and
drive the guard, but never reach the PDF. History belongs in comments,
CLAUDE.md and git. See AGENTS.md.

Incremental runs:
  Every object gets two fingerprints -- one over our own transcription and one
  over what the listing page itself says. They are stored in
  src/cache/objekt_fingerprints.json and compared against the cache on the next
  run:
    unchanged     the object section is reused as it stands from the fact base
    changed/new   the object is marked as updated and should be re-analysed
  The sections spanning several objects -- the ranking and the closing list --
  are always regenerated. The state machine itself lives in common/incremental.py.

Everything the reader sees is Swedish; the code around it is English. A string
that reaches the page is marked as such where it is defined.
"""
import os, re, sys, json, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import gallery, tables, neighbourhood
from common.fingerprint import sha
from common import final_prices
from common.text import normalise, listing_links

from facts import ACTIVE, DOCUMENT_COVERAGE  # noqa: E402
import facts as FACTS  # noqa: E402
import showings  # noqa: E402
import booli_list  # noqa: E402

# What the report analyses, ranks and prints: the properties in the saved list,
# and nothing else. A property that has left the list keeps its evidence in
# facts.ALL -- and a sale it closed still counts in the backtest -- but it gets
# no rank, no row and no section, and no
# later run re-reads it. Up to 2026-10-01 the departed were printed too, toned
# down, on the argument that they were what the remaining ones had to measure
# themselves against; by then most of the fifteen places had gone to properties
# nobody could bid on (uppdragsgivarens beslut 2026-10-01).

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image, PageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# The start date is the report's identity: two starts are two reports, and the
# file name says which one this is. From 2026-10-23 to 2026-11-16 there were
# two lists and two reports; there is one again (booli_list.py).
LIST_TITLE = booli_list.LIST_TITLE
START = showings.start()
OUT = os.path.join(ROOT, "Analys %s %s.pdf" % (LIST_TITLE, showings.file_label(START)))
IMAGE_DIR = os.path.join(HERE, "images")

# The monthly cost beside the maximum bid (beslut 2026-12-02). These are the
# client's assumptions, not estimates from the material, and Kort svar prints
# them so the reader sees what the figure rests on.
CASH = 5_000_000           # kontantinsats
INTEREST = 0.035           # assumed nominal mortgage rate
# Skattereduktion for underskott av kapital: 30 % of the interest up to
# 100 000 kr a year per borrower, 21 % above. Two borrowers share the loan, so
# the 30 % reaches twice that -- a flat 30 % undercounts the cost of a loan
# above some 5.7 MSEK at 3.5 %.
TAX_RELIEF = 0.30
TAX_RELIEF_ABOVE = 0.21
TAX_RELIEF_CAP = 100_000
BORROWERS = 2
# The amortisation requirement, only as far as the bank demands it: a share of
# the loan a year above each loan-to-value, the highest that applies. The
# stricter requirement on debt above 4.5 times income is left out -- the
# analysis knows no income.
AMORTISATION = ((0.70, 0.02), (0.50, 0.01))
# What the client can carry a month (beslut 2026-12-06). It does not touch the
# maximum bid, which says what the flat is worth: where the bid would cost more
# than this a month, the band prints beside it the highest price that does not
# (capped_bid()). Kept apart so that the report can still tell a flat priced
# above its value from one priced above the purse.
MONTHLY_CAP = 10_000

# ---------------------------------------------------------- colours / styles
DARK   = colors.HexColor("#1F3A2E")
ACCENT = colors.HexColor("#2E6B4F")
LIGHT   = colors.HexColor("#EAF1ED")
LIGHT2  = colors.HexColor("#F6F8F7")
GREY    = colors.HexColor("#5A6560")
RULE  = colors.HexColor("#C9D6CF")
# The background behind a toned-down row; see S["cell_d"].
DAMPBG = colors.HexColor("#EEF1F0")
RED    = colors.HexColor("#9B2C2C")
AMBER    = colors.HexColor("#8A6D1F")

# Risk level -> colour. The same ladder as the house analysis, so the two
# reports can be read against each other.
RISK_COLOUR = {"Kritisk": RED, "Hög": RED, "Medel": AMBER, "Låg": ACCENT}


def font(name, files):
    for f in files:
        p = os.path.join(r"C:\Windows\Fonts", f)
        if not os.path.exists(p):
            return False
    try:
        pdfmetrics.registerFont(TTFont(name, os.path.join(r"C:\Windows\Fonts", files[0])))
        pdfmetrics.registerFont(TTFont(name + "-B", os.path.join(r"C:\Windows\Fonts", files[1])))
        pdfmetrics.registerFont(TTFont(name + "-I", os.path.join(r"C:\Windows\Fonts", files[2])))
        from reportlab.pdfbase.pdfmetrics import registerFontFamily
        registerFontFamily(name, normal=name, bold=name + "-B", italic=name + "-I",
                           boldItalic=name + "-B")
        return True
    except Exception:
        return False


if font("Body", ["georgia.ttf", "georgiab.ttf", "georgiai.ttf"]):
    F, FRAME_BODY, FRAME_INNER = "Body", "Body-B", "Body-I"
else:
    F, FRAME_BODY, FRAME_INNER = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

if font("Head", ["seguisb.ttf", "segoeuib.ttf", "segoeuii.ttf"]):
    HEAD, HEAD_BOLD = "Head", "Head-B"
else:
    HEAD, HEAD_BOLD = FRAME_BODY, FRAME_BODY

S = {}
S["h1"]       = ParagraphStyle("h1", fontName=HEAD_BOLD, fontSize=17, leading=21, textColor=colors.white,
                               spaceBefore=0, spaceAfter=0)
S["h2"]       = ParagraphStyle("h2", fontName=HEAD_BOLD, fontSize=12.5, leading=16, textColor=DARK,
                               spaceBefore=9, spaceAfter=4)
S["h3"]       = ParagraphStyle("h3", fontName=HEAD_BOLD, fontSize=10, leading=13, textColor=ACCENT,
                               spaceBefore=7, spaceAfter=3)
S["p"]        = ParagraphStyle("p", fontName=F, fontSize=9.2, leading=13.4, textColor=colors.HexColor("#1B211E"),
                               alignment=TA_JUSTIFY, spaceAfter=5)
S["pS"]       = ParagraphStyle("pS", parent=S["p"], fontSize=8.4, leading=12)
S["li"]       = ParagraphStyle("li", parent=S["p"], leftIndent=9, bulletIndent=1, spaceAfter=3.5)
S["cell"]     = ParagraphStyle("cell", fontName=F, fontSize=8.2, leading=11)
# The toned-down cell style common/tables.py asks for. No row uses it since
# 2026-10-16: what can no longer be bought has no row in the ranking.
S["cell_d"]     = ParagraphStyle("cell_d", parent=S["cell"], textColor=GREY)
S["cell_r"]     = ParagraphStyle("cell_r", parent=S["cell"], alignment=TA_RIGHT)
S["cellH"]    = ParagraphStyle("cellH", fontName=HEAD_BOLD, fontSize=8.2, leading=11, textColor=colors.white)
S["bild"]     = ParagraphStyle("bild", fontName=FRAME_INNER, fontSize=7.2, leading=9, textColor=GREY,
                               alignment=TA_CENTER)
S["fot"]      = ParagraphStyle("fot", fontName=F, fontSize=7.4, leading=10, textColor=GREY)
S["lead"]     = ParagraphStyle("lead", parent=S["p"], fontSize=10, leading=15, textColor=DARK)


def P(t, st="p"):
    return Paragraph(t, S[st])


def kr(v):
    if v is None:
        return "–"
    return "{:,.0f}".format(v).replace(",", "\u00a0") + " kr"


def kr_model(v):
    """The model's own amounts, rounded to the nearest ten thousand.

    J is a percentile of fifteen restated final prices. Seven significant
    figures assert a precision it does not have, and running text in which
    every price ends in "9 271 056 kr" is hard to read besides. Asking prices
    and final prices are exact amounts from the source and are never rounded --
    those are written with kr().
    """
    return kr(None if v is None else round(v, -4))


def num(v, dec=0):
    if v is None:
        return "–"
    s = ("{:,.%df}" % dec).format(v).replace(",", "\u00a0")
    return s.replace(".", ",")


def mkr(v):
    """A model amount in Mkr with two decimals -- the ten thousand of kr_model()."""
    return num(v / 1e6, 2)


# ---------------------------------------------------------------- the model
# The price range comes from valuation.py and not from handwritten numbers in
# facts.py. That is the same device the house analysis uses: the model is the
# only source of J, so the figures in the text and the figures in the model
# cannot drift apart.
#
# Three layers since 2026-09-24, as in the house analysis: bedomt slutpris
# (J_low-J_high, what the market pays), motiverat varde (J minus part of what
# it adds above the comparables, the association term and the flat's own
# renovation, what it is worth to us) and
# the maximum bid, which is the upper bound of the justified value and nothing
# else -- no premium for a high floor (removed 2026-09-20). There is no budget
# either: the frame was removed from both analyses on 2026-10-23.
import valuation as VL  # noqa: E402
import association  # noqa: E402
import sold  # noqa: E402
import prebuild_check  # noqa: E402
import rank_check  # noqa: E402
from facts import ALL as ALL_OBJECTS  # noqa: E402
import fingerprints  # noqa: E402
from common import incremental  # noqa: E402
import document_set  # noqa: E402
import document_watch  # noqa: E402

_POOL = VL.read_pools()
# The listing pages' own particulars. Needed already in enrich() for days on
# market, and for a property still in the list that has sold, the final price.
_BOOLI = sold.all_of([o["slug"] for o in ACTIVE])


def model(o):
    """J_low, median, J_high, the justified value and the selection metadata.

    The maximum bid is maxbud, valuation.max_bid(): the higher of J_high and
    v_hog (client's decision 2026-11-16). It is carried as a field because it
    is no longer the same number as either bound; it is computed in one place,
    justified_value(), and read from there everywhere. A fixed price has no
    maximum bid, and the field is then not read.

    For a sold property its own sale is cleared out of the pool
    (valuation.without_own). That used to be done only in the backtest, because
    the report printed no price assessment for the sold ones: they sat in a
    section of their own and were compared against the outcome there. Now they
    stand in the ranking with their price assessment beside the remaining ones,
    and then the figure has to be clean -- otherwise the reader compares a guess
    against a property the model has already seen the answer for, and the sold
    one looks more accurate than the model is.

    It also means the table's median and the backtest's are the same number.
    They used to be two, computed over different sets, standing in the same
    document without being said to differ -- precisely the failure
    method_figures.backtest() was written to close.
    """
    pool = _POOL
    f = _BOOLI.get(o["slug"]) or {}
    if f.get("sald") and f.get("slutpris"):
        pool = VL.without_own(o["slug"], f["slutpris"], _POOL)
    rows, lo, median, hi, meta = VL.value_of(o["slug"], pool)
    mv = VL.justified_value(o["slug"], lo, hi, median, meta["jmf"])
    return dict(jmf=rows, pris_lag=lo, pris_med=median, pris_hog=hi, meta=meta,
                v_lag=mv["v_lag"], v_med=mv["v_med"], v_hog=mv["v_hog"], maxbud=mv["maxbud"], mv=mv)


# ------------------------------------------------------- derived figures
def enrich(o):
    o = dict(o)
    o.update(model(o))
    up = o.get("asking_price")
    o["golvyta"] = o["living_area"] + (o["secondary_area"] or 0)
    o["kvm_pris"] = (up / o["living_area"]) if up else None
    o["kvm_pris_golv"] = (up / o["golvyta"]) if up else None
    o["avgift_kvm_ar"] = o["fee"] * 12 / o["living_area"]
    o["mid"] = (o["pris_lag"] + o["pris_hog"]) / 2
    o["avvikelse"] = ((o["mid"] - up) / up * 100) if up else None
    # What we would end up paying: the maximum bid, or at a fixed price the
    # price itself -- there is nothing to bid. The monthly cost stands beside it.
    o["avgift_hojd"], o["hojning"] = fee_after_increase(o)
    o["manad"] = monthly_cost(o["asking_price"] if o.get("fast_pris") else o["maxbud"],
                              o["avgift_hojd"])
    # The highest price within MONTHLY_CAP, only where it is below the maximum
    # bid: at a fixed price there is no bid to lower (beslut 2026-12-06).
    # 0 where the fee alone is above the cap: no price is within it.
    if o.get("fast_pris"):
        o["takpris"] = None
    else:
        cb = capped_bid(o["avgift_hojd"])
        o["takpris"] = 0 if cb is None else (cb if cb < o["maxbud"] else None)
    f = _BOOLI.get(o["slug"]) or {}
    o["publicerad"] = f.get("publicerad")
    o["dagar_ute"] = ((datetime.date.today()
                       - datetime.date(*[int(x) for x in o["publicerad"].split("-")])).days
                      if o["publicerad"] else None)
    return o


def monthly_cost(price, fee):
    """The least it costs a month to own the flat at this price: fee, interest after relief, amortisation.

    The least and not the whole: running costs (electricity, insurance, the
    fee's add-ons) are out, and amortisation only as far as the bank demands
    it. Amortisation is saving rather than cost, but it leaves the account each
    month all the same.
    """
    loan = max(0, price - CASH)
    ltv = loan / price if price else 0
    interest = loan * INTEREST
    cap = TAX_RELIEF_CAP * BORROWERS
    relief = min(interest, cap) * TAX_RELIEF + max(0, interest - cap) * TAX_RELIEF_ABOVE
    amort_pct = next((pct for limit, pct in AMORTISATION if ltv > limit), 0.0)
    amort = loan * amort_pct / 12
    total = fee + (interest - relief) / 12 + amort
    return dict(lan=loan, belaningsgrad=ltv, ranta_netto=(interest - relief) / 12,
                amort_pct=amort_pct, amort=amort, total=total)


def fee_after_increase(o):
    """The fee the flat will cost, and the announced increase in it (percent, or None).

    An increase announced but not yet in the listing's fee (hojning in
    facts.ASSOCIATION_RISK) is a cost the buyer will pay from the first months,
    and the cap is about what the client can carry (beslut 2026-12-06). One
    already in force is in the listing's fee and is not added again.
    """
    h = (FACTS.ASSOCIATION_RISK.get(o["slug"]) or {}).get("hojning")
    return (o["fee"] * (1 + h / 100), h) if h else (o["fee"], None)


def capped_bid(fee, cap=MONTHLY_CAP):
    """The highest price whose monthly cost at this fee stays within cap; None if the fee alone exceeds it.

    Solved by bisection on monthly_cost() rather than in closed form: the cost
    rises with the price but in steps where amortisation begins, and the
    tax-relief ceiling bends it, so a formula would hold only as long as the
    assumptions keep the cap below both. Rounded down to 10 000 kr, so the
    printed figure never costs more than the cap.
    """
    if monthly_cost(CASH, fee)["total"] > cap:
        return None
    lo, hi = CASH, CASH + 100_000_000
    while hi - lo > 1_000:
        mid = (lo + hi) / 2
        if monthly_cost(mid, fee)["total"] <= cap:
            lo = mid
        else:
            hi = mid
    return lo // 10_000 * 10_000


# ---------------------------------------------------------------- the guard
# The fact base used to be allowed handwritten price ranges, and when the model
# was re-estimated the two drifted apart without anything breaking: the report
# printed "Rimligt slutpris 9,4-9,9 Mkr" in the object's section and the
# model's 11.3 MSEK in the bid strategy, in the same document. That is not an
# error one catches on a read-through, so it must not be possible to make.
#
# Costs in MSEK stay -- renovation, riser replacement, maintenance. They do not
# compete with the model. What is forbidden is wording that asserts something
# about what the property is worth or what you may bid.
FORBIDDEN_PHRASES = ("rimligt slutpris", "takbud", "vårt tak", "vi landar på",
             "vi sätter det till", "vårt intervall ger",
             # Since 2026-09-24 the model produces two numbers, and the second
             # must not be written by hand either.
             "motiverat värde", "motiverade värdet", "maxbudet är", "maxbudet blir",
             "motiverat mittvärde", "motiverade mittvärdet",
             "maxbud på", "maxbud om")


def check_prose(objects):
    error = []
    for o in objects:
        texts = [("pris_motiv", o.get("price_reason") or ""),
                  ("renovering", o.get("renovation") or "")]
        texts += [("risk/%s" % r[0], " ".join(x for x in r if isinstance(x, str)))
                   for r in o.get("risks") or []]
        for field, txt in texts:
            low = txt.lower()
            for f in FORBIDDEN_PHRASES:
                if f in low:
                    error.append("%s %s: '%s'" % (o["slug"], field, f))
    if error:
        raise SystemExit(
            "Prisslutsatser i faktabasen – modellen ska vara enda källan till J, "
            "motiverat värde och maxbudet:" + "".join(chr(10) + "  " + f for f in error))


# The flats in the saved list that the start date selects. Everything below --
# the guard, the fingerprints, the ranking, the sections -- is asked of these
# and no others. The listing pages' age is still measured over the whole list
# (_LISTING_FILES):
# those pages are what feeds the viewing log, so a stale one can let a flat
# through that has in fact been shown.
IN_RUN = showings.selection(ACTIVE, START)
if not IN_RUN:
    raise SystemExit("Ingen analyserad bostad visas från %s eller är ovisad. Har "
                     "refresh_listings.py körts?" % START)
check_prose(IN_RUN)

OBJECTS = [enrich(o) for o in IN_RUN]

# ------------------------------------------------------- the method's figures
# Everything describing the material is taken from method_figures and not
# written as numbers here. The reason is in that module's preamble: estimated in
# one place, they can no longer say different things in two.
import method_figures as M  # noqa: E402

_U = M.evidence()
# The OLDEST file and not the newest. A max() lets a single re-fetched advert
# claim freshness for the whole evidence base: right now sixteen of seventeen
# pages were fetched on the 13th and one on the 14th, and max() would have
# printed the 14th in the report. The difference today is one day, but the
# mechanism is unbounded -- re-fetch one advert and the report claims all
# seventeen are fresh. The oldest file is what is actually true: everything has
# been checked at least that recently.
# Only the objects that actually appear in the report. If departed objects'
# pages remain in raw/obj/ -- and they do, their evidence is to be kept -- an old
# page among them would set the date for the whole evidence base, and the guard
# would stop a build whose own adverts are fresh. A flat on request that is not
# on Booli counts with its agency page, which is its listing page.
_LISTING_FILES = [p for p in (showings.source_file(o) for o in showings.members(ACTIVE)) if p]
_LISTING_DATE = min(
    (datetime.date.fromtimestamp(os.path.getmtime(p)) for p in _LISTING_FILES),
    default=_U["horisont"]).isoformat()
_V = M.floors()
_B = M.backtest()
_OB = M.overbid()
_DRIFT = M.market_drift()

_NUMBER_WORDS = ("noll", "ett", "två", "tre", "fyra", "fem", "sex", "sju", "åtta",
             "nio", "tio", "elva", "tolv", "tretton", "fjorton", "femton",
             "sexton", "sjutton", "arton", "nitton", "tjugo")


def plus(v):
    """An amount with an explicit sign -- a fittings term should read as an uplift."""
    return ("+" if v >= 0 else "−") + num(abs(round(v, -3)))


def spell(n):
    """Numbers spelled out where Swedish wants that, digits above twenty."""
    return _NUMBER_WORDS[n] if 0 <= n < len(_NUMBER_WORDS) else str(n)


def _association_sentence(o):
    """Vad foreningstermen gjorde med just den har bostaden.

    Beloppen star i klartext och inte bara som en justerad prisbild. En term som
    flyttar prisbilden med sexsiffriga belopp ska ga att folja i rapporten, och
    den bostad vars forening vi inte last ska kunna se att den behandlats som
    genomsnittlig -- det ar en upplysning och inte en utelamnad rad.

    De tva halvorna redovisas var for sig aven nar de tar ut varandra. En
    forening som lanat tungt och nyss gjort sitt stambyte ar inte samma sak som
    en genomsnittlig forening, aven om summan rakar bli noll.
    """
    a = o["mv"]["forening"]
    delar = []
    if not a["last"]:
        delar.append("<b>Föreningens skuld</b> är inte inläst ur ett bokslut för det här "
                     "objektet, så modellen räknar den som genomsnittlig och gör ingen "
                     "justering. Det är inte ett besked om att den är genomsnittlig")
    elif abs(a["d_skuld"]) < 15000:
        delar.append("<b>föreningens skuld</b> ligger på materialets median, %s kr/kvm mot %s, "
                     "så den halvan är försumbar"
                     % (num(a["skuld_kvm"]), num(a["referens"])))
    else:
        delar.append("<b>föreningens skuld</b> drar det motiverade värdet %s med %s — %s kr/kvm mot "
                     "materialets median på %s"
                     % ("ned" if a["d_skuld"] > 0 else "upp", kr(abs(a["d_skuld"])),
                        num(a["skuld_kvm"]), num(a["referens"])))
    if not a["u_last"]:
        delar.append("underhållshistoriken räcker inte för att räkna på kommande underhåll, "
                     "så <b>den halvan lämnas orörd</b>")
    elif a["u_fonderat"]:
        delar.append("det kommande underhållet är <b>fullt fonderat</b> och kostar därför "
                     "ingenting utöver det som redan är betalt")
    elif abs(a["d_underhall"]) < 15000:
        delar.append("<b>kommande underhåll</b> ligger på materialets median")
    else:
        delar.append("<b>kommande underhåll</b> drar %s med %s — %s, mot medianens %s kr/kvm "
                     "i ofinansierat behov"
                     % ("ned" if a["d_underhall"] > 0 else "upp", kr(abs(a["d_underhall"])),
                        ("föreningen har sitt tunga underhåll bakom sig"
                         if a["u_andel"] < 0.10 else
                         "%d %% av en underhållsrunda återstår ofinansierad"
                         % round(100 * a["u_andel"])),
                        num(a["u_referens"])))
    txt = delar[0] + ", och " + delar[1] + "."
    # Versalen ska pa forsta bokstaven och inte pa "<" i taggen som inleder raden.
    _i = 3 if txt.startswith("<b>") else 0
    txt = txt[:_i] + txt[_i].upper() + txt[_i + 1:]
    if o["mv"]["forening_kapat"]:
        txt += (" Sammanlagt är skillnaden så stor att justeringen slår i taket på %d %% av "
                "det bedömda slutpriset; det som räknats in är alltså mindre än beloppen ovan."
                % round(100 * association.CAP))
    return txt


def _value_steps(o):
    """The step from the market's upper bound to the justified value's, in kronor,
    the maximum bid as the higher of the two (valuation.max_bid), and from the
    median to the middle figure the ranking table prints.

    The house report prints each layer with its amounts so that the final figure
    can be checked; the band under the pictures gives the result, this the
    arithmetic.
    """
    mv = o["mv"]
    d = mv["d_forening_hog"]
    steps = ("dras %s för föreningen" % kr(round(d, -3)) if d >= 0 else
             "läggs %s till för föreningen" % kr(round(-d, -3)))
    p_hog, p_med = mv["d_premie_hog"], mv["d_premie_med"]
    if p_hog:
        steps = ("dras %s, hälften av vad den ligger över jämförelserna; sedan %s"
                 % (kr(round(p_hog, -3)), steps))
    if o.get("fast_pris"):
        # No bidding: the justified value is not a ceiling to bid up to but the
        # figure the fixed price is tested against.
        gap = o["asking_price"] - o["v_hog"]
        txt = ("Från det bedömda andrahandsvärdets övre gräns, %s, %s. <b>Det motiverade värdets "
               "övre gräns blir %s</b>, och bostaden säljs till fast pris utan budgivning: "
               "det fasta priset, %s, ligger %s."
               % (kr_model(o["pris_hog"]), steps, kr_model(o["v_hog"]), kr(o["asking_price"]),
                  ("<b>%s över</b> den" % kr(round(gap, -3))) if gap > 0 else
                  ("%s under den" % kr(round(-gap, -3)))))
    else:
        # valuation.max_bid: the higher of the two upper bounds.
        txt = ("Från det bedömda slutprisets övre gräns, %s, %s. Det motiverade värdets övre "
               "gräns blir %s. <b>Maxbudet blir %s</b>: det högre av de två övre gränserna, "
               "här %s."
               % (kr_model(o["pris_hog"]), steps, kr_model(o["v_hog"]), kr_model(o["maxbud"]),
                  "det motiverade värdets" if o["v_hog"] > o["pris_hog"] else
                  "det bedömda slutprisets"))
    # The middle figure the same way, from the median. The association term is
    # capped against each J on its own, so the amount drawn from the median is
    # stated and not taken for the one above.
    d_med = mv["d_forening_med"]
    premium_med = ""
    if p_med:
        premium_med = ", där hälften av vad det ligger över jämförelserna är %s," % kr(round(p_med, -3))
    elif p_hog:
        premium_med = ", som inte ligger över jämförelserna,"
    txt += (" Samma räkning från det förväntade %s, %s%s ger <b>motiverat mittvärde "
            "%s</b>%s."
            % ("andrahandsvärdet" if o.get("fast_pris") else "slutpriset",
               kr_model(o["pris_med"]) + ("" if premium_med else ","), premium_med, kr_model(o["v_med"]),
               "" if abs(d_med - d) < 1 else
               " — där %s för föreningen, eftersom avdragets tak räknas mot medianen"
               % ("dras %s" % kr(round(d_med, -3)) if d_med >= 0
                  else "läggs %s till" % kr(round(-d_med, -3)))))
    return txt


def _without_price():
    """The objects with no published asking price, with the reason where given."""
    return [o for o in RANK_OBJECTS if not o["asking_price"]]


def _without_price_share():
    u = _without_price()
    return "%s av %s" % (spell(len(u)), spell(len(RANK_OBJECTS)))


# The evidence's age. Under a month it cannot be told from the noise; over it,
# it belongs in the report, because a growing share of every J is then pure
# extrapolation across months nobody has observed.
DATA_IS_FRESH = _U["alder_man"] < VL.DATA_AGE_FLAG
DATE_LINE = "underlag per %s" % _U["nyast"]
COVER_DATE_TEXT = ("Slutprisunderlag till och med %s, annonsuppgifter hämtade %s, "
                "rapporten byggd %s. Därtill årsredovisningar, energideklarationer "
                "och publika slutprisregister."
                % (_U["nyast"], _LISTING_DATE, _U["varderingsdag"]))
if not DATA_IS_FRESH:
    DATE_LINE += " — %d mån gammalt" % _U["alder_man"]
    COVER_DATE_TEXT += (" <b>Underlaget är %d %s gammalt.</b> Prisnivån mäts bara så långt "
                     "materialet räcker, så varje prisbild står på marknaden som den var då och "
                     "ser ingenting av vad som hänt sedan — hämta om innan siffrorna används "
                     "skarpt."
                     % (_U["alder_man"], "månad" if _U["alder_man"] == 1 else "månader"))


# ------------------------------------------------------ fingerprints / cache
# The prose may reason; the figures come from here. The sentence gives kr/m2,
# which the box below does not show, and therefore does not repeat what already
# stands there.
def conclusion(o):
    """Modellens egen avslutningsmening till objektets prisresonemang."""
    lo = o["pris_lag"] / o["living_area"]
    hi = o["pris_hog"] / o["living_area"]
    if o.get("fast_pris"):
        return ("<b>Modellen landar på %s–%s kr/kvm boarea, med %s som förväntat "
                "andrahandsvärde, mot det fasta priset %s.</b>"
                % (num(round(lo, -2)), num(round(hi, -2)), kr_model(o["pris_med"]),
                   kr(o["asking_price"])))
    return ("<b>Modellen landar på %s–%s kr/kvm boarea, med %s som förväntat slutpris.</b>"
            % (num(round(lo, -2)), num(round(hi, -2)), kr_model(o["pris_med"])))


def fill_placeholders(text, o):
    """Replaces placeholders in handwritten text with computed values.

    A sentence like "efter 75 dagar pa marknaden" ages one day at a time and
    cannot be kept current by hand. The figure is therefore computed at build
    time, and the fact base carries only the claim.

    {j_golv} exists for a closely related reason. AGENTS.md step 5 says the model
    is the only source of J, so the prose may not carry price ranges of its own
    -- but for a property with a large secondary area the price per square metre
    of total floor area says something the price per square metre of living area
    does not. The difference between computing it here and writing it by hand is
    that the first follows along when the model is re-estimated. The handwritten
    variant did not: Kvarngatan 22 carried "vart intervall 100 000-110 000
    kr/kvm" on the line above the model's own 120 500-139 600.
    """
    if "{" not in (text or ""):
        return text
    floor_area = o.get("golvyta") or o["living_area"]
    return (text.replace("{dagar}", num(o["dagar_ute"]) if o["dagar_ute"] else "?")
                .replace("{publicerad}", o["publicerad"] or "?")
                .replace("{golvyta}", num(floor_area))
                .replace("{j_golv}", "%s–%s kr/kvm" % (num(round(o["pris_lag"] / floor_area, -2)),
                                                       num(round(o["pris_hog"] / floor_area, -2)))))


# The field's name in the cache (left) against its name in the fact base
# (right). They used to be the same string, but the fact base's keys are now
# English while the cache's must stay: the hash is a stored format, and renaming
# it would have made every object "ny" on the next run and thrown away the
# analysed dates.
_FINGERPRINT_FIELDS = (
    ("utgangspris", "asking_price"), ("boarea", "living_area"),
    ("biarea", "secondary_area"), ("rum", "rooms"), ("avgift", "fee"),
    ("drift", "running_costs"), ("vaning", "floor"), ("byggar", "build_year"),
    ("energi", "energy"), ("forening", "association"), ("orgnr", "org_number"),
    ("mark", "land"),
)


def transcript_fingerprint(o):
    """Our own transcription. The analysis is excluded -- it must not trigger itself."""
    return sha({lagrat: o[vart] for lagrat, vart in _FINGERPRINT_FIELDS})


def source_fingerprint(f):
    """The source's own fields. None when the listing page is missing or unparseable.

    sald, slutpris and borttagen are the point: they are the only things in the
    evidence that know whether the property can still be bought, and they do not
    appear in our transcription.

    The field names are the STORED format and stay Swedish -- renaming one
    would change every fingerprint.
    """
    if f is None:
        return None
    d = {k: f.get(k) for k in ("typ", "sald", "slutpris", "utgangspris", "borttagen",
                               "publicerad", "avgift", "drift", "byggar", "boarea",
                               "biarea", "rum", "vaning")}
    d["amenities"] = sorted(f.get("amenities") or [])
    return sha(d)


_norm = normalise


def identity(o, f):
    """Does the source point at the property we think? None if it all matches.

    A fingerprint over the wrong page is worse than no fingerprint at all: it
    reports faithfully that nothing has changed about someone else's property.
    """
    if f is None:
        return None
    name = (o.get("name") or "").split(",")[0]
    a, b = _norm(name), _norm(f.get("adress"))
    if a and b and (a.startswith(b) or b.startswith(a)):
        return None
    return "%s pekar på %s" % (name, f.get("adress") or "okänd adress")


CACHE = fingerprints.read()
FIRST_RUN = not os.path.exists(fingerprints.CACHE_FILE)
# Departed objects keep their entries. If an object falls out of the list its
# fingerprint is to be preserved with the rest of its evidence -- otherwise it
# counts as new if it comes back. incremental.classify() carries them over
# untouched; only the objects in the list are classified.
STATUS = {}
SOURCE_DEVIATIONS = []
_TODAY_ISO = datetime.date.today().isoformat()
# Which association documents are in docs/ right now. A third axis beside the
# two sums, and the only one that can see a set of accounts arrive: it leaves no
# trace in our transcription until somebody has read it, and Booli does not
# report the broker's document vault. See document_set.py.
_DOCUMENTS = document_set.present([o["slug"] for o in OBJECTS])

_SLUGS = [o["slug"] for o in OBJECTS]
_FP_TRANSCRIPT = {o["slug"]: transcript_fingerprint(o) for o in OBJECTS}
_FP_SOURCE = {s_: source_fingerprint(_BOOLI.get(s_)) for s_ in _SLUGS}

_ST, NEW_DOCUMENTS, NEXT_CACHE = incremental.classify(
    _SLUGS, CACHE, _FP_TRANSCRIPT, _FP_SOURCE, _DOCUMENTS, FIRST_RUN, _TODAY_ISO,
    document_set.newly_added)
STATUS = {s_: fingerprints.STATUS_TEXT[v] for s_, v in _ST.items()}

# A fingerprint or a final price from the wrong page is worse than none. A flat
# on request that is not on Booli has no page here to be missing: its listing
# is the agency's, and broker_documents.py is what watches it.
for o in OBJECTS:
    s_ = o["slug"]
    if not showings.on_booli(o):
        continue
    f_ = _BOOLI.get(s_)
    _error = ("ingen tolkbar annonssida i raw/obj/" if f_ is None
            else identity(o, f_))
    if _error:
        SOURCE_DEVIATIONS.append("%s: %s" % (s_, _error))

# Does the coverage table say "Saknas" about a document sitting in docs/? See
# document_set.contradictions() -- that is one of the two ways the table and the
# directory can drift apart, and the only one that leans in the direction where
# the report becomes quietly false.
DOCUMENT_CONTRADICTIONS = document_set.contradictions(_DOCUMENTS, DOCUMENT_COVERAGE,
                                {o["slug"]: o["name"].split(",")[0] for o in OBJECTS})

# The pre-build evidence check -- see prebuild_check.py. BY_SLUG is built
# further down, and the guard must run before anything else gets to use the
# evidence.
_NAME_OF = {o["slug"]: o["name"] for o in OBJECTS}
_FETCH_DATE = datetime.date(*[int(x) for x in _LISTING_DATE.split("-")])

# The object list itself. It lives on Booli and not in the repository, so it may
# have moved without a single file changing -- see booli_list.py. The
# transcription is read up here because both the guard and LIST_DATE need it,
# and ALL and not ACTIVE is passed in: a property that has come back into the
# list is a different thing from one we have never seen.
SAVED_LIST = booli_list.read()
LIST_STOPS, LIST_WARNINGS = booli_list.deviations(
    SAVED_LIST, ALL_OBJECTS, datetime.date.today(), FACTS.NOT_ANALYSED, FACTS.ON_REQUEST)
# Which of the flats in the run stand in the saved list. The ones on request
# need not, and the summary counts them apart.
IN_LIST = booli_list.listed(SAVED_LIST, ACTIVE)
# The flats in the run by the list and the start, and the ones in it only by
# being asked for. Counted apart wherever the report says why a flat is here:
# folded together, the sentence would claim a place in the list, or that the
# flat has not been shown, which the second kind need not have.
BY_LIST = [o for o in OBJECTS
           if o["slug"] in IN_LIST and not showings.shown_only_before(o["slug"], START)]
BY_REQUEST = [o for o in OBJECTS if o not in BY_LIST]
OFF_BOOLI = [o for o in OBJECTS if not showings.on_booli(o)]
# A flat the start selects that has only a minimal entry. The report would
# otherwise leave it out without a word.
LIST_STOPS += ["%s ingår från %s men är inte analyserad — flytta posten ur "
               "facts.NOT_ANALYSED till facts.ALL och analysera den" % (o["name"], START)
               for o in showings.unanalysed_in_run(START)]
# Still saved in the list, but with no advert left to bid through. Such a
# property stays ACTIVE -- the list is the list -- and is out of play all the
# same (decided 2026-09-29): advice to bid on it would be as false as advice
# to bid on a sold one.
WITHDRAWN = booli_list.withdrawn(SAVED_LIST, ACTIVE)

OVERRIDE_GUARD = "--override-guard" in sys.argv
import fetch_sold_prices  # noqa: E402
import enrich as _enrich  # noqa: E402
_ENRICHED = _enrich.read()
GUARD_STOPS, GUARD_WARNINGS = prebuild_check.check(
    SOURCE_DEVIATIONS, _FETCH_DATE, datetime.date.today(),
    # The warning concerns the properties in the list, which you therefore still
    # believe can be bought.
    sold_slugs=[o["name"] for o in OBJECTS if (_BOOLI.get(o["slug"]) or {}).get("sald")],
    # The guard stops only on objects whose status is actually "nya dokument".
    # NEW_DOCUMENTS is broader: what was downloaded and transcribed in the same run
    # appears there too, and a stop on an object where the transcription has already
    # caught up would not be a safeguard but a false alarm.
    new_documents={_NAME_OF[s_]: document_set.describe(NEW_DOCUMENTS[s_])
           for s_ in NEW_DOCUMENTS if STATUS[s_] == "nya dokument"},
    document_contradictions=DOCUMENT_CONTRADICTIONS, list_stops=LIST_STOPS, list_warnings=LIST_WARNINGS,
    # The other half of the document rule. new_documents covers documents that
    # have landed in docs/ and not been read; this covers documents the coverage
    # table denies on an object nobody has been back to the broker for since the
    # advert was last fetched. A departed property is not asked: its vault is shut
    # and its evidence is deliberately frozen, so sending anyone to look would be
    # an errand with no possible outcome.
    vault_overdue=document_watch.overdue(sorted(_SLUGS), _NAME_OF),
    # The sold-price pools behind the printed prices, by fetch age (uppdragsgivarens
    # beslut 2026-11-08). Until then a pool was fetched once and left to age, and
    # the cover measured the newest sale in the whole material, which hid it.
    stale_pools=[(p_, f_, a_, [_NAME_OF.get(x_, x_) for x_ in s_])
                 for p_, f_, a_, s_ in fetch_sold_prices.stale_run_pools()],
    # Comparables the model uses without their listing page: no fee, build year
    # or fittings, so no adjustment for them. A warning -- see prebuild_check.
    unenriched={_NAME_OF[o["slug"]]: n for o in OBJECTS
                for n in [sum(1 for r in o["jmf"] if r.get("url") and r["url"] not in _ENRICHED)]
                if n})
# The guard's verdict is printed and decides whether the build may proceed --
# but that happens in main(), not here. A module that terminates the process on
# import cannot be asked anything.
GUARD_OVERRIDDEN = bool(GUARD_STOPS) and OVERRIDE_GUARD


# ------------------------------------------------------------ page templates
PW, PH = A4
M = 17 * mm


def _background(c, d):
    c.saveState()
    c.setFillColor(colors.HexColor("#FFFFFF"))
    c.rect(0, 0, PW, PH, stroke=0, fill=1)
    c.restoreState()


def _footer(c, d):
    c.saveState()
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.line(M, 13 * mm, PW - M, 13 * mm)
    c.setFont(F, 7.4)
    c.setFillColor(GREY)
    c.drawString(M, 9 * mm, "Lägenhetsanalys Stockholm 2026   |   " + DATE_LINE)
    c.drawRightString(PW - M, 9 * mm, "Sida %d" % c.getPageNumber())
    c.restoreState()


def page_normal(c, d):
    _background(c, d)
    _footer(c, d)


frame_full = Frame(M, 18 * mm, PW - 2 * M, PH - 18 * mm - 16 * mm, id="full",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

doc = BaseDocTemplate(OUT, pagesize=A4,
                      leftMargin=M, rightMargin=M, topMargin=16 * mm, bottomMargin=18 * mm,
                      title="Analys %s – %s" % (LIST_TITLE, showings.file_label(START)),
                      author="Claude (Opus 5)",
                      subject="Risk- och prisanalys av %d bostadsrätter" % len(OBJECTS))
doc.addPageTemplates([PageTemplate(id="normal", frames=[frame_full], onPage=page_normal)])

W = PW - 2 * M


# ----------------------------------------------------------- building blocks
def band_heading(txt):
    t = Table([[Paragraph(txt, S["h1"])]], colWidths=[W], rowHeights=[11.5 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 3, ACCENT),
    ]))
    return t


def section_start(A, title, name, first=False):
    """Open a top-level section: a new page, the outline entry, the band.

    Every section the report has -- the ranking, each flat, the closing list
    -- starts this way and no other, so that the three kinds read as one
    level both on paper and in the PDF's outline. The anchor stands after the
    page break, so a link lands on the top of the page the section opens.
    """
    if not first:
        A(PageBreak())
    A(tables.Anchor(name, title))
    A(band_heading(title))
    A(Spacer(1, 4 * mm))


# The data tables come from common/tables.py, which both reports share so that
# they cannot drift apart again -- see that module for why they are open, with
# no frame around them. The palette and the cell styles are this report's own
# and are bound once, here, so that no call site has to mention them.
table = tables.Tables(cell=S["cell"], damped=S["cell_d"], head=S["cellH"],
                      accent=ACCENT, zebra=LIGHT2, damped_bg=DAMPBG,
                      rule=RULE).table


def fact_box(title, rows, width=None, colour=LIGHT):
    width = width or W
    inner = [[Paragraph(title, S["h3"])]]
    for r in rows:
        inner.append([Paragraph(r, S["pS"])])
    t = Table(inner, colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colour),
        ("BOX", (0, 0), (-1, -1), 0.6, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def image_row(slug, captions):
    files = [os.path.join(IMAGE_DIR, slug, "sel%d.jpg" % i) for i in (1, 2, 3)]
    files = [f for f in files if os.path.exists(f)]
    if not files:
        return Spacer(1, 1)
    from PIL import Image as PILImage
    bw = (W - 2 * 3 * mm) / 3.0
    bh = bw * 2.0 / 3.0
    cells, texts = [], []
    for i, f in enumerate(files):
        cropped = f.replace(".jpg", "_c.jpg")
        if not os.path.exists(cropped):
            im = PILImage.open(f).convert("RGB")
            iw, ih = im.size
            target = 3.0 / 2.0
            if iw / ih > target:
                nw = int(ih * target)
                im = im.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
            else:
                nh = int(iw / target)
                top = int((ih - nh) * 0.42)
                im = im.crop((0, top, iw, top + nh))
            im.thumbnail((1200, 800))
            im.save(cropped, quality=88)
        cells.append(Image(cropped, width=bw, height=bh))
        texts.append(Paragraph(captions[i] if i < len(captions) else "", S["bild"]))
    t = Table([cells, texts], colWidths=[bw] * len(files))
    t.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, 0), 0),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("TOPPADDING", (0, 1), (-1, 1), 0),
    ]))
    return t


CAPTIONS = {
 # --- tillkomna med lasningen av listan 12 december 2026
 "sockerbruksgrand10": ["Balkongen över Årstaviken och Tantolunden", "Vardagsrummet med balkongdörren mot vattnet", "Köket med fönster vid matplatsen"],
 "vapengatan15": ["Vardagsrummet med fönstren mot gården", "Söderbalkongen mot den lummiga gården", "Köket med matplatsen"],
 "ekensbergsvagen124": ["Utsikten från balkongen över trädtopparna", "Vardagsrummet med balkongdörren", "Köket"],
 "gotlandsgatan64": ["Utsikten från terrassen över takåsarna och Sofia kyrka", "Vardagsrummet under snedtaket", "Matplatsen vid vindsfönstren"],
 "olausmagnusvag57": ["Den stora balkongen bland tallarna", "Vardagsrummet med balkongdörren", "Köket med de dubbla fönstren"],
 "odengatan12a": ["Söderbalkongen mot gården", "Vardagsrummet med kakelugnen", "Köket i öppen planlösning"],
 "asogatan167a": ["Utsikten från balkongen över takåsarna", "Vardagsrum och kök med de höga fönstren", "Sovrummet"],
 # --- tillkomna med lasningen av listan Lagenheter 4 december 2026
 "vanskapsvagen36vaning3": ["Utsikten över Mälaren mot Essingeleden", "Vardagsrummet under takbjälkarna med braskaminen", "Balkongen i väster ovanför tallarna"],
 "grondalsvagen120": ["Balkongen i sydväst mot grönskan", "Vardagsrummet med fönster åt två håll", "Köket med matplatsen"],
 "arbetargatan34": ["Huset på Arbetargatan", "Planritningen med den öppna spisen i vardagsrummet", "Karlbergssjön ett par kvarter bort"],
 "atlasvagen31": ["Sicklasjön och kvarteren kring Atlasvägen", "Badplatsen i Nackareservatet", "Planritningen"],
 # --- tillkomna med lasningen av listan Lagenheter 2 december 2026
 "fridhemsgatan15": ["Vardagsrummet med den öppna spisen", "Utsikten från balkongen över takåsarna", "Balkongen från sovrummet"],
 "gjorwellsgatan17": ["Huset på Gjörwellsgatan", "Rålambshovsparken intill", "Mälaren ett kvarter bort"],
 "kungsholmsstrand109": ["Utsikten över Karlbergssjön från balkongen", "Vardagsrummet med fönster åt två håll", "Balkongen i öster"],
 "wollmaryxkullsgatan10": ["Den öppna spisen i matsalen", "Balkongen mot den lummiga gården", "Sovrummet med balkongdörren"],
 "rosenlundsgatan28a": ["Vardagsrummet med den gröna kakelugnen", "Balkongen i söder mot gårdarna", "Rummet mot gatan med de stora fönstren"],
 "upplandsgatan46": ["Sällskapsrummet med fönstren mot gatan", "Kakelugnen i sällskapsrummet", "Balkongen mot gården"],
 # --- tillkomna med lasningen av listan Lagenheter 28 november 2026
 "grenljusbacken21": ["Utsikten från vardagsrummet över Trekanten", "Sovrumsbalkongen mot Liljeholmen och Globen", "Vardagsrummet med fönsterbandet"],
 "wennerbergsgatan6bvaning6": ["Utsikten från huset över trädtopparna", "Utsikten över Kungsholmens tak", "Huset på Wennerbergsgatan"],
 "wennerbergsgatan6bvaning5": ["Vardagsrummet med fönster åt två håll", "Balkongen mot gatan och grönskan", "Köket"],
 "sysslomansgatan22": ["Sällskapsrummet med de stora fönstren", "Den öppna spisen i sällskapsrummet", "Balkongen mot träden"],
 "adanilssonsgata5": ["Köket med nya luckor och bänkskiva", "Balkongen i söder", "Köket mot vardagsrummet"],
 "karlbergsvagen67": ["Huset på Karlbergsvägen", "Innergården", "Porten till nummer 67"],
 # --- tillkomna med lasningen av listan Lagenheter 26 november 2026
 "vindragarvagen4": ["Balkongen i söder med utsikt mot Hornstull och City", "Hörnvardagsrummet med fönster åt två håll", "Kvällsljuset över vattnet och grönskan från balkongen"],
 "midsommarvagen31": ["Balkongen i söder högst upp, i trädkronorna", "Vardagsrummet med balkongdörren", "Köket från 2019"],
 "lundagatan37": ["Köket med matplatsen och de tredelade fönstren", "Balkongen i söder över Södermalms tak", "Utsikten från balkongen"],
 "hovdingagatan34": ["Balkongen över föreningens lummiga gård", "Vardagsrummet i gaveln med det spröjsade fönsterpartiet", "Gården och parken från balkongen"],
 "skontorpsvagen9": ["Den stora balkongen i kvällssol", "Vardagsrummet med det stora fönsterpartiet", "Originalköket med matplats"],
 # --- tillkomna med lasningen av listan Lagenheter 25 november 2026, och Tideliusgrand 5 pa begaran
 "tideliusgrand5": ["Vardagsrummet med fönster mot gränden", "Matplatsen i hörnet", "Föreningens innergård"],
 "tomtebogatan44": ["Vardagsrummet med balkongdörren", "Utsikten från balkongen", "Sovrummet med den fungerande kakelugnen"],
 # --- tillkomna med lasningen av listan Lagenheter 22 november 2026
 "gjutargatan4a": ["Vardagsrummet mot gården", "Köket med kalkstensbänkskivor", "Balkongen mot innergården"],
 "lindhagensterrassen9": ["Den inglasade balkongen på elfte våningen", "Planritningen"],
 "malmgardsvagen28": ["Vardagsrummet med fönster mot parken", "Utsikten över Vitabergsparken", "Balkongen i sydost"],
 "olauspetrigatan4": ["Sällskapsrummet med balkongdörren", "Eldstaden", "Balkongen i trädkronorna"],
 "backvagen120": ["Vardagsrummet med den öppna spisen", "Köket", "Utsikten från balkongen"],
 "kamrerarvagen30": ["Vardagsrummet med kök", "Utsikten över skogen", "Kvällsljus från balkongen"],
 "swedenborgsgatan15avaning6": ["Vardagsrummet", "Köket med matplats", "Balkongen över Södermalms tak"],
 "marieviksgatan38": ["Vardagsrummet med fönster åt tre håll", "Takterrassen", "Köket med matplats"],
 "torsgatan27": ["Vardagsrummet mot Vasaparken", "Köket med matplats", "Utsikten mot Vasaparken"],
 "lindhagensgatan55": ["Balkongen mot gårdsträdgården", "Vardagsrummet", "Gårdsträdgården"],
 "dannemoragatan16a": ["Vardagsrummet med balkongdörren", "Köket", "Balkongen över gårdarna"],
 # --- tillkomna med lasningen av listan Lagenheter 20 november 2026
 "dobelnsgatan47": ["Utsikten över Vasastans tak", "Vardagsrummet med takfönster och takbjälkar", "Köket"],
 "mariaprastgardsgata14": ["Vardagsrummet med braskaminen", "Takterrassen mot gården", "Köket med köksön"],
 "hagerstensvagen159avaning1": ["Balkongen mot gårdens träd", "Det renoverade köket", "Gården mellan husen"],
 # --- tillkomna med lasningen av listan Lagenheter 17 november 2026
 "runiusgatan3": ["Vardagsrummet med den öppna spisen", "Köket", "Huset från 1931 på Runiusgatan"],
 "ehrensvardsgatan3": ["Utsikten över Riddarfjärden", "Sällskapsrummet med eldstaden", "Köket med köksön i ek"],
 "dalagatan30": ["Vardagsrummet med de välvda fönstren", "Köket mot gården", "Huset från 1886 på Dalagatan"],
 "lovealmqvistsvag10": ["Utsikten från balkongen över trädkronorna", "Vardagsrummet med balkongdörren", "Balkongen i sydost"],
 "ostermalmsgatan": ["Vardagsrummet med kakelugnen", "Köket", "Föreningens innergård"],
 "swedenborgsgatan15a": ["Utsikten från balkongen över taken", "Vardagsrum och matplats", "Balkongen i väster"],
 "lundagatan50": ["Utsikten från balkongen", "Föreningens lummiga innergård", "Huset på Lundagatan"],
 "pokalvagen3": ["Utsikten över Reimersholme och vattnet", "Vardagsrummet", "Balkongen i hörnet"],
 "instrumentvagen26": ["Vardagsrummet", "Balkongen i sydväst", "Föreningens gård"],
 "ivarvidfamnesgata6": ["Utsikten från balkongen i söder", "Vardagsrummet", "Köket"],
 "blommensbergsvagen159": ["Vardagsrummet mot grönskan", "Balkongen bland tallarna", "Huset bland tallarna"],
 "hornsgatan156": ["Den gröna kakelugnen", "Balkongen mot innergården", "Vardagsrummet"],
 "hagerstensvagen130": ["Vardagsrummet mot Hägerstensvägen", "Köket", "Sovrummet"],
 "vulcanusgatan3": ["Huset på Vulcanusgatan", "Föreningens innergård", "Planritningen"],
 "vindragarvagen2": ["Balkongen i ekens krona", "Vardagsrummet med burspråket", "Utsikten från balkongen"],
 # --- tillkomna med lasningen av listan Killer lagenheter 12 november 2026
 "birgerjarlsgatan115a": ["Vardagsrummet med glasdörrarna mot terrassen",
                          "Terrassen i sydväst",
                          "Utsikten från terrassen över takåsarna"],
 "hagerstensvagen126": ["Matplatsen i det ena burspråket",
                        "Vardagsrummet med det andra burspråket",
                        "Utsikten från balkongen i lövträden över Hägerstensvägen"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 10 november 2026
 "smedsbacksgatan3a": ["Utsikten från balkongen över Gärdet mot Kaknästornet",
                       "Vardagsrummet med den platsbyggda bokhyllan och den öppna spisen",
                       "Den stora balkongen i sydväst"],
 "smedsbacksgatan32vaning3": ["Utsikten från balkongen över trädtopparna",
                              "Vardagsrummet med den öppna spisen",
                              "Matrummet med fönster åt två håll och balkongdörr"],
 "erikdahlbergsgatan29a": ["Balkongen i söderläge över hustaken",
                           "Vardagsrummet med fönster åt två håll",
                           "Köket i öppen planlösning mot vardagsrummet"],
 "vikingagatan24": ["Vardagsrummet med de två fönstren mot gatan",
                    "Kakelugnen i vardagsrummet",
                    "Balkongen mot gården"],
 "hagerstensvagen159a": ["Vardagsrummet med parkett i original",
                         "Utsikten från balkongen över gården",
                         "Det renoverade köket"],
 # --- tillkomna med lasningen av listan Killer lagenheter 10 november 2026
 "volundsgatan3vaning4": ["Balkongen högst upp, över innergårdarna och takåsarna",
                          "Vardagsrummet med den fungerande öppna spisen",
                          "Köket i lantlig stil med träbänkskivor"],
 "furusundsgatan9": ["Matplatsen med den öppna spisen och funkisfönstren",
                     "Tallar och lövträd utanför fönstret",
                     "Balkongen i sydväst"],
 "valhallavagen146b": ["Vardagsrummet med fönstren mot balkongen",
                       "Den stora balkongen i soligt läge",
                       "Utsikten över föreningens gröna innergård"],
 "lojtnantsgatan14": ["Vardagsrummet med balkongdörrarna i sydväst",
                      "Den stora balkongen högst upp",
                      "Utsikten över takåsarna på Gärdet"],
 # --- tillkomna med lasningen av listan Killer lagenheter 8 november 2026
 "mariatorget8a": ["Balkongen i sydost över Mariatorgets träd och Sankt Paulskyrkan",
                   "Vardagsrummet med kakelugnen och fönster åt två håll",
                   "Köket med matplatsen vid det höga fönstret"],
 "drottningholmsvagen4": ["Utsikten över Kronobergsparken",
                          "Köket med köksö och dörrarna ut till balkongen",
                          "Sovrummet med den fungerande kakelugnen"],
 "brannkyrkagatan54a": ["Föreningens gröna innergård – annonsen har inga bilder inifrån",
                        "Huset på Mariaberget mot Brännkyrkagatan",
                        "Planritningen med fönster åt två håll"],
 "drottningholmsvagen76": ["Balkongen mot den lummiga innergården",
                           "Vardagsrummet med den öppna spisen",
                           "Köket mot gården"],
 "hokensgata6": ["Vardagsrummet med kakelugnen och fönstren i söder",
                 "Det andra sovrummet, som också kan vara matsal",
                 "Det nyrenoverade köket"],
 "karlbergsvagen54": ["Balkongen mot den lummiga trädgården",
                      "Vardagsrummet med kakelugnen och det stora fönsterpartiet",
                      "Köket från 2024"],
 "ringvagen123": ["Utsikten från balkongen över Skanstull",
                  "Burspråket med matplatsen och fönster åt tre håll",
                  "Vardagsrummet med stuckaturen och stavparketten"],
 "sankteriksgatan65": ["Utsikten från tornhuset över Karlbergssjön och Kungsholmen",
                       "Vardagsrummet och matplatsen med fönster åt två håll",
                       "Köket i massivt trä"],
 "vastmannagatan90": ["Vardagsrummet med kakelugnen",
                      "Det stora köket med plats för tio vid bordet",
                      "Utsikten över Vasastans takåsar"],
 "alfhildtammsgata5": ["Planritningen – annonsen har ännu inga bilder"],
 # --- tillagd pa begaran 5 november 2026
 "hovdingagatan36": ["Vardagsrummet med det breda fönsterpartiet i söderläge",
                     "Köket med fönster mot parken",
                     "Föreningens funkishus och balkongerna mot Hövdingagatan"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 3 november 2026
 "dannemoragatan8": ["Utsikten från balkongen över gården och takåsarna",
                     "Vardagsrummet med brädgolv och balkongdörrarna mot gården",
                     "Köket med diskmaskin och fönster mot gården"],
 "grevgatan23b": ["Vardagsrummet med balkongdörrar och matplats",
                  "Balkongen mot den vildvinsklädda gården",
                  "Kakelugnen i vardagsrummet"],
 "idrottsgatan6": ["Huset i Gamla Råsunda från gatan",
                   "Planritningen; annonsen har inga bilder inifrån",
                   "Gårdens paviljong med grillplats"],
 "gjorwellsgatan15": ["Huset från Gjörwellsgatan",
                      "Planritningen; annonsen har inga bilder inifrån",
                      "Utsikten från föreningens gemensamma takterrass"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 1 november 2026
 "rasundavagen74": ["Vardagsrummet med fiskbensparkett och fönster i söderläge",
                    "Utsikten från balkongen över Råsundavägens ekar",
                    "Det renoverade köket med matplats vid fönstret"],
 "sverkersgatan2": ["Vardagsrummet med burspråket i hörnet",
                    "Balkongen mot tallarna på skogsbacken",
                    "Det nyrenoverade köket med köksö"],
 "heleneborgsgatan14": ["Utsikten från balkongen över Långholmen och Riddarfjärden",
                        "Vardagsrummet med furutiljor och fönster i väster",
                        "Köket i ek med matplatsen och balkongdörren"],
 "norrtullsgatan63": ["Den privata takterrassen längs lägenheten",
                      "Matplatsen och köket i öppen planlösning",
                      "Terrassen med utsikt över takåsarna mot Norrtull"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 30 oktober 2026
 "rindogatan7": ["Lamellhusen på Rindögatan, från 1943",
                 "Planritningen: genomgående, med balkongen mot gården",
                 "Ladugårdsgärdet, några minuter bort"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 27 oktober 2026
 "svarvargatan10": ["Utsikten från balkongen över Karlbergssjön",
                    "Balkongen från vardagsrummet",
                    "Vardagsrummet med fönsterpartiet mot sjön"],
 "solnavagen108": ["Den fungerande kakelugnen i vardagsrummet",
                   "Balkongen mot den gröna gården",
                   "Köket från 2025"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 25 oktober 2026
 "ralambsvagen29": ["Huset från 1943 bland träden",
                    "Utsikten från föreningens takterrass",
                    "Planritningen – annonsen har inga bilder inifrån"],
 "karlsviksgatan9": ["Vardagsrummet i hörnet, med fiskbensparkett",
                     "Balkongen i väster mot den gröna innergården",
                     "Köket i öppen planlösning"],
 "hagerstensvagen97b": ["Vardagsrummet med stora fönster åt två håll",
                        "Den stora balkongen i söderläge",
                        "Det renoverade köket"],
 "torkelknutssonsgatan29": ["Vardagsrummet med originalfönster mot gården",
                            "Köket med matplats vid fönstret",
                            "Gårdens trädäck med planteringar"],
 "andersreimersvag15": ["Vardagsrummet i hörnläget",
                        "Den franska balkongen mot grönskan och strandpromenaden",
                        "Köket med matplats"],
 "jakobsdalsvagen18": ["Vardagsrummet i gaveln, med fönster åt två håll",
                       "En av de två inglasade balkongerna",
                       "Köket i öppen planlösning"],
 "hagerstensvagen157a": ["Vardagsrummet med balkongdörr",
                         "Balkongen i väster, högst upp",
                         "Köket"],
 "hagerstensvagen165b": ["Vardagsrummet med parkett i holländskt förband",
                         "Balkongen i kvällssol",
                         "Det renoverade köket"],
 "styrbjornsvagen24": ["Balkongen högst upp i huset",
                       "Utsikten från balkongen över trädtopparna",
                       "Vardagsrummet"],
 "mittfaltsgatan3": ["Huset från 2020 vid parken",
                     "Råstasjön, i närheten – annonsen har inga bilder inifrån",
                     "Planritningen med den stora balkongen"],
 "rastavagen8b": ["Kakelugnen från 1910 i vardagsrummet",
                  "Utsikten från balkongen över Solparken",
                  "Det platsbyggda köket"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 24 oktober 2026
 "pelargatan11": ["Utsikten från balkongen över trädtopparna mot staden",
                  "Den öppna spisen i vardagsrummet",
                  "Matplatsen vid fönstret"],
 "vanskapsvagen36": ["Balkongen bland tallarna och lövträden",
                     "Vardagsrummet med stora fönster mot trädgården",
                     "Köket med matplats"],
 "nackrosvagen33": ["Vardagsrummet i gaveln, med fönster åt två håll och balkongdörr",
                    "Balkongen mot gatans träd",
                    "Det renoverade köket"],
 "sjobjornsvagen15e": ["Den egna uteplatsen framför lägenheten",
                       "Sovrummet med stora fönster mot uteplatsen",
                       "Uteplatsen, och Mälaren mellan husen"],
 "ivarvidfamnesgata14": ["Västerbalkongen bland trädkronorna",
                         "Vardagsrummet med fönster åt två håll och balkongdörr",
                         "Köket med matplats vid fönstret"],
 # --- tillkomna med lasningen av listan Killer lagenheter 23 oktober 2026
 "karlsviksgatan19": ["Vardagsrummet med den öppna spisen under takbjälkarna",
                      "Terrassen i västläge",
                      "Utsikten över Kungsholmens takåsar"],
 "karlavagen92a": ["Matsalen med balkongdörren",
                   "Balkongen över gården",
                   "Vardagsrummet med spiraltrappan till övre planet"],
 "karlbergsvagen73": ["Matsalen i burspråket",
                      "Balkongen mot Karlbergsvägens allé",
                      "Allén utanför fönstren"],
 # --- tillkomna med lasningen av listan Billiga lagenheter 23 oktober 2026
 "ostervagen28b": ["Takterrassen längs sydvästfasaden, sedd uppifrån",
                   "Vardagsrummet med dörr ut mot terrassen",
                   "Köket med köksö i det öppna sällskapsrummet"],
 "sodralanggatan32": ["Balkongen över grannhusens tak i kvällsljus",
                      "Matplatsen under takbjälkarna, med fönster åt två håll",
                      "Vardagsrummet under snedtaket"],
 "allanedwallsgata4": ["Den inglasade balkongen mot ekallén",
                       "Vardagsrummet i gaveln, med fönster åt två håll",
                       "Köket med matplats vid gavelfönstren"],
 "husabyvagen17": ["Söderbalkongen mot föreningens gård",
                   "Vardagsrummet med fiskbensparkett och matplats",
                   "Sovrummet med dubbeldörrar ut mot balkongen"],
 "hovdingagatan28": ["Vardagsrummet med spröjsade fönster åt två håll mot grönskan",
                     "Balkongen mot trädgården",
                     "Köket i det öppna rummet"],
 "radiusbacken23vaning1": ["Vardagsrummet med de två meter höga fönstren och takhöjden 3,6 m",
                           "Sovloftet ovanför vardagsrummet",
                           "Köket bakom industriglasväggen"],
 "johannesbergsgatan3": ["Utsikten från vindsplanet över trädkronorna mot staden",
                         "Vardagsrummet, öppet upp till nock med takbjälkar",
                         "Det nyrenoverade köket med det tredelade originalfönstret"],
 # --- tillkomna med listlasningen 22 oktober 2026
 "frejgatan36a": ["Enkehusparken nedanför terrassen",
                  "Terrassen i väster i kvällssol",
                  "Matplatsen vid glaspartierna, med köket bakom"],
 "sankteriksgatan58c": ["Vardagsrummet öppnar sig mot den privata terrassen",
                        "Utsikten mot Sankt Eriksbron och Hagastaden",
                        "Vardagsrum och kök under takfönstren"],
 "hantverkargatan86": ["Vardagsrummet med den öppna spisen och glasdörrar mot balkongen",
                       "Balkongen bland takåsarna",
                       "Utsikten över Kungsholmens tak"],
 "lundagatan46": ["Vardagsrummet med balkongdörr",
                  "Balkongen mot gården",
                  "Matrummet mot gatan"],
 "dalagatan74a": ["Kakelugnen",
                  "Övre planet med takfönster",
                  "Balkongen mot gårdens takåsar"],
 # --- tillkomna med listlasningen 21 oktober 2026 (andra laddningen)
 "lumaparksvagen1": ["Balkongen i hörnet, med kvällsljus över Sjöstadens takåsar",
                     "Vardagsrummet med fönster åt två håll",
                     "Matplatsen vid köket, under de stora fönsterpartierna"],
 "barnangsgrand4": ["Utsikten från terrassen över Barnängens trädkronor och takåsar",
                    "Terrassen om cirka 14 kvm i söderläge, med markis",
                    "Vardagsrummet med glasdörrar mot terrassen"],
 "bergsundsgatan4": ["Utsikten från balkongen över trädkronorna mot Kungsholmen",
                     "Vardagsrummet med fönster och balkongdörr i väster",
                     "Köket med matplats vid fönstret"],
 "sankteriksgatan25a": ["Vardagsrummet mot Sankt Eriksgatan, med takrosett och stuckatur",
                        "Matsalen, som också kan bli ett tredje sovrum",
                        "Balkongen från köket mot innergården"],
 "disponentgatan6b": ["Balkongen mot trädkronorna och takåsarna",
                      "Vardagsrummet med matplats vid de stora fönstren",
                      "Köket med köksö"],
 # --- tillkomna med listlasningen 21 oktober 2026
 "radiusbacken23": ["Allrummet i hörnet, med de höga fönstren och takbalkarna",
                    "Köket med marmorstänkskydd i den semiöppna delen",
                    "Balkongen över gårdens trädkronor"],
 "lillavasterbron6": ["Utsikten från balkongen över taken mot Rålambshovsparken",
                      "Vardagsrummet med det breda fönsterpartiet",
                      "Planritningen – genomgående med balkong och fransk balkong"],
 "asvagen2": ["Den öppna spisen vid den friade tegelväggen",
              "Den stora balkongen över Råsundas trädkronor",
              "Planritningen – genomgående på översta våningen"],
 "surbrunnsgatan9": ["Planritningen – annonsen har ännu inga bilder"],
 # --- tillkommen med listlasningen 20 oktober 2026; budgivning pagar
 "heleneborgsgatan50": ["Kök och vardagsrum i öppen planlösning under snedtaken",
                        "Utsikten från vardagsrummet över Långholmen och Pålsundet",
                        "Sovrummet mot gården, med fönsterpartiet över takåsarna"],
 # --- tillkommen med listlasningen 19 oktober 2026, snart till salu utan visning
 "fredhallsgatan3": ["Vardagsrummet med matplatsen vid fönstren mot parken",
                     "Köket, delvis öppet mot vardagsrummet",
                     "Utsikten från balkongen över Tora Dahls park"],
 # --- tillkommen med listlasningen 19 oktober 2026, med visning 22-25 oktober
 "sodermannagatan45": ["Sällskapsrummet med den öppna spisen, takbjälkarna och takfönstren",
                       "Balkongen över Södermalms takåsar",
                       "Utsikten mot Sofia kyrka och Vita bergen"],
 # --- tillkomna med listlasningen 18 oktober 2026, med visning 25-26 oktober
 "krukmakargatan5": ["Vardagsrummet med kakelugnen, eldad",
                     "Balkongen mot den större gården",
                     "Köket i öppen planlösning mot vardagsrummet"],
 "bellmansgatan32": ["Takterrassen i sydväst över Södermalms takåsar",
                     "Vardagsrummet på entréplanet, med fönster över taken",
                     "Kakelugnen i vardagsrummet, eldad"],
 # --- tillkommen med listlasningen 17 oktober 2026, med visning 25-26 oktober
 "wennerbergsgatan2": ["Vardagsrummet med den öppna spisen och matplatsen mot balkongen",
                       "Utsikten från balkongen över gården, med en glimt av Mälaren",
                       "Balkongen i söder, sjätte våningen"],
 # --- tillkomna med listlasningen 16 oktober 2026, med visning fran 17 oktober
 "lignagatan4": ["Vardagsrummet med den gröna kakelugnen, som går att elda i",
                 "Balkongen mot den lugna gården",
                 "Köket mot Lignagatan"],
 "tjurbergsgatan34": ["Vardagsrummet och köket i öppen plan, med balkongdörren mot gården",
                      "Balkongen i sydväst",
                      "Utsikten över gårdens trädkronor"],
 "ostgotagatan75": ["Vardagsrummet med kakelugnen",
                    "Matplatsen i burspråket mot Östgötagatan",
                    "Utsikten från balkongen över den lummiga gården"],
 # --- i urvalet sedan analysen gäller bostäderna från ett startdatum
 "marviksvagen5": ["Utsikten över Årstaskogen och Årstaviken mot Södermalm",
                   "Vardagsrummet med balkongdörren",
                   "Köket med matplatsen"],
 "folkungagatan81": ["Vardagsrummet mot Folkungagatan",
                     "Fönstren mot gatans träd och Folkungakyrkan",
                     "Köket med matplatsen mot gården"],
 "surbrunnsgatan4": ["Kungsbalkongen längs Surbrunnsgatan",
                     "Sovrummet med balkongdörren",
                     "Vardagsrummet med köket bortom"],
 "bjurholmsplan17": ["Vardagsrummet med de stora fönstren",
                     "Utsikten över Bjurholmsplan",
                     "Matplatsen i hörnet mot parken"],
 # --- tillkommen med listlasningen 12 oktober 2026, med visning 13-19 oktober
 # --- på begäran 16 oktober 2026; alla tre ar byggherrens visualiseringar
 "alkemisten1904": ["Takvåningarna och deras terrasser, med den inglasade pergolan "
                    "– visualisering",
                    "En takvåning i huset med kamin och glasparti mot terrassen – visualisering",
                    "Huset mot Solnavägen – visualisering"],
 "havsfruvagen4": ["Vardagsrummet med matplatsen och den öppna spisen",
                   "Utsikten från balkongen över radhustaken mot Mälaren",
                   "Det renoverade köket"],
 "kvarnholmsvagen104a": ["Utsikten från terrassen över inloppet mot Saltsjön",
                         "Sällskapsytan med fönsterväggen mot terrassen",
                         "Köket"],
 # --- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "hokensgata8": ["Vardagsrummet mot Hökens gata",
                 "Den ena kakelugnen, i bruk",
                 "Vardagsrummet med den andra kakelugnen"],
 "folkskolegatan20": ["Terrassen i söderläge över Södermalms takåsar",
                      "Vardagsrummet med braskaminen och takbjälkarna",
                      "Köket under takfönstret"],
 "fleminggatan45": ["Balkongen mot trädkronorna",
                    "Planritningen – annonsen visar inga bilder inifrån",
                    "Kronobergsparken, runt hörnet"],
 "sanktgoransgatan78": ["Utsikten från köket över gården och takåsarna",
                        "Vardagsrummet mot Sankt Göransgatan",
                        "Köket, helrenoverat 2023"],
 "katarinabangata37": ["Huset från 1912 vid Katarina Bangata",
                       "Vardagsrummet med matplatsen mot gatan",
                       "Köket, totalrenoverat 2024"],
 "pontonjargatan33": ["Utsikten från balkongen mot Västerbron och Riddarfjärden",
                      "Mot Mälaren och Långholmen över gårdens grönska",
                      "Balkongen"],
 "tegelviksgatan14": ["Vardagsrummet med fönster åt två håll",
                      "Köket i öppen planlösning",
                      "Balkongen i söderläge mot innergården"],
 "ingemarsgatan5": ["Hörnfönstren över takåsarna",
                    "Utsikten mot Vanadislunden",
                    "Köket med marmorbänkar"],
 "tralgrand1": ["Balkongen högst upp, mot vattnet och takåsarna",
                "Vardagsrummet med utgång till balkongen",
                "Köket"],
 "torsgatan25": ["Vardagsrummet med det bågformade fönstret",
                 "Utsikten över Vasaparken från den största balkongen",
                 "Köket från Canadakök i massiv björk"],
 "badstrandsvagen26": ["Utsikten över takåsarna mot Äppelviken och Brommas stränder",
                       "Vardagsrummet med den öppna spisen",
                       "Sovrummet på övervåningen, under takfönstren"],
 "storskarsgatan6": ["Balkongen runt hörnet, över Tessinparken och Gärdets tak",
                     "Den öppna spisen i vardagsrummet",
                     "Köket, med plats för en stor matplats"],
 # --- tillkommen med listlasningen 28 september 2026
 "sjobjornsvagen12": ["Utsikten över Mälaren mot Essingeöarnas stränder",
                      "Vardagsrummets murade öppna spis",
                      "Vardagsrummet under nocken, med fönster och balkongdörr mot vattnet"],
 # --- tillkommen med listlasningen 24 september 2026
 "fabrikorvagen20": ["Balkongen mot Stockholms inlopp, med tallar i förgrunden",
                     "Vardagsrummet och matplatsen, med fönsterväggen mot grönskan",
                     "Utsikten över farleden och den skogklädda stranden på andra sidan"],
 "pipersgatan16": ["Västerterrassen högst upp, med Kungsholmens takåsar och city i blickfånget",
                   "Vardagsrummet, i delvis öppen planlösning mot köket",
                   "Utsikten ned mot Rådhuset och den anlagda trädgården framför"],
 "formansvagen21": ["Söderbalkongen högst upp, mot den skogsklädda bergsknallen",
                    "Sällskapsytan med köksö och fönster åt flera håll",
                    "Hörnrummets fönster mot grönskan och kvarteret"],
 # --- tillkomna med listlasningen 22 september 2026
 "upplandsgatan62": ["Sällskapsrummet: kakelugn, stuckaturfris, fiskbensparkett och "
                     "fönsterparti mot gatan",
                     "Den stora balkongen mot innergården – gårdens trädgård ligger nedanför, "
                     "takåsarna runtom",
                     "Köket i fil med matplatsen, och dörren ut till den andra balkongen"],
 # -- tillkomna 2026-10-08
 "sigtunagatan5": ["Utsikten över Vasastans takåsar från terrassen", "Terrassen i sydväst",
                   "Eldstaden under takbjälkarna"],
 "smedsbacksgatan32": ["Utsikten mot Värtan och Lidingö", "Terrassen om 15 kvm högst upp",
                       "Eldstaden i köket"],
 "volundsgatan3": ["Balkongen mot gården och dess stora träd", "Vardagsrummet",
                   "Köket med den öppna spisen"],
 "ludvigsbergsgatan33": ["Riddarfjärden och Stadshuset genom vardagsrummets fönster",
                         "Utsikten från Skinnarviksberget", "Vardagsrummet"],
 "mjolnarvagen4b": ["Takterrassen om 40 kvm mot Stockholms inlopp och Djurgården",
                    "Vardagsrummet med fönster åt två håll och dörren ut mot terrassen",
                    "Köket med köksö och fönster mot söder"],
 "valhallavagen67": ["Utsikten från balkongen i sydvästläge: trädkronorna först, takåsarna "
                     "och kyrktornet bakom",
                     "Sällskapsrummet med den marmorinfattade öppna spisen",
                     "Matplatsen med balkongdörrarna öppna mot vyn"],
 # --- tillkomna med listlasningen 20 september 2026. Tva av de tre saljs som
 # kommande forsaljningar, och for dem finns inga interiorbilder publicerade:
 # planritningen ar det enda som visar bostaden inifran, och den far darfor en
 # plats i stallet for en bild som inte finns.
 "norrastationsgatan62b": ["Innergården med växthus och grillplatser",
                           "Norra Stationsparken utanför porten, med Café Volta i huset",
                           "Planlösningen: fyra rum, två badrum och balkong mot gården"],
 "hagagatan14": ["Sällskapsrummet med fiskbensparkett, stuckatur och speglade pardörrar",
                 "Fönstret mot gatan, och den fungerande eldstaden",
                 "Balkongen mot innergården, i morgon- och förmiddagssol"],
 # Byrån har bara publicerat en bild och en planritning (2026-09-23); den
 # tredje bilden på sidan är mäklarens porträtt.
 "sandhamnsgatan75c": ["Innergården i Stettin 7 – annonsens enda publicerade bild",
                       "Planlösningen: terrass från sällskapsytan och balkong från sovrummet"],
 "vastmannagatan22": ["Fasaden mot Västmannagatan – huset uppfördes 1898",
                      "Planlösningen: tre rum, ett badrum och uteplats från sovrum 1"],
 # --- tillkommet med listlasningen 19 september 2026
 "roslagsgatan32": ["Sällskapsytan i hörnet, högst upp: fönster i två väderstreck och takåsar utanför",
                    "Fönstren i fil genom köket och vidare in i nästa rum – kalkstensö och stuckatur",
                    "Balkongen mot gården: stadens fasader och tak, och ställningarna för takprojektet"],
 # --- tillkomna med listlasningen 19 september 2026
 "nybodaringen89": ["Terrassen på det övre planet, med kvällssol och Södermalm i horisonten",
                    "Vardagsrummet på entréplanet och trätrappan upp till sovdelen",
                    "Fönstren mot söder – trädkronor närmast, stadens siluett bakom"],
 "kungsgatan86": ["Fasaden mot Kungsgatan – huset uppfördes 1888",
                  "Entréhallen med målat tak, stuckatur och bevarad färgsättning",
                  "Innergården med gräsyta och uteplats"],
 "bravallagatan9b": ["Vardagsrummet med platsbyggd bokvägg och fiskbensparkett",
                     "Köket, utbytt och med plats för matbord",
                     "Balkongen, femte våningen över Vasastans tak"],
 "skanegatan95": ["Utsikten från översta våningen: Sofia kyrka över Vita Bergens trädkronor",
                  "Köket från Ballingslöv och matplatsen, totalrenoverat 2021",
                  "Sofia kyrka sedd från balkongen i söderläge"],
 "amarantergrand1": ["Piperska murens barockträdgård – annonsens enda publicerade bild"],
 # --- departed from the saved list. Not printed: a property outside the list has
 # no section. The captions are kept with the images, as the rest of its evidence
 # is, and are needed again only if it comes back into the list.
 "bastugatan55": ["Kök och matplats under snedtaket, med takfönster",
                  "Vardagsrummet med braskamin, takstolar och bokvägg",
                  "Utsikten över Riddarfjärden och Söders trädkronor"],
 "folkungagatan118": ["Vardagsrum och matplats med fönster mot gatan",
                      "Trädallén längs Folkungagatan, sedd uppifrån",
                      "Balkongen med matplats över trädkronorna"],
 "robertalmstromsgatan10": ["Vardagsrummet med utgång till sydvästterrassen",
                            "Köket och sällskapsytan under snedtaket",
                            "Takåsarna och kvarterets landmärken från terrassen"],
 "johannesplan1": ["Sällskapsrummet med stuckatur och högresta fönster",
                   "Söderbalkongen med utsikt över takåsar och kyrktorn",
                   "Vardagsrummet med öppen spis och fönster åt två håll"],
 "hantverkargatan81": ["Burspråket mot Hantverkargatan, med sittplats",
                       "Köket och matplatsen med dörr ut till balkongen",
                       "Balkongen mot den slutna gården — ingen grönska i sikte"],
 "atlasgatan11": ["Vardagsrummet i fil, med fönster mot gatan",
                  "Söderbalkongen mot innergårdens grönska",
                  "Sällskapsrummet med pardörrar mot matsalen"],
 "torstenssonsgatan8": ["Matsalen med 1800-talstakhöjd och kristallkrona",
                        "Vardagsrummet med det stora rundbågade fönstret",
                        "Kullerstensgården med trädet, där uteplatsen får byggas"],
 "nybrogatan73a": ["Matplats och kök med kakelugn och fil mot vardagsrummet",
                   "Balkongen mot gården, över ateljéns plåttak",
                   "Gårdens grönska sedd från balkongen"],
 "frejgatan37": ["Vardagsrummet med braskamin och spiraltrappa till vindsplanet",
                 "Balkongen i höjd med Vanadislundens trädkronor",
                 "Vindsplanet under snedtak med takfönster"],
 "sanktpaulsgatan18": ["Utblicken över Maria Magdalena kyrkogårds trädkronor",
                       "Vardagsrummet med fiskbensparkett och två fönster",
                       "Kyrkan och lindalléerna som ligger rakt under fönstren"],
 "kvarnholmsvagen126": ["Söderbalkongen mot Svindersviken och skogssluttningen",
                        "Vattnet och skogen från vardagsrummets fönster",
                        "Köksön och matplatsen i öppen planlösning"],
 "hornsbergsstrand21": ["Sällskapsytan med fönster mot kvarterets grönska",
                        "Köket med köksö, vinkyl och matplats",
                        "Master bedroom med fönster åt två håll"],
 "sandelsgatan23a": ["Sällskapsytan med köksö i terrazzosten",
                     "Den franska balkongens helglasade pardörrar",
                     "Den eldningsbara öppna spisen i vardagsrummet"],
 "ekhagsvagen12": ["Utsikten från balkongen över Lilla Värtan",
                   "Balkongen med matplats i grönskan",
                   "Matplats och vardagsrum på övre plan"],
 "eknasvagen8b": ["Sjöutsikten över Mälaren från gavellägenheten",
                  "Vardagsrum med fungerande öppen spis",
                  "Den stora balkongen med eftermiddagssol"],
 "lindvallsgatan2": ["Balkongen mot den grönskande innergården",
                     "Vardagsrum och matplats i öppen planlösning",
                     "Sovrummet med direkt utgång till balkongen"],
 "dobelnsgatan87": ["Uteplatsen mot gårdens grönska",
                    "Kakelugnen i vardagsrummet – i dag inte i bruk",
                    "Sekelskiftesrum med brädgolv och höga fönster"],
 "artillerigatan85": ["Fungerande öppen spis i sällskapsrummet",
                      "Vardagsrummet med fönster åt två väderstreck",
                      "Matsalen med fiskbensparkett och skjutdörrar"],
 "riddargatan54": ["Balkongen i sydvästläge över takåsarna",
                   "Sällskapsrummet med två högresta fönster",
                   "Kakelugnen – i dagsläget inte fungerande"],
 "ostgotagatan19": ["Den fungerande kakelugnen och siktlinjen genom bostaden",
                    "Vardagsrummet med stuckatur och 3,2 m takhöjd",
                    "Balkongen mot gården med morgonsol"],
 "karlbergsvagen78": ["Söderbalkongen mot innergården",
                      "Utblicken från balkongen över gården",
                      "Vardagsrummet med utgång till balkongen"],
 "alstromergatan35": ["Vardagsrummet med öppet bjälklag och takfönster",
                      "Braskaminen, installerad av nuvarande ägare",
                      "Köket med pardörr ut till balkongen"],
 "bellmansgatan19": ["Utsikten från balkongen över takåsarna",
                     "Den fungerande kakelugnen från 1896",
                     "Föreningens gård intill Van der Nootska palatset"],
 "fleminggatan70": ["Utsikten över Kungsholmens tak",
                    "Vardagsrummet med synliga takbjälkar och takfönster",
                    "Matplats och kök i öppen planlösning"],
 "danderydsgatan28b": ["Uteplatsen mot den grönskande innergården",
                       "Matplats och sällskapsyta med fönster åt två håll",
                       "Fönstersätet med grönskan utanför"],
 "atlasgatan20": ["Vardagsrummet med öppen spis och fransk balkong",
                  "Franska balkongen mot Atlasområdets takåsar",
                  "Fiskbensparkett genom hela bostaden"],
 "gotgatan69": ["Den privata terrassen över Södermalms takåsar",
                "Utsikten från terrassen, fri från insyn",
                "Vardagsrum i öppen planlösning med utgång till terrassen"],
 "teknologgatan7c": ["Utsikten från terrassen över Vasastans tak",
                     "Sällskapsrummet med fungerande öppen spis",
                     "Terrassen om ca 7 kvm mot innergården"],
 "roslagsgatan37": ["Terrassen i sydvästläge med Vanadislunden i blickfånget",
                    "Sällskapsrummet med utgång till terrassen",
                    "Eldstaden och takbjälkarna i vindsvåningen"],
 "valhallavagen172": ["Balkongen i trädkronehöjd, insynsskyddad",
                      "Vardagsrummet med stort fönsterparti mot grönskan",
                      "Köket med köksö och inbyggd spishäll"],
 "narkesgatan2": ["", "", ""],
 # -- kvarvarande ur den forra listan
 "mjolnarvagen26": ["Vardagsrum och matplats under snedtak", "Utsikt över Saltsjön",
                    "Djurgården i blickfånget"],
 "katarinabangata33": ["Öppen social yta på entréplan", "Utsikt från takterrassen",
                       "Privat takterrass"],
 "kvarngatan22": ["Vardagsrum med öppen spis under synliga takbjälkar",
                  "Takterrassen i trädkronehöjd", "Utsikt över Södermalms takåsar och grönska"],
 "heleneborgsgatan38": ["Utsikt från balkongen över Riddarfjärden och Stadshuset",
                        "Hörnrummet med fönster åt två väderstreck", "Fiskbensparkett och balkongdörr"],
 "tulegatan25": ["Matplats och vardagsrum under takstolarna",
                 "Terrassen i sydvästläge över Vasastans tak",
                 "Föreningens innergård med pergola"],
 "bellmansgatan15": ["Balkongen mot grönskan och Maria Magdalena kyrka",
                     "Vardagsrum och matplats i öppen planlösning",
                     "Sovrummets balkong över Van der Nootska och takåsarna"],
 "pipersvag165": ["Entréplanets öppna planlösning med 2,90 m takhöjd",
                  "Balkongen ut mot föreningens trädgård",
                  "Övervåningen under snedtak med takfönster"],
 "disponentgatan6": ["Utsikten från balkongen över Mälaren och takåsarna",
                     "Huset från gatan, med ICA Essingen i bottenplanet",
                     "Strandpromenaden och badbryggorna hundra meter bort"],
}

_GREEN_RATING = {
 # --- tillkomna med lasningen av listan 12 december 2026
 "sockerbruksgrand10": "Utmärkt",
 "vapengatan15": "God",
 "ekensbergsvagen124": "Mycket god",
 "gotlandsgatan64": "Svag",
 "olausmagnusvag57": "Utmärkt",
 "odengatan12a": "Måttlig",
 "asogatan167a": "Svag",
 # --- tillkomna med lasningen av listan Lagenheter 4 december 2026
 "vanskapsvagen36vaning3": "Utmärkt",
 "grondalsvagen120": "Mycket god",
 "arbetargatan34": "Svag",
 "atlasvagen31": "God",
 # --- tillkomna med lasningen av listan Lagenheter 2 december 2026
 "fridhemsgatan15": "Måttlig",
 "gjorwellsgatan17": "God",
 "kungsholmsstrand109": "God",
 "wollmaryxkullsgatan10": "Måttlig",
 "rosenlundsgatan28a": "Måttlig",
 "upplandsgatan46": "Svag",
 "sigurdringsgata5": "God",
 # --- tillkomna med lasningen av listan Lagenheter 28 november 2026
 "wennerbergsgatan6bvaning6": "Mycket god",
 "wennerbergsgatan6bvaning5": "Måttlig",
 "grenljusbacken21": "Mycket god",
 "karlbergsvagen67": "Svag",
 "sysslomansgatan22": "Måttlig",
 "adanilssonsgata5": "Svag",
 # --- tillkomna med lasningen av listan Lagenheter 26 november 2026
 "skontorpsvagen9": "God",
 "vindragarvagen4": "Mycket god",
 "midsommarvagen31": "God",
 "hovdingagatan34": "God",
 "lundagatan37": "Måttlig",
 # --- tillkomna med lasningen av listan Lagenheter 25 november 2026, och Tideliusgrand 5 pa begaran
 "tideliusgrand5": "Måttlig",
 "tomtebogatan44": "Måttlig",
 # --- tillkomna med lasningen av listan Lagenheter 22 november 2026
 "gjutargatan4a": "Måttlig",
 "lindhagensterrassen9": "Svag",
 "malmgardsvagen28": "Utmärkt",
 "olauspetrigatan4": "Mycket god",
 "backvagen120": "God",
 "kamrerarvagen30": "Utmärkt",
 "swedenborgsgatan15avaning6": "Svag",
 "marieviksgatan38": "Svag",
 "torsgatan27": "God",
 "lindhagensgatan55": "God",
 "dannemoragatan16a": "Måttlig",
 # --- tillkomna med lasningen av listan Lagenheter 20 november 2026
 # Kocksgatan 30 ser takasar och grannfasader; gronskan ar innergardens nedanfor balkongen:
 # Svag, som Birger Jarlsgatan 115A.
 "kocksgatan30": "Svag",
 "dobelnsgatan47": "Svag",
 "mariaprastgardsgata14": "Svag",
 "hagerstensvagen159avaning1": "Måttlig",
 # --- tillkomna med lasningen av listan Lagenheter 17 november 2026
 "runiusgatan3": "Svag",
 "ehrensvardsgatan3": "Mycket god",
 "dalagatan30": "Svag",
 "lovealmqvistsvag10": "God",
 "ostermalmsgatan": "Måttlig",
 "swedenborgsgatan15a": "Måttlig",
 "lundagatan50": "God",
 "pokalvagen3": "Mycket god",
 "instrumentvagen26": "Måttlig",
 "ivarvidfamnesgata6": "God",
 "blommensbergsvagen159": "Mycket god",
 "hornsgatan156": "Måttlig",
 "hagerstensvagen130": "Svag",
 "vulcanusgatan3": "God",
 "vindragarvagen2": "Mycket god",
 # --- tillkomna med lasningen av listan Killer lagenheter 12 november 2026, satta mot
 # annonsens bilder. Birger Jarlsgatan 115A ser takasar fran terrassen, med en planterad
 # gard nedanfor: Svag, som Karlsviksgatan 19. Hagerstensvagen 126 ser fran burspraken och
 # balkongen rakt in i stora lovtrad over gatan: God, som Ivar Vidfamnes gata 14.
 "birgerjarlsgatan115a": "Svag", "hagerstensvagen126": "God",
 # --- tillkomna med lasningen av listan Billiga lagenheter 10 november 2026, satta mot
 # annonsens bilder. Smedsbacksgatan 32 vaning 3 ser vida over hostfargade tradkronor mot
 # Hjorthagen: Mycket god. Smedsbacksgatan 3A ser trädtoppar och parken bakom huset, med
 # Gardet langre bort: God. Torsten Alms gata 17 ser Aspuddsparken, Stockholmsvagen 19
 # gronskan pa baksidan och Tellusborgsvagen 33 tradkronorna pa garden: God. Erik
 # Dahlbergsgatan 29A ser popplar over taken, Hagerstensvagen 159A gardens trad och
 # Hollandargatan 9A takasar och enstaka trad: Mattlig. Vikingagatan 24 och Sankt
 # Eriksgatan 66 ser fasader och gardar: Svag.
 "smedsbacksgatan32vaning3": "Mycket god", "smedsbacksgatan3a": "God",
 "torstenalmsgata17": "God", "stockholmsvagen19": "God", "tellusborgsvagen33": "God",
 "erikdahlbergsgatan29a": "Måttlig", "hagerstensvagen159a": "Måttlig",
 "hollandargatan9a": "Måttlig", "vikingagatan24": "Svag", "sankteriksgatan66": "Svag",
 # --- tillkomna med lasningen av listan Killer lagenheter 10 november 2026, satta mot
 # annonsens bilder. Furusundsgatan 9 har tallar och lovtrad direkt utanfor fonstren och
 # Valhallavagen 146B tradkronorna langs Valhallavagen och en stor gron innergard: God.
 # Volundsgatan 3 ser over gardarnas trad och takasar: Mattlig. Lojtnantsgatan 14 ser bara
 # takasar: Svag.
 "furusundsgatan9": "God", "valhallavagen146b": "God", "volundsgatan3vaning4": "Måttlig",
 "lojtnantsgatan14": "Svag",
 # --- tillkomna med lasningen av listan Killer lagenheter 8 november 2026, satta mot
 # annonsens bilder. Rorstrandsgatan 58 ser over Karlbergskanalen och slottsparken, och
 # Sandhamnsgatan 75F over Gardets oppna falt: Mycket god. Mariatorget 8A ser rakt in i
 # tradkronorna vid Sankt Paulskyrkan, Drottningholmsvagen 4 over Kronobergsparken,
 # Karlbergsvagen 54 en lummig tradgard och Sankt Eriksgatan 65 Karlbergssjon med
 # strandens trad: God. Gardar med trad, en allé eller takasar med gronska ger Mattlig;
 # rena takasar och gatuvyer Svag. Alfhild Tamms gata 5 har inga bilder: Svag.
 "rorstrandsgatan58": "Mycket god", "sandhamnsgatan75f": "Mycket god",
 "mariatorget8a": "God", "drottningholmsvagen4": "God", "karlbergsvagen54": "God",
 "sankteriksgatan65": "God", "valhallavagen141": "God",
 "brannkyrkagatan54a": "Måttlig", "drottningholmsvagen76": "Måttlig",
 "mariaprastgardsgata22": "Måttlig", "vastmannagatan90": "Måttlig",
 "katarinabangata33vaning3": "Måttlig", "vasterasgatan5": "Måttlig",
 "sankteriksgatan5": "Måttlig",
 "hokensgata6": "Svag", "ringvagen123": "Svag", "roslagsgatan40a": "Svag",
 "norraagnegatan32": "Svag", "alfhildtammsgata5": "Svag",
 # --- tillagd pa begaran 5 november 2026, satt mot maklarens bilder. Hovdingagatan 36 ser
 # fran hogsta vaningen at bada hall rakt in i lovtradens kronor, utan vid utblick: God.
 "hovdingagatan36": "God",
 # --- tillkomna med lasningen av listan Billiga lagenheter 3 november 2026, satta mot
 # annonsens bilder. Dannemoragatan 8 ser fran balkongen hogt upp lovtrad pa garden och
 # takasar: Mattlig. Grevgatan 23B har vildvin och planteringar pa en sluten gard, och
 # Idrottsgatan 6 och Gjorwellsgatan 15 gatutrad utan bilder inifran: Mattlig.
 # Forradsgatan 14 har bjorkar och gronytor mellan punkthusen rakt framfor balkongen: God.
 "dannemoragatan8": "Måttlig", "grevgatan23b": "Måttlig", "idrottsgatan6": "Måttlig",
 "gjorwellsgatan15": "Måttlig", "forradsgatan14": "God",
 # --- tillkomna med lasningen av listan Billiga lagenheter 1 november 2026, satta mot
 # annonsens bilder. Heleneborgsgatan 14 ser fran balkongen hogst upp Langholmens
 # gronska och Riddarfjarden: Mycket god. Sverkersgatan 2 har tallar och lovtrad rakt
 # framfor burspraket, utan vid utblick: God. Rasundavagen 74 ser gatans ekar och husen
 # mittemot, och Norrtullsgatan 63 takasar med gronska i fjarran: Mattlig.
 "heleneborgsgatan14": "Mycket god", "sverkersgatan2": "God",
 "rasundavagen74": "Måttlig", "norrtullsgatan63": "Måttlig",
 # --- tillkomna med lasningen av listan Billiga lagenheter 30 oktober 2026, satta mot
 # annonsens bilder. Rindogatan 7 har inga bilder inifran, varken pa Booli eller hos
 # maklaren; balkongen ligger mot en gron gard mellan lamellhusen enligt texten: Mattlig.
 "rindogatan7": "Måttlig",
 # --- tillkomna med lasningen av listan Billiga lagenheter 27 oktober 2026, satta mot
 # annonsens bilder. Svarvargatan 10 ser fran fjarde vaningen ut over Karlbergssjon,
 # strandens lovtrad och Karlbergs slottspark: Mycket god. Solnavagen 108 ser fran
 # balkongen en gron gard mellan gardsfasaderna och fran vardagsrummet husen mittemot:
 # Mattlig. Riksdalervagen 16 har inte bilderna granskade; annonsen sager fri utsikt i
 # vaster utan att namna gronska: Mattlig.
 "svarvargatan10": "Mycket god", "solnavagen108": "Måttlig", "riksdalervagen16": "Måttlig",
 # --- tillkomna med lasningen av listan Billiga lagenheter 25 oktober 2026, satta mot
 # annonsens bilder. Styrbjornsvagen 24 ser fran balkongen hogst upp ett hav av
 # tradkronor till horisonten, utan vatten: Mycket god, som Pelargatan 11. Anders Reimers
 # vag 15 har lovtrad rakt utanfor fonstren mot strandpromenaden: God. Hagerstensvagen 97B
 # har tradkronor och bergknallen framfor de stora fonstren: God. Rastavagen 8B ser
 # Solparkens tallar och lovtrad fran balkongen, mellan fasaderna: God. Ralambsvagen 29
 # har inga bilder ur bostaden; annonsen och husbilderna visar stora trad runt huset:
 # Mattlig. Karlsviksgatan 9 ser en lummig plantering pa en sluten gard, Torkel
 # Knutssonsgatan 29 en gard med trad och planteringar, Hagerstensvagen 157A och 165B
 # gardar med trad mellan grannhusen, och Jakobsdalsvagen 18 takasar och enstaka trad:
 # Mattlig. Mittfaltsgatan 3 har inga bilder ur bostaden; annonsen visar Rastasjon och
 # parker i omradet, inte utsikten: Mattlig.
 "styrbjornsvagen24": "Mycket god", "andersreimersvag15": "God", "hagerstensvagen97b": "God",
 "rastavagen8b": "God", "ralambsvagen29": "Måttlig", "karlsviksgatan9": "Måttlig",
 "torkelknutssonsgatan29": "Måttlig", "hagerstensvagen157a": "Måttlig",
 "hagerstensvagen165b": "Måttlig", "jakobsdalsvagen18": "Måttlig", "mittfaltsgatan3": "Måttlig",
 # --- tillkomna med lasningen av listan Billiga lagenheter 24 oktober 2026, satta mot
 # annonsens bilder. Pelargatan 11 ser fran fjarde vaningen ut over ett hav av tradkronor
 # mot horisonten: Mycket god. Vanskapsvagen 36 har tallar och lovtrad nara balkongerna:
 # God. Ivar Vidfamnes gata 14 ser fran balkongen rakt in i tradkronorna: God.
 # Sjobjornsvagen 15E har tradgardens gronska framfor uteplatsen och Malaren mellan husen:
 # God. Nackrosvagen 33 ser gatans trad och tegelhusen mittemot, koket en tallskog: Mattlig.
 "pelargatan11": "Mycket god", "vanskapsvagen36": "God", "ivarvidfamnesgata14": "God",
 "sjobjornsvagen15e": "God", "nackrosvagen33": "Måttlig",
 # --- tillkomna med lasningen av listan Killer lagenheter 23 oktober 2026, satta mot
 # annonsens bilder och text. Tengdahlsgatan 49 ser fran hogsta vaningen ut over Hammarby
 # sjo: Mycket god. Karlbergsvagen 73 har allens lovtrad rakt utanfor fonstren: God.
 # Bergsgatan 26 vaning 4 ser fran balkongen ner i gardens lovtrad: Mattlig. Karlsviksgatan 19
 # ser takasar fran terrassen och har en planterad gard nedanfor: Svag. Karlavagen 92A ser
 # gardsfasader och tak: Svag.
 "tengdahlsgatan49": "Mycket god", "karlbergsvagen73": "God", "bergsgatan26v4": "Måttlig",
 "karlsviksgatan19": "Svag", "karlavagen92a": "Svag",
 # --- tillkomna med lasningen av listan Billiga lagenheter 23 oktober 2026, satta mot
 # annonsens bilder. Hovdingagatan 28 ser fran forsta vaningen at tre hall rakt in i
 # tradgardens och kvarterets lovtrad: God. Allan Edwalls gata 4 har en ekalle och gardens
 # tradkronor framfor balkongen: God. Husabyvagen 17 ser fran balkongen ut over gardens stora
 # lovtrad: God. Radiusbacken 23 (forsta vaningen) har en vagg av lovtrad framfor fonstren:
 # God. Johannesbergsgatan 3 ser over tradkronor mot stadslandskapet: Mattlig. Sodra
 # Langgatan 32 ser tak och enstaka tradkronor: Mattlig. Ostervagen 28B ser fasader och tak
 # med nagra trad nedanfor: Mattlig.
 "hovdingagatan28": "God", "allanedwallsgata4": "God", "husabyvagen17": "God",
 "radiusbacken23vaning1": "God", "johannesbergsgatan3": "Måttlig",
 "sodralanggatan32": "Måttlig", "ostervagen28b": "Måttlig",
 # --- tillkomna med listlasningen 22 oktober 2026, satta mot annonsens bilder. Frejgatan 36A
 # ser fran terrassen rakt ner i Enkehusparkens grasmattor och stora lovtrad: Mycket god.
 # Sankt Eriksgatan 58C har stadspanoramat med Karlbergskanalens trad nedanfor: Mattlig.
 # Lundagatan 46 har ett stort lovtrad pa en sluten gard: Mattlig. Hantverkargatan 86 och
 # Dalagatan 74A ser bara takasar och skorstenar: Svag.
 "frejgatan36a": "Mycket god", "sankteriksgatan58c": "Måttlig", "lundagatan46": "Måttlig",
 "hantverkargatan86": "Svag", "dalagatan74a": "Svag",
 # --- tillkomna med listlasningen 21 oktober 2026 (andra laddningen), satta mot annonsens
 # bilder. Barnangsgrand 4 ser fran terrassen ut over Barnangens tradkronor mot Hammarby
 # kanal: God. Bergsundsgatan 4 har ett tak av tradkronor framfor balkongen: God.
 # Disponentgatan 6 (4 tr) ser tradkronor och en glimt av Malaren: God. Lumaparksvagen 1
 # har takasar och nagra trad men inte parken i bild: Mattlig. Sankt Eriksgatan 25A ser
 # fasader at bada hall: Svag.
 "barnangsgrand4": "God", "bergsundsgatan4": "God", "disponentgatan6b": "God",
 "lumaparksvagen1": "Måttlig", "sankteriksgatan25a": "Svag",
 # --- tillkomna med listlasningen 21 oktober 2026, satta mot annonsens bilder.
 # Radiusbacken 23 ser fran allrum och balkong ut over gardens och kvarterets
 # lovtrad: God. Lilla Vasterbron 6 har parkens tradkronor pa avstand fran
 # balkongen men fasad fran vardagsrummet: Mattlig. Asvagen 2 ser fran balkongen
 # rakt ut over ett tak av lovtrad: Mycket god. Surbrunnsgatan 9 har inga bilder,
 # och natur som inte gatt att bedoma raknas som Svag.
 "radiusbacken23": "God", "lillavasterbron6": "Måttlig", "asvagen2": "Mycket god",
 "surbrunnsgatan9": "Svag",
 # --- tillkommen med listlasningen 20 oktober 2026, satt mot annonsens bilder.
 # Heleneborgsgatan 50 ser Langholmens och Palsundsparkens lovtrad over hela
 # utsikten fran vardagsrummet, med en glimt av Palsundet bakom tradkronorna
 # och Vasterbrons pafart i kanten: Mycket god, som Fredhallsgatan 3:s park --
 # vattnet ar for litet i bilden for att bara Utmarkt.
 "heleneborgsgatan50": "Mycket god",
 # --- tillkommen med listlasningen 19 oktober 2026, satt mot annonsens bilder.
 # Fredhallsgatan 3 ser rakt in i Tora Dahls parks stora lovtrad fran vardagsrum
 # och balkong, med Fredhallsklipporna ett par kvarter bort men inget vatten i
 # utsikten: Mycket god.
 "fredhallsgatan3": "Mycket god",
 # Sodermannagatan 45 ser takasar och, bortom dem, Vita bergens lovtrad kring
 # Sofia kyrka: Mattlig, ett steg over Bellmansgatan 32:s tak utan nagot gront.
 "sodermannagatan45": "Måttlig",
 # --- tillkomna med listlasningen 18 oktober 2026, satta mot annonsernas bilder.
 # Krukmakargatan 5 ser en gron gard med odlingar och nagra trad mellan gula
 # gardsfasader: Mattlig, som Bergsgatan 26. Bellmansgatan 32 ser takasar och
 # ingenting gront: Svag, som Folkskolegatan 20.
 "krukmakargatan5": "Måttlig", "bellmansgatan32": "Svag",
 # --- tillkommen med listlasningen 17 oktober 2026, satt mot annonsens bilder.
 # Wennerbergsgatan 2 ser en gron gard med stora lovtrad och, mellan lamellhusen,
 # en glimt av Malaren: God, som Smedsbacksgatans vatten bortom husen.
 "wennerbergsgatan2": "God",
 # --- tillkomna med listlasningen 16 oktober 2026, satta mot annonsernas bilder.
 # Tjurbergsgatan 34 och Ostgotagatan 75 ser stora lovtrad pa en lummig gard fran
 # balkongen: God. Lignagatan 4 ser gardens fasader och nagra rabatter: Svag.
 "tjurbergsgatan34": "God", "ostgotagatan75": "God", "lignagatan4": "Svag",
 "alkemisten1904": "Måttlig",
 "havsfruvagen4": "Mycket god",
 "kvarnholmsvagen104a": "Utmärkt",
 # --- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "fleminggatan45": "God", "folkskolegatan20": "Svag",
 "sanktgoransgatan78": "Måttlig",
 "tegelviksgatan14": "God", "ingemarsgatan5": "God", "tralgrand1": "Mycket god",
 "torsgatan25": "Mycket god",
 # Tillkomna 2026-10-08, satta mot annonsernas text och bilder. Vatten fran fonstren ger
 # Utmarkt: Siloplatsen 2 (Saltsjon och Djurgarden), Ormbergsvagen 20 och Gronviksvagen 191
 # (Malaren), Marviksvagen 5 (Arstaviken och Arstaskogen). Riddarfjarden over gata eller
 # gard ger Mycket god. Smedsbacksgatan 32 ser vatten och Lidingos strand, men bortom
 # Frihamnens kontorshus och hamn: God, liksom Bjurholmsplans kastanjer och Sandhamnsgatans
 # gronska. Ett stort trad pa en gron gard (Volundsgatan 3) och tradrader ar Mattlig;
 # takasar (Sigtunagatan 5, satt mot bilderna) och gardsfasader Svag.
 "siloplatsen2": "Utmärkt", "ormbergsvagen20": "Utmärkt", "gronviksvagen191": "Utmärkt",
 "marviksvagen5": "Utmärkt", "ludvigsbergsgatan33": "Mycket god",
 "pontonjargatan33": "Mycket god", "smedsbacksgatan32": "God",
 "bjurholmsplan17": "God", "sandhamnsgatan42b": "God",
 "volundsgatan3": "Måttlig", "katarinabangata37": "Måttlig", "bergsgatan26": "Måttlig",
 "tomtebogatan13b": "Svag", "sigtunagatan5": "Svag",
 # Tillkomna 2026-10-02, satta mot annonsernas bilder. Storskarsgatan 6 ser Tessinparkens
 # tradkronor fran balkongen och Valhallavagen 38 en lummig gard och esplanadens trad: God.
 # Sankt Eriksplan 15 ser takasar och gatans tradrader: Mattlig. Birkagatan 28A ser en smal
 # gata och garden, som inte ar visad: Svag.
 "storskarsgatan6": "God", "valhallavagen38": "God", "sankteriksplan15": "Måttlig",
 "birkagatan28a": "Svag",
 # Tillkomna 2026-10-01. Mjolnarvagen 4B ser Saltsjon och Djurgardens skog fran terrass
 # och balkong: Utmarkt. Torsgatan 63 ser fasader och takasar: Svag.
 "mjolnarvagen4b": "Utmärkt", "torsgatan63": "Svag",
 # Tillkomna 2026-09-29, satta mot annonsernas bilder ur bostaderna. Banergatan 55 ser rakt
 # in i stora lovtrad fran balkongen: Mycket god. Hagaesplanaden 73 har Norra Stationsparken
 # nedanfor balkongen och Rorgangargatan 11 Sjostadsviken over garden: God. Kampementsgatan
 # 14 ser grasmattor och trad mellan skivhusen: Mattlig. Torsplan 8 ser takasar: Svag.
 "banergatan55": "Mycket god", "hagaesplanaden73": "God", "rorgangargatan11": "God",
 "kampementsgatan14": "Måttlig", "torsplan8": "Svag",
 # Tillkomna 2026-09-28, satta mot annonsernas bilder ur bostaderna. Sjobjornsvagen 12 ser
 # Malaren, Essingeoarnas tradklatta strander och parken nedanfor huset: Utmarkt.
 # Folkungagatan 81 har tradkronor och kyrkan mot gatan och trad pa garden,
 # Folkungagatan 102 ett stort korsbarstrad rakt framfor balkongen och Karlsviksgatan 10
 # en gard med hoga lovtrad: God. Renstiernas gata 28 och Hogbergsgatan 67 ser mest tak,
 # med en stor gron gard respektive tradkronor i ett parkstrak: Mattlig. De ovriga ser
 # gardsfasader, gator eller tak. Angskarsgatan 6 har inga bilder ur bostaden och ar
 # darfor inte bedomd.
 "sjobjornsvagen12": "Utmärkt", "folkungagatan81": "God", "folkungagatan102": "God",
 "karlsviksgatan10": "God", "renstiernasgata28": "Måttlig", "hogbergsgatan67": "Måttlig",
 "riddargatan28b": "Svag", "tjarhovsgatan12": "Svag", "tomtebogatan46": "Svag",
 "rorstrandsgatan22a": "Svag", "surbrunnsgatan4": "Svag", "hokensgata8": "Svag",
 "surbrunnsgatan16": "Svag", "assessorsgatan14": "Svag", "angskarsgatan6": "Ej bedömd",
 # Tillkomna 2026-09-25, satta mot annonsernas bilder ur bostaderna och inte mot
 # maklarens panoraman. Lilla Vasterbron 10 ser Ralambshovsparken, Riddarfjarden
 # och Vasterbron i en glipa mellan grannhusen -- bilden med det oppna fonstret
 # visar fasader pa bada sidor -- och koksidan ett hotell och Essingeleden.
 # Badstrandsvagen 26 ser over takasar mot Appelviken och Brommas skogsklatta
 # strander: vattnet och skogen ligger bortom taken och inte i forgrunden. Bada
 # far darfor Mycket god och inte Utmarkt. Skoldgatan 5 har tradkronor utanfor
 # koket och en planterad gard, men vardagsrummet ser mot gardens fasader.
 "lillavasterbron10": "Mycket god", "badstrandsvagen26": "Mycket god", "skoldgatan5": "God",
 # Tillkomna 2026-09-24. Fabrikorvagen 20 ar satt mot annonsens egna bilder ur
 # bostaden: vattnet i Stockholms inlopp och tallar i forgrunden fran kok,
 # balkong och sovrum. Ekedalsgatan 10 ar nyproduktion och har bara
 # visualiseringar; betyget vilar pa dem och pa kartan -- kontorskvarter och
 # sparomrade, med en skogsklad bergsknalle vid sidan av huset.
 "fabrikorvagen20": "Utmärkt", "ekedalsgatan10": "Måttlig",
 # Senare samma dag. Arganggatan 1 ar satt mot annonsens bilder ur bostaden:
 # Arstaviken rakt fram, Arsta holme och Arstaskogens strand at ena sidan och
 # Tantolunden och Sodermalms takasar over vattnet. Samma grad som
 # Disponentgatan 6 -- vatten, tradkronor och stad -- och inte Utmarkt, eftersom
 # broarna, byggkranarna och grannhoghusen ar en lika stor del av vyn som det grona.
 "argangsgatan1": "Mycket god",
 # Tillkommen 2026-09-23, senare samma dag. Satt mot annonsbilderna: utsikten
 # ar takasar och city at alla hall, och det grona ar Radhusets anlagda
 # tradgard rakt nedanfor och enstaka tradkronor. Mer an Gotgatan 69:s rena
 # takvy, langt fran en park eller vatten i blickfanget.
 "pipersgatan16": "Måttlig",
 # Tillkommen 2026-09-23. Satt mot annonsbilderna: balkongen och hornrummets
 # fonster ser rakt ut over en skogsklad bergsknalle, och innergarden under ar
 # planterad. Den nya bebyggelsen runt omkring syns i samma bilder.
 "formansvagen21": "Mycket god",
 # Added 2026-09-19. The ratings are set against the listing photographs and not
 # against the sales text: Kungsgatan 86 has not a single interior picture, so
 # its rating rests on the courtyard shot.
 "roslagsgatan32": "Svag",
 # Added 2026-09-20. Vastmannagatan 22 has no photograph of the courtyard at all --
 # only the facade and the floor plan are published -- so it gets no rating rather
 # than a rating taken from the sales text.
 "norrastationsgatan62b": "God", "hagagatan14": "Måttlig",
 "vastmannagatan22": "Ej bedömd",
 "nybodaringen89": "Utmärkt", "kungsgatan86": "Svag",
 "bravallagatan9b": "Svag", "skanegatan95": "Utmärkt",
 "amarantergrand1": "Mycket god",
 "sanktpaulsgatan18": "Utmärkt", "kvarnholmsvagen126": "Utmärkt",
 "hornsbergsstrand21": "God", "sandelsgatan23a": "Mycket god",
 "roslagsgatan37": "Utmärkt", "disponentgatan6": "Mycket god", "fleminggatan70": "Svag",
 "heleneborgsgatan38": "Utmärkt", "gotgatan69": "Svag", "bellmansgatan15": "Mycket god",
 "eknasvagen8b": "Utmärkt", "kvarngatan22": "Mycket god", "pipersvag165": "Utmärkt",
 "teknologgatan7c": "Måttlig", "ekhagsvagen12": "Utmärkt", "artillerigatan85": "Måttlig",
 "valhallavagen172": "Mycket god", "lindvallsgatan2": "God", "karlbergsvagen78": "Måttlig",
 "alstromergatan35": "Svag", "bellmansgatan19": "Mycket god", "tulegatan25": "Svag",
 "atlasgatan20": "Svag", "mjolnarvagen26": "Utmärkt", "ostgotagatan19": "Svag",
 "danderydsgatan28b": "God", "dobelnsgatan87": "God", "riddargatan54": "Svag",
 "narkesgatan2": "Ej bedömd", "katarinabangata33": "Svag",
 # Tillkomna 2026-09-22, satta mot annonsbilderna som ovriga. Tva av dem har
 # inga inredningsbilder alls -- Fleminggatan 105 publicerar fasad, gard och
 # kvarter, Sandhamnsgatan 75C en enda gardsbild och en planritning -- sa deras
 # betyg vilar pa gardsbilden, precis som Kungsgatan 86:s gor. Ingen av dem har
 # en bild tagen ur ett fonster, vilket ar vad betyget egentligen fragar efter.
 "valhallavagen67": "Utmärkt", "upplandsgatan62": "Mycket god",
 "tulegatan32a": "Svag", "sandhamnsgatan75c": "God", "fleminggatan105": "Måttlig",
 # Departed. The rating is the property's and not the list's, so it stands
 # unchanged.
 "bastugatan55": "Utmärkt", "folkungagatan118": "Mycket god",
 "robertalmstromsgatan10": "Svag", "johannesplan1": "God",
 "hantverkargatan81": "Svag", "atlasgatan11": "Måttlig",
 "torstenssonsgatan8": "God", "nybrogatan73a": "Svag",
 "frejgatan37": "Mycket god",
}

# The ranking in full. It is computed and no longer written by hand: each
# criterion in AGENTS.md, *Rangordningen*, has a scale and a weight, and
# rank_check.rank() sorts on the sum -- see its docstring for the weights,
# the tie rule and why the hand had to go. Up to 2026-09-24 this was a list,
# and the weighing between the criteria lived in comments beside it, including
# a rule nobody had asked for that was applied to one single pair.
#
# Only the selected properties that can still be bought stand here; see the
# selection below. The tail stands where a rule puts it and not on merits: the
# properties whose light could not be judged at all (_UNJUDGED; Narkesgatan 2,
# with neither floor nor aspect in the material, until it left the list), since
# light is the first criterion and a sum without it would rank the property on
# everything but the thing that matters most. The associations that do not own
# their land stood after them until 2026-10-16, when the land became part of the
# selection.
def _pts(x):
    """1.5 -> '1,5', 1.0 -> '1', 0.75 -> '0,75'."""
    return num(x, next(d for d in (0, 1, 2) if round(x, d) == x))


_CRITERION_NAME = dict(ljus="ljus", natur="natur", forening="förening", uterum="uterum",
                       omrade="område", eldstad="eldstad")


def _or_list(items, word="eller"):
    return items[0] if len(items) == 1 else "%s %s %s" % (", ".join(items[:-1]), word, items[-1])


_steps = {}
for _k in rank_check.CRITERIA:
    if rank_check.even_steps(_k):
        _steps.setdefault(rank_check.points_per_step(_k), []).append(_CRITERION_NAME[_k])
STEP_TEXT = _or_list(["ett steg %s väger %s" % (_or_list(v), _pts(p_)) for p_, v in _steps.items()],
                     "och") + " poäng"


# ------------------------------------------------------------- the selection
# Of the flats the start date selects, only those whose association owns its
# land and is graded Medel or better are ranked and get a section. Okänd does
# not pass: an association nobody has read is not one to bid into, however
# good the flat. The grade rule dates from 2026-10-11; the land rule was the
# ranking's tail until 2026-10-16, when it became part of the selection
# (uppdragsgivarens beslut), as the house analysis already had it. A second
# rule -- motiverat mittvarde at most 11.4 MSEK -- was dropped on 2026-10-11;
# the price stands in the ranking table instead of deciding who is shown.
#
# The others are analysed exactly as the selected ones are -- documents,
# fact base, model -- and the report names them in a table at the end with
# the reason, so that a flat on the viewing schedule is never silently missing.
#
# A flat on request (facts.ON_REQUEST) is not put to the grade rule
# (uppdragsgivarens beslut 2026-10-16): the client asked to see it, and a flat
# Booli has not listed yet often has an association nobody has read, which is
# exactly the Okänd the rule keeps out. The land rule holds for it too. It is
# ranked by the same five criteria as the rest, and its weak grade weighs
# there; the report says why it is printed, and warns before a bid when its
# association is Okänd.
PASSING_GRADES = ("Mycket stark", "Stark", "Medel")
ON_REQUEST = showings.on_request()


def rejection(o):
    """Why the flat is not in the ranking, as Swedish phrases; empty if it is."""
    why = []
    if not o["owns_land"]:
        why.append("föreningen äger inte marken")
    g = association.grade(o["slug"])["betyg"]
    if o["slug"] not in ON_REQUEST and g not in PASSING_GRADES:
        why.append("föreningens betyg är %s" % g)
    return why


# What the run would hold but cannot be bought: sold, or still in the list
# with its advert withdrawn. Neither is ranked or gets a section; both stand
# in a table of their own at the end (uppdragsgivarens beslut 2026-10-16),
# ahead of the selection -- a withdrawn flat on a ground lease is withdrawn
# first. A sold flat never reaches OBJECTS (showings.selection() drops it), so
# it is read separately; the sold test on OBJECTS guards against a page read
# since.
SOLD_IN_RUN = showings.sold_in_run(ACTIVE, START)
OUT_OF_PLAY = [o["slug"] for o in OBJECTS
               if (_BOOLI.get(o["slug"]) or {}).get("sald") or o["slug"] in WITHDRAWN]
REJECTED = {o["slug"]: rejection(o) for o in OBJECTS
            if o["slug"] not in OUT_OF_PLAY and rejection(o)}
SELECTED = [o for o in OBJECTS if o["slug"] not in REJECTED and o["slug"] not in OUT_OF_PLAY]

# Omradets framtid (2026-10-24), computed from raw/omradesdata.json, which
# fetch_neighbourhood.py writes -- the build never fetches. A missing file
# leaves every signal unknown: each flat is then Neutral with the flag, and the
# terminal says why.
_NEIGHBOURHOOD_FILE = os.path.join(HERE, "raw", "omradesdata.json")
_NEIGHBOURHOOD_DATA = (json.load(open(_NEIGHBOURHOOD_FILE, encoding="utf-8"))
                       if os.path.exists(_NEIGHBOURHOOD_FILE) else {})
if not _NEIGHBOURHOOD_DATA:
    print("OBS: raw/omradesdata.json saknas - kör fetch_neighbourhood.py; "
          "Områdets framtid är Neutral och flaggad för alla.")
NEIGHBOURHOOD = {o["slug"]: neighbourhood.assess(o["slug"], _NEIGHBOURHOOD_DATA,
                                                 FACTS.NEIGHBOURHOOD_PLANS)
                 for o in SELECTED}
for _s, _a in NEIGHBOURHOOD.items():
    if {"tunnelbana", "befolkning"} & set(_a["okant"]):
        print("OBS: %s - Områdets framtid saknar %s" % (_s, ", ".join(_a["okant"])))

# Graded over the selected only. A rejected flat needs what the selection reads
# -- the association and the model -- and none of the ranking's hand-read
# grades: nothing in the report would print them.
RANK_GRADES = {
    o["slug"]: dict(ljus=o["light_rating"], natur=_GREEN_RATING[o["slug"]],
                    forening=association.grade(o["slug"])["betyg"],
                    uterum=FACTS.OUTDOOR_SPACE[o["slug"]][0],
                    omrade=NEIGHBOURHOOD[o["slug"]]["betyg"],
                    eldstad=FACTS.FIREPLACE[o["slug"]][0])
    for o in SELECTED}


RANK_POINTS = {s_: rank_check.points(RANK_GRADES[s_]) for s_ in (o["slug"] for o in SELECTED)
               if RANK_GRADES[s_]["ljus"] in rank_check.LIGHT}
_UNJUDGED = sorted(o["slug"] for o in SELECTED if o["slug"] not in RANK_POINTS)
# The association's score breaks ties within its grade and does nothing else:
# the sum is taken on the grade alone. See association.py, *poangen*.
_FINER = {s_: dict(forening=association.score(s_)) for s_ in RANK_GRADES}
# RANK_ALL is the selected flats in order, and every one of them is printed
# with a section of its own: the start date and the selection keep the report
# to what can still be acted on, so there is no cap. The tail stands where a
# rule puts it and not on merits: the flats whose light could not be judged
# (_UNJUDGED), since light is the first criterion and a sum without it would
# rank the property on everything but the thing that matters most.
RANK_ALL = (rank_check.rank({s_: RANK_GRADES[s_] for s_ in RANK_POINTS},
                             _FINER)
            + _UNJUDGED)

# The order the report prints them in (uppdragsgivarens beslut 2026-11-18): the
# flats with a dated viewing from the start first, then the rest, each part in
# ranking order. The report is read for what to go and see, and a top-ranked
# flat with nothing booked is less use this week than a lower one shown on
# Sunday. "Visning enligt overenskommelse" has no date and goes in the second
# part, and says so under its name in the table. The ranking itself is untouched: the
# split reorders, and the table carries no number since a split list numbered
# either way would read as a rank it is not.
WITH_VIEWING = [s_ for s_ in RANK_ALL if showings.upcoming(s_, START)]
WITHOUT_VIEWING = [s_ for s_ in RANK_ALL if s_ not in WITH_VIEWING]
PRINT_ORDER = WITH_VIEWING + WITHOUT_VIEWING


# ------------------------------------------------------- the verdict in figures
# The backtest used to appear in the report in three places and with three
# different numbers: 9.3 % computed without the property's own sale in the pool,
# 8 % computed with it still there, and 9 % written by hand in two places. The
# first two carried the same sentence -- "the model's median is on average X %
# from what was actually paid" -- so the reader could not see that they measured
# different things, and the last two aged silently. The figures now come from
# method_figures.backtest() and from nowhere else.
_MONTHS = ("januari", "februari", "mars", "april", "maj", "juni", "juli",
            "augusti", "september", "oktober", "november", "december")


def _date_text(iso):
    """2026-09-02 -> 'den 2 september 2026'."""
    y, m, d = [int(x) for x in iso.split("-")]
    return "den %d %s %d" % (d, _MONTHS[m - 1], y)


START_TEXT = "%d %s %d" % (START.day, _MONTHS[START.month - 1], START.year)


def _viewing_text(slug, short=False, first=False):
    """'tisdag 13/10 17:30, söndag 18/10 11:30' -- the flat's viewings from the start.

    short=True gives 'tis 13/10 17:30', one viewing per line, for the ranking
    table's narrow column. first=True gives only the next one, for the line
    under the flat's heading.
    """
    days = ("måndag", "tisdag", "onsdag", "torsdag", "fredag", "lördag", "söndag")
    # A viewing announced by date only comes through as midnight, and "00:00"
    # would read as a time the agent never gave.
    return ("<br/>" if short else ", ").join(
        "%s %d/%d%s" % (days[t.weekday()][:3 if short else None], t.day, t.month,
                        "" if (t.hour, t.minute) == (0, 0) else t.strftime(" %H:%M"))
        for t in showings.upcoming(slug, START)[:1 if first else None])


def _no_viewing_text(slug):
    """What the report says of a flat with no dated viewing from the start."""
    return ("Visning enligt överenskommelse" if showings.by_appointment(slug)
            else "Ingen visning planerad")


def no_interest_mark(slug):
    """'Intresse ej anmält' until the client has told the agent (facts.EXPRESSED_INTEREST), else ''.

    The mark is the step still to take, not the one taken (uppdragsgivarens
    beslut 2026-11-26): a flat with interest told says nothing. Nor does a flat
    with a planned viewing (WITH_VIEWING, beslut 2026-11-27), in its table row
    or its own section: the viewing is the contact with the agent.
    """
    return ("" if slug in FACTS.EXPRESSED_INTEREST or slug in WITH_VIEWING
            else "Intresse ej anmält")


def _viewing_cell(slug):
    """The Visning cell of a table: the viewings, or that there are none."""
    return _viewing_text(slug, short=True) or _no_viewing_text(slug)


def interest_cell(slug):
    """The Intresse cell of the table *Utan planerad visning*: 'Ej anmält', or blank once told.

    The column replaced Visning in that table (uppdragsgivarens beslut
    2026-11-30): every row there says no viewing is planned, and the heading
    already does. What still differs from row to row is whether the client has
    told the agent, so the column says that, and only when it is the step still
    to take (see no_interest_mark). "Visning enligt överenskommelse" moved to
    the name cell. The table *Utanför urvalet* has no such column: a flat that
    fails the selection is not one to tell an agent about.
    """
    return "Ej anmält" if no_interest_mark(slug) else ""


def by_appointment_line(slug):
    """'Visning enligt överenskommelse' as a small line under the name, or '' when not so."""
    if not showings.by_appointment(slug):
        return ""
    return "<br/><font color='#5A6560' size='7'><i>Visning enligt överenskommelse</i></font>"


def _bright_misses():
    """The sold flats the comparables alone underestimated by more than ten per cent.

    Counted and not written down. The summary, the method section and the bid
    strategy all say what that group was like -- bright, and far over asking --
    because it is the reason the asking price is read at all, and the backtest
    grows with every sale.
    """
    import statistics
    light = {o["slug"]: o.get("light_rating") for o in FACTS.ALL}
    miss = [s_ for s_, b in _B["per"].items() if b["fel_jmf"] < -10]
    over = [(_B["per"][s_]["slutpris"] / VL.SUBJECTS[s_]["asking_price"] - 1) * 100
            for s_ in miss if VL.SUBJECTS[s_]["asking_price"]]
    return dict(n=len(miss), bright=sum(1 for s_ in miss if light.get(s_) in ("Utmärkt", "Mycket god")),
                over=statistics.median(over) if over else None)


def _bright_sentence():
    bm = _bright_misses()
    if not bm["n"] or bm["over"] is None:
        return ""
    return ("av de %s sålda som jämförelserna ensamma underskattade med mer än tio procent hade %s "
            "ljuset Mycket god eller Utmärkt, och de gick i median %s %% över utgångspriset, mot %s %% "
            "i materialet som helhet"
            % (spell(bm["n"]), spell(bm["bright"]), num(bm["over"], 1),
               num(100 * (_OB["median"] - 1), 1)))


# The overbids are read off the last OVERBID_MAX_AGE + 1 calendar months: the
# valuation month and the ones before it (valuation.OVERBID_MAX_AGE).
_OVERBID_MONTHS_TEXT = spell(VL.OVERBID_MAX_AGE + 1)


def _asking_reading_text(o):
    """The asking-price reading of one property, in the words of its price section."""
    u = o["meta"]["utg"]
    if u["pooled"]:
        q = 100 * (u["pooled_median"] - 1)
        return ("%s, för få för en egen läsning, så marginalen över utgångspriset läses av hela "
                "materialet: de %s försäljningar i alla kvarter som har båda priserna och gjordes "
                "de senaste %s månaderna gick i median %s %% %s utgångspriset. Läst så ger "
                "bostadens utgångspris på %s %s och jämförelserna ensamma %s, och percentilerna "
                "räknas på båda läsningarna tillsammans."
                % (("Bara %s av jämförelseobjekten från de senaste %s månaderna har ett utgångspris"
                    % (spell(u["n_ratios"]), _OVERBID_MONTHS_TEXT))
                   if u["n_ratios"] else ("Inget av jämförelseobjekten från de senaste %s månaderna "
                                          "har ett utgångspris" % _OVERBID_MONTHS_TEXT),
                   num(u["n_pooled"]), _OVERBID_MONTHS_TEXT, num(abs(q), 0),
                   "över" if q > 0 else "under",
                   kr(o["asking_price"]), kr_model(u["asking"][1]), kr_model(u["comparables"][1])))
    if u["used"]:
        return ("Varje jämförelseobjekt som såldes de senaste %s månaderna med både utgångspris "
                "och slutpris läses dessutom en gång till, genom bostadens eget utgångspris på %s: "
                "%s av dem, och de gick i median %s. Läst så ger utgångspriset %s och "
                "jämförelserna ensamma %s, och percentilerna räknas på båda läsningarna "
                "tillsammans."
                % (_OVERBID_MONTHS_TEXT, kr(o["asking_price"]), spell(u["n_ratios"]),
                   ("för sitt utgångspris" if round(abs(100 * (u["ratio_median"] - 1))) == 0
                    else "%s %% %s utgångspriset" % (num(abs(100 * (u["ratio_median"] - 1)), 0),
                                                     "över" if u["ratio_median"] > 1 else "under")),
                   kr_model(u["asking"][1]), kr_model(u["comparables"][1])))
    if u["reason"] == VL.asking.NO_ASKING_PRICE:
        return ("Bostaden har inget utgångspris, så prisbilden vilar på jämförelserna ensamma — "
                "den andra läsningen, genom utgångspriset, finns inte här.")
    if u["reason"] == VL.asking.FIXED_PRICE:
        return ("Bostaden säljs till fast pris, %s, och ett fast pris läses inte genom "
                "jämförelsernas budgivning: det drar ingen budgivning, och det bär ofta ett "
                "påslag för nyskicket som andrahandsmarknaden inte betalar tillbaka. Prisbilden "
                "vilar därför på jämförelserna ensamma och är ett <b>bedömt andrahandsvärde</b> — "
                "vad bostaden sannolikt går för när den säljs vidare — och det fasta priset prövas "
                "mot den. Det betyder också att nyskicket, ljuset och utsikten bara når "
                "prisbilden genom jämförelserna, och står huset bland äldre hus kan den ligga lågt."
                % kr(o["asking_price"]))
    return ("Bara %s av jämförelseobjekten från de senaste %s månaderna har ett utgångspris, för "
            "få för en egen läsning, så prisbilden vilar på jämförelserna ensamma."
            % (spell(u["n_ratios"]), _OVERBID_MONTHS_TEXT))


# One per ranked property, and deliberately also for the ones the report does
# not print. They are written when the property is ranked, which is where the
# reasoning is fresh; deleting them the day a property slips past the cut
# would mean rewriting them from scratch the day it climbs back. The same
# goes for CAPTIONS and _GREEN_RATING: the dicts cover the ranking, the loops
# cover what is printed.
RANK_REASONS = {
 # --- tillkomna med lasningen av listan 12 december 2026
 "sockerbruksgrand10": "<b>Trea på sjunde våningen vid Tantolunden med balkong och utsikt över Årstaviken.</b> HSB Brf Tanto äger marken och lägenheten är renoverad, men föreningen är stor och belånad, fönstren från 1965 står på tur och eldstad saknas.",
 "vapengatan15": "<b>Funkistrea i Aspudden med fönster åt två håll och söderbalkong mot en lummig gård.</b> HSB Brf Taltrasten äger marken och har låg skuld, men lägenheten ligger på första våningen, de stående stammarna har ingen plan och eldstad saknas.",
 "ekensbergsvagen124": "<b>Minitrea högst upp i ett fyrtiotalshus i Gröndal med balkong över trädtopparna.</b> Brf Råseglet 1 äger marken och har stammar och fönster bakom sig, men taket läggs om 2027, huset saknar hiss och eldstad saknas.",
 "gotlandsgatan64": "<b>Vindstrea högst upp i SoFo med takterrass i rakt söderläge över takåsarna.</b> Brf Harven 55 äger marken och har låg skuld, men utsikten är tak och inte natur, stammarna är från 1996 och eldstad saknas.",
 "olausmagnusvag57": "<b>Trea högst upp i Hammarbyhöjden med två balkonger bland tallarna.</b> Brf Blåvingen 4 äger marken och är nästan skuldfri, men föreningen är liten, avgiften hög och eldstad saknas.",
 "odengatan12a": "<b>Sekelskiftestvåa i Lärkstaden med fungerande kakelugn och stor söderbalkong.</b> Brf Trasten 19 äger marken och är nästan skuldfri, men sparandet var negativt 2025, stammarna är bara delvis bytta och lägenheten ligger på andra våningen mot gården.",
 "asogatan167a": "<b>Genomgående sekelskiftestvåa högt upp i SoFo med balkong bland takåsarna.</b> Brf Nybygget 19 äger marken och har stammar, fasad och fönster bakom sig, men skulden är hög, huset saknar hiss och eldstad saknas.",
 # --- tillkomna med lasningen av listan Lagenheter 4 december 2026
 "vanskapsvagen36vaning3": "<b>Etagetrea högst upp på Stora Essingens klippa med sjöutsikt åt tre håll, braskamin och balkong i väster.</b> Brf Essingeklippan 5 äger marken, men skulden är hög för en så liten förening och hela lånestocken har fått ny ränta.",
 "grondalsvagen120": "<b>Gaveltrea i Gröndal med fönster åt två håll och balkong i sydväst mot grönskan.</b> Brf Bottenstocken 8 äger marken och är skuldfri efter att ha sålt en grönyta, men den ska bebyggas intill huset och bokslutet för 2025 saknas.",
 "arbetargatan34": "<b>Genomgående trea vid Fridhemsplan med öppen spis och balkong.</b> Brf Ankaret 21 äger marken och har låg skuld, men stammarna är från 1986, lägenheten ligger på andra våningen mot en smal gata och annonsen visar inget inifrån.",
 "atlasvagen31": "<b>Trea i högt och fritt läge i Sickla, nära sjön och Nackareservatet, med balkong i sol från förmiddag till kväll.</b> Brf Atlasbacken äger marken och har stammar, balkonger och fasad bakom sig, men huset saknar hiss och annonsen visar inget inifrån.",
 # --- tillkomna med lasningen av listan Lagenheter 2 december 2026
 "fridhemsgatan15": "<b>Genomgående tvåa på sjunde våningen vid Fridhemsplan med fungerande öppen spis och balkong med fri utsikt.</b> Brf Hemfrid 15 äger marken och har tak, fönster och fasad bakom sig, men hela lånestocken får ny ränta och köket och badrummet är äldre.",
 "gjorwellsgatan17": "<b>Trea på sjätte våningen i Marieberg med stor balkong, fri utsikt och öppen spis.</b> Brf Rålambshov 3 äger marken, har låg skuld och högt sparande, men stambytet är inte gjort och annonsen visar inget inifrån.",
 "kungsholmsstrand109": "<b>Tom trea på femte våningen vid Karlbergssjön med fönster åt två håll och balkong över trädtopparna.</b> Brf Tegelpråmen äger marken och har god ekonomi, men kök, badrum och golv ska byggas och eldstad saknas.",
 "wollmaryxkullsgatan10": "<b>Trea vid Mariatorget med öppen spis och balkong mot en lummig gård.</b> Brf Borätten 14 äger marken och är nästan skuldfri, men lägenheten ligger på första våningen.",
 "rosenlundsgatan28a": "<b>Genomgående sekelskiftestvåa med fungerande kakelugn och balkong i söder över lummiga gårdar.</b> Brf Yxkull äger marken och är nästan skuldfri, men huset saknar hiss och tvåan är liten.",
 "upplandsgatan46": "<b>Genomgående trea från 1883 vid Odenplan med kakelugn, 3,10 meter i tak och balkong mot gården.</b> Bostadsföreningen äger marken och har låg skuld med bundna lån, men lägenheten ligger på första våningen och föreningen är liten.",
 # --- tillkomna med lasningen av listan Lagenheter 28 november 2026
 "wennerbergsgatan6bvaning6": "<b>Trea högt upp i Marieberg med fönster åt tre väderstreck, vattenutsikt och stor balkong.</b> Brf Signalpatrullen 13 äger marken och amorterar, men skulden är hög och eldstad saknas.",
 "wennerbergsgatan6bvaning5": "<b>Gaveltrea på femte våningen i Marieberg med fönster åt flera håll och balkong.</b> Samma förening som våning 6, med hög skuld som amorteras; utsikten är inte beskriven och eldstad saknas.",
 "grenljusbacken21": "<b>Hörntrea på sjunde våningen i Gröndal med fri utsikt över Trekanten mot Globen.</b> Brf Ljussaxen äger marken och är skuldfri med 16 Mkr i kassan; balkongen är av vanlig storlek och eldstad saknas.",
 "karlbergsvagen67": "<b>Sekelskiftestvåa i Birkastan med två fungerande kakelugnar och söderbalkong mot gården.</b> Bostadsföreningen äger marken och har låg skuld, men upplåtelseformen är andel i bostadsförening, utsikten är gården och ytan är liten.",
 "sysslomansgatan22": "<b>Funkisvåning vid Norr Mälarstrand med fungerande öppen spis och solig balkong mot grönska.</b> Brf Sysslomannen äger marken och har stambytet bakom sig, men skulden är hög och lägenheten ligger på tredje våningen.",
 "adanilssonsgata5": "<b>Tvåa från 2010 i Fruängen med stor balkong i söder och nytt kök.</b> Brf Snöslungan äger marken och har amorterat extra; ytan är liten och eldstad saknas.",
 # --- tillkomna med lasningen av listan Lagenheter 26 november 2026
 "vindragarvagen4": "<b>Funkistrea högt och fritt på Reimersholme, med utsikt över vatten, grönska och stad och balkong i söder.</b> HSB Brf Mälaren äger marken och har låg skuld, men fasaden och balkongerna ska renoveras och eldstad saknas.",
 "midsommarvagen31": "<b>Hörntrea högst upp i Midsommarkransen med söderbalkong i trädkronorna.</b> Brf Kransstjärnan äger marken men sparar nästan ingenting inför fasaden 2027; ytan är liten, och hiss och eldstad saknas.",
 "lundagatan37": "<b>Genomgående sekelskiftestvåa högst upp med 3,3 meter i tak och balkong i söder.</b> Bf Lundagård äger marken, men upplåtelseformen är andel i bostadsförening, alla lån får ny ränta inom ett år och utsikten är mest tak.",
 "hovdingagatan34": "<b>Funkistrea högst upp med gavelvardagsrum och balkong över föreningens lummiga gård.</b> Brf Hövdingen äger marken och är nästan skuldfri, men balkongen vetter mot nordost och underhållets år är inte kända.",
 "skontorpsvagen9": "<b>Funkistrea i Årsta med stor balkong i kvällssol och Årstaskogen intill.</b> Brf Fegen 2 äger marken och har sänkt skulden kraftigt, men andra våningen och punkthusen mittemot begränsar utsikten, och eldstad saknas.",
 # --- tillkomna med lasningen av listan Lagenheter 25 november 2026, och Tideliusgrand 5 pa begaran
 "tideliusgrand5": "<b>Hörntrea från 2019 i toppskick vid Rosenlundsparken.</b> Brf Rosenlundshöjden äger marken men har hög skuld och är mycket räntekänslig; första våningen nära grannhusen ger måttligt ljus, och balkong och eldstad saknas.",
 "tomtebogatan44": "<b>Sekelskiftesetage med fungerande kakelugn och balkong över gårdarna.</b> BF Kadetten 22 äger marken och har mycket låg skuld, men är liten, har tunn buffert och inget redovisat stambyte, och alla fönster vetter åt samma håll.",
 # --- tillkomna med lasningen av listan Lagenheter 22 november 2026
 "gjutargatan4a": "<b>Två sammanslagna lägenheter vid Karlbergskanalen, med två balkonger och två badrum.</b> Brf Skutan 29 äger marken och har låg skuld, men första våningen mot gården ger måttligt ljus och ingen utsikt, och eldstad saknas.",
 "lindhagensterrassen9": "<b>Elfte våningen med fri utsikt över staden och inglasad balkong.</b> Brf Lindhagensterrassen 3 äger marken och har ett nytt hus, men är räntekänslig; skicket är inte visat, utsikten är stad och eldstad saknas.",
 "malmgardsvagen28": "<b>Hörntrea rakt mot Vitabergsparkens grönska, med balkong i sydost.</b> Brf Vitbetan 17 äger marken och har låg skuld, men avgiften höjs 7,5 % 2027 för stambytet, och eldstad saknas.",
 "olauspetrigatan4": "<b>Funkisvåning på 101 kvm med fungerande eldstad och balkong i trädkronorna.</b> Brf Ryttmästaren 7 äger marken och har stambytet bakom sig, men är räntekänslig, och andra våningen ger gott men inte fritt ljus.",
 "backvagen120": "<b>Funkistrea med fungerande öppen spis och balkong mot gårdens tallar.</b> Brf Dörrar på glänt äger marken och står stark, men första våningen ger måttligt ljus och ytan är liten.",
 "kamrerarvagen30": "<b>Gavellägenhet med fri utsikt över skogen och balkong.</b> Brf Guldmyntet äger marken och huset är nytt, men skulden är hög och räntekänsligheten 15 %; eldstad saknas.",
 "swedenborgsgatan15avaning6": "<b>Fyra rum på sjätte våningen vid Mariatorget, med balkong över taken.</b> Brf Emanuel 15 äger marken och har låg avgift, men alla lån får ny ränta inom ett år; utsikten är stad och eldstad saknas.",
 "marieviksgatan38": "<b>Takvåning med stor takterrass och ljus från tre håll.</b> Brf Entréhuset äger marken och huset är nytt, men skulden är hög och räntekänsligheten 12 %; utsikten är stad och eldstad saknas.",
 "torsgatan27": "<b>Tjugotalslägenhet med tre fönster i fil mot Vasaparkens grönska.</b> Brf Loket 16 äger marken och har fasaden gjord, men bostaden saknar balkong och eldstad.",
 "lindhagensgatan55": "<b>Balkong i sydväst mot en lummig gårdsträdgård, och plats för fyra rum.</b> Brf Mosippan äger marken och har låg skuld, men bokslutet är från 2024 och första våningen ger måttligt ljus; eldstad saknas.",
 "dannemoragatan16a": "<b>Tjugotalstrea på fjärde våningen med balkong över gårdarnas grönska.</b> Brf Sländan 12 äger marken och har låg skuld, men sparandet är tunt, och eldstad saknas.",
 # --- tillkomna med lasningen av listan Lagenheter 20 november 2026
 "kocksgatan30": "<b>Genomgående vid Nytorget, med stor inglasad balkong i söder och hiss.</b> "
                 "Brf Kox i Stockholm äger marken och har låg skuld, men stammarna relinas 2027 och "
                 "avgiften väntas höjas med omkring 10 %. Utsikten är tak och fasader, och eldstad "
                 "saknas.",
 "dobelnsgatan47": "<b>Vindsvåning högst upp i Vasastan, med terrass och fri sikt över taken.</b> Brf "
                   "Sjöråen 21 äger marken men har hög skuld och hög räntekänslighet. Lägenheten är ett "
                   "dödsbo som säljs som renoveringsobjekt, och terrassen är liten.",
 "mariaprastgardsgata14": "<b>Genomgående vindsvåning från 2016 med braskamin och takterrass vid "
                          "Mariatorget.</b> Brf S:t Göran 5 äger marken och har låg skuld, men alla lån "
                          "får ny ränta inom ett år. Terrassen är liten och vetter mot gården.",
 "hagerstensvagen159avaning1": "<b>Genomgående trea en halvtrappa upp med balkong mot gårdens "
                               "träd.</b> HSB Brf Korsriddaren äger marken och har tak, fasad och "
                               "fönster gjorda, men de flesta lånen får ny ränta inom ett år. Våningen "
                               "ger ingen utblick, och hiss och eldstad saknas.",
 # --- tillkomna med lasningen av listan Lagenheter 17 november 2026
 "runiusgatan3": "<b>Nyrenoverad trea med fungerande öppen spis i Fredhäll.</b> Brf Eken 11 äger marken "
              "och har låg skuld, men alla lån fick ny ränta 2026. Lägenheten ligger halvtrappa upp mot gatan och "
              "saknar balkong.",
 "ehrensvardsgatan3": "<b>Femte våningen vid Norr Mälarstrand, med eldstad och balkong över "
                   "Riddarfjärden.</b> Brf Hyllan äger marken men har hög skuld, och två tredjedelar av lånen får ny "
                   "ränta inom ett år.",
 "dalagatan30": "<b>Totalrenoverad trea med högt i tak vid Vasaparken.</b> Brf Tegnér äger marken och har "
             "mycket låg skuld. Lägenheten ligger i bottenvåningen mot gatan, utan balkong och eldstad.",
 "lovealmqvistsvag10": "<b>Hörntrea högt upp i Kristineberg med balkong i sydost bland trädkronorna.</b> "
                    "Brf Amorina 3 äger marken och har låg skuld, men de stående stammarna är från 1986. Eldstad saknas.",
 "ostermalmsgatan": "<b>Sekelskiftestvåa med kakelugn mot en grönskande innergård på Östermalm.</b> Brf "
                 "Bävern 10 äger marken och har låg skuld. Lägenheten saknar balkong och hiss, och den är liten.",
 "swedenborgsgatan15a": "<b>Högst upp vid Swedenborgsgatan med balkong i fritt västläge.</b> Brf Emanuel "
                     "15 äger marken men sparar lite, går med förlust och har alla lån kortfristiga. Lägenheten är liten "
                     "för tre rum.",
 "lundagatan50": "<b>Hörntrea med fönster åt tre håll och balkong i kvällssol på Lundagatan.</b> Brf "
              "Gnejsen 2 äger marken och är nästan skuldfri. Lägenheten är liten och skicket inte visat.",
 "pokalvagen3": "<b>Hörntrea på sjätte våningen på Reimersholme med panoramautsikt över vatten och "
             "träd.</b> HSB Brf Reimer äger marken och har relinat stammarna, men soliditeten och sparandet är "
             "låga. Eldstad saknas.",
 "instrumentvagen26": "<b>Renoverad gaveltrea med balkong i sydväst vid Örnsbergs strand.</b> Brf "
                   "Kejsarörnen äger marken och huset är nytt, men skulden är hög. Eldstad saknas och utsikten är mot "
                   "grannhusen.",
 "ivarvidfamnesgata6": "<b>Minitrea högst upp i Aspudden med balkong i rakt söderläge över "
                    "trädkronorna.</b> Brf Vidfamne äger marken och har tak, fönster och fasad gjorda. Lägenheten är liten "
                    "och saknar hiss.",
 "blommensbergsvagen159": "<b>Genomgående funkistrea i Aspudden med balkong mot tallar och grönska.</b> "
                       "HSB Brf Entitan äger marken och har fasad och fönster gjorda. Lägenheten ligger lågt och är liten.",
 "hornsgatan156": "<b>Sekelskiftestvåa vid Hornstull med fungerande kakelugn och balkong mot gården.</b> "
               "Brf Släggan äger marken och har låg skuld, men taket byts 2026–27. Lägenheten har två rum och alla "
               "fönster mot gården.",
 "hagerstensvagen130": "<b>Sekelskiftestrea med hiss i Aspuddens centrum.</b> Brf Ljungspoven äger marken "
                    "och har stammarna bytta. Lägenheten ligger lågt mot gatan och saknar balkong och eldstad.",
 "vulcanusgatan3": "<b>Renoverad trea i Atlas med öppen spis och balkong mot en grön innergård.</b> Brf "
                "Vulcanus 3 äger marken men sparar lite. Lägenheten ligger på andra våningen.",
 "vindragarvagen2": "<b>Funkistvåa på Reimersholme med burspråk och balkong i ekens krona.</b> HSB Brf "
                 "Mälaren äger marken och har låg skuld, men sparar för lite och ska renovera fasaden. Lägenheten har "
                 "två rum.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 10 november 2026
 "smedsbacksgatan3a": "<b>Hörnlägenhet högst upp i ett funkishus på Gärdet, med öppen spis och "
                      "stor balkong i sydväst.</b> Brf Trängen 1 äger marken och är skuldfri, med "
                      "stammar, fasad, fönster och tak gjorda. Bostaden är liten.",
 "smedsbacksgatan32vaning3": "<b>Fri utsikt över trädtopparna från fönster åt tre håll, med öppen "
                             "spis och tre balkonger.</b> Brf Smedsbacksgatan 32 äger marken och "
                             "halverade skulden 2025, men underhållsplanen är gammal. Ingen av "
                             "balkongerna är stor.",
 "erikdahlbergsgatan29a": "<b>Hörnlägenhet högst upp med stor balkong i söderläge vid "
                          "Tessinparken.</b> Brf Mässen äger marken men har gått med underskott "
                          "tre år i rad och ska renovera taken. Eldstad saknas.",
 "vikingagatan24": "<b>Sekelskiftestvåa i Birkastan med fungerande kakelugn och balkong mot "
                   "gården.</b> Brf Modellen 12 och 13 äger marken och bytte stammarna 2025, men "
                   "skulden steg med det. Husen står nära åt båda håll.",
 "hagerstensvagen159a": "<b>Genomgående trea högst upp med balkong i väster.</b> HSB Brf "
                        "Korsriddaren äger marken och har tak, fasad och fönster gjorda. Hiss och "
                        "eldstad saknas.",
 # --- tillkomna med lasningen av listan Killer lagenheter 10 november 2026
 "volundsgatan3vaning4": "<b>Högst upp vid Sankt Eriksplan, med öppen spis och solig balkong "
                         "mot gårdarna.</b> Brf Tendern 5 äger marken, har låg skuld som "
                         "amorteras och gjorde stambytet 2010. Vardagsrummet ligger mot en smal "
                         "gata.",
 "furusundsgatan9": "<b>Funkishörna på Övre Gärdet med öppen spis, sydvästbalkong och tallar "
                    "utanför fönstren.</b> Brf Y.K.-Huset äger marken och har låg skuld, men "
                    "lägenheten ligger på första våningen och stammarna är inte bytta.",
 "valhallavagen146b": "<b>Genomgående på femte våningen vid Karlaplan, med stor balkong i "
                      "soligt läge.</b> Brf Fältöversten äger marken och är skuldfri med 47 Mkr i "
                      "kassan, men går med förlust och har höjt avgiften två år i rad. Eldstad "
                      "saknas.",
 "lojtnantsgatan14": "<b>Genomgående högst upp på Nedre Gärdet med stor sydvästbalkong.</b> "
                     "Brf Ekern äger marken, är skuldfri med 31 Mkr i kassan och har en mycket "
                     "låg avgift. Utsikten är takåsar, och eldstad saknas.",
 # --- tillkomna med lasningen av listan Killer lagenheter 8 november 2026
 "mariatorget8a": "<b>Högst upp vid Mariatorget, genomgående med fönster åt två håll, två "
                  "kakelugnar och balkong över torgets träd.</b> Brf Rosendahl Mindre 29 äger "
                  "marken och är skuldfri, men taket byts 2027 med nya lån och avgiften måste "
                  "upp. Hiss saknas.",
 "drottningholmsvagen4": "<b>Vid Kronobergsparken, med kakelugn och balkong mot gården på "
                         "fjärde våningen.</b> Brf Parkkronan äger marken; skulden är måttlig och "
                         "en stor del av lånen får ny ränta 2026.",
 "brannkyrkagatan54a": "<b>Genomgående jugendvåning på Mariaberget med balkong mot en grön "
                       "gård.</b> Brf Viggen 4 äger marken och huset är totalrenoverat, men "
                       "andra våningen mot en smal gata håller ljuset nere, kakelugnarna är inte "
                       "i bruk och annonsen visar inga rum.",
 "drottningholmsvagen76": "<b>Öppen spis och balkong mot en lummig gård, genomgående på andra "
                          "våningen.</b> Brf Silverfasanen 2 äger marken och har mycket låg "
                          "skuld och en låg avgift.",
 "hokensgata6": "<b>Högst upp vid Mosebacke, 105 kvm med tre kakelugnar och vardagsrum i "
                "söder.</b> Brf Fiskaren Större 6 äger marken och har låg skuld, men bokslutet "
                "är från 2023. Balkong och hiss saknas.",
 "karlbergsvagen54": "<b>98 kvm med burspråk, tre kakelugnar och balkong mot en lummig "
                     "trädgård.</b> Brf Kakelugnen 8 äger marken men har högre skuld; första "
                     "våningen håller ljuset nere.",
 "ringvagen123": "<b>Hörnläge vid Skanstull med burspråk och rundad balkong åt tre håll.</b> "
                 "Brf Kolonnen 6 äger marken och har låg skuld, men avgiften vilar på "
                 "lokalhyrorna. Utsikten är stad, inte natur, och eldstad saknas.",
 "sankteriksgatan65": "<b>Tre väderstreck i tornhuset vid Sankt Eriksbron, med utsikt över "
                      "Karlbergssjön.</b> Brf Porslinsbruket 29 äger marken och är "
                      "färdigrenoverad, men alla lån får ny ränta 2026. Balkong och eldstad "
                      "saknas.",
 "vastmannagatan90": "<b>Högt upp över Vasastans tak med ett stort kök och två kakelugnar som "
                     "inte är i bruk.</b> Brf Torfyran äger marken och har låg skuld, men "
                     "balkong saknas.",
 "alfhildtammsgata5": "<b>Nyproduktion i Hagastaden, men annonsen beskriver ännu varken ljus "
                      "eller utsikt</b>, så bostaden står sist. Brf Lokstallarna Västra äger "
                      "marken men har hög skuld.",
 # --- tillagd pa begaran 5 november 2026
 "hovdingagatan36": "<b>Genomgående funkistrea högst upp, med balkong i söderläge och lövträd utanför fönstren åt båda håll.</b> Brf Hövdingen äger marken och är nästan skuldfri, men underhållets år är inte kända. Hiss och eldstad saknas.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 3 november 2026
 "dannemoragatan8": "<b>Högt upp över en lummig gård, med balkong och brädgolv från "
                    "1920-talet.</b> Brf Hugin 13 äger marken och väger Medel: stammarna är nya "
                    "2026, men skulden har stigit med lånen till stambytet. Hiss och eldstad "
                    "saknas.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 1 november 2026
 "heleneborgsgatan14": "<b>Högst upp med balkong i väster över Långholmen och "
                       "Riddarfjärden.</b> Brf Stämjärnet äger marken och är skuldfri, men "
                       "väger Medel: stammar och fönster från 1979 ligger framför. Bostaden "
                       "har bara ett sovrum, och eldstad saknas.",
 "sverkersgatan2": "<b>Hörnlägenhet med burspråk och balkong mot skogsbacken.</b> Brf "
                   "Kolibrin äger marken och väger Stark: låg skuld och nya fönster, tak och "
                   "balkonger. Sparandet är tunt, och eldstad saknas.",
 "rasundavagen74": "<b>Genomgående i söderläge med balkong, på fjärde våningen.</b> Brf Vasen "
                   "5 äger marken och väger Stark: låg skuld och stambyte 2006. Utsikten är "
                   "gatan och husen mittemot, och eldstad saknas.",
 "norrtullsgatan63": "<b>Vindsvåning högst upp med privat takterrass om 22 kvm.</b> Brf "
                     "Sländan 5 äger marken och väger Stark: låg skuld bunden till 2028. "
                     "Utsikten är takåsar snarare än natur, och eldstad saknas.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 30 oktober 2026
 "rindogatan7": "<b>Näst högst upp och genomgående, med balkong mot en grön gård.</b> Brf "
                "Arméfördelningen 2 äger marken och väger Stark: låg skuld och det tunga "
                "underhållet gjort. Ytan är liten, eldstad saknas och annonsen har inga "
                "bilder inifrån.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 27 oktober 2026
 "svarvargatan10": "<b>Utsikt över Karlbergssjön från fjärde våningen, med balkong.</b> Brf "
                   "Skutan 27 äger marken och väger Medel: låg skuld, men avgiften höjs 5 % "
                   "2027. Ytan är liten och eldstad saknas.",
 "solnavagen108": "<b>Fungerande kakelugn och stor balkong mot gården, på första våningen.</b> "
                  "Brf Ryttaren 6 är tio lägenheter med hög skuld och stammar från 1981, och "
                  "väger Svag.",
 "riksdalervagen16": "<b>Högst upp och genomgående, med balkong i väster.</b> Föreningens "
                     "bokslut är inte publicerat, så Brf Handpenningen väger Okänd.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 25 oktober 2026
 "styrbjornsvagen24": "<b>Högst upp med stor balkong och utsikt över ett hav av trädkronor.</b> "
                      "HSB Brf Styrgåsen äger marken och är skuldfri, men sparar lite inför "
                      "takrenoveringen 2028. Ingen hiss och ingen eldstad.",
 "rastavagen8b": "<b>Eldningsbar kakelugn från 1910 och balkong över Solparken, i Råsundas "
                 "slott.</b> Brf Råsundaslottet äger marken och väger Mycket stark, med nästan "
                 "ingen skuld. Ljuset håller sig på God bakom de djupa fönsternischerna.",
 "hagerstensvagen97b": "<b>Fönster åt tre håll och stor södervänd balkong högt upp, i ett hus "
                       "från 2007.</b> Brf Aspkronan äger marken men har hög skuld. Ingen "
                       "eldstad.",
 "jakobsdalsvagen18": "<b>Gavel högst upp med två inglasade balkonger i sydväst, nära "
                      "Mälaren.</b> Brf Kejsarörnen äger marken men har hög skuld. Utsikten är "
                      "mest tak, och ingen eldstad.",
 "hagerstensvagen157a": "<b>Genomgående trea högst upp med västerbalkong.</b> HSB Brf "
                        "Korsriddaren äger marken och har tak, fasad och fönster gjorda, men det "
                        "mesta av lånen får ny ränta inom ett år. Grannhusen över gården håller "
                        "ljus och utsikt nere; ingen hiss och ingen eldstad.",
 "hagerstensvagen165b": "<b>Renoverad trea med balkong i kvällssol, i hus i park.</b> Samma "
                        "förening som Hägerstensvägen 157A. Andra våningen och grannhusen "
                        "håller ljus och utsikt nere, och ingen eldstad.",
 "mittfaltsgatan3": "<b>Stor balkong i nyproduktion från 2020.</b> Brf Landskampen äger marken "
                    "men har en mycket hög skuld, och ett lån om 46 Mkr får ny ränta i november "
                    "2026. Annonsen har inga bilder inifrån, och ingen eldstad.",
 "andersreimersvag15": "<b>Hörntvåa mot grönskan på Reimersholme, med badbrygga i "
                       "föreningen.</b> HSB Brf Pålsundet äger marken och väger Stark. Det som "
                       "drar ned är att den franska balkongen inte är ett uterum, och ingen "
                       "eldstad.",
 "ralambsvagen29": "<b>Högt läge på sjätte våningen med balkong, nära Rålambshovsparken.</b> "
                   "Brf Rålambsvägen 29 äger marken och har stammar, fasad och fönster gjorda, "
                   "men sparar nästan inget. Annonsen har inga bilder inifrån, och ingen eldstad.",
 "karlsviksgatan9": "<b>Hörntvåa med balkong i väster mot en grön gård, på Kungsholmen.</b> Brf "
                    "Gjuteriet 4 äger marken och har låg skuld. Det låga läget en halv trappa "
                    "upp håller ljuset nere, och ingen eldstad.",
 "torkelknutssonsgatan29": "<b>Tyst gårdsläge vid Mariatorget, i ett grönklassat jugendhus.</b> "
                           "Brf Swedenborg äger marken, men hela skulden får ny ränta inom ett "
                           "år. Första våningen mot gården, ingen balkong och ingen eldstad.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 24 oktober 2026
 "pelargatan11": "<b>Högt gavelläge med utsikt över trädtopparna mot staden, balkong i "
                 "kvällssol och en öppen spis som används.</b> Brf Kolonnaden nr 3 äger marken "
                 "och är skuldfri. Det som drar ned är husets höga energiförbrukning.",
 "vanskapsvagen36": "<b>Två balkonger och två badrum bland tallarna på Stora Essingen.</b> "
                    "Brf Essingeklippan 5 äger marken men är liten, högt belånad och sparar "
                    "inget. Första våningen och ingen eldstad.",
 "ivarvidfamnesgata14": "<b>Gaveltrea med fönster åt tre håll och västerbalkong bland "
                        "trädkronorna, nära Mälarens klippbad.</b> Brf Vidfamne äger marken och "
                        "har tak, fönster och fasad gjorda, men går med underskott. Eldstad "
                        "saknas.",
 "sjobjornsvagen15e": "<b>Egen ingång och egen uteplats mot gräsmattan, ett stenkast från "
                      "Mälaren.</b> Brf Galjonen äger marken men har hög skuld och sparar lite. "
                      "Bottenvåningen håller ljuset nere, och ingen eldstad.",
 "nackrosvagen33": "<b>Gavellägenhet i toppskick med fönster åt tre håll och balkong.</b> Brf "
                   "Näckrosen i Solna äger marken, men fyra femtedelar av lånen får ny ränta "
                   "2026. Första våningen mot gatan och ingen eldstad.",
 # --- tillkomna med lasningen av listan Killer lagenheter 23 oktober 2026
 "karlsviksgatan19": "<b>Vindsetage högst upp med öppen spis, takfönster och terrass i "
                     "väster.</b> HSB Brf Fridhem 126 äger marken och väger Stark, med nya "
                     "stammar 2025, men stambytet ska betalas av elva nya bostäder i "
                     "bottenplanet. Utsikten är takåsar.",
 "karlavagen92a": "<b>Vindsetage högst upp i gårdshuset, med balkong i väster.</b> Brf Fanan 7 "
                  "äger marken och väger Stark, men hela lånet får ny ränta i december 2026. "
                  "Ingen eldstad, ingen hiss och ingen grönska i utsikten.",
 "karlbergsvagen73": "<b>Renoverad sekelskiftesvåning mot Karlbergsvägens allé, men lågt och "
                     "åt ett håll.</b> Brf Kadetten 10 äger marken och har låg skuld men litet "
                     "sparande och stammar som bara byts lägenhet för lägenhet. Ingen eldstad.",
 "bergsgatan26v4": "<b>Kakelugn, hiss och balkong mot gården i en mycket högt belånad "
                   "förening.</b> 26 471 kr/kvm i skuld och räntekänslighet 24 %: Brf Emerald 2 "
                   "väger Mycket svag.",
 "tengdahlsgatan49": "<b>Högst upp över Hammarby sjö med fönster åt tre håll, på "
                     "tomträtt.</b> Avgälden stiger med 1,67 Mkr om året till 2030, och inget "
                     "bokslut är publicerat.",
 # --- tillkomna med lasningen av listan Billiga lagenheter 23 oktober 2026
 "ostervagen28b": "<b>Högst upp i ett hus från 2021, med en takterrass om 12 kvm i "
                  "sydväst.</b> Utsikten går mot husen på andra sidan gatan, och två sovrum "
                  "ligger mot loftgången. Brf Råsunda 101 äger marken men bär nyproduktionens "
                  "höga skuld. Ingen eldstad.",
 "sodralanggatan32": "<b>Vindsvåning högst upp med takbjälkar, fönster åt tre håll och balkong "
                     "över taken.</b> Brf Plogen 17 äger marken och är lågt belånad, men har "
                     "bara 15 lägenheter. Ingen eldstad och ingen hiss.",
 "allanedwallsgata4": "<b>Gavellägenhet på fjärde våningen med fönster åt tre håll och en stor "
                      "inglasad balkong mot en ekallé.</b> Brf Kungsörnen i Örnsberg äger marken "
                      "i hus från 2009, men skulden är hög och en tredjedel av lånen får ny ränta "
                      "2026. Ingen eldstad.",
 "husabyvagen17": "<b>Funkistvåa i toppskick med söderbalkong mot en lummig gård.</b> Brf "
                  "Kräklan 6 äger marken, är nästan skuldfri och har stammar, tak och fasad "
                  "gjorda. Andra våningen, 45 kvm och ingen eldstad.",
 "hovdingagatan28": "<b>Gavelfyra med spröjsade fönster åt tre håll mot grönskan och balkong "
                    "mot trädgården.</b> Brf Hövdingen äger marken och är nästan skuldfri, men "
                    "det är första våningen och underhållets år är inte kända. Ingen eldstad.",
 "radiusbacken23vaning1": "<b>Industrivåning i Radiusfabriken med takhöjd 3,6 m, tre loft och "
                          "två meter höga fönster mot lövträden.</b> Första våningen, och "
                          "uterummet är en avsats som föreningen äger. Brf Radiusfabriken äger "
                          "marken men går med underskott.",
 "johannesbergsgatan3": "<b>Husets enda vindsvåning, med takbjälkar, murstock och utsikt mot "
                        "Globen.</b> Murstocken ger möjlighet till en eldstad, men bostaden "
                        "saknar balkong. Brf Blåklockan äger marken men har hög skuld och hög "
                        "avgift.",
 # --- tillkomna med listlasningen 22 oktober 2026
 "frejgatan36a": "<b>Vindsvåning högst upp med glaspartier och en terrass om 11 kvm mot "
                 "Enkehusparkens lövträd, och en gaseldad öppen spis.</b> BRF Lemuren 36 äger "
                 "marken men går med förlust, och avgiften är hög.",
 "sankteriksgatan58c": "<b>Vindsvåning från 2023 högst upp i Sportpalatset, med privat terrass "
                       "och utsikt över staden.</b> Brf Sportpalatset äger marken och är "
                       "skuldfri, men går med förlust. Ingen eldstad, och boytan är 60 kvm.",
 "hantverkargatan86": "<b>Vindsetage högst upp med fungerande öppen spis och balkong bland "
                      "takåsarna.</b> Brf Kulsprutan 2 äger marken och lever på sina "
                      "lokalhyror, men lånen får ny ränta inom ett år. Ingen grönska i "
                      "utsikten, och boytan är 50 kvm.",
 "lundagatan46": "<b>Genomgående trea högst upp, med balkong mot en sluten gård.</b> Brf "
                 "Gnejsen 2 äger marken och är nästan skuldfri. Ingen eldstad och ingen hiss.",
 "dalagatan74a": "<b>Sekelskiftesvind i två plan med kakelugn, takfönster och balkong mot "
                 "gården.</b> Brf Dalagatan 74 äger marken men har negativt sparande; ingen "
                 "grönska i utsikten och ingen hiss.",
 # --- tillkomna med listlasningen 21 oktober 2026 (andra laddningen)
 "barnangsgrand4": "<b>Högst upp med en terrass om 14 kvm i söderläge och fri utblick över "
                   "trädkronorna mot Hammarby kanal.</b> Ingen eldstad. Brf Barnängshusen äger "
                   "marken men har hissarna och garaget framför sig och en hög skuld.",
 "bergsundsgatan4": "<b>Västbalkong på fjärde våningen över ett tak av trädkronor.</b> HSB Brf "
                    "Kölhalningen äger marken och är lågt belånad, men kök och sovrum ligger åt "
                    "gatan och huset saknar eldstad.",
 "disponentgatan6b": "<b>Balkong mot trädkronorna med en glimt av Mälaren.</b> Brf Montebello 1 "
                     "äger marken, har låg nettoskuld och högt sparande men en hög avgift. "
                     "Ingen eldstad.",
 "lumaparksvagen1": "<b>Hörnfyra på fjärde våningen i ett hus från 2016, med balkong i "
                    "kvällssol.</b> Utblicken går över grannhusens takåsar. Brf Lumaparken äger "
                    "marken men är högt belånad och sparar lite.",
 "sankteriksgatan25a": "<b>Genomgående sekelskiftestrea på andra våningen, fasader åt båda "
                       "håll.</b> Balkong mot gården men ingen eldstad och ingen hiss. Brf "
                       "Kulsprutan 4 äger marken och har stora hyresintäkter.",
 # --- tillkomna med listlasningen 21 oktober 2026
 "radiusbacken23": "<b>Hörnvåning i den k-märkta Radiusfabriken med takhöjd 3,30 m och två "
                   "meter höga fönster åt två håll.</b> Balkong över gårdens trädkronor men "
                   "ingen eldstad. Brf Radiusfabriken äger marken och har amorterat, men går "
                   "med underskott och har just höjt avgiften.",
 "lillavasterbron6": "<b>Tionde våningen, genomgående, med balkong över taken mot "
                     "Rålambshovsparken.</b> Vardagsrummet ser en fasad och grönskan är "
                     "avlägsen, och det finns ingen eldstad. Brf Snöflingan 2 äger marken i ett "
                     "hus från 2009 men bär en hög skuld.",
 "asvagen2": "<b>Översta våningen med öppen spis och stor balkong över Råsundas "
             "trädkronor.</b> Genomgående, men vardagsrummets utsikt syns inte i annonsen. "
             "Brf Husberget äger marken; stambytet i ett hus från 1950-talet är inte "
             "redovisat.",
 "surbrunnsgatan9": "<b>Genomgående trea på fjärde våningen i en nästan skuldfri förening.</b> "
                    "Annonsen har bara en planritning, så ljuset vilar på planen och "
                    "solangivelsen och grönskan räknas som okänd. Brf Trasten 7 & 8 äger "
                    "marken men har stambytet framför sig utan plan.",
 # --- tillkommen med listlasningen 20 oktober 2026; budgivning pagar
 "heleneborgsgatan50": "<b>Vindsvåning högst upp med hiss och fönsterkupor över Långholmens "
                       "trädkronor och Pålsundet.</b> Fönster åt två håll och takfönster, men "
                       "gatusidan vetter mot norr, och utan balkong och eldstad är det uterummet "
                       "som håller den nere. Brf Huggjärnet 18-19 äger marken och är skuldfri, "
                       "men byter stammarna 2027–30 utan att ha finansierat det.",
 # --- tillkommen med listlasningen 19 oktober 2026, snart till salu utan visning
 "fredhallsgatan3": "<b>Genomgående fyra med vardagsrum och balkong mot Tora Dahls park.</b> "
                    "Fjärde våningen med hiss, trädkronorna utanför fönstren och sol från lunch "
                    "till kväll, men köket saknar eget fönster och det finns ingen eldstad. Brf "
                    "Fredhällen 3 äger marken och har låg skuld, men har gått med förlust och "
                    "höjt avgiften två gånger, och en ny hiss är planerad utan tidpunkt.",
 # --- tillkommen med listlasningen 19 oktober 2026, med visning 22-25 oktober
 "sodermannagatan45": "<b>Vindsvåning högst upp med hiss, fungerande öppen spis och stor balkong "
                      "över takåsarna mot Sofia kyrka.</b> Takfönster och fönster i två väggar; "
                      "det som håller den nere är naturen, som är tak med Vita bergens träd "
                      "bortom. Brf Räfsan 10 äger marken och har låg skuld, men gick med förlust "
                      "2025 och höjde avgiften 10 % i mars.",
 # --- tillkomna med listlasningen 18 oktober 2026, med visning 25-26 oktober
 "krukmakargatan5": "<b>Sekelskiftestvåa med kakelugn och balkong mot en grön gård, vid "
                    "Mariatorget.</b> Genomgående två och en halv trappor upp, men med "
                    "gårdsfasader på båda sidor, och det är ljuset som håller den nere. Brf "
                    "Hagblomman äger marken och har låg skuld, men byter alla stammar från 2027 "
                    "med nya lån och en avgiftshöjning som ännu inte är bestämd.",
 "bellmansgatan32": "<b>Etagevåning högst upp med takterrass i sydväst och kakelugn.</b> "
                    "Entréplanet från 1880-talet och en inredd vind med takfönster, båda med "
                    "fönster över takåsarna. Det som håller den nere är naturen: utsikten är tak "
                    "och ingenting grönt. Brf Småland 4 och 5 äger marken och har stammar, fasad "
                    "och fönster gjorda, men bär 6 669 kr/kvm i skuld med alla lån på ny ränta "
                    "samma dag.",
 # --- tillkommen med listlasningen 17 oktober 2026, med visning 25-26 oktober
 "wennerbergsgatan2": "<b>Funkistrea högt upp i gavelläge, med söderbalkong och fungerande "
                      "öppen spis.</b> Fönster åt söder och väster, men grannhusen står i samma "
                      "höjd på båda sidor om gården. Brf Signalpatrullen 12 äger marken och har "
                      "stammar, fasad, tak och fönster gjorda; skulden är hög men bunden till "
                      "2027–2029, och en avgiftshöjning från januari 2027 är inte utesluten.",
 # --- tillkomna med listlasningen 16 oktober 2026, med visning fran 17 oktober
 "ostgotagatan75": "<b>Sekelskiftestrea i en skuldfri förening, med kakelugn och balkong mot en "
                   "lummig gård.</b> Andra våningen, genomgående med burspråk mot gatan. Brf "
                   "Harvpinnen 75–79 äger marken och har amorterat bort sitt sista lån; den låga "
                   "avgiften bärs av lokalhyrorna. Ytan är liten och det tredje rummet nås genom "
                   "sovrummet.",
 "tjurbergsgatan34": "<b>20-talstrea högst upp med balkong i sydväst över en lummig gård.</b> "
                     "Alla rum vetter mot gården, men fönstren åt ett enda håll och huset saknar "
                     "hiss. HSB Brf Vågskivan äger marken och har låg skuld; stambytet ligger "
                     "omkring tio år bort.",
 "lignagatan4": "<b>Genomgående sekelskiftestrea med fungerande kakelugn och balkong mot "
                "gården.</b> Tredje våningen av fem, med fasader åt båda håll. Brf Släggan 11 "
                "äger marken, har låg skuld och sparar väl, men byter taket 2026–2027.",
 # --- på begäran 16 oktober 2026
 "alkemisten1904": "<b>Takvåning i nyproduktion med en terrass om 59 kvm och fönster åt tre "
                   "håll.</b> Nionde våningen under eget tak i ett hus som ännu inte är byggt, "
                   "med tillträde hösten 2028. Brf Alkemisten äger marken och har en låg "
                   "belåningsgrad, men betyget vilar på en kostnadskalkyl och lånen är inte "
                   "placerade. Eldstaden är en etanolkamin och räknas inte.",
 # --- tillkommen med listlasningen 12 oktober 2026, med visning 13-19 oktober
 "havsfruvagen4": "<b>Gavellägenhet vid Mälaren med fönster åt tre håll, sjöglimt och öppen "
                  "spis.</b> Andra våningen av tre i ett funkishus från 1940, renoverad och "
                  "klar att flytta in i. Brf Svanjungfrun 2 har mycket låg skuld och äger "
                  "marken, men gick med förlust 2020–2023, och det senaste lästa bokslutet "
                  "är från 2023.",
 "kvarnholmsvagen104a": "<b>Nyproduktion högst upp med terrass över inloppet.</b> Femte "
                        "och översta våningen, 111 kvm med fem rum, fönstervägg mot terrassen "
                        "och sovrum under takfönster. Brf Disponenten 1 i Nacka äger marken men "
                        "bär 12 741 kr/kvm i lån enligt den ekonomiska planen, och ekonomin i "
                        "drift är ännu inte redovisad i något bokslut.",
 # --- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "fleminggatan45": "<b>Öppen spis, balkong mot trädkronorna och en förening med låg skuld, men "
                   "lågt i huset.</b> Andra våningen vid Kronobergsparken, 90 kvm som disponeras "
                   "som 3,5 rum. Brf Jordgubben 20 bärs till mer än hälften av lokalhyror, och "
                   "annonsen visar inga bilder inifrån.",
 "folkskolegatan20": "<b>Vindsvåning högst upp med stor terrass i söder och braskamin.</b> "
                     "Takåsar och skyline åt alla håll, takbjälkar och upp till 3,3 meter i "
                     "takhöjd. Brf Fabriken 31 har stambyte, tak, fasad och fönster bakom sig.",
 "sanktgoransgatan78": "<b>Högst upp i ett sekelskifteshus med låg skuld och mycket låg avgift, men "
                       "utan balkong.</b> Fjärde och översta våningen med takåsar och himmel åt "
                       "gården, nyrenoverat kök och fungerande rökgångar för en kakelugn. Brf "
                       "Knoppen 22 bärs av lokalhyrorna.",
 "tegelviksgatan14": "<b>Nyproduktion med stor balkong i söder, men en tungt belånad förening.</b> "
                     "Femte våningen med fönster åt två håll, utsikt över Tvätt-Malins park och "
                     "2,80 meter i takhöjd. Brf Sofia Södra bär 15 841 kr/kvm i skuld på en "
                     "snittränta om 4,59 %.",
 "ingemarsgatan5": "<b>Hörnläge högt upp mot Vanadislunden, utan balkong.</b> Sjätte våningen "
                   "med stora fönster åt två håll över takåsar och park, och ett nytt kök i "
                   "marmor. Brf Ingemar 13 har medelhög skuld som villkorsändras inom ett år.",
 "tralgrand1": "<b>Högst upp vid Hammarbykanalen med två stora balkonger, i en skuldfri "
               "förening.</b> Genomgående trea med vatten och takåsar från båda balkongerna. "
               "Brf Tullstugan 3 amorterade bort nästan hela skulden 2025, men sparar lite inför "
               "hissbytena.",
 "torsgatan25": "<b>Högst upp i hörnet mot Vasaparken med tre balkonger, i en skuldfri "
                "förening.</b> Fönster åt tre håll över parken och Atlasområdet. Brf Eken nr 18 "
                "har ingen skuld men sparar lite, och en stamrenovering väntar inom fem år. Kök "
                "och badrum behöver göras om.",
 # --- tillkomna med listlasningen 8 oktober 2026
 "sigtunagatan5": "<b>Vindsvåning med terrass i sydväst och fungerande eldstad.</b> Högst upp "
                  "vid Vasaparken, med himmel och takåsar framför fönstren. Föreningen väger "
                  "Medel: låg skuld och positivt sparande, men stammar från 1984. Terrassen är "
                  "liten, cirka 5 kvm, och räknas som balkong.",
 "ludvigsbergsgatan33": "<b>Utsikt över Riddarfjärden i en skuldfri förening – på tomträtt.</b> "
                        "Femte våningen på Skinnarviksberget med söderbalkong mot gården. "
                        "Föreningen väger Medel: skuldfri, men avgälden stiger med 0,6 Mkr om "
                        "året till 2028. Tomträtten placerar bostaden bland tomträtterna sist.",
 "katarinabangata37": "<b>Totalrenoverad 2024 vid Nytorget, i en Stark förening.</b> Fjärde "
                      "våningen med balkong mot gården och nya stammar sedan 2021. Ljuset är "
                      "God och naturen Måttlig, och det finns ingen eldstad.",
 "tomtebogatan13b": "<b>Högst upp med kakelugn och söderbalkong, men en förening som väger "
                    "Mycket svag.</b> Stammar från 1972, hela skulden villkorsändras under 2026 "
                    "och räntekänsligheten är 8,14 %. Huset saknar hiss till fjärde våningen.",
 "bergsgatan26": "<b>Kakelugn och balkong mot en grön gård i en mycket högt belånad "
                 "förening.</b> 26 471 kr/kvm i skuld och räntekänslighet 24 %: föreningen väger "
                 "Mycket svag. Andra våningen, och ljuset är Måttligt.",
 "sandhamnsgatan42b": "<b>Fyra sovrum högst upp med stor balkong i sydväst, på tomträtt.</b> "
                      "Föreningen väger Mycket svag: 7 244 kr/kvm i skuld som villkorsändras nu, "
                      "och ett hus från 1993 där inget av de tunga arbetena är gjort.",
 "bjurholmsplan17": "<b>Hörnläge med burspråk över Bjurholmsplan, men ingen balkong.</b> "
                    "Föreningen väger Medel och ljuset God.",
 "volundsgatan3": "<b>Öppen spis och nytt kök i en Stark förening, men lågt i huset.</b> "
                  "Andra våningen av fem med balkong mot gården; stammar från 2010 och fasad "
                  "från 2021. Ljuset är Måttligt och naturen Måttlig – ett stort träd på gården.",
 "smedsbacksgatan32": "<b>Terrass högst upp, eldstad i köket och fri utsikt mot Lidingö.</b> "
                      "Ett etage på femte våningen och vinden, med ljuset Utmärkt och naturen "
                      "God – vattnet syns bortom Frihamnen. Föreningen väger Medel: skulden halverad 2025, men negativt "
                      "sparande och en gammal underhållsplan.",
 "siloplatsen2": "<b>Två balkonger över Saltsjön, men den näst högst belånade "
                 "föreningen.</b> 13 969 kr/kvm på en snittränta om 1,31 % som villkorsändras "
                 "2026–2027: föreningen väger Mycket svag. Ljus och natur är Utmärkta.",
 "ormbergsvagen20": "<b>Terrass mot Mälaren högst upp, men en förening som väger Mycket "
                    "svag.</b> 127 Mkr i skuld som villkorsändras under 2026 och "
                    "räntekänslighet 25 %; den låga avgiften vilar på lokalhyror.",
 "pontonjargatan33": "<b>Öppen spis och söderbalkong mot Riddarfjärden i en förening som just "
                     "höjt avgiften 61 %.</b> Bostaden är inte till salu ännu.",
 "gronviksvagen191": "<b>Sjöutsikt och balkong i sydväst i Nockeby.</b> Föreningen väger "
                     "Medel, men på ett bokslut från 2020: sju lägenheter och 4 477 kr/kvm i "
                     "skuld. Bostaden är inte till salu ännu.",
 "marviksvagen5": "<b>Fem rum med två inglasade balkonger över Årstaviken.</b> Föreningen "
                  "väger Stark på 2024 års bokslut: 7 674 kr/kvm i skuld, men ett sparande om "
                  "247 kr/kvm. Bostaden är inte till salu ännu.",
 # --- tillkomna med listlasningen 2 oktober 2026
 "storskarsgatan6": "<b>Hörnläge högt över Tessinparken, med öppen spis och balkong runt "
                    "hörnet.</b> Sjätte våningen av sju i husets sydöstra hörn, med fönster mot "
                    "söder och öster över parkens trädkronor och Gärdets tak. Föreningen väger "
                    "Medel: skulden femdubblades till 5 350 kr/kvm när fasaden "
                    "lånefinansierades 2025, men fasad, fönster, tak och stammar är därmed "
                    "gjorda och räntekänsligheten är 7,47 %.",
 "valhallavagen38": "<b>Två kakelugnar och två balkonger, men en förening utan sparande.</b> "
                    "Fjärde våningen av fem i ett hus från 1905, med den rymliga balkongen mot "
                    "en lummig gård. Föreningen väger Svag: negativt sparande två år i rad, en "
                    "avgift som inte höjts sedan 2024, och stammar från 1986 som ska utredas.",
 "sankteriksplan15": "<b>Högst upp med öppen spis och söderbalkong över takåsarna.</b> "
                     "Nyrenoverad tvåa med ett sovrum. Föreningen väger Medel: 5 208 kr/kvm i "
                     "skuld som fick ny ränta under 2026, men ett sparande om 545 kr/kvm. "
                     "Naturen är Måttlig – takåsar och gatans trädrader.",
 "birkagatan28a": "<b>Två kakelugnar i en förening utan skuld, men lågt mot en smal gata.</b> "
                  "Våning 2,5 av 4 i Birkastan, genomgående med burspråk. Ljuset är Måttligt "
                  "och naturen Svag, och skicket är inte visat: bostaden är i skedet Snart "
                  "till salu.",
 # --- tillkomna med listlasningen 28 september 2026
 "sjobjornsvagen12": "<b>Mälaren från balkongen och en öppen spis, men ingen hiss.</b> Översta "
                     "våningen i det Stjärnhus som ligger längst ut på klippan i Gröndal, med "
                     "fönster i tre väderstreck över vattnet mot Essingeöarna och en murad "
                     "öppen spis i ett vardagsrum öppet upp till nock – ljus och natur når "
                     "toppen. Föreningen väger Svag: 8 208 kr/kvm i skuld, över materialets "
                     "median, men med 14,4 Mkr i underhållsfonden. Huset saknar hiss och är "
                     "kulturskyddat.",
 "tjarhovsgatan12": "<b>Högst upp med terrass, balkong och öppen spis.</b> Vindsvåning i ett "
                    "sekelskifteshus vid Medborgarplatsen, med fönster åt tre håll över "
                    "takåsarna, en terrass i sydost och en balkong mot gatan – ljuset når "
                    "toppen. Naturen är tak och himmel. Föreningen väger Medel: skulden är "
                    "låg, 2 561 kr/kvm, men räntekänsligheten 46 % räknas mot en årsavgift om "
                    "56 kr/kvm, eftersom lokalhyrorna bär föreningen.",
 "hogbergsgatan67": "<b>Högst upp med loft, öppen spis och söderbalkong – i en förening som "
                    "lever på en skola.</b> Etage med över fyra meter i takhöjd och takfönster "
                    "mellan Mariatorget och Medborgarplatsen. Ljuset når toppen. Föreningen "
                    "väger Mycket svag: 7 106 kr/kvm i skuld, hela skulden med ny ränta i "
                    "vintras, och en räntekänslighet om 44 % mot avgifter som bara är en "
                    "tiondel av intäkterna.",
 "surbrunnsgatan16": "<b>Takfönster, terrass och öppen spis, men två rum.</b> Vindsvåning från "
                     "2011 högst upp vid Surbrunnsgatan, med sju takfönster och en liten "
                     "terrass över takåsarna. Föreningen väger Svag: hela skulden fick ny "
                     "ränta i somras, och stammarna är odaterade.",
 "riddargatan28b": "<b>Kakelugn och egen uteplats vid Strandvägen, men en halvtrappa upp i "
                   "ett gårdshus.</b> Genomgående mot två gårdar med fasader på nära håll – "
                   "ljuset stannar på Mindre god och naturen på Svag. Föreningen väger Mycket "
                   "svag: 8 835 kr/kvm i skuld och tio av sexton miljoner med ny ränta i mars "
                   "2026, från 1,26 %.",
 "folkungagatan81": "<b>Genomgående jugendtrea med söderljus och en stor gårdsbalkong.</b> "
                    "Första våningen vid Folkungagatan, med kyrkan och trädkronor mot gatan "
                    "och träd på gården. Föreningen väger Medel: skulden är måttlig, 4 785 "
                    "kr/kvm, men alla lån fick ny ränta på en gång. Eldstad saknas.",
 "folkungagatan102": "<b>Två kakelugnar och en balkong under gårdens körsbärsträd, i en svag "
                     "förening.</b> Andra våningen av fem i SoFo. Föreningen väger Mycket svag: "
                     "stammar från 1982 utan plan, negativt eget kapital och hela skulden "
                     "rörlig.",
 "karlsviksgatan10": "<b>Två kakelugnar och en skuldfri förening, men lågt och två rum.</b> "
                     "En och en halv trappa upp vid Rålambshovsparken, med hörnbalkong i söder "
                     "mot en lummig gård. Föreningen väger Stark.",
 "rorstrandsgatan22a": "<b>Kakelugn och söderbalkong i Birkastan, men lågt mot "
                       "gårdsfasader.</b> Första våningen med tyst gårdsläge åt båda håll. "
                       "Föreningen väger Stark: tak, fasader och fönster är gjorda 2022–2023.",
 "surbrunnsgatan4": "<b>Öppen spis och kungsbalkong i söder, i en förening mitt i ett "
                    "stambyte.</b> Fjärde trappan med fem fönster i fil mot gatan – men bara åt "
                    "ett håll, så ljuset stannar på God. Föreningen väger Medel på bokslutets "
                    "tal; lånet om cirka 6,8 Mkr för köksstammarna 2026 är ännu inte i dem.",
 "hokensgata8": "<b>Två kakelugnar och söderbalkong högst upp vid Mosebacke, men två rum mot en "
                "smal gata.</b> Föreningen väger Stark: högt sparande och det tunga "
                "underhållet bakom sig, även om stammarna byts lägenhet för lägenhet.",
 "renstiernasgata28": "<b>Högst upp och genomgående med fyra sovrum, men utan balkong och "
                      "eldstad.</b> Takåsar och Sofia kyrka åt ena hållet, en stor grön gård åt "
                      "det andra. Föreningen väger Mycket svag: skulden steg till 9 913 kr/kvm "
                      "med stambytet i den nyare delen, och två tredjedelar av lånen får ny "
                      "ränta under 2026.",
 "tomtebogatan46": "<b>Renoverad trea med balkong över taken, i en förening med stammar från "
                   "1980.</b> Tredje våningen i Birkastan, med fasader framför vardagsrummet. "
                   "Föreningen väger Mycket svag: tungt underhåll framför sig, 8 % soliditet "
                   "och hela skulden kortfristig. Eldstad saknas.",
 "angskarsgatan6": "<b>Öppen spis och balkong högt upp vid Tessinparken – men inga bilder ur "
                   "bostaden.</b> Ljuset är bedömt ur ritningen, fönster åt tre håll på sjätte "
                   "våningen, och naturen är inte bedömd. Föreningen väger Stark.",
 "assessorsgatan14": "<b>Tomträtt.</b> Kakelugn och västerbalkong högst upp, i en skuldfri "
                     "förening – men föreningen äger inte marken, och avtalet omförhandlas "
                     "2029. Bostaden står därför i svansen, efter markägarna.",
 # --- tillkomna med listlasningen 25 september 2026
 "badstrandsvagen26": "<b>En eldstad och en skuldfri förening, men inget uterum.</b> Översta "
                      "våningen i ett grönmärkt hus från 1931 på Stora Essingen: vardagsrummet med "
                      "öppen spis och två västerfönster över takåsar mot Äppelviken, och en "
                      "nybyggd övervåning med takfönster. Föreningen väger Stark – skuldfri vid "
                      "bokslutet, med nytt tak och nyrenoverade balkonger – men planerar ett lån "
                      "2026 för fönstren. Det som håller den under strecket är uterummet: "
                      "bostaden har ingen egen balkong, och det är ett helt kriterium som ger "
                      "noll. Vattnet och skogen ligger bortom grannhusens tak och inte i "
                      "förgrunden.",
 "lillavasterbron10": "<b>Högst upp och genomgående, men grannhusen står framför.</b> Översta "
                      "våningen i ett hus från 2009 vid Rålambshovsparken, med fyra rum och en "
                      "stor balkong i västläge. Parken, Riddarfjärden och Västerbron syns från "
                      "vardagsrummet i en glipa mellan grannkvarterets hus, och köksidan ser ut "
                      "över grannhusens tak mot ett hotell och Essingeleden – ljus och natur "
                      "stannar därför på Mycket god. Föreningen väger Medel: 8 518 kr/kvm i "
                      "skuld, sjunkande, i ett hus utan tunga poster framför sig. Eldstad saknas.",
 "skoldgatan5": "<b>Låg skuld, men en förening som inte sparar.</b> Femte våningen av sju vid "
                "Ringvägen, med en inglasad söderbalkong och renoverat kök och badrum. "
                "Vardagsrummet och balkongen ser mot gårdens fasader och bara köket över "
                "trädkronor, så ljuset stannar på God. Skulden är låg, 3 533 kr/kvm, men "
                "föreningen väger Mycket svag: sparandet var noll 2024 och 22 kr/kvm 2025 enligt "
                "mäklaren, stammarna från 1990 har ett byte eller en relining framför sig, och "
                "hela skulden fick ny ränta inom ett år från bokslutet. Eldstad saknas.",
 # --- tillkommen med listlasningen 24 september 2026, senare samma dag
 "argangsgatan1": "<b>Vatten framför och en balkong som är ett extra rum, men ljuset når inte "
                  "toppen.</b> Sjuttonde våningen i frontläge över Årstaviken, med Tantolunden, "
                  "Södermalm och Årstabroarna i vyn och en inglasad balkong i hela lägenhetens "
                  "bredd. Framsidan vetter åt öster, balkongen skuggar vardagsrummets framsida, "
                  "och sovrummen på långsidan ser mot grannhöghuset – ljuset stannar därför på "
                  "Mycket god. Naturen är vatten och gröna stränder, men lika mycket broar och "
                  "stad. Föreningen väger Medel: 8 751 kr/kvm i skuld, över materialets median men "
                  "sjunkande, en underhållsfond om 18,5 Mkr och ett hus från 2016 utan tunga poster "
                  "framför sig. Eldstad saknas.",
 # --- tillkomna med listlasningen 24 september 2026
 "fabrikorvagen20": "<b>Sjöutsikt och tallar i en förening som äger sin mark.</b> Femte våningen av sju i Nacka Strand, fönster åt tre "
                    "håll och en stor balkong mot Stockholms inlopp, med tallar i förgrunden och "
                    "ingen insyn – naturen i vyn väger lika tungt som för bostäderna högst upp i "
                    "listan. Ljuset når inte ända upp: två våningar ligger ovanför och vattnet "
                    "ligger åt norr. Föreningen väger Medel: 5 589 kr/kvm i skuld, över "
                    "materialets median och utan amortering sedan 2024, sparande 177 kr/kvm och "
                    "ingen avgiftshöjning planerad. Eldstad saknas. Bostaden är i skedet Snart "
                    "till salu och har inget utgångspris; kök och badrum är husets ursprungliga "
                    "från 2000.",
 "ekedalsgatan10": "<b>Grundkravet är inte kontrollerat: inget dokument säger om Brf "
                   "Ekedalsterrassen äger marken.</b> Bostaden står därför bland dem som inte "
                   "uppfyller kravet tills frågan är besvarad. Den är nyproduktion med tillträde "
                   "2027 och säljs till fast insats från säljstarten den 27 september, så det "
                   "finns ingen budgivning att förbereda. Hörnläget åt söder på sjunde våningen "
                   "ger ljuset Mycket god, men utsikten är kontors- och bostadskvarter, "
                   "föreningen är okänd – varken ekonomisk plan eller kostnadskalkyl är "
                   "publicerad – och balkongen är 6 kvm. Modellen värderar den som ett "
                   "andrahandsköp i Stadshagen, och där ligger insatsen högt.",
 # --- tillkommen med listlasningen 23 september 2026, senare samma dag
 "pipersgatan16": "<b>Ljus i urvalets toppklass, men inte dess grönska.</b> Översta våningen i "
                  "etage i Kungsklippans höga funkishus, en västerterrass om 25 kvm och en "
                  "östbalkong, och utsikt åt alla håll över Kungsholmens tak och Rådhuset. "
                  "Huset stambyttes 2019–2020 och föreningen äger marken. Men det man ser är "
                  "stad – Rådhusets trädgård och enstaka trädkronor – och Mjölnarvägen 26, som "
                  "står före, har samma ljus och samma föreningsbetyg med Saltsjön och "
                  "Djurgården i vyn. Föreningen väger Medel: skulden är 5 573 kr/kvm och steg "
                  "med 28 Mkr under 2025 för att finansiera stambytet i föreningens elva andra "
                  "hus, avgiften är urvalets högsta per kvm, 1 529 kr om året, efter höjningar "
                  "om 13 och 7 %, och energiklassen är G.",
 # --- tillkommen med listlasningen 23 september 2026
 "formansvagen21": "<b>Ljus i toppklass och en av urvalets starkaste föreningar.</b> Översta våningen i "
                   "hörnläge, en lång söderbalkong som ingen bostad ligger ovanför, fönster åt flera håll "
                   "och en skogsklädd bergsknalle rakt ut från både balkong och hörnrum. Bakom det står "
                   "Brf Byggledaren 1, med betyget Stark: 5 559 kr/kvm i skuld, 4,0 Mkr amorterade under "
                   "2025, sparande 359 kr/kvm och ingen avgiftshöjning beslutad för 2026. Huset är från "
                   "2004 och har ingen av de tunga underhållsposterna framför sig. Eldstad saknas. Det "
                   "som skiljer den från innerstadsobjekten är miljön – Liljeholmskajens 2000-tal i "
                   "stället för stenstadens sekelskifte – och att föreningen har bostaden registrerad som "
                   "två rum och kök.",
 # --- tillkomna med listlasningen 22 september 2026
 "upplandsgatan62": "<b>En bostad som svarar på era två miljökriterier "
                    "samtidigt.</b> Två balkonger i skilda väderstreck, och den stora vetter "
                    "ut över en planterad innergård som på flygbilden är en riktig trädgård "
                    "och inte en asfaltsgård – sol både förmiddag och eftermiddag, och "
                    "grönskan syns från den ena av dem. Våning 4 av 5 med hiss. Bostaden "
                    "själv är i urvalets översta skikt: genomgående renoverad, kakelugn, "
                    "fiskbensparkett, takrosett, stuckaturfris, walk-in-closet och "
                    "tvättpelare inbyggd i köket. Därtill två saker som är sällsynta i ett "
                    "hus från 1906: <b>energiklass D</b>, bäst av urvalets sekelskifteshus, "
                    "och ett <b>stambyte 2015</b> med fasad, fönster och balkonger gjorda "
                    "2018. Det som håller den från toppen är föreningen. Brf Hansa No. 1 har "
                    "9 661 kr/kvm i skuld på sexton bostadsrätter, soliditet 53 %, och "
                    "prognosticerar själv att skulden står kvar på 9,6 Mkr om fem år – "
                    "alltså ingen amortering att tala om. Till det kommer att varken "
                    "radonmätning eller OVK är utförd, vilket energideklarationen från 2020 "
                    "anger rakt ut, och att utgångspriset ligger över vad modellen bär.",
 "mjolnarvagen4b": "<b>Takterrass om 40 kvm över Saltsjön, men den högst belånade föreningen "
                   "bland de redovisade.</b> Tionde våningen av elva på Kvarnholmens kaj: "
                   "hörnlägenhet med fönster åt tre håll, en terrass i väster mot Stockholms "
                   "inlopp och en inglasad balkong mot Djurgården. Föreningen väger Mycket svag: "
                   "14 342 kr/kvm i skuld, en räntekänslighet om 17 % och 49,1 Mkr på 0,85 % "
                   "som fick ny ränta i juni 2026. Eldstad saknas.",
 "valhallavagen67": "<b>Trädkronor i vyn, öppen spis och en stark förening, men energiklass G "
                    "vid en trafikled.</b> Fjärde våningen av fem med sydvästbalkong över ett "
                    "sammanhängande tak av trädkronor, med takåsar och ett kyrktorn bortom. "
                    "Föreningen väger Stark: Brf Roslagsbanan 11 har 5 374 kr/kvm i skuld, "
                    "amorterar, och stammar, tak, fasad och fönster är gjorda 2004–2019. "
                    "Avgiften 3 986 kr inkluderar värme, vatten, tv och bredband. Det som "
                    "håller den nere är ljuset – fönster åt ett håll mot en "
                    "bred infartsgata – och energiklassen, 130 kWh/kvm mot kravets 51.",
 "tulegatan32a": "En välhållen sekelskiftestvåa med kakelugn, rymlig hörnbalkong och hiss i "
                 "ett hus från 1903, i en förening som äger sin fastighet sedan 1906 och bär "
                 "måttliga 4 621 kr/kvm i skuld. Avgiften är låg och badrummet är renoverat. "
                 "Det som håller nere placeringen är dels storleken – <b>två rum om 59 kvm</b> "
                 "är urvalets minsta, och ni sökte tre – dels att både utblicken och "
                 "våningsplanet går emot era kriterier: två trappor upp, med tak och fasader "
                 "i vyn och ingen grönska. Till det tre frågetecken som alla har samma orsak, "
                 "att försäljningen ännu är kommande: ingen objektsbeskrivning, inget "
                 "dokumentvalv och ett bokslut från 2023 där varken stam, fasad eller tak är "
                 "daterade. Och som för Hagagatan 14 är upplåtelseformen <b>andel i "
                 "bostadsförening</b> och inte bostadsrätt – en fråga till er bank före "
                 "budgivning, inte en prisfråga.",
 "sandhamnsgatan75c": "<b>Urvalets öppnaste ljus och dess sämsta balansräkning.</b> Våning 8 av 9 med terrass"
                      " mot Gärdets öppna fält och en balkong därtill – ingenting skymmer, och fönstren ser "
                      "ut över det största öppna landskapet i innerstaden. Nyproduktion från 2018: inget "
                      "stambyte, ingen fasad och inget tak inom överskådlig tid. Naturen i vyn är fält och "
                      "inte skog eller vatten, och eldstad saknas. Sedan kommer föreningen, med betyget "
                      "Mycket svag. Brf Stettin 7 bär <b>22 486 kr/kvm i skuld</b> – urvalets högsta – med 22"
                      " % räntekänslighet, negativt sparande och en avgift som redan höjts omkring 10 % från "
                      "1 augusti 2026. <b>Byggherren Oscar Properties är i konkurs</b>, och föreningen driver"
                      " krav mot de underentreprenörer som byggt badrum och takbeläggning: den bedömer alltså"
                      " själv att det finns fel i två av husets dyraste delar, med motparten borta. Någon "
                      "långsiktig underhållsplan har inte upprättats. Modellens föreningsavdrag slår i taket,"
                      " vilket betyder att avdraget i verkligheten kan vara större än det modellen får lov "
                      "att dra.",
 "fleminggatan105": "<b>Grundkravet är inte uppfyllt: Brf Herden 5 innehar marken med "
                    "tomträtt.</b> Avgäldsperioden omförhandlades från 2025 och avgälden "
                    "trappas upp till 1 658 900 kr om året fram till 2029; mäklaren "
                    "uppskattar att det kräver omkring 5 % avgiftshöjning per år i fem år, "
                    "och avtalet skrivs om igen 2035. Varken Booli eller annonstexten säger "
                    "det – det står i föreningens egen årsredovisning och i mäklarens "
                    "kommentar till månadsavgiften. På meriter hade bostaden ändå inte nått "
                    "högt: 91 kvm hörnlägenhet fyra trappor upp med tre kakelugnar, "
                    "originalgolv och generös takhöjd är starkt, men den saknar balkong, "
                    "har energiklass F och beskrivs av mäklaren själv som i behov av "
                    "renovering utan att omfattningen anges. Annonsen publicerar inte en "
                    "enda inredningsbild.",
 # --- tillkomna med listlasningen 20 september 2026
 "hagagatan14": "<b>En stark balansräkning i dag bakom en av urvalets svagaste våningar – "
                "och med det tunga framför sig.</b> "
                "BF Eken nr 2 bär 3 440 kr/kvm i skuld, 1,96 % i snittränta – urvalets lägsta – "
                "positivt resultat, ett sparande som steg från 27 till 135 kr/kvm, en yttre fond "
                "på 1,28 Mkr och marken i egen ägo sedan 1909. Men hela lånestocken får ny "
                "ränta under 2026, så den låga räntan är en ögonblicksbild, och fasad, fönster "
                "och tak är alla från 1991. Avgiften är 3 711 kr, 566 kr/kvm "
                "och år, med värme och vatten inkluderat. Bostaden själv är ett välbevarat "
                "sekelskifte: 81 kvm genomgående med fiskbensparkett, takstuckatur, speglade "
                "pardörrar, <b>fungerande eldstad</b>, <b>badrum renoverat 2025</b>, hiss, "
                "klädkammare, två förråd och en stor möblerbar balkong mot en lugn gård i "
                "morgonsol. Tre saker håller ned den ytterligare. <b>Våning 1 av 5</b> – en och en "
                "halv trappa upp mot en smal gata är det motsatta av det ni satte högst. <b>Energiklass F</b>, 162 mot "
                "kravets 85, med värmekostnaden som föreningens tyngsta driftpost. Och "
                "upplåtelseformen är <b>andel i bostadsförening</b>, inte bostadsrätt – "
                "skattemässigt likställd, men alla banker belånar inte andelsrätter, och det är "
                "en fråga ni måste ställa till er egen bank innan ni budar. Därtill: stammarna "
                "är från 1990–91, spolade och filmade 2025 men inte bytta, och den posten står "
                "inte i underhållsplanen fram till 2030.",
 "norrastationsgatan62b": "<b>Urvalets bästa bostad och dess sämsta balansräkning, i samma "
                "objekt.</b> Fyra rum om 83,5 kvm med tre separata sovrum, <b>två badrum</b>, "
                "tvättmaskin och torktumlare i bostaden, klädkammare, treglasfönster, "
                "<b>energiklass C</b> och en byggnad från 2022 uppförd enligt Svanen – ingenting "
                "behöver göras, och ingen annan bostad i urvalet kan säga det med samma "
                "täckning. Balkongen vetter mot en stor planterad innergård med växthus och "
                "grillplatser, och utanför porten ligger Norra Stationsparken. Men Brf Haga "
                "Venue bär <b>16 946 kr/kvm i skuld, bland urvalets högsta</b>, "
                "vilket på bostadens yta motsvarar omkring <b>1,42 Mkr som följer med köpet</b>. "
                "Räntekänsligheten är 19,5 %, näst högst i urvalet efter Sandhamnsgatan 75C, "
                "och <b>86,7 av 130,9 Mkr villkorsändras i december 2026</b> – varav 44,2 Mkr "
                "från 2,21 %, en ränta som ligger under marknaden i dag. Året gav −5,6 Mkr, "
                "kassan föll från 7,2 till 2,3 Mkr, och föreningen har <b>ingen underhållsplan</b>. "
                "Till det kommer att våning 6 av 8 varken är översta eller näst översta, att "
                "ingen interiörbild är publicerad, och att huset saknar det sekelskiftesvärde "
                "som bär de flesta objekten ovanför i listan. Placeringen är alltså inte en dom "
                "över bostaden utan över vad den kostar att äga.",
 "vastmannagatan22": "Ett sekelskifte med ovanligt goda mått – <b>takhöjd kring 3,20 meter</b>, "
                "stora fönster med bågformade överstycken, stuckatur, originalgolv i furu, "
                "ståtlig kakelugn, ett kök med matplats för tio till tolv och en <b>egen "
                "uteplats</b> mot gården, vilket är ovanligt på den här höjden. Föreningen äger "
                "marken och är lågt belånad: 4 071 kr/kvm, 3,73 Mkr totalt. Två saker drar ned "
                "den, och båda står i årsredovisningen och inte i annonsen. Den första är "
                "ekonomisk riktning snarare än nivå: <b>styrelsen skriver att årsavgifterna "
                "måste höjas med minst tio procent under 2026</b>, efter fyra raka förlustår och "
                "ett sparande på −108 kr/kvm – och med elva lägenheter och inte en enda lokal "
                "finns ingenting annat än avgiften att ta av. Den andra är rörstammarna: bytta "
                "1997–98, och vid filmningen 2014 bedömda ha tio till femton år kvar, alltså "
                "till någonstans mellan 2024 och 2029. Underhållsplanen till 2033 nämner dem "
                "inte. Därtill <b>våning 0,5 av 5</b>, det lägsta läget bland urvalets treor i "
                "innerstaden, och ett underlag utan en enda interiörbild – skicket är beskrivet "
                "men inte visat.",
 # --- tillkommet med listlasningen 19 september 2026
 "roslagsgatan32": "Den billigaste bostaden att <b>äga</b> i hela urvalet, och en av de "
                   "ljusaste. <b>Översta våningen, 4 av 4, i hörnläge med fem stora fönster "
                   "i fil</b> – ljuset kommer från mer än ett väderstreck, ingen bor ovanför, "
                   "och sovrummet ligger åt andra hållet mot en tyst gård med balkong i "
                   "morgonsol. Avgiften är 419 kr/kvm och år, näst lägst i urvalet, men "
                   "bostaden är den <b>enda där hushållselen ingår</b> – utöver avgiften är "
                   "driftkostnaden 1 560 kr om året, alltså försäkringen, vilket gör den "
                   "billigast i urvalet att faktiskt bo i. Föreningen sålde vinden, amorterade 4,0 Mkr och lät skulden falla "
                   "från 9 032 till 6 593 kr/kvm – och samma vindsaffär betalar just nu "
                   "takomläggning, hiss och trapphus, alltså de två dyraste posterna i ett hus "
                   "från 1884, utan avgiftshöjning. Bostaden är dessutom genomgående "
                   "renoverad och behöver ingenting. Tre saker håller ned den. <b>Utblicken "
                   "är stad och inte grön</b>: mäklaren skriver 'grönskande innergård', men "
                   "annonsens egen balkongbild visar en sluten gård av fasader och tak – det "
                   "är det kriterium ni själva satt högst tillsammans med ljuset, och här "
                   "levereras bara det ena. <b>Hissen finns ännu inte</b> utan byggs och ska "
                   "vara klar hösten 2026; till dess är det fyra trappor. Och upplåtelseformen "
                   "är <b>andel i en bostadsförening</b>, inte bostadsrätt – skattemässigt "
                   "likställd, men alla banker belånar inte andelsrätter, vilket både är en "
                   "fråga ni måste ställa till er egen bank före bud och en förklaring till "
                   "att köparkretsen, och därmed priset vid en framtida försäljning, är "
                   "smalare. Modellen sätter ändå ett bedömt slutpris över utgångspriset, så "
                   "objektet är prissatt med marginal.",
 # --- tillkomna med listlasningen 19 september 2026
 "skanegatan95": "<b>Högst upp, söderbalkong och Vita Bergen i vyn – men bara en balkong och ingen "
                 "eldstad.</b> Utsikten är urvalets grönaste vid sidan av Roslagsgatan 37:s – Sofia "
                 "kyrka mitt i Vita Bergens trädkronor, och därifrån vidare över Hammarby Sjöstad – med "
                 "båda sovrummen mot en tyst innergård, så att den har både vyn och en sovsida. "
                 "Totalrenoverad 2021 med kök och badrum från Ballingslöv och ekgolv, och med garage i "
                 "huset. Föreningens årsredovisning är läst: "
                 "<b>komplett stambyte med badrumsrenovering 2007–2008</b>, marken i föreningens ägo, 3 "
                 "904 kr/kvm i skuld, sparande 287 kr/kvm och en underhållsplan som sträcker sig till "
                 "2070. Kvar står två invändningar av måttlig tyngd: energiklass E, och att innergårdens"
                 " bjälklag enligt planen rivs och läggs om 2028. Den står efter Sankt Paulsgatan 18, som "
                 "har samma ljus och natur men en eldstad där Skånegatan har en balkong – och en "
                 "fungerande eldstad väger mer än en vanlig balkong.",
 "bravallagatan9b": "<b>Urvalets kanske starkaste förening</b> i en bostad som är för liten för "
                    "att bära den. Brf Majolica har soliditet 88 %, en skuld på 2 232 kr/kvm som "
                    "krympte 19 % under 2025 genom extraamortering, räntekänslighet 2,99 % – och "
                    "framför allt ett el- och rörstambyte som redan är gjort, 1996. Det sista är "
                    "värt att stanna vid: annonsens renoveringslista börjar 2011 och ser ut att "
                    "sakna stambyte, men årsredovisningen redovisar det. Bostaden själv är "
                    "renoverad med hög standard, har fungerande kakelugn, fiskbensparkett, "
                    "balkong och mätbevisad area, och ligger femte våningen av sex med ljus från "
                    "två håll. Det som håller nere placeringen är att det <b>bara är två rum på "
                    "63 kvm</b> utan redovisad möjlighet att dela av, att utsikten är tak och "
                    "fasader och inte grönska, och att utgångspriset 8 995 000 kr motsvarar "
                    "142 778 kr/kvm – urvalets tredje högsta kvadratmeterpris, i Birkastan. Ni "
                    "betalar Östermalmsnivå för en tvåa, och det är inte föreningen som är "
                    "problemet utan vad pengarna räcker till.",
 "amarantergrand1": "En bostad med goda förutsättningar och en förening som äter upp dem. Läget "
                    "vid Piperska muren är ett av Kungsholmens lugnaste, bostaden ligger högst "
                    "upp av fyra med hiss, har 3,5 rum på mätbevisade 77 kvm, och annonsens enda "
                    "publicerade bild är utblicken över barockträdgården nedanför. Huskroppen är "
                    "omhändertagen: fasad och fönster 2021, fjärrvärmecentral 2017, nya hissar "
                    "2025. Men <b>Brf Päronet 3 har höjt årsavgiften 15 % från 1 juli 2025 och "
                    "ytterligare 15 % från årsskiftet</b> – omkring 32 % på ett halvår – och har "
                    "ändå 10–12 stammar kvar att renovera för beräknade 6–7 Mkr, i takt om tre "
                    "per år. Fördelat på 28 lägenheter är det i storleksordningen 230 000 kr "
                    "styck. Räntekänsligheten är 9 %, urvalets högsta, skulden steg under 2025 "
                    "när nya lån om 2,7 Mkr togs upp, och 43 % av intäkterna kommer från fyra "
                    "lokaler varav en restaurang som redan kostat föreningen fettavskiljare, "
                    "ljuddämpning och källaröversvämningar. Till det: energiklass F, och "
                    "<b>ingen balkong – stämmans balkongbeslut undantar uttryckligen den "
                    "översta våningen</b>, så möjligheten är stängd och inte bara obefintlig.",
 "kungsgatan86": "<b>Utgår på formell grund: fastigheten innehas med tomträtt.</b> Det visste "
                 "framgår av årsredovisningen och inte av annonsen, som är en 'Kommande'-publicering "
                 "utan utgångspris, utan faktaruta och utan en enda interiörbild, men "
                 "<b>föreningens årsredovisning låg i mäklarens dokumentvalv</b>, och den säger "
                 "två saker som ingen annan källa sade. Den ena bekräftar säljtexten: Brf "
                 "Härolden 32 är skuldfri sedan 2022, med 96 % soliditet och noll "
                 "räntekänslighet – urvalets starkaste balansräkning. Den andra tar bort "
                 "bostaden ur rangordningen: <b>Härolden 32 är upplåten med tomträtt sedan "
                 "1993</b>, och avgälden är avtalad att stiga från 164 000 kr om året till "
                 "253 600 kr från mars 2024 och 368 500 kr från år fem – en ökning på 125 % i "
                 "en förening som omsätter 961 tkr. Bostaden i sig är stark: 97 kvm, fyra rum, "
                 "tre sovrum, fungerande kakelugn, stuckatur, balkong i väster, hiss och "
                 "<b>urvalets högsta redovisade takhöjd, cirka 3,41 meter</b>. Men "
                 "energideklarationen, som låg i samma valv, ger klass F – 187 mot kravets 85. "
                 "Skulle ni "
                 "vilja frångå grundkravet är det här den tomträtt som är minst dålig: "
                 "föreningen har full lånekapacitet kvar att möta avgälden med.",
 "nybodaringen89": "Sist, och det är regeln och inte bostaden som avgör det. På era egna "
                   "kriterier är den mycket stark: <b>124 kvm – urvalets största</b> – i två "
                   "etage med egen trappa, två helkaklade badrum med golvvärme, en stor terrass "
                   "i kvällssol, fönster i tre väderstreck högst upp i ett hus som står fritt på "
                   "en höjd, och utsikt över Årstaskogens trädkronor mot Södermalms siluett. "
                   "Huset är från 1998, så stammar, tak och fasad har inte nått sin första "
                   "underhållscykel. Men <b>föreningen äger inte marken</b>, och ni har sagt "
                   "att bara föreningar som gör det kommer i fråga – övriga redovisas ändå, kort "
                   "och med motivering. Här är motiveringen dessutom skarpare än för de tre "
                   "andra tomträtterna: årsredovisningen slår fast att <b>avtalet skrivs om "
                   "under 2027</b>, alltså inom ett år från ett köp, avgälden har redan höjts "
                   "från 148 950 kr till 198 600 kr på ett år, och föreningens försök till "
                   "nedsättning gav ingenting. Avgälden är 8,3 % av samtliga intäkter och bärs "
                   "av årsavgifterna ensamma – föreningen har inte en enda lokal. Lägg till "
                   "räntekänslighet 7,95 % och att utgångspriset 9 995 000 kr redan ligger på "
                   "modellens median, så finns varken marginal i priset eller i kalkylen. "
                   "Bostaden är urvalets bästa boende; den är inte urvalets bästa köp.",
 "sanktpaulsgatan18": "<b>Ljus från tre håll och en av urvalets tre gröna innerstadsvyer – men ingen "
                      "balkong.</b> Femte våningen rakt ut över Maria Magdalena kyrkogårds trädkronor, med "
                      "kyrktornet och takåsarna bakom, och planritningen visar fönster åt tre väderstreck. "
                      "Tre riktiga rum på 71 kvm utan att något behöver byggas, och en öppen spis som "
                      "bilderna visar i bruk. Det är avsaknaden av uterum som håller den efter Förmansvägen 21 "
                      "och Kvarngatan 22, trots att båda har en utsikt ett steg mindre grön."
                      " Föreningens kritiska post är "
                      "stammarna: <b>de är original i ett hus från 1929</b> och något stambyte "
                      "finns varken utfört eller planerat. Fasaden mot Bellmansgatan står 2027, avgiften "
                      "höjdes 6 % i maj 2026 och ett nytt lån togs upp i mars. Skulden är samtidigt mycket "
                      "låg (1 560 kr/kvm), så föreningen har utrymme att låna till fasaden — det är stammarna"
                      " som är den öppna frågan. Annonsen är en 'Kommande'-publicering och redovisar inte den"
                      " öppna spisen, så modellen prissätter bostaden utan den.",
 "sandelsgatan23a": "Det objekt i urvalet där föreningens tunga poster ligger mest samlat bakom "
                    "i stället för framför: <b>stambytet är gjort 2013–2014</b>, fasad och tak "
                    "2009–2010, fönster 2009 och 2019, hissdörrar 2018. Soliditeten är 80 %, "
                    "skulden har sjunkit tre år i rad, likviditeten är 2,47 Mkr och avgiften har "
                    "stått stilla sedan 2023. Bostaden matchar: genomgående planlösning med "
                    "sällskapsytan i ljus mot gatan och båda sovrummen mot den lummiga gården, "
                    "eldningsbar öppen spis, fiskbensparkett, ett badrum som byggdes ut och "
                    "renoverades för fyra år sedan, en separat gästtoalett och hiss. Huset är "
                    "ett grönklassat Frölén-hus från 1951 vid Tessinparken. Två saker håller "
                    "tillbaka placeringen, och båda är era egna kriterier: bostaden ligger "
                    "<b>våning 3 av 4</b> och har en fransk balkong i burspråk i stället för en "
                    "riktig balkong — ljuset finns, höjden och uterummet inte. Därtill "
                    "<b>energiklass F</b> i ett grönklassat hus där fasaden inte får isoleras, "
                    "och ett lokalberoende som är urvalets tyngsta: årsavgifterna bär bara "
                    "41,1 % av rörelseintäkterna.",
 "kvarnholmsvagen126": "<b>Vatten och skog i samma bild, och en förening som håller den tillbaka.</b> Högst "
                       "upp i huset, stor balkong i direkt söderläge, och Svindersviken med sin skogsklädda "
                       "sluttning rakt utanför fönstren i samtliga rum. 108 kvm, fyra rum som kan bli fem, två"
                       " helkaklade badrum och ett hus från 2025 där ingenting behöver göras på trettio år. "
                       "Ljuset och naturen är desamma som hos bostäderna överst. Det som håller den efter dem är "
                       "föreningen och att eldstad saknas, och föreningsinvändningen är "
                       "en avläsning ur föreningens egen ekonomiska plan: <b>15 641 kr/kvm i skuld</b>, en "
                       "räntekänslighet omkring 17 %, en fondavsättning på 30 kr/kvm mot ett underhållsbehov "
                       "på 150 kr/kvm, och en <b>avgiftshöjning om cirka 20 % mellan år 1 och år 5 som redan "
                       "ligger inskriven i planen</b>. JM:s räntegaranti, värd drygt en miljon kronor år 1, "
                       "trappas ned till noll år 5. Ett nybyggt hus ger er dessutom inte "
                       "den uppsida ni normalt skapar med egen hand. Någon årsredovisning finns inte ännu; "
                       "begär den, eller styrelsens senaste ekonomiska rapport, innan ni går vidare.",
 "hornsbergsstrand21": "Står i svansen, och skälet är inte bostaden utan att <b>affären inte går "
                       "att bedöma med det underlag som finns</b>. Föreningen bildades vid en "
                       "ombildning i januari 2026 och har varken bokslut eller historik; "
                       "mäklaren anger själv att nettoskulden inte gått att få fram; och den "
                       "ekonomiska planens egen känslighetsanalys visar varför det avgör allt: "
                       "vid 100 % anslutningsgrad är skulden 71,9 Mkr, vid 90 % är den "
                       "126,0 Mkr och vid 70 % 234,3 Mkr. Spannet är större än hela "
                       "köpeskillingen. Därtill är fastigheten upplåten med <b>tomträtt</b>, "
                       "vilket bryter mot ert grundkrav, avgälden på 2,54 Mkr räknas om "
                       "2030-01-01, och planen skriver uttryckligen att föreningen kan bli "
                       "skattemässigt oäkta om verksamheten inte når 60 %. Bostaden i sig är "
                       "inte problemet: 106 kvm och fyra rum för 77 358 kr/kvm är det lägsta "
                       "kvadratmeterpriset bland objekten med publicerat pris, huset är från "
                       "2012 med hela tioårsbehovet fonderat vid förvärvet, skicket är "
                       "nyrenoverat med köksö och vinkyl, och lägenheterna på Hornsbergs strand "
                       "21 har aktiv kyla via kylbafflar. Men den ligger <b>våning 2 i ett hus "
                       "om 7–8 våningar och saknar balkong</b> — fler våningar ovanför sig än "
                       "något annat objekt i urvalet. Gå vidare "
                       "bara om styrelsen kan lämna anslutningsgrad, lånespecifikation och "
                       "skattestatus skriftligt.",
 "roslagsgatan37": "<b>Svarar på ljus, natur, uterum och eldstad, och det är föreningen som håller den "
                   "efter bostäderna ovanför.</b> Vindsvåning högst upp med takfönster, stor terrass i sydvästläge fri från "
                   "insyn, eldstad och framtagna takbjälkar – och med grönskande Vanadislunden rakt i "
                   "blickfånget. Det är en av tre innerstadsutblickar i urvalet där grönskan ligger i vyn "
                   "och inte runt hörnet; de andra är Sankt Paulsgatan 18 över Maria Magdalena kyrkogård "
                   "och Valhallavägen 67 över trädkronorna mot Gärdet. Därtill <b>urvalets bästa energiprestanda: klass "
                   "C, 65 kWh/kvm och år mot ett nybyggnadskrav på 80</b>, och en avgift som inkluderar "
                   "värme, vatten, tv och bredband. Bostaden har både stor terrass och eldstad, "
                   "men föreningen väger bara Medel: 7 321 kr/kvm i skuld, ett sparande på noll två "
                   "år i rad, i praktiken ingen amortering och en soliditet som i sin helhet vilar på en "
                   "uppskrivningsfond. Begär underhållsplanen, och besiktiga tätskikt och takfönster – "
                   "vinden är inredd 2007.",
 "disponentgatan6": "Den bäst underbyggda värderingen i urvalet. Vindsvåning högst upp med fönster åt två "
                    "väderstreck, balkong rakt ut mot Mälaren och riktiga tre rum – utan att kräva en enda "
                    "renovering. Utblicken förenar vatten, trädkronor och takåsar, och strandpromenaden med"
                    " badbryggorna ligger hundra meter bort. Brf Montebello 1 äger marken, har <b>urvalets "
                    "högsta sparande – 626 kr/kvm</b> och stigande fyra år i rad, och amorterar 1,0 Mkr om "
                    "året av egen kraft; stambytet är gjort 1986. Kvar som invändningar: avgiften, som hör till urvalets högsta, att "
                    "hela lånestocken om 9,0 Mkr villkorsändrades i januari 2026 från en snittränta på 1,72"
                    " %, och att eldstad saknas.",
 "fleminggatan70": "Den renaste kombinationen av vindsvåning och hiss i urvalet, till urvalets "
                   "lägsta boendekostnad bland de högt belägna. Högst upp med takfönster, "
                   "flera fönsterpartier, synliga takbjälkar och 83 kvm golvyta – och en avgift "
                   "på 3 566 kr i månaden, 585 kr/kvm och år, inklusive värme, vatten och "
                   "bredband 1000/1000. Brf Dykaren 15 äger marken, har 71 % soliditet, "
                   "2 724 kr/kvm i skuld, positivt resultat, 2,62 Mkr i yttre fond och gjorde en "
                   "extra amortering om 200 tkr i början av 2026; fönstren renoverades 2025 och "
                   "stammarna byttes 1986. Bostaden behöver ingenting. Tre saker håller den från "
                   "toppen: utblicken är takåsar och inte grönska, sovrummen vetter mot "
                   "gården, och knappt 40 % av föreningens intäkter kommer från två lokaler. "
                   "Hissrenoveringen 2029 är den enda beslutade posten – och det är just hissen "
                   "som gör bostaden till vad den är. Föreningen är sund men utan något som "
                   "sticker ut, och den står därför efter bostäder med samma takåsar och samma "
                   "ljus vars föreningar har stambytet och fasaden bakom sig.",
 "heleneborgsgatan38": "Riddarfjärden och Stadshuset åt ett håll, Långholmens skog åt det andra – urvalets "
                       "bästa utblick – våning 4 av 5 i hörnläge med fönster åt två väderstreck, 85 kvm "
                       "riktiga tre rum och 2,8 m takhöjd, i en skuldfri förening som äger marken. Ljuset är "
                       "Mycket god och inte Utmärkt, därför att huvudutblicken vetter mot norr och "
                       "öster: mycket dagsljus över öppet vatten, men lite direkt sol. Balkongen finns, "
                       "eldstad inte, och det är den saknade eldstaden som håller den under strecket.",
 "gotgatan69": "Stark på ljus, uterum och förening, men utsikten är takåsar och eldstad saknas: "
               "<b>högst upp i huset med hiss och "
               "en stor privat terrass</b> utan insyn, öppen planlösning, loft, badrum med badkar "
               "och tvättpelare, och en avgift på 2 937 kr i månaden. Föreningen är dessutom "
               "stark på papperet – 2 347 kr/kvm i skuld, sparande 378 kr/kvm, resultat "
               "+1,08 Mkr, nya hissar 2019, samtliga fönster renoverade 2023 och oförändrade "
               "avgifter 2026. Två saker drar ned den, och båda ligger utanför "
               "bostaden. <b>Det är en bostadsförening u.p.a. och inte en bostadsrättsförening</b>, "
               "vilket kan begränsa er belåning och ställer överlåtelse och ombyggnad utanför "
               "bostadsrättslagen – stäm av med banken innan bud. Och hela lånestocken lades 2025 "
               "om på ett år med rörlig ränta, Stibor plus 0,8 %, vilket är billigt i dag och helt "
               "oskyddat i morgon. Lägg därtill 58 kvm boarea och ett trafikerat gatuläge.",
 "bellmansgatan15": "Klarar båda era miljökriterier – en av få som gör det. Två balkonger åt skilda håll ger två utblickar: lummig grönska med Maria "
                    "Magdalena kyrka åt ett håll, Van der Nootska palatset och Södermalms takåsar "
                    "åt det andra. Näst översta våningen med hiss i ett kulturmärkt "
                    "Birger Ljungar-hus, fönster åt mer än ett väderstreck, kök och badrum gjorda "
                    "2013 och en förening som äger marken med 6,61 Mkr i lån, urvalets lägsta "
                    "räntekänslighet bland de belånade (2,59 %) och 97,3 % av intäkterna från "
                    "årsavgifter. Två saker håller tillbaka den: stammarna har aldrig bytts i ett "
                    "hus från 1929, och bostaden ger i dag bara ett sovrum – trean finns som "
                    "ritning, inte som vägg.",
 "eknasvagen8b": "<b>Högst poäng i urvalet, delad med Bastugatan 55 och före den på föreningen.</b>"
                 " Gavellägenhet högst upp med <b>fönster i tre väderstreck</b> och fri sikt över "
                 "Mälaren – urvalets bredaste ljusinsläpp, och ljuset kommer in över vatten och inte mot"
                 " en fasad. Därtill en stor balkong med eftermiddags- och kvällssol och en "
                 "<b>fungerande öppen spis</b>. Fyra rum på 89 kvm med fiskbensparkett och bevarade "
                 "detaljer, på en ö där bad, klippor och båthamn ligger på gångavstånd innanför "
                 "tullarna. Tre väderstreck är en egenskap ingen renovering kan skapa. Föreningen väger "
                 "Medel: sexton medlemmar och en årsavgift bland urvalets högsta per kvadratmeter. Köket"
                 " behöver göras om, vilket för er är en möjlighet snarare än ett hinder – men det ska "
                 "budgeteras vid sidan av budet. Huset saknar hiss; det väger inte i rangordningen, men "
                 "våning 3 av 3 till fots är värt att pröva på visningen.",
 "kvarngatan22": "En av de starkaste kombinationerna av era två miljökriterier: vindsvåning "
                 "med kupfönster åt flera håll, två balkonger och en takterrass där trädkronorna "
                 "når upp i räckeshöjd. Föreningen äger marken, har 1 775 kr/kvm i skuld och "
                 "hämtar 99,1 % av intäkterna från medlemmarna – ingen lokalexponering alls. "
                 "Terrassen och en fungerande öppen spis är det som lyfter den förbi bostäder med "
                 "bättre ljus; det som håller den under toppen är att ljuset och naturen båda är ett "
                 "steg från det bästa – kupfönster ger ljus åt flera håll, men inte det öppna "
                 "landskapet – och att föreningen väger bara Medel: skulden är låg, men underhållet framför den "
                 "är tungt och sparandet, 162 kr/kvm, täcker det inte. Utanför kriterierna: 91 kvm ger bara "
                 "två rum, uppvärmningen är direktverkande el i ett hus från 1840, och huset saknar "
                 "hiss, vilket inte väger i rangordningen men är värt att pröva på visningen. Inget "
                 "utgångspris är publicerat.",
 "pipersvag165": "Objektet som scorar högst av alla på era två miljökriterier – och som "
                 "samtidigt har urvalets tunnaste underlag. "
                 "108 + 16 kvm över två plan med 2,90 m takhöjd, snedtak och takfönster på "
                 "övervåningen, och en balkong rakt ut i föreningens egen trädgård med fruktträd, "
                 "med Brunnsviken, Bergianska och Nationalstadsparken runt knuten. Bostaden är "
                 "genomrenoverad 2017–2018 och behöver ingenting. Föreningen äger marken. "
                 "Placeringen är villkorad: objektet ligger som 'på förhand' utan pris och utan "
                 "publicerad årsredovisning, marknaden i Bergshamra är tunn, och energiklass E "
                 "med tvåglasfönster pekar mot ett fönsterprojekt som ingen har budgeterat.",
 "teknologgatan7c": "Takvåning i etage högst upp, med <b>tre fönster i fil, fungerande öppen spis, "
                    "balkong och en terrass om sju kvadratmeter</b> mot en lugn innergård – två "
                    "uteplatser i samma bostad. Föreningen är ovanligt ren: <b>100 % av intäkterna "
                    "kommer från årsavgifter</b>, ingen lokalexponering alls, soliditet 89 %, låg "
                    "skuld och en underhållsplan som sträcker sig till 2073. Stambytet gjordes "
                    "2005 tillsammans med samtliga badrum. Det som håller den under strecket är "
                    "utsikten, en lugn gård och inte natur. Utanför kriterierna: hiss saknas till en bostad tre trappor upp plus "
                    "intern trappa, energiklass F, och att föreningen haft stora kostnader för vattenskador som enligt "
                    "årsredovisningen fortsätter belasta 2026. Mäklaren anger också ett "
                    "outspecificerat renoveringsbehov – begär rumsbeskrivning innan ni räknar.",
 "ekhagsvagen12": "Urvalets mest utpräglade natur- och vattenläge vid sidan av Pipers väg 165: "
                  "det mest sjönära huset i Ekhagen, med fri utsikt rakt över Lilla Värtan och "
                  "Nationalstadsparkens ekskogar, stränder och klippor utanför porten. 101 kvm i "
                  "etage med fyra rum, två helkaklade badrum och walk-in-closet, helt "
                  "inflyttningsklart. Föreningen äger marken, sänkte avgiften 18 % 2025 och bytte "
                  "värmesystem 2024 med 30–35 % lägre energiförbrukning som följd. Faller på tre saker: bostaden ligger på <b>plan 1+2 av 3</b> och inte "
                  "högt, föreningen har 8 350 kr/kvm i skuld med 9,52 % räntekänslighet, och "
                  "<b>köpet avser formellt två bostadsrätter</b> som nyttjas som en – en fråga som "
                  "måste redas ut med styrelse och bank före bud.",
 "artillerigatan85": "Den starkaste kombinationen av yta, förening och sol i urvalets mellanskikt: "
                     "fyra riktiga rum på 90 kvm med fungerande öppen spis, 2,75 m takhöjd och en "
                     "stor hörnbalkong som enligt mäklaren har sol från tidig morgon till sen "
                     "kväll, med fönster åt två väderstreck. Brf Artilleriberget 10 äger marken, "
                     "har 2 291 kr/kvm i skuld, 88 % soliditet, 3,72 % räntekänslighet och gjorde "
                     "en extra amortering 2025; stambytet är gjort 2004 och fjärrvärmecentralen "
                     "bytt 2024. Nedre Gärdet ger Ladugårdsgärdet och Djurgården några minuter "
                     "bort. Håller tillbaka: <b>våning 2 av 5</b>, energiklass F, och att en dryg "
                     "tredjedel av föreningens intäkter kommer från lokaler.",
 "valhallavagen172": "<b>En av urvalets lägst belånade föreningar: 1 481 kr/kvm</b> – soliditet 96 %, "
                     "friköpt mark och en avgift på 3 290 kr i månaden – och en bostad som är "
                     "genomgående nyrenoverad i toppskick, med modernt kök med köksö, badrum med "
                     "regndusch och tvättpelare, separat gäst-wc och fiskbensparkett. Balkongen "
                     "ligger i högt, insynsskyddat läge med vy mot grönska, och fasad och balkonger "
                     "är nyrenoverade med renoveringsskulden nedbetald under 2025. Det som höll "
                     "tillbaka den: 65 kvm gör bostaden till en av urvalets minsta och den är "
                     "<b>registrerad som 2 rok</b>, eldstaden är möjlig men inte i bruk, och fem "
                     "stora underhållsposter ligger inom fem år mot ett sparande på 29 kr/kvm. Den "
                     "såldes i september, i övre delen av modellens intervall.",
 "lindvallsgatan2": "Högt läge med hiss, stora fönster, fiskbensparkett och generös takhöjd, en "
                    "stor balkong mot en grönskande innergård med föreningens växthus, och ett "
                    "nyrenoverat badrum med golvvärme – inflyttningsklart, till 4 478 kr i "
                    "månaden för 69 kvm ett stenkast från Hornstull. Brf Härden 109 äger marken "
                    "och har 80,8 % soliditet och en belåningsgrad på 18,7 %. Två saker håller "
                    "tillbaka den. <b>Balkongen ligger i norr</b>, vilket mäklaren skriver ut och "
                    "vilket går rakt emot ert ljuskriterium. Och underlaget är ett år äldre än för "
                    "alla andra: den senaste publicerade årsredovisningen avser 2024, med en "
                    "snittränta på 4,3 % och ett sparande som fallit fyra år i rad till 63 kr/kvm. "
                    "Begär 2025 års redovisning innan bud.",
 "karlbergsvagen78": "Tre rum på 69 kvm med hiss, stor söderbalkong mot innergården och en "
                     "förening med <b>mycket låg belåning – 5,6 % av taxeringsvärdet</b>, 2 530 kr/kvm i "
                     "skuld, positivt resultat efter ett bankbyte som sänkte räntekostnaderna med "
                     "85 tkr, och bastu, hobbyrum och två tvättstugor i källaren. Birkastan är en "
                     "av Vasastans mest efterfrågade adresser. Det som drar ned: bostaden ligger i "
                     "<b>gårdshuset</b> utan fri sikt och utan grönska i fönstren, avgiften har "
                     "stigit 50 % på tre år och höjdes ytterligare 5 % 2026, föreningen relinar "
                     "stammar löpande, och bostaden har separat wc och separat duschrum av äldre "
                     "snitt.",
 "alstromergatan35": "Bostaden hör hemma i toppskiktet och föreningen i botten, och det är "
                     "föreningen som avgör placeringen. Högst upp i huset, plan 5–6 av 6 i etage, "
                     "med takfönster i två riktningar, 378 cm takhöjd som mest, öppet bjälklag, "
                     "synligt murverk, braskamin, sovloft, två renoverade badrum och balkong i "
                     "solläge – till 3 620 kr i månaden. Men Brf Ankaret 23 har "
                     "<b>urvalets näst högsta skuld (14 390 kr/kvm), lägsta soliditet (11 %) och "
                     "näst högsta räntekänslighet (15,51 %)</b> – i båda fallen passerad bara av "
                     "nyproduktionen på Norra Stationsgatan 62B, och till skillnad från den av "
                     "en förening som lånat upp sig i efterhand. Därtill fyra förlustår i rad och avgiftshöjningar "
                     "på 15 % och 12 % två år i rad. Snitträntan på 2,08 % är urvalets lägsta, "
                     "vilket betyder att risken ligger helt på uppsidan. Därtill värms vindsplanet "
                     "med eldrivna element som ni betalar själva, och 26 av 81 kvadratmeter är "
                     "inte mätvärd area.",
 "bellmansgatan19": "En bevarad sekelskiftesvåning på en av Södermalms bästa adresser: "
                    "<b>3,4 meter i takhöjd</b>, fungerande kakelugn från byggnadsåret 1896, "
                    "stuckaturer, höga bröstpaneler och en genomgående planlösning med fönster åt "
                    "två väderstreck, plus en rymlig balkong mot en stor, lummig gård intill "
                    "Van der Nootska palatset. Energiklassen är D med 91 kWh/kvm sedan "
                    "direktverkande el konverterades till vattenburen "
                    "fjärrvärme 2023. Det som drar ned är först ljuset, det svagaste bland de redovisade: "
                    "våning 2 av 3 med fönster mot gata och gård ger God och inte mer. Därtill "
                    "saknar huset hiss – det väger inte i "
                    "rangordningen, men är värt att pröva på visningen – och föreningens sparande är i "
                    "praktiken noll "
                    "(23 kr/kvm) med ett resultat på −423 tkr, trots en avgiftshöjning på 10 % i "
                    "april 2026. Stammarna är renoverade och spolade 2021 men inte utbytta.",
 "tulegatan25": "Urvalets ljusaste bostad räknat på bostaden ensam, och den enda med en egen "
                "terrass i sydvästläge: vindsvåning 4 av 4 med hiss ända upp, fönster åt två "
                "väderstreck, takfönster och fungerande öppen spis. Bostaden i sig behöver "
                "ingenting. Den faller på tre saker som inte går att bygga bort. Utblicken är "
                "Vasastans tak – grönskan finns på den fina innergården, men den syns inte från "
                "våning 4. Föreningen har urvalets tredje högsta skuld per kvadratmeter (8 421 kr) "
                "och en hög avgift per kvadratmeter, och hela lånestocken på 15,9 Mkr sätts om "
                "under 2026 samtidigt som fasaden mot gatan ska handlas upp. Och 63 kvm ger ett "
                "enda sovrum utan möjlighet till ombyggnad.",
 "atlasgatan20": "Urvalets mest utpräglade konflikt mellan nuläge och framtid. I dag har "
                 "föreningen <b>urvalets lägsta avgift (422 kr/kvm och år, 2 432 kr i månaden för "
                 "77 kvm) och en av dess lägsta skulder (1 685 kr/kvm)</b>, 91 % soliditet, 2,17 Mkr i "
                 "kassan och samtliga fönster renoverade 2024–2025. Bostaden är smakfullt "
                 "renoverad med öppen spis, fiskbensparkett och hiss, 150 meter från "
                 "S:t Eriksplan. Men föreningen anger själv att ett <b>stam- och reliningprojekt "
                 "startar kvartal ett 2027 och ökar lånen med 6–10 Mkr</b> – och att arbetet "
                 "börjar med just det här huset, med badrumstak som tas ned i varje lägenhet och "
                 "vatten och avlopp periodvis avstängt. Lägg därtill en tredje avgiftshöjning om "
                 "8 % från 2027, att 62 % av intäkterna kommer från lokaler, energiklass F, "
                 "våning 2 av 5 och att balkongen bara är fransk.",
 "mjolnarvagen26": "<b>Utsikt och ljus i toppskiktet, och en söderterrass.</b> Vindsvåning högst upp i "
                   "frontläge med tre fönster i fil mot Saltsjön och Djurgården och ett tornrum med "
                   "fönster åt flera håll – ljus från det öppnaste landskapet i urvalet. Eldstad "
                   "saknas, och det kostar placeringar; terrassen väger upp en del "
                   "av det, men inte allt. Priset är omstritt: kvarterets jämförelser bär betydligt "
                   "mindre än utgångspriset, medan utgångspriset läst genom kvarterets egna budutfall "
                   "hamnar mycket högre, och det är ett skäl att inte bjuda över maxbudet snarare än "
                   "att placera bostaden lågt. Föreningen har sju medlemmar, 227 tkr i kassa och 7 856 "
                   "kr/kvm i skuld, men det tunga underhållet är gjort, och betyget är Medel.",
 "ostgotagatan19": "En ovanligt genomarbetad bostad i ett svårt läge. Helrenoverad 2020 med "
                   "3,2 meter i takhöjd, stuckatur, brädgolv, spegeldörrar, två kakelugnar varav "
                   "en fullt fungerande, ett för huset ovanligt stort badrum med golvvärme, "
                   "balkong med morgonsol och ett stambyte som redan är gjort i just den här "
                   "lägenheten. Föreningen går åt rätt håll med ett sparande på 418 kr/kvm och "
                   "+350 tkr i resultat. Men tre saker väger tungt åt andra hållet: "
                   "<b>våning 1 av 3 utan hiss</b>, <b>urvalets högsta årsavgift per "
                   "kvadratmeter i föreningen (1 004 kr)</b> och <b>urvalets sämsta energiklass (G, 195 kWh/kvm)</b> i en "
                   "grönklassad fastighet där fönsterarbeten är dyrare än normalt.",
 "danderydsgatan28b": "En stilfull sekelskiftesbostad med egen uteplats mot en grönskande, ostörd "
                      "innergård – ovanligt på Östermalm – med öppen spis, välbevarade "
                      "originalstuckaturer, fönster i två väderstreck och hiss, till 3 555 kr i "
                      "månaden. Föreningen har omförhandlat 28 Mkr i lån till 2,38–2,83 % med "
                      "spridning över ett, tre och fyra år, och lokalintäkterna ökar under 2026. "
                      "Faller ändå långt ned: <b>våning 0,5 av 4</b> är det lägsta läget i urvalet, "
                      "bostaden ger två rum på 62 kvm, föreningen har 8 852 kr/kvm i skuld och fyra "
                      "förlustår i rad, och mäklarens underlag saknar både rumsbeskrivning och "
                      "uppgift om underhåll.",
 "dobelnsgatan87": "Objektet för den som vill bygga sitt hem själv: 89 kvm bevarad "
                   "sekelskiftesvåning från 1904 med generös takhöjd, brädgolv, speglade "
                   "pardörrar, djupa fönsternischer, rikt dekorerade taklister och en egen "
                   "stenlagd uteplats mot gårdens grönska i sydvästläge. Föreningen har "
                   "<b>en av urvalets lägsta skulder (1 697 kr/kvm)</b>, 87 % soliditet och 99,6 % av "
                   "intäkterna från medlemmarna – ingen lokalexponering alls – plus råvindar som "
                   "ett orealiserat värde. Men bostaden ligger <b>en halvtrappa upp i ett "
                   "femvåningshus utan hiss</b>, vilket är det sämsta ljusläget i urvalet "
                   "tillsammans med Danderydsgatan 28B, kök och duschrum är av äldre standard och "
                   "renoveringen kostar 0,6–1,1 Mkr vid sidan av budet, och föreningens sparande "
                   "är noll.",
 "riddargatan54": "Kvaliteterna är verkliga: <b>energiklass C, 74 kWh/kvm primärenergital mot "
                  "ett nybyggnadskrav på 75</b>, "
                  "en stor sydvästbalkong med gott om soltimmar, högresta fönster i en "
                  "genomgående planlösning, kakelugn och stuckatur, och ett ovanligt ostört läge "
                  "på en enkelriktad gata med ett kontorshus mitt emot, ett kvarter från "
                  "Strandvägen. Nedre Östermalm är också urvalets dyraste delmarknad, och "
                  "modellen landar därför högt — betydligt högre än utgångspriset. Det som "
                  "sänker objektet är att huset "
                  "<b>saknar hiss</b>, att 76 kvm bara ger två rum och kök — 71 kvm enligt "
                  "föreningens eget register — och att föreningen är en av urvalets tre minsta, "
                  "med tolv lägenheter, hämtar <b>bara 37,5 % av intäkterna från årsavgifter</b>, sparar "
                  "minus 27 kr/kvm och själv lägger fasad, fönster, el och ventilation inom "
                  "samma decennium.",
 # --- departed from the saved list. Not printed: a property outside the list is
 # not ranked. The reasoning is kept as the rest of its evidence is, and would
 # have to be read again against the current ranking if it came back.
 "bastugatan55": "Urvalets bredaste utblick — fönster i tre väderstreck, egen takterrass, braskamin, "
                 "Riddarfjärden och Skinnarviksberget rakt utanför — och utmärkt ljus i en vindsvåning "
                 "högst upp. Den har samma poäng som Eknäsvägen 8B och står efter den för att föreningen "
                 "väger Svag mot Medel. Den står inte i den sparade listan, och skälet är priset "
                 "och inte bostaden: utgångspriset ligger långt över vad jämförelseobjekten bär.",
 "folkungagatan118": "Översta våningen i hörnläge, egen balkong, fungerande öppen spis och gröna takåsar mot"
                     " Vita bergen, i en förening med betyget Stark. Ljuset är Mycket god och inte Utmärkt –"
                     " väderstrecken redovisades aldrig – och energiklass F i ett hus från 1937 höll "
                     "tillbaka den. Modellen träffade affären på två tiondels procent.",
 "robertalmstromsgatan10": "Nyproducerad vindsvåning högst upp med panoramafönster, takkupor "
                           "åt flera håll och sydvästterrass — men utblicken är takåsar och "
                           "inte grönska, och 54 kvm boarea är urvalets minsta. Gick 13 % "
                           "över modellen.",
 "johannesplan1": "3,5 meters takhöjd, två högresta fönster och söderbalkong över takåsar och "
                  "kyrktorn. Johannes kyrkogårdspark ligger intill, men det är en park i city "
                  "och inte den naturutblick ni bett om. Affären slutade 26 % över modellen — "
                  "urvalets största miss, och en påminnelse om vad en adress mitt i staden kan "
                  "dra i en budgivning.",
 "hantverkargatan81": "Sekelskiftestrea på 84 kvm med burspråk och söderbalkong, men balkongen "
                      "vetter mot en hårdgjord gård utan grönska, och våningen är inte den "
                      "översta. Såldes strax under modellens intervall.",
 "atlasgatan11": "Våning 2 av 5 mot sluten gård ger måttligt ljus, vilket är kravlistans "
                 "tyngsta post. Balkongen i söderläge mot en grönskande innergård och "
                 "Vasaparken runt hörnet talar för. Till salu men inte i den sparade listan — "
                 "utgångspriset ligger under modellens intervall.",
 "torstenssonsgatan8": "Gatuplan faller på ljuskravet, och det går inte att renovera bort. "
                       "Emot det står 1800-talstakhöjd, stora fönster åt två håll och ett "
                       "beviljat bygglov för egen uteplats mot en kullerstensgård med ett "
                       "stort träd — den enda bostaden i urvalet som kan skaffa sig en "
                       "uteplats den inte har.",
 "nybrogatan73a": "Våning 1 med fönster åt endast ett väderstreck och utsikt över en "
                  "stadsgård. Läget är Östermalm och bostaden välhållen, men den svarar inte "
                  "mot vare sig ljus- eller utblickskravet. Såldes 8 % över modellen.",
 "narkesgatan2": "Rätt kvarter — SoFo vid Nytorget — men underlaget räcker inte till en "
                 "bedömning. Annonsen var en kommande-publicering utan våningsplan, utan "
                 "energideklaration och utan rumsbeskrivning, och den är borttagen. "
                 "Prisbedömningen står, ljusbedömningen gör det inte.",
 "frejgatan37": "Utgår på formell grund: fastigheten är upplåten med tomträtt, precis som "
                "Katarinabangatan 33. Det är synd, för på ytan är det urvalets mest lockande "
                "bostad — 104 kvm etage, 5 meters takhöjd, takfönster och en balkong i höjd "
                "med trädkronorna i Vanadislunden.",
 "katarinabangata33": "Utgår på formell grund: fastigheten är upplåten med tomträtt och "
                      "avgäldsperioden löper ut 2028. Dessutom högt kr/kvm, tre olika areauppgifter "
                      "i underlaget och ett rum helt utan fönster som räknas som boyta – raka "
                      "motsatsen till ert ljuskrav.",
}
BY_SLUG = {o["slug"]: o for o in OBJECTS}
RANK_OBJECTS = [BY_SLUG[s_] for s_ in RANK_ALL]


def anchor(s_):
    """The name of the place in the PDF where this property's section begins.

    One function rather than the string written at both ends, because a link
    to a name nobody bookmarked is not a dead link in ReportLab -- it is an
    exception when the document is saved.
    """
    return "bostad-" + s_


# The report describes the list as it stands and never how it moved: no
# "nya sedan förra versionen", no "fallit ur". That history belongs in git and
# in the build's terminal output, not in a document the buyer reads
# (uppdragsgivarens beslut 2026-09-25).

# The date the saved list on Booli was read. lista.json is a dated
# transcription of exactly the reading the report rests on, so the date is read
# from it and never written by hand: a handwritten date could stand there when
# the list was re-read, and the report would describe a different reading from
# the one the guard checked.
LIST_DATE = SAVED_LIST["last"]
LIST_DATE_TEXT = _date_text(LIST_DATE)[len("den "):]


def _name_list_of(objects, empty="–"):
    """The names in a list, with the Swedish "och" before the last.

    The same shape as _name_list, but defined up here because the summary
    needs it long before that.
    """
    n = [o["name"] for o in objects]
    if not n:
        return empty
    if len(n) == 1:
        return n[0]
    return ", ".join(n[:-1]) + " och " + n[-1]


NO_PRICE_SHARE = _without_price_share()


def outdoor_text(slug):
    """'Stor terrass (vasterterrass om cirka 25 kvm ...)' -- the grade and what it rests on."""
    grade, _kvm, note, _booli = FACTS.OUTDOOR_SPACE[slug]
    return "%s (%s)" % (grade, note) if note else grade


def fireplace_text(slug):
    grade, note, _booli = FACTS.FIREPLACE[slug]
    return "%s (%s)" % (grade, note) if note else grade


# The association's grade per property, with the strengths and weaknesses it
# rests on -- the ranking reads only the grade, the tables print the rest.
GRADES = {s_: association.grade(s_) for s_ in RANK_ALL}


def grade_text(slug):
    """'Medel 5,4': the grade with its score, the grade alone for Okänd."""
    b = GRADES[slug]
    return b["betyg"] if b["poang"] is None else "%s %s" % (b["betyg"], num(b["poang"], 1))


def forecast_text(slug):
    """What a grade resting on a forecast rests on, said beside it.

    A cost calculation or an economic plan is the board's forecast before
    there are accounts: the debt is planned, the fee is calculated and the
    interest assumed. The grade is computed on them as on a set of accounts,
    and the reader is told so, the same way an unread association is.
    """
    return {"kostnadskalkyl": "prognos ur kostnadskalkylen",
            "ekonomisk_plan": "prognos ur den ekonomiska planen"}[GRADES[slug]["kalla"]]

# Uterum and fireplace are read by hand and not taken from Booli's list of
# fittings; see facts.OUTDOOR_SPACE for why. Where the two disagree without the entry
# saying why, the guard says so -- over the whole ranking: a grade below the cut
# is one the next list change can lift into the report.
for _s, _what, _grade in rank_check.amenity_contradictions(
        FACTS.OUTDOOR_SPACE, FACTS.FIREPLACE, {s_: VL.SUBJECTS[s_].get("amenities") for s_ in RANK_ALL}):
    GUARD_WARNINGS.append(prebuild_check.MESSAGES["fittings_contradiction"]
                          % (BY_SLUG[_s]["name"], _what, _grade, _what.upper()))


def _name_list(objects):
    """The names in a list, with the Swedish "och" before the last."""
    n = [o["name"] for o in objects]
    if not n:
        return "inget objekt"
    if len(n) == 1:
        return n[0]
    return ", ".join(n[:-1]) + " och " + n[-1]

# ================================================================ DOKUMENT



# The ranking row in the first section. The band under each property's pictures
# repeated it column for column until 2026-09-24; it now has two rows of its
# own (verdict_band), the grades in this table's order and the price in its
# three layers. The table keeps one price column, the justified value: it is
# what the property is worth to you, which is what a ranking of your own
# criteria is read beside. It prints the middle figure and not the
# range, as the house analysis does: one number per row reads down the
# column, and the range stands under each property's pictures.
#
# The viewings stand next to the name (uppdragsgivarens beslut 2026-10-16):
# since the run has no end date, the table is also the calendar, and a flat
# with no date yet says so rather than leaving the cell blank.
#
# Two tables since 2026-11-18, the flats with a planned viewing and those
# without (PRINT_ORDER), and no "#" column: see PRINT_ORDER. In the second the
# Visning column is Intresse instead (beslut 2026-11-30, interest_cell).
RANK_COLUMNS = ["Objekt", "Visning", "Motiverat mittvärde, Mkr",
                "Ljus", "Natur", "Uterum", "Eldstad", "Förening", "Område"]
RANK_WIDTHS = [0.205, 0.125, 0.090, 0.090, 0.090, 0.100, 0.095, 0.105, 0.080]


def request_mark(s_):
    """'Tillagd på begäran', '... – inte på Booli', or '' for a flat in the run by its viewing."""
    if s_ not in ON_REQUEST:
        return ""
    return "Tillagd på begäran" + ("" if showings.on_booli(BY_SLUG[s_]) else " – inte på Booli")


def rank_row(s_):
    """The property's row in the ranking table: the name and viewings (or interest) as markup, the rest as text."""
    o = BY_SLUG[s_]
    _name = "<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>" % (
        o["name"], o["district"].split(",")[0])
    if request_mark(s_):
        _name += "<br/><font size=7 color='#5A6560'><i>%s</i></font>" % request_mark(s_)
    _name += by_appointment_line(s_)
    # The second table has no viewings to show and says instead whether the
    # client has told the agent (interest_cell); its header follows suit.
    return [_name,
            _viewing_cell(s_) if s_ in WITH_VIEWING else interest_cell(s_),
            mkr(o["v_med"]), o["light_rating"], _GREEN_RATING[s_],
            FACTS.OUTDOOR_SPACE[s_][0], FACTS.FIREPLACE[s_][0], grade_text(s_),
            NEIGHBOURHOOD[s_]["betyg"]]


def market_turn_text():
    """The early warning, or '' (method_figures.market_drift(), uppdragsgivarnas beslut 2026-12-05).

    Said only when the latest month's sales went on average further under the
    model than DRIFT_THRESHOLD: a market that is turning shows there first,
    because the price index measures the fall only as the sales come in. On a
    steady market nothing is printed -- the figures are in method_figures.py.
    """
    t = _DRIFT["turned"]
    if not t:
        return ""
    month, n, bias = t
    y, m = month.split("-")
    return (" <b>Marknaden kan ha vänt.</b> De %s försäljningarna i %s %s gick i snitt %s %% under "
            "vad modellen hade sagt om dem utifrån försäljningarna före dem. Prisnivån mäts bara "
            "allteftersom affärerna kommer in, så en vändning hinner den inte ifatt direkt: "
            "prisbilderna kan ligga för högt, och maxbuden med dem."
            % (num(n), _MONTHS[int(m) - 1], y, num(-100 * bias, 1)))


def summary_and_ranking(A):
    """The first section, printed as "Kort svar": the ranking and what it rests on.

    The dating and the guard's verdict open it. They stood on the cover until
    the cover was dropped (2026-10-16), and a build made past the guard has to
    say so where the reader starts, not on a page nobody turns to.
    """
    section_start(A, "Kort svar", "kort-svar", first=True)
    _guard = ""
    if GUARD_WARNINGS:
        _guard += " " + ". ".join(v[0].upper() + v[1:] for v in GUARD_WARNINGS) + "."
    if GUARD_OVERRIDDEN:
        _guard += (" <b>Rapporten är byggd trots att underlagskontrollen sa ifrån:</b> "
                   + "; ".join(GUARD_STOPS) + ". Bygget kördes med --override-guard, alltså "
                   "som ett medvetet undantag. Åtgärda innan siffrorna används skarpt.")
    A(P(COVER_DATE_TEXT + _guard + market_turn_text(), "pS"))
    _extra = BY_REQUEST
    _off_booli = [o for o in _extra if o in OFF_BOOLI]
    _asked = [s_ for s_ in RANK_ALL if s_ in ON_REQUEST]
    _sold_listed = [o for o in SOLD_IN_RUN if o["slug"] in IN_LIST]
    A(P("<b>%s bostäder står i den sparade listan på Booli</b> den %s, och <b>%s av dem har "
        "visning från %s eller har inte visats</b>, med eller utan planerad visning.%s <b>%s klarar "
        "urvalet</b> — föreningen äger marken och har betyget Medel eller bättre — och "
        "redovisas här%s: först de med en planerad visning, sedan de utan, var grupp för sig "
        "i rangordning. De övriga står sist i rapporten med skälet, liksom "
        "de som är sålda eller vars annons är borttagen."
        % (spell(len(booli_list.listed(SAVED_LIST, ACTIVE + FACTS.NOT_ANALYSED))).capitalize(),
           LIST_DATE_TEXT,
           spell(len(BY_LIST) + len(_sold_listed)), START_TEXT,
           ((" Därtill har ni bett om ytterligare en bostad, som analyseras oavsett visning "
             "och plats i listan%s." % (" och inte finns på Booli" if _off_booli else ""))
            if len(_extra) == 1 else
            (" Därtill har ni bett om ytterligare %s bostäder, som analyseras oavsett visning "
             "och plats i listan%s." % (spell(len(_extra)),
                                        "; %s av dem finns inte på Booli"
                                        % ("en" if len(_off_booli) == 1 else spell(len(_off_booli)))
                                        if _off_booli else ""))
            if _extra else ""),
           spell(len(RANK_ALL) - len(_asked)).capitalize(),
           (", tillsammans med %s på er begäran, som redovisas oavsett föreningens betyg"
            % ("den" if len(_asked) == 1 else "de %s" % spell(len(_asked)))) if _asked else ""),
        "lead"))
    # Since 2026-12-02 the flat's own renovation is no term in the justified
    # value (valuation.justified_value); the sentence that named the flats
    # carrying one went with it.
    A(P("I en bostadsrätt äger man ytskiktet och inåt, så de tunga posterna sitter i "
        "föreningen: tak, stammar, fasad och grund. Det är därför föreningens ekonomi och "
        "underhållsplan som bär den största risken i den här rapporten, inte bostadens skick. "
        "Renoveringsbehoven står i varje bostads avsnitt men dras inte från det motiverade "
        "värdet: renoveringar är inget hinder för er."))
    # Generated and not handwritten (2026-10-11): the selected set changes with
    # every run, and a sentence naming properties by hand names the wrong ones
    # a week later.
    _grades = {}
    for s_ in RANK_ALL:
        _grades.setdefault(association.grade(s_)["betyg"], []).append(BY_SLUG[s_])
    A(P("<b>Föreningarna skiljer mer än bostäderna.</b> %s Skulden och de stambyten som ligger "
        "framför föreningarna prissätts av föreningsavdraget; lånens villkor och det som inte "
        "är nedskrivet gör det inte, och de vägs i stället i föreningens betyg och i "
        "rangordningen. Betyget och vad det vilar på står i varje bostads avsnitt. %s saknar "
        "dessutom utgångspris helt."
        # Every grade and not only the passing ones: a flat on request is
        # printed whatever its association's grade.
        % (" ".join("Betyget %s har %s." % (g, _name_list(_grades[g]))
                    for g in association.GRADES if g in _grades),
           NO_PRICE_SHARE.capitalize())))
    A(P("<b>Marknaden betalar inte för höjd, men för ljuset.</b> "
        "Medianpriset per kvadratmeter är i praktiken platt från plan två och uppåt i "
        + num(_V["n_tot"]) + " undersökta försäljningar, och det enda som syns är ett avdrag på "
        + num(abs(100 * _V["niva"][0]), 1) + " % för gatuplan och "
        + num(abs(100 * _V["niva"][1]), 1) + " % för första våningen, mot plan två och uppåt i "
        "samma kvarter. De sålda bostäderna säger ändå något annat om just det ni letar efter: "
        + _bright_sentence() + ". Ni konkurrerar alltså med en budgivarskara som jagar samma "
        "egenskap. Prisbilden tar in en del av det genom utgångspriset, som mäklaren satt med "
        "bostaden framför sig, men inte genom ett påslag för höjd — det finns ingen våningsterm, "
        "varken i värderingen eller i maxbudet. Ljuset väger dessutom i rangordningen, och "
        "våningen bara så långt den friar utsikten."))
    A(Spacer(1, 2 * mm))

    # The columns after the price are the ranking's five criteria, one column
    # each, so that the table shows everything the order is computed from.
    # One table per part of PRINT_ORDER, under its own heading; an empty part
    # is left out rather than printed as a heading over nothing.
    # Same widths in both, so the two tables line up as one.
    for _title, _part, _second in (("Med planerad visning", WITH_VIEWING, "Visning"),
                                   ("Utan planerad visning", WITHOUT_VIEWING, "Intresse")):
        if not _part:
            continue
        # keepWithNext: a heading left at the foot of a page with its table
        # on the next reads as an empty part.
        A(Paragraph(_title, ParagraphStyle("parthead", parent=S["h3"], keepWithNext=1)))
        _r = [[RANK_COLUMNS[0], _second] + RANK_COLUMNS[2:]]
        for s_ in _part:
            _row = rank_row(s_)
            _row[0] = Paragraph(_row[0], S["cell"])
            # One viewing per line, at the table's own 7 pt: the cell has to be
            # markup for the line breaks, and a Paragraph keeps its style's size.
            _row[1] = Paragraph(_row[1], ParagraphStyle(
                "visning", parent=S["cell"], fontSize=7.0, leading=7.0 * tables.LEADING))
            _r.append(_row)
        A(table(_r, [W * w for w in RANK_WIDTHS],
                align={2: "RIGHT"}, fontsize=7.0,
                links={i: anchor(s_) for i, s_ in enumerate(_part)}))
        A(Spacer(1, 3 * mm))
    A(Paragraph("Motiverat mittvärde är det förväntade slutpriset, där bara hälften av det som "
                "ligger över jämförelserna räknas, minus föreningsavdraget — vad bostaden är "
                "värd för er, inte vad marknaden "
                "betalar. Bedömt slutpris, motiverat värde och maxbud står under varje bostads "
                "bilder. Förening är föreningens betyg, rangordningens mått på den risk i "
                "föreningens ekonomi som föreningsavdraget inte bär — skuld, underhåll, "
                "räntechock och aviserade höjningar. Område är områdets framtid: beslutad "
                "tunnelbana, hur inkomst och utbildning utvecklas mot resten av länet och "
                "planerat byggande i närheten. Det påverkar bara ordningen, aldrig priset, "
                "eftersom det marknaden redan vet om området står i slutpriserna. Mot de %s "
                "sålda objekten träffar modellen i snitt inom %s %%."
                % (spell(_B["n"]), num(_B["medelfel"], 1)), S["fot"]))
    # The client's assumptions behind the monthly cost in each band (beslut
    # 2026-12-02), from the constants so that the text cannot drift from them.
    A(Spacer(1, 1.5 * mm))
    A(Paragraph("På maxbudets rad står den lägsta månadskostnaden om ni köper för maxbudet, vid "
                "fast pris för priset: avgiften, räntan efter ränteavdrag och amorteringen där "
                "banken kräver den. Den räknas med <b>en kontantinsats på %s Mkr</b> och <b>en "
                "bolåneränta på %s %%</b>. Ränteavdraget är %s %% av räntan upp till %s om året "
                "för var och en av er och %s %% därutöver, och amorteringen %s. En aviserad "
                "avgiftshöjning som inte ligger i annonsens avgift är inräknad. Drift, el och "
                "försäkring ingår inte. Där maxbudet kostar mer än <b>%s i månaden</b> står i en "
                "egen ruta det högsta pris som ryms inom det. Rutan är en gräns för vad ni vill "
                "betala i månaden, inte en värdering, och maxbudet står kvar bredvid."
                % (num(CASH / 1e6, 1), num(100 * INTEREST, 1), num(100 * TAX_RELIEF),
                   kr(TAX_RELIEF_CAP), num(100 * TAX_RELIEF_ABOVE),
                   " eller ".join("%s %% av lånet om året över %s %% belåning"
                                  % (num(100 * pct), num(100 * limit))
                                  for limit, pct in AMORTISATION),
                   kr(MONTHLY_CAP)),
                S["fot"]))
    A(Spacer(1, 4 * mm))

    A(P("Rangordningen räknas fram ur er egen kravlista. Tyngst väger mycket naturligt ljus, "
        "helst genom fönster mot något öppet – vatten, park, fält eller takåsar – och därefter "
        "natur i utsikten, föreningens betyg, alltså den risk i föreningens ekonomi som priset "
        "inte bär, balkong eller terrass, områdets framtid och en eldstad: %s. "
        "Renoveringsbehov räknas inte emot "
        "en bostad." % STEP_TEXT, "h3"))
    # In the tables' order and unnumbered, as the tables are (see PRINT_ORDER).
    for s_ in PRINT_ORDER:
        o = BY_SLUG[s_]
        # The whole entry links to the property's own section, as the row in
        # the table above does. No colour and no underline: the report is read
        # on paper as often as on a screen, and a tinted list would say "web
        # page" on both.
        A(Paragraph('<a href="#%s"><b>%s, %s</b> — %s</a>'
                    % (anchor(s_), o["name"], o["district"].split(",")[0], RANK_REASONS[s_]),
                    S["li"], bulletText="▪"))


def verdict_band(o):
    """The dark band under each property's pictures: the grades, then the prices.

    What the section exists to produce, directly under the pictures and above
    the facts it is drawn from -- the same place the house report puts its own.
    It used to close the section, which meant the reader met the price reasoning
    before the price and had to read the section twice.

    Two rows since 2026-09-24. The first is the ranking's five criteria, in the
    order of the ranking table. The second is the price in its three
    layers with the asking price first, read left to right as the house
    report's is: what the seller asks, what the market will probably pay, what
    the property is worth to us, and what we bid up to.

    The maximum bid is the upper bound of the justified value beside it, to the
    krona, and it is printed anyway: the reader bidding needs one number, not a
    range, and the cell says where it comes from. Task.md step 6 used to forbid
    exactly this when the ceiling was J_high -- the same number under two
    headings -- and it was the client's call to print it; the rule now is that
    the bid cell names its source, so that the two cannot be read as two
    answers.
    """
    s_ = o["slug"]
    mv = o["mv"]
    small = "<br/><font size=6.5 color='#C9D6CF'>%s</font>"
    # A fifth price cell only where the maximum bid costs more than the cap a
    # month (beslut 2026-12-06); elsewhere the row keeps its four.
    # The bid cell keeps its quarter of the band either way -- it holds the bid
    # and the monthly cost side by side, and a fifth of the band wraps the cost
    # -- so the fifth cell's room comes from the price cells, whose text wraps
    # more gracefully.
    price_widths = ([0.25] * 4 if o["takpris"] is None
                    else [0.15, 0.195, 0.195, 0.25, 0.21])

    def cells(pairs):
        return [Paragraph("<font size=6.5 color='#C9D6CF'>%s</font><br/>"
                          "<font color='#FFFFFF'>%s</font>" % (label.upper(), value), S["cell"])
                for label, value in pairs]

    grades = cells([("Ljus", o["light_rating"]), ("Natur", _GREEN_RATING[s_]),
                    ("Uterum", FACTS.OUTDOOR_SPACE[s_][0]), ("Eldstad", FACTS.FIREPLACE[s_][0]),
                    ("Förening", grade_text(s_)
                     + (small % forecast_text(s_) if GRADES[s_]["prognos"] else "")),
                    ("Område", NEIGHBOURHOOD[s_]["betyg"])])

    def bid_cell(label, value, note):
        """The last price cell: the figure, and on its line, right-aligned, the monthly cost at it.

        A cell of its own because a Paragraph cannot align half a line; the
        figure and the cost, each under its label, share two lines in a
        two-column table without padding.
        """
        m = o["manad"]
        inner_w = W * price_widths[3] - 8   # the cell less its padding (row() below)
        head = "<font size=6.5 color='#C9D6CF'>%s</font>"
        line = Table([[Paragraph(head % label.upper(), S["cell"]),
                       Paragraph(head % "KOSTNAD/MÅN", S["cell_r"])],
                      [Paragraph("<font color='#FFFFFF'>%s</font>" % value, S["cell"]),
                       Paragraph("<font color='#FFFFFF'><b>%s</b></font>"
                                 "<font size=6.5 color='#C9D6CF'> kr/mån</font>"
                                 % num(round(m["total"], -2)), S["cell_r"])]],
                     colWidths=[inner_w * 0.45, inner_w * 0.55])
        line.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                                  ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                  ("TOPPADDING", (0, 0), (-1, -1), 0),
                                  ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                                  ("VALIGN", (0, 0), (-1, -1), "BOTTOM")]))
        # What the cost holds is told once, in Kort svar; the cell names only
        # the amortisation, the one part that differs between flats.
        if m["amort_pct"]:
            note += " · amortering %s %%" % num(100 * m["amort_pct"])
        if o["hojning"]:
            note += " · avgiften +%s %% aviserad" % num(o["hojning"])
        return [line,
                Paragraph("<font size=6.5 color='#C9D6CF'>%s</font>" % note, S["cell"])]

    v_notes = []
    if mv["d_premie_hog"] or mv["d_premie_med"]:
        v_notes.append("halva premien över jämförelserna")
    if not mv["forening"]["last"]:
        v_notes.append("föreningen ej läst")
    if o.get("fast_pris"):
        # No bid to place: the cell tests the fixed price against the value.
        gap = o["asking_price"] - o["v_hog"]
        last = bid_cell("Fast pris mot värdet",
                        "<b>%s Mkr över</b>" % mkr(gap) if gap > 0 else "<b>Inom värdet</b>",
                        "mot motiverat värdes övre gräns · ingen budgivning")
    else:
        # Says where the figure comes from (valuation.max_bid), so that it is
        # not read as a third answer beside the two intervals.
        source = ("motiverat värde" if o["v_hog"] > o["pris_hog"] else "bedömt slutpris")
        last = bid_cell("Maxbud", "<b>%s Mkr</b>" % mkr(o["maxbud"]),
                        "= övre gränsen för %s, den högre av de två" % source)
    prices = cells([
        # The seller's own figure, to the krona: it is not a model amount.
        ("Fast pris" if o.get("fast_pris") else "Utgångspris",
         kr(o["asking_price"]) if o["asking_price"] else "Ej angivet"),
        ("Bedömt andrahandsvärde" if o.get("fast_pris") else "Bedömt slutpris",
         "%s–%s Mkr" % (mkr(o["pris_lag"]), mkr(o["pris_hog"]))
         + small % ("förväntat %s Mkr" % mkr(o["pris_med"])
                    + ("" if o["meta"]["utg"]["used"] else " · bara jämförelser"))),
        ("Motiverat värde", "%s–%s Mkr" % (mkr(o["v_lag"]), mkr(o["v_hog"]))
         + small % " · ".join(["mittvärde %s Mkr" % mkr(o["v_med"])] + v_notes))]) + [last]
    if o["takpris"] is not None:
        # Said only where the cap leaves the bid below the lower bound of the
        # expected final price: the flat is then out of reach in practice.
        # Elsewhere the figure stands alone (client's call 2026-12-06). It is a
        # cost limit, not a valuation, so it says nothing about what the flat
        # is worth.
        tp = o["takpris"]
        if not tp:
            value = "<b>Inget pris</b>" + small % "avgiften ensam är över gränsen"
        else:
            value = "<b>%s Mkr</b>" % mkr(tp)
            if tp < o["pris_lag"]:
                value += small % "under bedömt slutpris"
        prices += cells([("Inom %s/mån" % kr(MONTHLY_CAP), value)])

    def row(cs, widths=None):
        t = Table([cs], colWidths=[W * w for w in widths] if widths
                  else [W / len(cs)] * len(cs))
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), DARK),
            ("LINEAFTER", (0, 0), (-2, -1), 0.7, ACCENT),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        return t

    band = Table([[row(grades)], [row(prices, price_widths)]], colWidths=[W])
    band.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, ACCENT),
    ]))
    return band


def property_sections(A):
    """One section per ranked flat, in the tables' order (PRINT_ORDER)."""
    def object_section(o):
        out = []
        section_start(out.append, "%s — %s" % (o["name"], o["district"].split(",")[0]),
                      anchor(o["slug"]))

        flag = ""
        # Why the flat is here when it is not here by its viewing, and the one
        # warning the selection used to give by leaving it out: an association
        # nobody has read is not one to bid into.
        if request_mark(o["slug"]):
            flag += "<font color='#5A6560'><b>%s.</b></font><br/>" % request_mark(o["slug"])
            if association.grade(o["slug"])["betyg"] == "Okänd":
                flag += ("<font color='#9B2C2C'><b>Föreningens ekonomi är inte läst – lägg inget "
                         "bud innan årsredovisningen är läst.</b></font><br/>")
        nxt = _viewing_text(o["slug"], first=True)
        out.append(Paragraph("%s<b>%s</b> &nbsp;·&nbsp; %s &nbsp;·&nbsp; Mäklare: %s &nbsp;·&nbsp; %s%s" %
                             (flag, o["heading"], o["association"], o["agent"],
                              "Nästa visning: %s" % nxt if nxt
                              else _no_viewing_text(o["slug"]),
                              " &nbsp;·&nbsp; <i>%s</i>" % no_interest_mark(o["slug"])
                              if no_interest_mark(o["slug"]) else ""), S["pS"]))
        out.append(Spacer(1, 2.5 * mm))
        out.append(image_row(o["slug"], CAPTIONS[o["slug"]]))
        out.append(Spacer(1, 1.5 * mm))
        out.append(Paragraph(listing_links(o["url_booli"], o["agent"], o["url_agency"]), S["fot"]))
        out.append(Spacer(1, 3.5 * mm))

        out.append(verdict_band(o))
        out.append(Spacer(1, 4 * mm))

        # fact block in two columns
        v = [["Pris per kvm boarea", (num(o["kvm_pris"]) + " kr") if o["kvm_pris"] else "–"],
             ["Boarea / biarea", "%s kvm%s" % (num(o["living_area"]),
                                               (" + %s kvm" % num(o["secondary_area"])) if o["secondary_area"] else "")],
             ["Rum", o["rooms"] + " rum och kök"],
             ["Månadsavgift", "%s (%s kr/kvm/år)%s" % (kr(o["fee"]), num(o["avgift_kvm_ar"]),
                                                       o.get("fee_note", ""))],
             ["Driftkostnad", kr(o["running_costs"]) + ("/mån" if o["running_costs"] else " (ej redovisad)")],
             ["Våning", o["floor"]],
             ["Hiss", o["lift"]],
             ["Ljusinsläpp", "%s – %s" % (o["light_rating"], o["light_short"])],
             ["Uterum", outdoor_text(o["slug"])],
             ["Eldstad", fireplace_text(o["slug"])]]
        h = [["Byggår", o["build_year"]],
             ["Energiprestanda", o["energy"]],
             ["Förening", o["association"]],
             ["Org.nr", o["org_number"]],
             ["Markupplåtelse", o["land"]],
             ["Föreningens storlek", o["association_size"]],
             ["Annons (byrå)", o["agent"]],
             ["Underlagets årtal", o["accounts_year"]],
             ["Natur i utsikten", _GREEN_RATING[o["slug"]]],
             ["Föreningens betyg", grade_text(o["slug"])],
             ["Områdets framtid", NEIGHBOURHOOD[o["slug"]]["betyg"]]]

        def mini_table(rows, width):
            data = [[Paragraph("<b>%s</b>" % a, S["cell"]), Paragraph(b_, S["cell"])] for a, b_ in rows]
            t = Table(data, colWidths=[width * 0.42, width * 0.58])
            t.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 2.6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, RULE),
                ("BOX", (0, 0), (-1, -1), 0.6, RULE),
                ("BACKGROUND", (0, 0), (0, -1), LIGHT2),
            ]))
            return t

        col_width = (W - 4 * mm) / 2
        wrap = Table([[mini_table(v, col_width), mini_table(h, col_width)]],
                     colWidths=[col_width, col_width])
        wrap.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                  ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                  ("RIGHTPADDING", (0, 0), (0, 0), 4 * mm),
                                  ("RIGHTPADDING", (1, 0), (1, 0), 0),
                                  ("TOPPADDING", (0, 0), (-1, -1), 0),
                                  ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        out.append(wrap)

        out.append(P("Bostaden", "h2"))
        out.append(P(o["condition"]))
        out.append(P("<b>Utsikt och närmiljö.</b> " + o["view"]))
        out.append(P("<b>Ljusinsläpp (%s).</b> %s" % (o["light_rating"], o["light"])))
        out.append(P("<b>Områdets framtid (%s).</b> %s"
                     % (NEIGHBOURHOOD[o["slug"]]["betyg"],
                        neighbourhood.describe(NEIGHBOURHOOD[o["slug"]]))))

        out.append(P("Föreningens ekonomi", "h2"))
        nk = o["key_figures"]
        half = (len(nk) + 1) // 2
        rows = []
        for i in range(half):
            a = nk[i]
            b_ = nk[i + half] if i + half < len(nk) else ("", "")
            rows.append([a[0], a[1], b_[0], b_[1]])
        out.append(table([["Nyckeltal", "Värde", "Nyckeltal", "Värde"]] + rows,
                          [W * 0.30, W * 0.20, W * 0.30, W * 0.20],
                          align={1: "RIGHT", 3: "RIGHT"}))
        out.append(Spacer(1, 2.5 * mm))
        out.append(P("<b>Utfört underhåll.</b> " + o["maintenance_done"], "pS"))
        out.append(P("<b>Planerat underhåll.</b> " + o["maintenance_plan"], "pS"))

        out.append(P("Styrkor", "h2"))
        for b_ in o["strengths"]:
            out.append(Paragraph(fill_placeholders(b_, o), S["li"], bulletText="\u2713"))

        out.append(P("Risker och frågetecken", "h2"))
        for heading, level, txt in o["risks"]:
            colour = RISK_COLOUR[level].hexval().replace("0x", "#")
            out.append(Paragraph(
                '<font color="%s"><b>%s</b></font>  <b>%s.</b> %s'
                % (colour, level.upper(), fill_placeholders(heading, o), fill_placeholders(txt, o)), S["li"], bulletText="▸"))

        out.append(P("Prisbild och fast pris" if o.get("fast_pris") else "Prisbild och maxbud", "h2"))
        m = o["meta"]
        out.append(P("Jämförelseobjekten är hämtade ur %s, inom %s och ±%d %% av "
                     "bostadens boarea samt ±1 rum. %s Varje objekt är därefter räknat om "
                     "till den här bostadens egenskaper: boarea, byggnadsepok, hiss, balkong, "
                     "öppen spis, våningsplan, tid och avgift. Tabellen "
                     "visar de tio närmaste; percentilerna nedan räknas på alla %d. %s"
                     % (VL.read_pools()[VL.SUBJECTS[o["slug"]]["pool"]]["namn"],
                        ("de senaste %d månaderna" % m["window"]),
                        round(m["band"] * 100),
                        ("Fönstret är vidgat från sex månader eftersom underlaget annars "
                         "inte räcker, och det ska läsas som en osäkerhetsmarkering. "
                         if m["widened_time"] else ""),
                        m["n"], _asking_reading_text(o)), "pS"))
        _j = [["Jämförelseobjekt", "Yta", "Våning", "Byggår", "Slutpris", "kr/kvm", "Mot utgång",
               "Justerat", "Via utgång", "Datum"]]
        for r in sorted(o["jmf"], key=lambda r: abs(r["boa"] - o["living_area"]))[:10]:
            _j.append([r["adress"], "%s kvm" % num(r["boa"]),
                       ("vån %s" % num(r["vaning"])) if r["vaning"] is not None else "–",
                       str(r["byggar"] or "–"), kr(r["pris"]), num(r["kvm"]),
                       ("%+.0f %%" % (100 * (r["kvot"] - 1))).replace("-", "−") if r["kvot"] else "–",
                       kr(r["just"]), kr(r["via_utg"]) if r["via_utg"] else "–", r["datum"]])
        out.append(table(_j, [W * 0.18, W * 0.065, W * 0.07, W * 0.075, W * 0.115, W * 0.075,
                               W * 0.08, W * 0.115, W * 0.115, W * 0.11],
                          align={1: "RIGHT", 4: "RIGHT", 5: "RIGHT", 6: "RIGHT", 7: "RIGHT",
                                 8: "RIGHT", 9: "CENTER"},
                          fontsize=7.0))
        if m["hus_n"]:
            _h = sorted(m["hus"], key=lambda r: r["datum"], reverse=True)
            _text = ", ".join("%s, %s, %s kvm, %s" % (r["adress"], r["datum"], num(r["boa"]), kr(r["pris"]))
                             for r in _h[:4])
            if m["hus_viktat"] and m["hus_n"] == 1:
                out.append(fact_box("Såld i samma förening – väger dubbelt", [
                    "%s. Omräknad till den här bostadens storlek och skick motsvarar den "
                    "<b>%s</b>, mot %s för jämförelseobjekten i stort."
                    % (_text, kr_model(m["hus_med"]), kr_model(o["pris_med"])),
                    "En försäljning i samma förening har samma ekonomi och nästan alltid samma "
                    "läge och epok som bostaden vi värderar. Det är bara en försäljning, och den "
                    "kan spegla en ovanligt fin bostad eller en ovanligt ivrig köpare, men den "
                    "ligger nära i storlek. Den väger därför dubbelt så tungt som en rad ur "
                    "poolen i övrigt, och prisbilden ovan är räknad med den vikten."]))
            elif m["hus_viktat"]:
                out.append(fact_box("Sålda i samma förening – väger tyngre än övriga", [
                    "%s. Omräknade till den här bostadens storlek och skick motsvarar de "
                    "<b>%s</b>, mot %s för jämförelseobjekten i stort."
                    % (_text, kr_model(m["hus_med"]), kr_model(o["pris_med"])),
                    "En försäljning i samma förening har samma ekonomi och nästan alltid samma "
                    "läge och epok som bostaden vi värderar. Med %d sålda i föreningen "
                    "väger de därför fyra gånger så tungt som en rad ur poolen i övrigt, "
                    "och prisbilden ovan är räknad med den vikten." % m["hus_n"]]))
            else:
                out.append(fact_box("Såld i samma förening – redovisad vid sidan av", [
                    "%s. Omräknad till den här bostadens storlek och skick motsvarar den "
                    "<b>%s</b>, mot %s för jämförelseobjekten i stort – en skillnad på %+.0f %%."
                    % (_text, kr_model(m["hus_med"]), kr_model(o["pris_med"]),
                       100 * (m["hus_med"] / o["pris_med"] - 1)),
                    "Det är den mest närliggande jämförelsen som finns, men det är en enda "
                    "försäljning, och den skiljer sig mer än %d %% i storlek. Underlaget säger "
                    "inte om den speglar en ovanligt fin bostad, en ovanligt ivrig köpare eller "
                    "marknadsnivån. Den får därför inte styra prisbilden ovan – den redovisas så "
                    "att avvikelsen syns." % round(100 * VL.SAME_ASSOCIATION_SINGLE_BAND)]))
            out.append(Spacer(1, 2.5 * mm))
        out.append(P(fill_placeholders(o["price_reason"], o) + " " + conclusion(o)))
        out.append(P("Från bedömt %s till motiverat värde"
                     % ("andrahandsvärde" if o.get("fast_pris") else "slutpris"), "h3"))
        out.append(P(_association_sentence(o), "pS"))
        out.append(P(_value_steps(o), "pS"))
        out.append(P("<b>Renoveringsbehov.</b> " + fill_placeholders(o["renovation"], o)))
        return out


    for s_ in PRINT_ORDER:
        for fl in object_section(BY_SLUG[s_]):
            A(fl)


def _sentence_case(t):
    """First letter up and nothing else: str.capitalize() would print "Mycket svag" as "mycket svag"."""
    return t[:1].upper() + t[1:]


def others_section(A):
    """The last section: the flats in the run that are not in the ranking.

    Two tables. The first is what was analysed and failed the selection, with
    the reason; the second is what can no longer be bought -- sold, or still in
    the list with its advert withdrawn -- with the price it went for where
    there is one. Both are named because they are in the saved list or were
    asked for: a flat the reader knows is for sale and cannot find in the
    report reads as an oversight. Nothing in the run outside the ranking: no
    section.
    """
    _gone = [BY_SLUG[s_] for s_ in OUT_OF_PLAY] + SOLD_IN_RUN
    if not REJECTED and not _gone:
        return
    section_start(A, "Övriga bostäder", "ovriga")

    def name_cell(o):
        return Paragraph("<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>"
                         % (o["name"], o["district"].split(",")[0]), S["cell"])

    if REJECTED:
        A(P("Utanför urvalet", "h2"))
        A(P("Analyserade på samma sätt som de rangordnade, men utan eget avsnitt: urvalet "
            "kräver att föreningen äger marken och har betyget Medel eller bättre.", "pS"))
        _r = [["Bostad", "Visning", "Skäl"]]
        for o in OBJECTS:
            if o["slug"] in REJECTED:
                _r.append([name_cell(o),
                           Paragraph(_viewing_cell(o["slug"]),
                                     ParagraphStyle("visning_o", parent=S["cell"], fontSize=7.0,
                                                    leading=7.0 * tables.LEADING)),
                           Paragraph(_sentence_case(" och ".join(REJECTED[o["slug"]])), S["cell"])])
        A(table(_r, [W * 0.30, W * 0.25, W * 0.45], fontsize=7.5))
        A(Spacer(1, 5 * mm))

    if _gone:
        A(P("Sålda eller med annonsen borttagen", "h2"))
        A(P("I listan eller tillagda på er begäran, men utan något att buda på. De analyseras "
            "inte vidare; ett slutpris räknas ändå med när modellen prövas mot de sålda.", "pS"))
        _r = [["Bostad", "Status", "Utgångspris", "Slutpris", "Över utgångspris"]]
        for o in _gone:
            f = _BOOLI.get(o["slug"]) or {}
            final, asking = f.get("slutpris"), o.get("asking_price")
            _r.append([name_cell(o),
                       "Såld" if f.get("sald") else "Annonsen borttagen",
                       kr(asking) if asking else "–",
                       kr(final) if final else "–",
                       ("%+.0f %%" % (100.0 * (final / asking - 1))).replace("-", "−")
                       if final and asking else "–"])
        A(table(_r, [W * 0.30, W * 0.19, W * 0.17, W * 0.17, W * 0.17],
                align={2: "RIGHT", 3: "RIGHT", 4: "RIGHT"}, fontsize=7.5))


def final_price_section(A):
    """The closing section: every sold flat against the model.

    The figures are the backtest's own, so that this table and the mean error
    above cannot say different things. A flat sold at a fixed price is marked,
    because its J is a second-hand value and not an expected final price. A
    fixed price has no maximum bid (MODELL.md), so that column stays empty. No
    sold flat: no section.
    """
    per = _B["per"]
    if not per:
        return
    section_start(A, final_prices.TITLE, "slutpriser")
    A(P(final_prices.INTRO % "bostäder", "pS"))
    _num = ParagraphStyle("slutpris_tal", parent=S["cell"], alignment=2, fontSize=7.5,
                          leading=7.5 * tables.LEADING)
    _by_slug = {o["slug"]: o for o in FACTS.ALL}
    _value = {s_: VL.justified_value(s_, b_["lag"], b_["hog"], b_["median"], b_["jmf"]) for s_, b_ in per.items()}
    _bid = {s_: None if _by_slug[s_].get("fast_pris") else _value[s_]["maxbud"] for s_ in per}
    _means = final_prices.averages([(b_["slutpris"], b_["median"], _value[s_]["v_med"], _bid[s_])
                                    for s_, b_ in per.items()])
    _t = table([["", "Genomsnitt"]] + [[label, Paragraph(cell, _num)] for label, cell in _means],
               [W * 0.28, W * 0.14], align={1: "RIGHT"}, fontsize=7.5)
    _t.hAlign = "LEFT"  # this report's tables are centred, which only shows on a narrow one
    A(_t)
    A(Spacer(1, 4 * mm))
    _r = [["Bostad"] + final_prices.HEADERS]
    for slug in final_prices.most_over_first(list(per), lambda s_: per[s_]["slutpris"], _bid.get):
        b, o, mv = per[slug], _by_slug[slug], _value[slug]
        place = o["district"].split(",")[0] + (" – fast pris" if o.get("fast_pris") else "")
        _r.append([Paragraph("<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>"
                             % (o["name"].split(",")[0], place), S["cell"]),
                   Paragraph(final_prices.estimate_cell(mkr(b["lag"]), mkr(b["median"]), mkr(b["hog"])), _num),
                   Paragraph(final_prices.estimate_cell(mkr(mv["v_lag"]), mkr(mv["v_med"]), mkr(mv["v_hog"])), _num),
                   Paragraph(kr(b["slutpris"]), _num),
                   Paragraph(final_prices.over_cell(b["slutpris"], b["median"]), _num),
                   Paragraph(final_prices.over_cell(b["slutpris"], mv["v_med"]), _num),
                   Paragraph(final_prices.over_cell(b["slutpris"], _bid[slug]), _num)])
    A(table(_r, [W * 0.21, W * 0.17, W * 0.17, W * 0.135, W * 0.11, W * 0.11, W * 0.095],
            align={1: "RIGHT", 2: "RIGHT", 3: "RIGHT", 4: "RIGHT", 5: "RIGHT", 6: "RIGHT"},
            fontsize=7.5))


    # ================================================================ BYGG


def story():
    """The sections in printing order.

    Four kinds: the ranking, one section per ranked flat, the flats that were
    analysed but are not in the ranking (all three since 2026-10-16,
    uppdragsgivarens beslut), and every sold flat against the model (since
    2026-11-04). Each starts on a page of its own with a top-level heading and
    a top-level entry in the PDF outline. The cover, the concepts page, the
    method, the comparisons, the sold test, the bid strategy, the checklist and
    the source list were dropped the same day: the report is read for what to
    view and what to bid, and the rest is in the code and in AGENTS.md.
    """
    ut = []
    A = ut.append
    summary_and_ranking(A)
    property_sections(A)
    others_section(A)
    final_price_section(A)
    return ut

def _listing_images(slug):
    """How many pictures a selected flat must have: three, or fewer when the listing has fewer.

    A flat that is snart till salu can carry nothing but its floor plan, and
    Surbrunnsgatan 9 did on 2026-10-21 -- with no photos at the agency either.
    Its section is printed with what the listing has (uppdragsgivarens beslut
    2026-10-21) rather than held back until the photographer has been. The
    count is read off the Booli snapshot; a flat without one, or whose
    snapshot cannot be read, still needs three.
    """
    o = next((x for x in ALL_OBJECTS if x["slug"] == slug), None)
    p = showings.source_file(o) if o and showings.on_booli(o) else None
    if not p:
        return 3
    try:
        import booli
        html = open(p, encoding="utf-8", errors="replace").read()
        n = max(len(x.get("images") or []) for x in booli.poster(html)
                if x.get("__typename") == "Listing")
    except ValueError:
        return 3
    return max(1, min(3, n))


def save_galleries():
    """Every listing photograph of every flat that gets a section, in images/<slug>/gallery/.

    Before the check for the three printed pictures, so that a flat printed
    for the first time already has its whole gallery on disk to choose them
    from. See common/gallery.py; nothing here can stop the build.
    """
    entries = []
    for s_ in RANK_ALL:
        o = next(x for x in ALL_OBJECTS if x["slug"] == s_)
        snapshot = showings.source_file(o) if showings.on_booli(o) else None
        entries.append((s_, os.path.join(IMAGE_DIR, s_, "gallery"), snapshot, o.get("url_booli")))
    gallery.save_all(entries, datetime.date.today().isoformat())


def missing_per_property():
    """What a selected flat still lacks before its section can be printed.

    The selection changes with every period, so a flat can be ranked for the
    first time in a run that has analysed it but never printed it: its
    pictures and captions are written only for flats that get a section. Said as a list before the build starts,
    rather than as a KeyError halfway through it.
    """
    out = []
    for s_ in RANK_ALL:
        lack = [name for name, table_ in (("CAPTIONS", CAPTIONS),
                                          ("RANK_REASONS", RANK_REASONS),
                                          ("_GREEN_RATING", _GREEN_RATING))
                if s_ not in table_]
        lack += ["images/%s/sel%d.jpg" % (s_, i) for i in range(1, _listing_images(s_) + 1)
                 if not os.path.exists(os.path.join(IMAGE_DIR, s_, "sel%d.jpg" % i))]
        if lack:
            out.append("%s: %s" % (s_, ", ".join(lack)))
    return out


def main():
    """Builds the report and writes the cache.

    Everything with a side effect lives here. The module used to be impossible
    to import -- an import rendered a PDF, wrote the cache and could terminate
    the process through the guard's sys.exit -- and fingerprints.py came about
    precisely because document_set.py --acknowledge needed to reach the cache
    without building. That reason is gone; fingerprints.py stays because being
    the cache file's single owner is its own and better reason.

    The cache is written only after a successful build. If the rendering
    breaks, the next run should see the same situation this one did, not
    believe everything is already analysed.
    """
    if prebuild_check.report(GUARD_STOPS, GUARD_WARNINGS, OVERRIDE_GUARD):
        return 1
    save_galleries()
    _missing = missing_per_property()
    if _missing:
        print("Bostäder i urvalet saknar det deras avsnitt trycks ur:")
        for m_ in _missing:
            print("  %s" % m_)
        return 1
    doc.build(story())
    fingerprints.write(NEXT_CACHE)
    print("Skrev %s" % OUT)
    for slug in [o["slug"] for o in OBJECTS]:
        print("  %-26s %-14s %s"
              % (slug, STATUS[slug],
                 document_set.describe(NEW_DOCUMENTS[slug]) if slug in NEW_DOCUMENTS else ""))
    for deviation in SOURCE_DEVIATIONS:
        print("  AVVIKELSE  %s" % deviation)
    return 0


if __name__ == "__main__":
    sys.exit(main())
