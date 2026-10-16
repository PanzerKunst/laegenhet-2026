# -*- coding: utf-8 -*-
"""Builds Analys Lägenheter från <datum>.pdf.

The report covers the flats in the saved list that have not been shown before
the start date stored by visning.py -- with a viewing on or after it, or with
none planned yet -- and the flats asked for by name, and nothing else
(uppdragsgivarens beslut 2026-10-11, the start without an end since
2026-10-16). Of those, the ones that pass SELECTION
below are ranked and get a section each; the rest are named in a short list
saying they were analysed and why they did not make it.

The report carries no history (the client's decision 2026-09-25): it describes
the situation as it stands and never what differs from a previous run -- no
added or departed objects, no per-object status, no changes of method, no
"sedan förra versionen". The statuses below are printed to the terminal and
drive the guard, but never reach the PDF. History belongs in comments,
CLAUDE.md and git. See Task.md.

Incremental runs:
  Every object gets two fingerprints -- one over our own transcription and one
  over what the listing page itself says. They are stored in
  src/cache/objekt_fingerprints.json and compared against the cache on the next
  run:
    unchanged     the object section is reused as it stands from the fact base
    changed/new   the object is marked as updated and should be re-analysed
  Sections spanning several objects -- comparisons, ranking, bid strategy -- are
  always regenerated. The state machine itself lives in common/incremental.py.

Everything the reader sees is Swedish; the code around it is English. A string
that reaches the page is marked as such where it is defined.
"""
import os, re, sys, json, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import tables
from common.fingerprint import sha
from common.text import normalise

from facts import ACTIVE, DOCUMENT_COVERAGE  # noqa: E402
import facts as FACTS  # noqa: E402
import visning  # noqa: E402

# What the report analyses, ranks and prints: the properties in the saved list,
# and nothing else. A property that has left the list keeps its evidence in
# facts.ALL -- and a sale it closed still counts in the backtest, the sold table
# and the source list -- but it gets no rank, no row and no section, and no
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
                                Table, TableStyle, Image, KeepTogether, PageBreak,
                                HRFlowable, NextPageTemplate)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# The start date is the report's identity: two starts are two reports, and the
# file name says which one this is.
START = visning.start()
OUT = os.path.join(ROOT, "Analys Lägenheter %s.pdf" % visning.file_label(START))
IMAGE_DIR = os.path.join(HERE, "images")

BUDGET = 12_000_000
CASH = 5_700_000
INTEREST = 0.0375          # assumed nominal mortgage rate
TAX_RELIEF = 0.30  # interest relief up to 100 kSEK of interest per person

# ---------------------------------------------------------- colours / styles
DARK   = colors.HexColor("#1F3A2E")
ACCENT = colors.HexColor("#2E6B4F")
LIGHT   = colors.HexColor("#EAF1ED")
LIGHT2  = colors.HexColor("#F6F8F7")
GREY    = colors.HexColor("#5A6560")
RULE  = colors.HexColor("#C9D6CF")
# The background behind a row that can no longer be bought. Lighter than the
# zebra and towards the cooler end, so the row reads as toned down and not as
# highlighted -- a warmer tone would have looked like emphasis, which is the
# exact opposite.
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
S["titel"]    = ParagraphStyle("titel", fontName=HEAD_BOLD, fontSize=30, leading=35, textColor=DARK)
S["undertit"] = ParagraphStyle("undertit", fontName=F, fontSize=13, leading=18, textColor=ACCENT)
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
S["li_d"]     = ParagraphStyle("li_d", parent=S["li"], textColor=GREY)
S["cell"]     = ParagraphStyle("cell", fontName=F, fontSize=8.2, leading=11)
S["cellB"]    = ParagraphStyle("cellB", fontName=FRAME_BODY, fontSize=8.2, leading=11)
# Toned-down cell styles for the properties that can no longer be bought. Toning
# down and striking out are not the same thing, and toning down is what is meant:
# the row should be readable and comparable with the others -- that is the whole
# reason it is still there -- but the eye should find the buyable ones first. An
# inner <font color=...> still comes through, so a red leasehold marker stays
# legible.
S["cell_d"]     = ParagraphStyle("cell_d", parent=S["cell"], textColor=GREY)
S["cell_d_num"] = ParagraphStyle("cell_d_num", parent=S["cell"], textColor=GREY,
                                 alignment=TA_RIGHT)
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
# (J_low-J_high, what the market pays), motiverat varde (J minus the
# association term and the flat's own renovation, what it is worth to us) and
# the maximum bid, which is the upper bound of the justified value and nothing
# else -- no premium for a high floor (removed 2026-09-20) and no budget arm
# (Task.md: the ceiling holds even above the frame).
import valuation as VL  # noqa: E402
import forening as FG  # noqa: E402
import sold  # noqa: E402
import prebuild_check  # noqa: E402
import rank_check  # noqa: E402
import booli_list  # noqa: E402
from facts import ALL as ALLA_OBJ  # noqa: E402
import fingerprints  # noqa: E402
from common import incremental  # noqa: E402
import document_set  # noqa: E402
import document_watch  # noqa: E402
import pools as POOLS  # noqa: E402

_POOL = VL.read_pools()
# The listing pages' own particulars. Needed already in enrich() for days on
# market, and for a property still in the list that has sold, the final price.
_BOOLI = sold.all_of([o["slug"] for o in ACTIVE])


def model(o):
    """J_low, median, J_high, the justified value and the selection metadata.

    The maximum bid is v_hog and is not carried as a field of its own: a
    second copy of the same number is what makes it possible for the two to
    say different things. The band under the pictures prints it in a cell of
    its own, read from v_hog.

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
    mv = VL.motiverat_varde(o["slug"], lo, hi, median)
    return dict(jmf=rows, pris_lag=lo, pris_med=median, pris_hog=hi, meta=meta,
                v_lag=mv["v_lag"], v_med=mv["v_med"], v_hog=mv["v_hog"], mv=mv)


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
    # The loan is sized on the maximum bid, the most we would end up paying.
    loan = max(0, o["v_hog"] - CASH)
    o["lan"] = loan
    o["belaningsgrad"] = loan / o["v_hog"] * 100 if o["v_hog"] else 0
    o["ranta_brutto"] = loan * INTEREST / 12
    o["ranta_netto"] = o["ranta_brutto"] * (1 - TAX_RELIEF)
    if o["belaningsgrad"] > 70:
        amortisation_pct = 0.02
    elif o["belaningsgrad"] > 50:
        amortisation_pct = 0.01
    else:
        amortisation_pct = 0.0
    o["amort_pct"] = amortisation_pct
    o["amort"] = loan * amortisation_pct / 12
    f = _BOOLI.get(o["slug"]) or {}
    o["publicerad"] = f.get("publicerad")
    o["dagar_ute"] = ((datetime.date.today()
                       - datetime.date(*[int(x) for x in o["publicerad"].split("-")])).days
                      if o["publicerad"] else None)
    o["drift_eff"] = o["running_costs"] if o["running_costs"] is not None else 900
    o["manad"] = o["ranta_netto"] + o["amort"] + o["fee"] + o["drift_eff"]
    o["inom_budget"] = o["v_hog"] <= BUDGET
    return o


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
             # must not be written by hand either. "Maxbudet lämnar {ram_kvar}"
             # stays allowed: the placeholder is computed.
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


# The flats the start date selects. Everything below -- the guard, the
# fingerprints, the ranking, the sections -- is asked of these and no others.
# The listing pages' age is still measured over the whole list (_LISTING_FILES):
# those pages are what feeds the viewing log, so a stale one can let a flat
# through that has in fact been shown.
IN_RUN = visning.selection(ACTIVE, START)
if not IN_RUN:
    raise SystemExit("Ingen analyserad bostad är ovisad före %s. Har refresh_listings.py "
                     "körts?" % START)
check_prose(IN_RUN)

OBJECTS = [enrich(o) for o in IN_RUN]

# ------------------------------------------------------- the method's figures
# Everything describing the material is taken from method_figures and not
# written as numbers here. The reason is in that module's preamble: estimated in
# one place, they can no longer say different things in two.
import method_figures as M  # noqa: E402

_U = M.evidence()
# The listing pages' fetch date, read from the files themselves. The final
# prices and the adverts are fetched at different times, and the cover must not
# claim they are the same thing.
_OBJ_DIR = os.path.join(HERE, "raw", "obj")
# The OLDEST file and not the newest. A max() lets a single re-fetched advert
# claim freshness for the whole evidence base: right now sixteen of seventeen
# pages were fetched on the 13th and one on the 14th, and max() would have
# printed the 14th on the cover. The difference today is one day, but the
# mechanism is unbounded -- re-fetch one advert and the cover claims all
# seventeen are fresh. The oldest file is what is actually true: everything has
# been checked at least that recently.
# Only the objects that actually appear in the report. If departed objects'
# pages remain in raw/obj/ -- and they do, their evidence is to be kept -- an old
# page among them would set the date for the whole evidence base, and the guard
# would stop a build whose own adverts are fresh. A flat on request that is not
# on Booli counts with its agency page, which is its listing page.
_LISTING_FILES = [p for p in (visning.source_file(o) for o in ACTIVE) if p]
_LISTING_DATE = min(
    (datetime.date.fromtimestamp(os.path.getmtime(p)) for p in _LISTING_FILES),
    default=_U["horisont"]).isoformat()
_R = M.regression()
_E = M.eras()
_V = M.floors()
_T = M.fittings()
_B = M.backtest()
_OB = M.overbid()

_NUMBER_WORDS = ("noll", "ett", "två", "tre", "fyra", "fem", "sex", "sju", "åtta",
             "nio", "tio", "elva", "tolv", "tretton", "fjorton", "femton",
             "sexton", "sjutton", "arton", "nitton", "tjugo")


def plus(v):
    """An amount with an explicit sign -- a fittings term should read as an uplift."""
    return ("+" if v >= 0 else "−") + num(abs(round(v, -3)))


def spell(n):
    """Numbers spelled out where Swedish wants that, digits above twenty."""
    return _NUMBER_WORDS[n] if 0 <= n < len(_NUMBER_WORDS) else str(n)


def _era_sentence():
    name = {1900: "≤1899 betalar", 1930: "1900–29", 1960: "1930–59",
            1990: "1960–89", 9999: "1990+"}
    parts = []
    for g, _level in _E["tabell"]:
        median = _E["median"].get(g)
        if not median:
            continue
        parts.append("%s %s%s" % (name[g], num(round(median, -2)),
                                  " kr/kvm" if g == 1900 else ""))
    return ", ".join(parts[:-1]) + " och " + parts[-1]


def _floor_sentence():
    return ", ".join(num(round(_V["median"][p], -2))
                     for p in range(2, 7) if p in _V["median"])


def _fittings_caveat():
    """Which of the three terms rests on the least contrast, and how little."""
    a = _T["svagast"]
    name = {"elevator": "hiss", "balcony": "balkong", "fireplace": "öppen spis"}
    without = _T["n"] - _T["finns"][a]
    return ("%s finns i %s av de %s raderna, så den termen identifieras ur bara %s "
            "motexempel och rör sig kraftigt mellan körningar. De två övriga har jämnare "
            "kontrast och är stabilare."
            % (name[a], num(_T["finns"][a]), num(_T["n"]), num(without)))


def _widened_sentence():
    """Vilka objekt som behovde vidga urvalet, avlast ur modellens egen metadata."""
    rows = []
    for o in OBJECTS:
        m = o["meta"]
        flags = []
        if m["widened_time"]:
            flags.append("fönster %d mån" % m["window"])
        if m["widened_band"]:
            flags.append("band ±%d %%" % round(m["band"] * 100))
        if m["fallback"]:
            flags.append("median ±5 %")
        if flags:
            rows.append("%s (%s)" % (o["name"], ", ".join(flags)))
    if not rows:
        return "Inget objekt behövde vidga urvalet."
    if len(rows) == 1:
        return "Endast %s behövde vidgas — delmarknaden är för tunn för sex månader." % rows[0]
    return "Vidgat urval: %s." % "; ".join(rows)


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
                % round(100 * FG.TAK))
    return txt


def _renovation_sentence(o):
    """What the flat's own renovation does to the justified value.

    The unknown is written out for the same reason as an unread association: a
    zero that stands for "we do not know" must not read as "nothing is needed".
    """
    rn = o["mv"]["renovering"]
    parts = []
    for hink, vikt, label in (("akut", VL.VIKT_AKUT, "akut"),
                              ("vardehojande", VL.VIKT_VARDEHOJANDE, "värdehöjande")):
        poster = [(p_, b_) for h_, p_, b_ in rn["poster"] if h_ == hink]
        if poster:
            parts.append("%s — %s, vägt %s, alltså %s"
                         % (", ".join("%s %s" % (p_.lower(), kr(b_)) for p_, b_ in poster),
                            label, num(vikt, 1),
                            kr(round(vikt * sum(b_ for _p, b_ in poster), -3))))
    if parts:
        txt = ("<b>Bostadens egen renovering</b> drar det motiverade värdet ned: %s."
               % "; ".join(parts))
    elif not rn["okand"]:
        txt = ("<b>Bostadens egen renovering</b> är noll: inget kök, badrum eller ytskikt är "
               "slitet och prissatt.")
    else:
        txt = ""
    if rn["okand"]:
        txt += ((" " if txt else "") +
                "<b>Skicket går inte att bedöma%s</b> — %s — och det okända räknas som noll. "
                "Det är inte ett besked om att inget behövs."
                % (" fullt ut" if rn["poster"] else "", rn["okand"]))
    return txt


def _value_steps(o):
    """The step from the market's upper bound to the maximum bid, in kronor, and
    from its median to the middle figure the ranking table prints.

    The house report prints each layer with its amounts so that the final figure
    can be checked; the band under the pictures gives the result, this the
    arithmetic.
    """
    mv = o["mv"]
    d = mv["d_forening_hog"]
    r = kr(round(mv["renovering"]["r"], -3))
    steps = ("dras %s för föreningen och %s för renoveringen" % (kr(round(d, -3)), r)
             if d >= 0 else
             "läggs %s till för föreningen och dras %s för renoveringen" % (kr(round(-d, -3)), r))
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
        txt = ("Från det bedömda slutprisets övre gräns, %s, %s. <b>Maxbudet blir %s.</b>"
               % (kr_model(o["pris_hog"]), steps, kr_model(o["v_hog"])))
    if o["v_hog"] < o["pris_med"] and not o.get("fast_pris"):
        txt += (" Det ligger under det förväntade slutpriset, %s: <b>ni blir sannolikt "
                "överbjudna</b>, och det är föreningen eller skicket och inte marknaden som "
                "säger det." % kr_model(o["pris_med"]))
    # The middle figure the same way, from the median. The association term is
    # capped against each J on its own, so the amount drawn from the median is
    # stated and not taken for the one above.
    d_med = mv["d_forening_med"]
    txt += (" Samma räkning från det förväntade %s, %s, ger <b>motiverat mittvärde "
            "%s</b>%s."
            % ("andrahandsvärdet" if o.get("fast_pris") else "slutpriset",
               kr_model(o["pris_med"]), kr_model(o["v_med"]),
               "" if abs(d_med - d) < 1 else
               " — där %s för föreningen, eftersom avdragets tak räknas mot medianen"
               % ("dras %s" % kr(round(d_med, -3)) if d_med >= 0
                  else "läggs %s till" % kr(round(-d_med, -3)))))
    return txt


DAYS_WORTH_NOTING = 30       # liggtid vard att namna i lopande text


def _without_price():
    """The objects with no published asking price, with the reason where given."""
    return [o for o in RANK_OBJECTS if not o["asking_price"]]


def _without_price_share():
    u = _without_price()
    return "%s av %s" % (spell(len(u)), spell(len(RANK_OBJECTS)))


def _without_price_sentence():
    u = _without_price()
    if not u:
        return "Samtliga objekt har ett publicerat utgångspris."
    # Time on market is mentioned only when it says something. An advert up for a
    # week without a price is expected; one up for three months is informative.
    name = []
    for o in u:
        if o["dagar_ute"] and o["dagar_ute"] >= DAYS_WORTH_NOTING:
            name.append("%s efter %s dagar på marknaden" % (o["name"], num(o["dagar_ute"])))
        else:
            name.append(o["name"])
    joined = ", ".join(name[:-1]) + (" och " if len(name) > 1 else "") + name[-1]
    return ("<b>%s objekt saknar utgångspris</b> helt: %s. För dem är kolumnerna för pris och "
            "kr/kvm tomma eftersom varken Booli eller byrån anger något. Avgiften däremot är "
            "publicerad på Booli och hämtad därifrån."
            % (spell(len(u)).capitalize(), joined))


ERA_SENTENCE = _era_sentence()
FLOOR_SENTENCE = _floor_sentence()
FITTINGS_CAVEAT = _fittings_caveat()
WIDENED_SENTENCE = _widened_sentence()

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
    COVER_DATE_TEXT += (" <b>Underlaget är %d månader gammalt.</b> Vid 0,6 %% per månad är en "
                     "växande del av varje prisbild ren framskrivning över månader som inte "
                     "finns i materialet — hämta om innan siffrorna används skarpt."
                     % _U["alder_man"])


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

    {ram_kvar} exists for the same reason: "lamnar cirka 1,8 Mkr av er ram
    outnyttjad" was a number written once that then aged every time the model
    was re-estimated.

    {j_golv} exists for a closely related reason. Task.md step 5 says the model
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
    _left = BUDGET - o["v_hog"]
    _frame = (("%s av er ram på %s Mkr outnyttjad" % (kr(round(_left, -4)), num(BUDGET / 1e6, 1)))
            if _left > 0 else
            ("ingen del av er ram på %s Mkr outnyttjad – maxbudet ligger %s över den"
             % (num(BUDGET / 1e6, 1), kr(round(-_left, -4)))))
    return (text.replace("{ram_kvar}", _frame)
                .replace("{dagar}", num(o["dagar_ute"]) if o["dagar_ute"] else "?")
                .replace("{publicerad}", o["publicerad"] or "?")
                .replace("{golvyta}", num(floor_area))
                .replace("{j_golv}", "%s–%s kr/kvm" % (num(round(o["pris_lag"] / floor_area, -2)),
                                                       num(round(o["pris_hog"] / floor_area, -2)))))


# The field's name in the cache (left) against its name in the fact base
# (right). They used to be the same string, but the fact base's keys are now
# English while the cache's must stay: the hash is a stored format, and renaming
# it would have made every object "ny" on the next run and thrown away the
# analysed dates.
_FINGERPRINT_FALT = (
    ("utgangspris", "asking_price"), ("boarea", "living_area"),
    ("biarea", "secondary_area"), ("rum", "rooms"), ("avgift", "fee"),
    ("drift", "running_costs"), ("vaning", "floor"), ("byggar", "build_year"),
    ("energi", "energy"), ("forening", "association"), ("orgnr", "org_number"),
    ("mark", "land"),
)


def transcript_fingerprint(o):
    """Our own transcription. The analysis is excluded -- it must not trigger itself."""
    return sha({lagrat: o[vart] for lagrat, vart in _FINGERPRINT_FALT})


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
# The properties in the saved list, as a set. Since 2026-10-01 that is the same
# as OBJECTS; the name stays because the sold table also shows departed sales and
# asks of each one whether it is still in the list.
_ACTIVE = {o["slug"] for o in ACTIVE}

_SLUGS = [o["slug"] for o in OBJECTS]
_FU = {o["slug"]: transcript_fingerprint(o) for o in OBJECTS}
_FK = {s_: source_fingerprint(_BOOLI.get(s_)) for s_ in _SLUGS}

_ST, NEW_DOCUMENTS, NEXT_CACHE = incremental.classify(
    _SLUGS, CACHE, _FU, _FK, _DOCUMENTS, FIRST_RUN, _TODAY_ISO,
    document_set.newly_added)
STATUS = {s_: fingerprints.STATUS_TEXT[v] for s_, v in _ST.items()}

# A fingerprint or a final price from the wrong page is worse than none. A flat
# on request that is not on Booli has no page here to be missing: its listing
# is the agency's, and broker_documents.py is what watches it.
for o in OBJECTS:
    s_ = o["slug"]
    if not visning.on_booli(o):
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
    SAVED_LIST, ALLA_OBJ, datetime.date.today(), FACTS.EJ_ANALYSERADE, FACTS.PA_BEGARAN)
# Which of the flats in the run stand in the saved list. The ones on request
# need not, and the cover counts them apart.
IN_LIST = booli_list.listed(SAVED_LIST, ACTIVE)
# The flats in the run by the list and the start, and the ones in it only by
# being asked for. Counted apart wherever the report says why a flat is here:
# folded together, the sentence would claim a place in the list, or that the
# flat has not been shown, which the second kind need not have.
BY_LIST = [o for o in OBJECTS
           if o["slug"] in IN_LIST and not visning.shown_before(o["slug"], START)]
BY_REQUEST = [o for o in OBJECTS if o not in BY_LIST]
OFF_BOOLI = [o for o in OBJECTS if not visning.on_booli(o)]
# A flat the start selects that has only a minimal entry. The report would
# otherwise leave it out without a word.
LIST_STOPS += ["%s ingår från %s men är inte analyserad — flytta posten ur "
               "facts.EJ_ANALYSERADE till facts.ALL och analysera den" % (o["name"], START)
               for o in visning.unanalysed_in_run(START)]
# Still saved in the list, but with no advert left to bid through. Such a
# property stays ACTIVE -- the list is the list -- and is out of play all the
# same (decided 2026-09-29): advice to bid on it would be as false as advice
# to bid on a sold one.
WITHDRAWN = booli_list.withdrawn(SAVED_LIST, ACTIVE)

OVERRIDE_GUARD = "--forbiga-vakt" in sys.argv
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
    vault_overdue=document_watch.overdue(sorted(_SLUGS), _NAME_OF))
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


def page_cover(c, d):
    c.saveState()
    c.setFillColor(DARK)
    c.rect(0, PH - 118 * mm, PW, 118 * mm, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, PH - 122 * mm, PW, 4 * mm, stroke=0, fill=1)
    c.restoreState()
    _footer(c, d)


frame_full = Frame(M, 18 * mm, PW - 2 * M, PH - 18 * mm - 16 * mm, id="full",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
frame_cover = Frame(M, 18 * mm, PW - 2 * M, PH - 18 * mm - 16 * mm, id="oms",
                     leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

doc = BaseDocTemplate(OUT, pagesize=A4,
                      leftMargin=M, rightMargin=M, topMargin=16 * mm, bottomMargin=18 * mm,
                      title="Analys Lägenheter – %s" % visning.file_label(START),
                      author="Claude (Opus 5)",
                      subject="Risk- och prisanalys av %d bostadsrätter" % len(OBJECTS))
doc.addPageTemplates([
    PageTemplate(id="omslag", frames=[frame_cover], onPage=page_cover),
    PageTemplate(id="normal", frames=[frame_full], onPage=page_normal),
])

W = PW - 2 * M


# ----------------------------------------------------------- building blocks
def band_heading(txt, number=None):
    inner = txt if number is None else "%s\u00a0\u00a0\u00a0%s" % (number, txt)
    t = Table([[Paragraph(inner, S["h1"])]], colWidths=[W], rowHeights=[11.5 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), DARK),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 3, ACCENT),
    ]))
    return t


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
# criterion in Task.md, *Sa lases kriterierna*, has a scale and a weight, and
# rank_check.ordna() sorts on the sum -- see its docstring for the weights,
# the tie rule and why the hand had to go. Up to 2026-09-24 this was a list,
# and the weighing between the criteria lived in comments beside it, including
# a rule nobody had asked for that was applied to one single pair.
#
# Only the properties in the saved list stand here. One that has left the list
# is not ranked at all (decided 2026-10-01); a sold or withdrawn property that is
# still in the list keeps its place.
#
# The tail stands where a rule puts it and not on merits. Last of all are the
# associations that do not own their land: Task.md makes that a requirement, and
# a property that fails it is still reported briefly with the reason. Kungsgatan
# 86 joined it on 2026-09-20, when its 2023 accounts said the property is held
# on a ground lease, and Fleminggatan 105 on 2026-09-22. Before them stand the
# freeholds whose light could not be judged at all (_UNJUDGED; Narkesgatan 2,
# with neither floor nor aspect in the material, until it left the list) since
# light is the first criterion and a sum without it would rank the property on
# everything but the thing that matters most.
def _pts(x):
    """1.5 -> '1,5', 1.0 -> '1', 0.75 -> '0,75'."""
    return num(x, next(d for d in (0, 1, 2) if round(x, d) == x))


_CRITERION_NAME = dict(ljus="ljus", natur="natur", forening="förening", uterum="uterum",
                       eldstad="eldstad")


def _or_list(items, word="eller"):
    return items[0] if len(items) == 1 else "%s %s %s" % (", ".join(items[:-1]), word, items[-1])


# The weights as the report prints them, read from rank_check and never
# written out: a weight described by hand goes on describing the old one.
WEIGHTS_TEXT = _or_list(["%s %s" % (_CRITERION_NAME[k], _pts(rank_check.VIKT[k]))
                         for k in rank_check.KRITERIER], "och")
_steps = {}
for _k in rank_check.KRITERIER:
    if rank_check.jamn(_k):
        _steps.setdefault(rank_check.per_steg(_k), []).append(_CRITERION_NAME[_k])
STEP_TEXT = _or_list(["ett steg %s väger %s" % (_or_list(v), _pts(p_)) for p_, v in _steps.items()],
                     "och") + " poäng"
# A scale whose steps are not even is printed grade by grade: "ett steg eldstad
# vager 0,5" would describe a step no property can take. See rank_check.
UNEVEN_TEXT = " ".join(
    "Undantaget är kriteriet %s, vars steg inte är lika stora: %s." % (
        _CRITERION_NAME[_k],
        _or_list(["%s ger %s" % (g, _pts(rank_check.grad_poang(_k, g)))
                  for g in sorted(rank_check.SKALA[_k], key=rank_check.SKALA[_k].get, reverse=True)],
                 "och"))
    for _k in rank_check.KRITERIER if not rank_check.jamn(_k))


# ------------------------------------------------------------- the selection
# Of the flats the start date selects, only those whose association is
# graded Medel or better are ranked and get a section (uppdragsgivarens beslut
# 2026-10-11, Task.md). Okänd does not pass: an association nobody has read is
# not one to bid into, however good the flat. A second rule -- motiverat
# mittvärde at most 11.4 MSEK -- was dropped the same day; the price stands in
# the ranking table and the frame sentence instead of deciding who is shown.
#
# The others are analysed exactly as the selected ones are -- documents,
# fact base, model -- and the report names them in a short list with the
# reason, so that a flat on the viewing schedule is never silently missing.
#
# A flat on request (facts.PA_BEGARAN) is not put to the selection at all
# (uppdragsgivarens beslut 2026-10-16): the client asked to see it, and a flat
# Booli has not listed yet often has an association nobody has read, which is
# exactly the Okänd the rule keeps out. It is ranked by the same five criteria
# as the rest, and its weak grade weighs there; the report says why it is
# printed, and warns before a bid when its association is Okänd.
PASSING_GRADES = ("Mycket stark", "Stark", "Medel")
ON_REQUEST = set(FACTS.PA_BEGARAN)


def rejection(o):
    """Why the flat is not in the ranking, as Swedish phrases; empty if it is."""
    if o["slug"] in ON_REQUEST:
        return []
    why = []
    g = FG.betyg(o["slug"])["betyg"]
    if g not in PASSING_GRADES:
        why.append("föreningens betyg är %s" % g)
    return why


REJECTED = {o["slug"]: rejection(o) for o in OBJECTS if rejection(o)}
SELECTED = [o for o in OBJECTS if o["slug"] not in REJECTED]

# Graded over the selected only. A rejected flat needs what the selection reads
# -- the association and the model -- and none of the ranking's hand-read
# grades: nothing in the report would print them.
RANK_GRADES = {
    o["slug"]: dict(ljus=o["light_rating"], natur=_GREEN_RATING[o["slug"]],
                    forening=FG.betyg(o["slug"])["betyg"],
                    uterum=FACTS.UTERUM[o["slug"]][0], eldstad=FACTS.ELDSTAD[o["slug"]][0])
    for o in SELECTED}


RANK_POINTS = {s_: rank_check.poang(RANK_GRADES[s_]) for s_ in (o["slug"] for o in SELECTED)
               if RANK_GRADES[s_]["ljus"] in rank_check.LJUS}
_WITHIN_FRAME = {o["slug"]: o["inom_budget"] for o in SELECTED}
_OWNS = [o["slug"] for o in SELECTED if o["owns_land"]]
_LEASE = [o["slug"] for o in SELECTED if not o["owns_land"]]
_UNJUDGED = sorted(s_ for s_ in _OWNS if s_ not in RANK_POINTS)
_LEASE_JUDGED = [s_ for s_ in _LEASE if s_ in RANK_POINTS]
# The association's score breaks ties within its grade and does nothing else:
# the sum is taken on the grade alone. See forening.py, *poangen*.
_FINER = {s_: dict(forening=FG.poang(s_)) for s_ in RANK_GRADES}
RANK_ALL = (rank_check.ordna({s_: RANK_GRADES[s_] for s_ in _OWNS if s_ in RANK_POINTS},
                             _WITHIN_FRAME, _FINER)
            + _UNJUDGED
            + rank_check.ordna({s_: RANK_GRADES[s_] for s_ in _LEASE_JUDGED}, _WITHIN_FRAME, _FINER)
            + sorted(s_ for s_ in _LEASE if s_ not in RANK_POINTS))

# Three sets.
#
# RANK_ALL     the selected flats in order: every one of them is printed with a
#              section of its own. The top-fifteen cap was removed 2026-10-11 --
#              the start date and the selection keep the report to what can
#              still be acted on.
# OUT_OF_PLAY  what is selected but cannot be bought: its advert withdrawn
#              (WITHDRAWN). A sold flat never gets this far -- visning.selection()
#              drops it (uppdragsgivarens beslut 2026-10-16) -- so the sold test
#              below stays only as a guard against a page read since. Rare, since a flat that has not
#              been shown is normally still for sale, but a sale can come
#              before the first viewing. Toned down in the tables, with a
#              short section.
# RANK         what remains to take a position on. Every section about what
#              you should DO -- comparisons, economics, bid strategy,
#              recommendation -- is counted over this set. Advice about a
#              property that has already gone to someone else is not
#              cautious, it is false.
FEATURED = RANK_ALL

SOLD = [s_ for s_ in RANK_ALL if VL.SUBJECTS[s_]["sald"]]
OUT_OF_PLAY = [s_ for s_ in RANK_ALL if VL.SUBJECTS[s_]["sald"] or s_ in WITHDRAWN]
FEATURED_OUT = list(OUT_OF_PLAY)
RANK = [s_ for s_ in FEATURED if s_ not in OUT_OF_PLAY]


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


def _viewing_text(slug, short=False):
    """'tisdag 13/10 17:30, söndag 18/10 11:30' -- the flat's viewings from the start.

    short=True gives 'tis 13/10 17:30', one viewing per line, for the ranking
    table's narrow column.
    """
    days = ("måndag", "tisdag", "onsdag", "torsdag", "fredag", "lördag", "söndag")
    # A viewing announced by date only comes through as midnight, and "00:00"
    # would read as a time the agent never gave.
    return ("<br/>" if short else ", ").join(
        "%s %d/%d%s" % (days[t.weekday()][:3 if short else None], t.day, t.month,
                        "" if (t.hour, t.minute) == (0, 0) else t.strftime(" %H:%M"))
        for t in visning.upcoming(slug, START))


def _no_viewing_text(slug):
    """What the report says of a flat with no dated viewing from the start."""
    return ("Visning enligt överenskommelse" if visning.by_appointment(slug)
            else "Ingen visning planerad")


def _viewing_sentence(slug):
    """'Visning tisdag 13/10 17:30.', or that none is planned."""
    t = _viewing_text(slug)
    return ("Visning %s." % t) if t else _no_viewing_text(slug) + "."


def _backtest_sentence():
    error = [v["fel"] for v in _B["per"].values()]
    both_ends = any(f > 0 for f in error) and any(f < 0 for f in error)
    return ("Modellens median ligger i snitt %s %% från det som faktiskt betalades%s; med "
            "jämförelserna ensamma, utan utgångsprisläsningen, hade felet varit %s %%."
            % (num(_B["medelfel"], 1),
               ", och felen går åt båda håll" if both_ends else "",
               num(_B["medelfel_jmf"], 1)))


def _over_asking():
    """(name, per cent over asking) for the sold ones that went above asking.

    Over the whole backtest set and not only the sold ones still in the list:
    that is the same set the table shows, and the sentence must agree with it.
    """
    ut = []
    for s_ in _B["per"]:
        f = VL.SUBJECTS[s_]
        up, sp = f.get("asking_price"), f.get("slutpris")
        if up and sp and sp > up:
            ut.append((VL.SUBJECTS[s_]["name"], (sp - up) / up * 100))
    return sorted(ut, key=lambda r: r[1])


def _over_asking_sentence():
    ut = _over_asking()
    if not ut:
        return "Inget av de sålda objekten gick över utgångspriset."
    return ("Att %s av %s gick över utgångspriset med %s–%s %% är i sig en upplysning inför "
            "de bostäder som är kvar."
            % (spell(len(ut)), spell(len(_B["per"])), num(ut[0][1], 0), num(ut[-1][1], 0)))


def _outlier_sentence():
    """The object that went furthest over asking, with the model's own error.

    The deviation against the model is computed against the MEDIAN and not
    against the final price: the claim is how far the sale went above what the
    model expected, so the model's figure is the denominator. The error column
    in the table beside it measures the other way -- how far the model lay from
    the outcome -- and the two are therefore not the same percentage.
    """
    ut = _over_asking()
    if not ut:
        return "ingen av affärerna avvek påtagligt från utgångspriset"
    name, pct = ut[-1]
    slug = next(s_ for s_ in _B["per"] if VL.SUBJECTS[s_]["name"] == name)
    b = _B["per"][slug]
    vs_model = (b["slutpris"] - b["median"]) / b["median"] * 100
    return ("<b>%s</b> gick %s %% över utgångspriset och %s %% %s vad modellen trodde"
            % (name, num(pct, 0), num(abs(vs_model), 0),
               "över" if vs_model >= 0 else "under"))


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


def _without_asking(objects):
    """(no asking price, too few ratios, pooled ratios, fixed price) among the given properties."""
    u = [o["meta"]["utg"] for o in objects]
    return (sum(1 for x in u if x["reason"] == VL.asking.NO_ASKING_PRICE),
            sum(1 for x in u if x["reason"] == VL.asking.TOO_FEW_RATIOS),
            sum(1 for x in u if x["pooled"]),
            sum(1 for x in u if x["reason"] == VL.asking.FIXED_PRICE))


_BACKTEST = {}


def _backtest_figures():
    """Mean errors from backtest.py, for the method section's account of the rule.

    Computed at build time and not written in: the figures move with every sale
    that enters the pools, and a transcribed one would age without anything
    breaking.
    """
    if not _BACKTEST:
        import backtest
        from common import backtest as shared
        pd = VL.read_pools()
        cases = backtest.cases(pd)
        for name, member, variants in (("local", shared.local_ratios, ("rule", "each_once", "comparables")),
                                       ("fallback", shared.lacks_ratios, ("rule", "no_pooled"))):
            sub = [c for c in cases if member(c)]
            row = dict(n=len(sub))
            for v in variants:
                row[v] = shared.score(sub, shared.VARIANTS[v][1], backtest.range_of)["mae"]
            _BACKTEST[name] = row
        _BACKTEST["pooled"] = VL.pooled_ratios(pd)
    return _BACKTEST


def _asking_reading_text(o):
    """The asking-price reading of one property, in the words of its price section."""
    u = o["meta"]["utg"]
    if u["pooled"]:
        q = 100 * (u["pooled_median"] - 1)
        return ("%s, för få för en egen läsning, så marginalen över utgångspriset läses av hela "
                "materialet: de %s försäljningar i alla kvarter som har båda priserna och gjordes "
                "de senaste sex månaderna gick i median %s %% %s utgångspriset. Läst så ger "
                "bostadens utgångspris på %s %s och jämförelserna ensamma %s, och percentilerna "
                "räknas på båda läsningarna tillsammans."
                % (("Bara %s av jämförelseobjekten har ett utgångspris" % spell(u["n_ratios"]))
                   if u["n_ratios"] else "Inget av jämförelseobjekten har ett utgångspris",
                   num(u["n_pooled"]), num(abs(q), 0), "över" if q > 0 else "under",
                   kr(o["asking_price"]), kr_model(u["asking"][1]), kr_model(u["comparables"][1])))
    if u["used"]:
        return ("Varje jämförelseobjekt med både utgångspris och slutpris läses dessutom en gång "
                "till, genom bostadens eget utgångspris på %s: %s av dem har båda, och de gick i "
                "median %s. Läst så ger utgångspriset %s och jämförelserna ensamma %s, och "
                "percentilerna räknas på båda läsningarna tillsammans."
                % (kr(o["asking_price"]), spell(u["n_ratios"]),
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
    return ("Bara %s av jämförelseobjekten har ett utgångspris, för få för en egen läsning, så "
            "prisbilden vilar på jämförelserna ensamma." % spell(u["n_ratios"]))


BACKTEST_SENTENCE = _backtest_sentence()
OVER_ASKING_SENTENCE = _over_asking_sentence()
OUTLIER_SENTENCE = _outlier_sentence()
# One per ranked property, and deliberately also for the ones the report does
# not print. They are written when the property is ranked, which is where the
# reasoning is fresh; deleting them the day a property slips past the cut
# would mean rewriting them from scratch the day it climbs back. The same
# goes for CAPTIONS, _GREEN_RATING and the per-property entries in the bid
# strategy and the checklist: the dicts cover the ranking, the loops cover
# what is printed.
RANK_REASONS = {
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
                    "Föreningen väger Medel och ljuset God. Bostaden är inte till salu ännu.",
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
                  "väger Medel på 2024 års bokslut: 7 674 kr/kvm i skuld, men ett sparande om "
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
                      "skuld, sjunkande, i ett hus utan tunga poster framför sig. Eldstad saknas. "
                      "Utgångspriset 9 995 000 kr ligger inom ramen.",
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
                  "framför sig. Eldstad saknas. Utgångspriset 11 495 000 kr ligger inom ramen.",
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
                    "håller den efter Förmansvägen 21 är ljuset – fönster åt ett håll mot en "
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
                 "energideklarationen, som låg i samma valv, ger klass F – 187 mot kravets 85 – "
                 "och modellens median för Östra Kungsholmen ligger över er ram. Skulle ni "
                 "vilja frångå grundkravet är det här den tomträtt som är minst dålig: "
                 "föreningen har full lånekapacitet kvar att möta avgälden med.",
 "nybodaringen89": "Sist, och det är regeln och inte bostaden som avgör det. På era egna "
                   "kriterier är den mycket stark: <b>124 kvm – urvalets största</b> – i två "
                   "etage med egen trappa, två helkaklade badrum med golvvärme, en stor terrass "
                   "i kvällssol, fönster i tre väderstreck högst upp i ett hus som står fritt på "
                   "en höjd, och utsikt över Årstaskogens trädkronor mot Södermalms siluett. "
                   "Huset är från 1998, så stammar, tak och fasad har inte nått sin första "
                   "underhållscykel. Men <b>föreningen äger inte marken</b>, och Task.md säger "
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
 "bellmansgatan15": "Klarar båda era miljökriterier utan att förbruka ramen – en av få som gör "
                    "det. Två balkonger åt skilda håll ger två utblickar: lummig grönska med Maria "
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
                 "utgångspris är publicerat, och modellens övre gräns ligger över ramen.",
 "pipersvag165": "Objektet som scorar högst av alla på era två miljökriterier och lämnar störst "
                 "marginal mot ramen – och som samtidigt har urvalets tunnaste underlag. "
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
                    "utsikten, en lugn gård och inte natur, och att modellens övre gräns ligger över "
                    "ramen. Utanför kriterierna: hiss saknas till en bostad tre trappor upp plus "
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
                    "våning 2 av 3 med fönster mot gata och gård ger God och inte mer. Därtill ligger "
                    "modellens övre gräns över ramen, huset saknar hiss – det väger inte i "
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
                  "modellen landar därför högt — betydligt högre än utgångspriset. Det är just "
                  "det som sänker objektet: <b>maxbudet ligger långt över er ram</b>, så "
                  "bostaden går i praktiken inte att köpa inom 12,0 Mkr. Lägg därtill att huset "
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
# Over hela faktabasen och inte bara de redovisade: metodavsnittet namnger
# foreningar ur materialet, och materialet ar storre an de femton som trycks.
_ALL_BY_SLUG = {o["slug"]: o for o in ALLA_OBJ}
RANK_OBJECTS = [BY_SLUG[s_] for s_ in RANK]
_OUT_OF_PLAY = set(OUT_OF_PLAY)


def is_out_of_play(s_):
    """Can the property no longer be bought, although it is in the list? Sold, or withdrawn."""
    return s_ in _OUT_OF_PLAY


def damped_rows(slugs):
    """Body-row indices for the properties that can no longer be bought."""
    return [i for i, s_ in enumerate(slugs) if is_out_of_play(s_)]


def anchor(s_):
    """The name of the place in the PDF where this property's section begins.

    One function rather than the string written at both ends, because a link
    to a name nobody bookmarked is not a dead link in ReportLab -- it is an
    exception when the document is saved.
    """
    return "bostad-" + s_


def cell_style(s_, num=False):
    """Cell style for a table row -- toned down when the property cannot be bought.

    The toning is a paragraph style and not a TEXTCOLOR in the table: TEXTCOLOR
    only bites on plain text, and the cells here are Paragraphs, so a TEXTCOLOR
    would have read as a working option while doing nothing.
    """
    if is_out_of_play(s_):
        return S["cell_d_num"] if num else S["cell_d"]
    return S["cell"]


def outcome_short(s_):
    """What happened to the property? Empty for those that can still be bought.

    Two outcomes for a property still in the list: sold, or its advert taken
    down without a sale.
    """
    if not is_out_of_play(s_):
        return ""
    f = _BOOLI.get(s_) or {}
    return "Såld %s" % kr_model(f["slutpris"]) if f.get("slutpris") else "Ej till salu"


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

    The same shape as _name_list, but defined up here because section 1
    needs it long before that.
    """
    n = [o["name"] for o in objects]
    if not n:
        return empty
    if len(n) == 1:
        return n[0]
    return ", ".join(n[:-1]) + " och " + n[-1]




def _sold_in_list_sentence():
    """Sold properties still standing in the saved list.

    An empty set is the normal state, and then the sentence should be dropped
    rather than printed as "Noll av de 29".

    The question is whether a property you believe you can buy has already
    gone. The sold ones that have left the list are not counted: they are not
    in the ranking.
    """
    n = len([s_ for s_ in RANK_ALL if VL.SUBJECTS[s_]["sald"]])
    if not n:
        return ("Samtliga redovisade bostäder går att köpa; de sålda "
                "prövas mot modellen i avsnitt %d. " % NR_SOLD)
    # Bostad is utrum, so one is "en" and not spell()'s "ett", and the
    # predicate follows it into the singular.
    if n == 1:
        return ("En av de %s redovisade är redan såld och redovisas i avsnitt %d. "
                % (spell(len(RANK_ALL)), NR_SOLD))
    return ("%s av de %s redovisade är redan sålda och redovisas i "
            "avsnitt %d. " % (spell(n).capitalize(), spell(len(RANK_ALL)), NR_SOLD))
LEASEHOLD = [BY_SLUG[s_] for s_ in RANK if not BY_SLUG[s_]["owns_land"]]


def _renovation_summary():
    """What the flats' own condition does to the justified value -- computed, not written.

    The sentence used to name Eknasvagen 8B by hand and say that its kitchen
    stood beside the bid and not in it. Since 2026-09-24 the flat's own
    renovation is a term in the justified value, and which properties carry one
    follows the table in facts.RENOVERING.
    """
    akut = [o for o in RANK_OBJECTS if o["mv"]["renovering"]["akut"]]
    reno = [o for o in RANK_OBJECTS if o["mv"]["renovering"]["vardehojande"]]
    unknown = [o for o in RANK_OBJECTS
               if o["mv"]["renovering"]["okand"] and not o["mv"]["renovering"]["poster"]]
    txt = ("Inget av de redovisade objekten kräver kritisk eller omedelbar renovering för att "
           "kunna bebos." if not akut else
           "<b>%s kräver akut renovering</b>, som dras med %s %% i det motiverade värdet."
           % (_name_list_of(akut), round(100 * VL.VIKT_AKUT)))
    if reno:
        txt += (" I %s är kök, badrum eller ytskikt slitna, och %s %% av kostnaden dras från "
                "det motiverade värdet — resten kommer tillbaka i värde, och arbetet gör ni själva."
                % (_name_list_of([dict(name="<b>%s</b>" % o["name"]) for o in reno]),
                   round(100 * VL.VIKT_VARDEHOJANDE)))
    if unknown:
        txt += (" För %s går skicket inte att bedöma ur annonsen, och där räknas ingenting."
                % _name_list_of(unknown))
    return txt


def _frame_sentence():
    """Which objects have a bid ceiling above the frame -- computed, not written.

    The maximum bid is the upper bound of the justified value even when it
    passes the frame (Task.md): it says what the property is worth, not what you
    can afford. Which ones pass changes with every re-estimation and must
    therefore not stand as a handwritten list.
    """
    above = [o for o in RANK_OBJECTS if o["v_hog"] > BUDGET]
    if not above:
        return ("Ramen på %s Mkr binder inte i något fall – samtliga maxbud ligger inom den."
                % num(BUDGET / 1e6, 1))
    name = ["<b>%s</b> (%s Mkr)" % (o["name"], mkr(o["v_hog"])) for o in above]
    joined = ", ".join(name[:-1]) + (" och " if len(name) > 1 else "") + name[-1]
    return ("Ramen på %s Mkr binder i %s fall: %s. För övriga %s kan hela ramen användas till "
            "budet. Maxbudet är det motiverade värdets övre gräns även där det passerar "
            "ramen — det säger vad bostaden är värd, inte vad ni har råd med."
            % (num(BUDGET / 1e6, 1), spell(len(above)), joined, spell(len(RANK_OBJECTS) - len(above))))


FRAME_SENTENCE = _frame_sentence()
NO_PRICE_SHARE = _without_price_share()
NO_PRICE_SENTENCE = _without_price_sentence()
# The comparison sections concern the properties that can be bought. The sold
# ones have a section of their own; their data remains and they still appear in
# the source list and in the comparable material for the others.
ACTIVE_OBJECTS = [BY_SLUG[s_] for s_ in RANK]

# Section numbering. Must stand before section 1, which refers to the section
# on the sold objects.
FIRST_OBJECT_SECTION = 6
# The section number runs across the whole featured ranking, the out-of-play
# included. They get a shorter section but a number of their own: a line in the contents
# pointing at nothing would be worse than no number at all, and the number is
# besides what binds the table's place to the section.
SECTION_NUMBER = {s_: FIRST_OBJECT_SECTION + i for i, s_ in enumerate(FEATURED)}
NR_SOLD = FIRST_OBJECT_SECTION + len(FEATURED)
NR_RECOMMENDATION = NR_SOLD + 1
NR_CHECKLIST = NR_RECOMMENDATION + 1
NR_SOURCES = NR_RECOMMENDATION + 2
# Only here, once the section numbers exist, can the sentence be assembled.
SOLD_IN_LIST_SENTENCE = _sold_in_list_sentence()



# Figures and tables that more than one section needs. They used to sit inside
# whichever section happened to use them first, which bound the sections to each
# other in the order they were printed: section 4 read _FEE_MAX out of section
# 3, section 5 read _FEE_ROWS out of section 4. Here they are input to all of
# them instead.


def uterum_text(slug):
    """'Stor terrass (vasterterrass om cirka 25 kvm ...)' -- the grade and what it rests on."""
    grade, _kvm, note, _booli = FACTS.UTERUM[slug]
    return "%s (%s)" % (grade, note) if note else grade


def eldstad_text(slug):
    grade, note, _booli = FACTS.ELDSTAD[slug]
    return "%s (%s)" % (grade, note) if note else grade


# The association's grade per property, with the strengths and weaknesses it
# rests on -- the ranking reads only the grade, the tables print the rest.
BETYG = {s_: FG.betyg(s_) for s_ in RANK_ALL}


def betyg_text(slug):
    """'Medel 5,4': the grade with its score, the grade alone for Okänd."""
    b = BETYG[slug]
    return b["betyg"] if b["poang"] is None else "%s %s" % (b["betyg"], num(b["poang"], 1))


def prognos_text(slug):
    """What a grade resting on a forecast rests on, said beside it.

    A cost calculation or an economic plan is the board's forecast before
    there are accounts: the debt is planned, the fee is calculated and the
    interest assumed. The grade is computed on them as on a set of accounts,
    and the reader is told so, the same way an unread association is.
    """
    return {"kostnadskalkyl": "prognos ur kostnadskalkylen",
            "ekonomisk_plan": "prognos ur den ekonomiska planen"}[BETYG[slug]["kalla"]]

# Uterum and fireplace are read by hand and not taken from Booli's list of
# fittings; see facts.UTERUM for why. Where the two disagree without the entry
# saying why, the guard says so -- over the whole ranking: a grade below the cut
# is one the next list change can lift into the report.
for _s, _what, _grade in rank_check.utrustning_motsagelser(
        FACTS.UTERUM, FACTS.ELDSTAD, {s_: VL.SUBJECTS[s_].get("amenities") for s_ in RANK_ALL}):
    GUARD_WARNINGS.append(prebuild_check.MESSAGES["fittings_contradiction"]
                          % (BY_SLUG[_s]["name"], _what, _grade, _what.upper()))

# The association table's rows. They sit here and not beside the table in
# section 5, because the interest range in section 3 reads from them.
_FEE_ROWS = {
 # --- tillkommen med listlasningen 12 oktober 2026; bokslutet ar fran 2023
 # --- på begäran 16 oktober 2026; kostnadskalkylen, inget bokslut
 "alkemisten1904": ("2026‡", "14 900 kr‡", "13 %‡‡‡", "160 kr‡", "16,0 %‡", "795 kr‡",
                    "4,00 %‡", "92,2 Mkr‡"),
 "havsfruvagen4": ("2023", "1 057 kr (netto)", "69 %", "−45 kr", "2,28 %", "574 kr", "5,35 %", "1,31 Mkr"),
 "kvarnholmsvagen104a": ("2024‡", "12 741 kr‡", "14 %‡‡‡", "107 kr‡", "13,7 %‡", "754 kr‡",
                         "3,30 %‡", "87,9 Mkr‡"),
 # --- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "fleminggatan45": ("2025", "3 708 kr", "83 %", "312 kr", "7 %", "525 kr", "2,49 %", "9,23 Mkr"),
 "folkskolegatan20": ("2025", "6 526 kr", "68 %", "195 kr", "7 %", "870 kr", "3,15 %", "17,0 Mkr"),
 "sanktgoransgatan78": ("2025", "2 064 kr", "87 %", "237 kr", "7,21 %", "286 kr", "2,69 %", "5,35 Mkr"),
 "katarinabangata37": ("2025", "4 927 kr", "3 %", "250 kr", "6 %", "822 kr", "2,81 %", "18,6 Mkr"),
 "pontonjargatan33": ("2025", "4 517 kr", "19 %", "−290 kr", "7,16 %", "631 kr", "–", "–"),
 "tegelviksgatan14": ("2025", "15 841 kr", "85 %", "92 kr", "15,97 %", "992 kr", "4,59 %", "–"),
 "ingemarsgatan5": ("2025", "6 664 kr", "74 %", "328 kr", "10 %", "657 kr", "3,0 %", "22,85 Mkr"),
 "tralgrand1": ("2025", "341 kr (totalyta)", "97 %", "59 kr", "1 %", "678 kr", "–", "–"),
 "torsgatan25": ("2025", "0 kr", "95 %", "50 kr", "0 %", "577 kr", "–", "0 Mkr"),
 "badstrandsvagen26": ("2025", "0 kr", "97 %", "85 kr", "0 %", "644 kr", "–", "0 Mkr"),
 # --- tillkomna med listlasningen 8 oktober 2026. Volundsgatan 3:s snittranta ar
 # beraknad av oss ur rantekostnaden och skulden, markt med *.
 "sigtunagatan5": ("2025", "1 999 kr", "80 %", "231 kr", "3,61 %", "554 kr", "3,85 %",
                   "3,66 Mkr"),
 "volundsgatan3": ("2025", "3 542 kr", "90 %", "298 kr", "4,47 %", "792 kr", "1,2 %*",
                   "3,47 Mkr"),
 "smedsbacksgatan32": ("2025", "4 426 kr", "82 %", "−241 kr", "5,51 %", "804 kr", "2,65 %",
                       "4,65 Mkr"),
 "ludvigsbergsgatan33": ("2025", "0 kr", "97,8 %", "52 kr", "0 %", "573 kr", "–", "0 Mkr"),
 # --- tillkomna med listlasningen 2 oktober 2026
 "storskarsgatan6": ("2025", "5 350 kr", "0 %", "−121 kr", "7,47 %", "717 kr", "2,85 %",
                     "12,37 Mkr"),
 "valhallavagen38": ("2025", "4 618 kr", "49 %", "−309 kr", "6,58 %", "702 kr", "2,81 %",
                     "6,49 Mkr"),
 "sankteriksplan15": ("2025", "5 208 kr", "79 %", "545 kr", "10,6 %", "490 kr", "2,38 %*",
                      "14,5 Mkr"),
 "birkagatan28a": ("2025", "319 kr", "95 %", "191 kr", "0,78 %", "409 kr", "3,15 %",
                   "0,75 Mkr"),
 # --- tillkomna med listlasningen 28 september 2026. Snitträntan ar beraknad av oss
 # ur lanenoten och markt med * dar bokslutet inte anger den.
 "riddargatan28b": ("2025", "8 835 kr", "46 %", "110 kr", "12,5 %", "709 kr", "1,76 %*",
                    "16,0 Mkr"),
 "tjarhovsgatan12": ("2024/25", "2 561 kr", "60 %", "227 kr", "46 %", "56 kr", "2,40 %",
                     "2,2 Mkr"),
 "tomtebogatan46": ("2024◊", "6 532 kr", "8 %", "184 kr", "7 %", "988 kr", "ej angiven",
                    "9,07 Mkr"),
 "folkungagatan81": ("2025", "4 785 kr", "71 %", "93 kr", "11 %", "455 kr", "2,95 %*",
                     "4,0 Mkr"),
 "renstiernasgata28": ("2025", "9 913 kr", "63 %", "290 kr", "19,7 %", "508 kr", "2,85 %",
                       "85,9 Mkr"),
 "karlsviksgatan10": ("2025", "0 kr", "97 %", "259 kr", "0 %", "769 kr", "–", "0 kr"),
 "rorstrandsgatan22a": ("2025", "3 970 kr", "71 %", "296 kr", "8,29 %", "479 kr", "3,13 %",
                        "8,47 Mkr"),
 "surbrunnsgatan4": ("2025", "4 156 kr", "11 %", "317 kr", "4 %", "982 kr", "2,87 %*",
                     "6,03 Mkr"),
 "folkungagatan102": ("2025", "6 958 kr", "0 %", "47 kr", "12,31 %", "565 kr", "2,75 %",
                      "8,09 Mkr"),
 "hokensgata8": ("2025", "6 812 kr", "30 %", "474 kr", "7,16 %", "952 kr", "2,98 %",
                 "17,0 Mkr"),
 "surbrunnsgatan16": ("2025", "6 368 kr", "80 %", "239 kr", "10,16 %", "627 kr", "2,11 %",
                      "15,76 Mkr"),
 "sjobjornsvagen12": ("2025", "8 208 kr", "65 %", "247 kr", "9,32 %", "880 kr", "3,17 %",
                      "104,5 Mkr"),
 "hogbergsgatan67": ("2025", "7 106 kr", "74 %", "326 kr", "44 %", "162 kr", "2,40 %*",
                     "13,34 Mkr"),
 "assessorsgatan14": ("2025", "0 kr", "98 %", "94 kr", "0 %", "584 kr", "–", "0 kr"),
 "angskarsgatan6": ("2025", "5 891 kr", "15 %", "162 kr", "7,24 %", "813 kr", "2,42 %",
                    "16,22 Mkr"),
 # --- tillkommen med listlasningen 24 september 2026. Snitträntan ar beraknad
 # av oss ur not 7 och markt med *.
 "fabrikorvagen20": ("2025", "5 589 kr", "76 %", "177 kr", "7,8 %", "720 kr", "2,6 %*",
                     "37,2 Mkr"),
 # --- tillkommen med listlasningen 23 september 2026, senare samma dag. Sparandet
 # ar arsredovisningens 986 kr minus engangsaterbetalningen av moms; se facts.py.
 "pipersgatan16": ("2025", "5 573 kr", "34 %", "740 kr", "3,66 %", "1 529 kr", "1,91 %",
                   "225,2 Mkr"),
 # --- tillkommen med listlasningen 23 september 2026
 "formansvagen21": ("2025", "5 559 kr", "84 %", "359 kr", "10 %", "552 kr", "2,94 %",
                    "55,5 Mkr"),
 # --- tillkomna med listlasningen 22 september 2026
 "upplandsgatan62": ("2025", "9 661 kr", "53 %", "131 kr", "11,17 %", "865 kr", "3,07 %",
                     "9,93 Mkr"),
 "valhallavagen67": ("2025", "5 374 kr", "67 %", "176 kr", "9 %", "598 kr", "3,28 %*",
                     "8,33 Mkr"),
 "mjolnarvagen4b": ("2025", "14 342 kr", "85 %", "162 kr", "17,06 %", "817 kr", "2,59 %*",
                    "239,6 Mkr"),
 "tulegatan32a": ("2023◊", "4 621 kr", "31 %", "−81 kr", "7,6 %*", "610 kr",
                  "4,23 %*", "8,42 Mkr"),
 "sandhamnsgatan75c": ("2025", "22 486 kr", "77 %", "−57 kr", "22 %", "1 022 kr",
                       "ej angiven", "307,0 Mkr"),
 "fleminggatan105": ("2024◊", "6 610 kr", "80 %", "158 kr", "9,4 %", "700 kr",
                     "ej angiven", "30,22 Mkr"),
 # --- tillkomna med listlasningen 20 september 2026
 "norrastationsgatan62b": ("2025", "16 946 kr", "84 %", "118 kr", "19,5 %", "867 kr", "3,26 %",
                           "130,9 Mkr"),
 "hagagatan14": ("2025", "3 440 kr", "8 %◊◊◊", "135 kr", "6,1 %", "566 kr", "1,96 %",
                 "5,64 Mkr"),
 "vastmannagatan22": ("2025", "4 071 kr", "0 %◊◊◊", "−108 kr", "6,6 %", "617 kr",
                      "3,18 %", "3,73 Mkr"),
 # --- tillkommet med listlasningen 19 september 2026
 "roslagsgatan32": ("2025", "6 593 kr", "3,0 %§§§", "12 kr", "14,6 %", "453 kr", "2,62 %",
                    "10,78 Mkr"),
 # --- tillkomna med listlasningen 19 september 2026
 "nybodaringen89": ("2025", "5 988 kr", "59,3 %", "275 kr", "7,95 %", "753 kr", "3,14 %",
                    "15,2 Mkr"),
 "bravallagatan9b": ("2025", "2 232 kr", "88 %", "148 kr", "2,99 %", "745 kr", "4,11 %",
                     "ca 5,5 Mkr¶¶"),
 "amarantergrand1": ("2025", "5 504 kr", "–◊◊", "198 kr", "9 %", "597 kr", "ej angiven",
                     "ej angiven"),
 "kungsgatan86": ("2023◊", "0 kr", "96 %", "40 kr", "0 %", "659 kr", "–", "0 kr"),
 "skanegatan95": ("2025", "3 904 kr", "41 %", "287 kr", "5,31 %", "735 kr", "3,37 %",
                  "14,66 Mkr"),
 "sanktpaulsgatan18": ("2025", "1 560 kr¶", "38 %", "57 kr", "2,59 %", "601 kr", "3,47 %",
                       "6,61 Mkr"),
 "sandelsgatan23a": ("2025", "3 291 kr", "80 %", "315 kr†††", "6,13 %", "537 kr",
                     "3,46 %", "9,45 Mkr"),
 "kvarnholmsvagen126": ("2024‡", "15 641 kr‡", "17 %‡‡‡", "30 kr‡",
                        "ca 17 %‡", "900 kr‡", "4,60 %‡", "105,2 Mkr"),
 "hornsbergsstrand21": ("2025‡", "7 960 kr‡", "–‡‡‡", "30 kr‡",
                        "ca 9,4 %‡", "843 kr‡", "4,15 %‡", "71,87 Mkr‡"),
 "roslagsgatan37": ("2025", "7 321 kr", "61 %**", "0 kr", "6 %", "736 kr", "ej angiven",
                    "ca 25,1 Mkr"),
 "disponentgatan6": ("2025", "4 710 kr", "83,7 %", "626 kr", "6,1 %", "767 kr", "1,72 %‡‡",
                     "9,0 Mkr"),
 "fleminggatan70": ("2025", "2 724 kr", "71 %", "201 kr", "4,66 %", "585 kr", "2,46 %", "4,37 Mkr"),
 "heleneborgsgatan38": ("2025", "0 kr", "97 %", "101 kr", "0,0 %", "481 kr", "–", "0 kr"),
 "gotgatan69": ("2025", "2 347 kr§§", "55 %", "378 kr", "5,27 %", "446 kr", "2,82 %", "ca 6,4 Mkr"),
 "bellmansgatan15": ("2025", "1 560 kr¶", "38 %", "57 kr", "2,59 %", "601 kr", "3,47 %", "6,61 Mkr"),
 "eknasvagen8b": ("2025", "5 429 kr", "31 %", "286 kr", "5,68 %", "956 kr", "2,48 %",
                  "ej utläsbar¶¶"),
 "kvarngatan22": ("2024", "1 775 kr", "55,7 %", "162 kr", "3,10 %", "573 kr", "2,75 %", "0,78 Mkr"),
 "pipersvag165": ("2024/25", "7 637 kr", "89 %", "101 kr", "9,74 %", "784 kr", "3,12 %",
                  "14,48 Mkr"),
 "teknologgatan7c": ("2025", "2 750 kr", "89 %", "133 kr", "3,28 %", "838 kr", "3,13 %", "5,20 Mkr"),
 "ekhagsvagen12": ("2025", "8 350 kr", "46 %", "332 kr", "9,52 %", "877 kr", "2,82 %", "10,58 Mkr"),
 "artillerigatan85": ("2025", "2 291 kr", "88 %", "181 kr", "3,72 %", "616 kr", "3,21 %", "4,28 Mkr"),
 "valhallavagen172": ("2025", "1 481 kr", "96 %", "29 kr", "2,54 %", "583 kr", "2,83 %", "2,0 Mkr"),
 "lindvallsgatan2": ("2024†", "4 688 kr", "80,8 %", "63 kr", "5,8 %", "814 kr", "4,3 %",
                     "ej utläsbar¶¶"),
 "karlbergsvagen78": ("2025", "2 530 kr", "–", "–", "3,0 %", "845 kr",
                      "2,98 %", "7,39 Mkr"),
 "alstromergatan35": ("2025", "14 390 kr", "11 %", "37 kr", "15,51 %", "928 kr", "2,08 %",
                      "ca 17,5 Mkr"),
 "bellmansgatan19": ("2025", "3 578 kr", "36 %**", "23 kr", "5 %", "659 kr", "ej angiven",
                     "ca 12,8 Mkr"),
 "tulegatan25": ("2025", "8 421 kr", "33,1 %§", "214 kr", "8,5 %", "995 kr", "2,64 %", "15,93 Mkr"),
 "atlasgatan20": ("2025", "1 685 kr", "91 %", "281 kr", "4,0 %", "422 kr", "ej angiven",
                  "ca 4,3 Mkr"),
 "mjolnarvagen26": ("2025", "7 856 kr*", "89 %", "n/a", "11,1 %*", "711 kr*", "3,38 %",
                    "5,24 Mkr"),
 "ostgotagatan19": ("2025", "8 059 kr", "–", "418 kr", "8,03 %", "1 004 kr", "2,88 %",
                    "10,3 Mkr"),
 "danderydsgatan28b": ("2025", "8 852 kr", "84 %", "52 kr", "13,29 %", "663 kr", "2,04 %",
                       "32,6 Mkr"),
 "dobelnsgatan87": ("2025", "1 697 kr", "87 %", "0 kr", "2,56 %", "663 kr", "2,83 %", "3,39 Mkr"),
 "riddargatan54": ("2025", "5 924 kr", "76 %", "−27 kr", "8,32 %", "712 kr", "3,36 %", "5,50 Mkr"),
 "narkesgatan2": ("–", "ej redovisad", "ej redovisad", "ej redovisad", "ej redovisad",
                  "ej redovisad", "ej redovisad", "ej redovisad"),
 "katarinabangata33": ("2026", "0 kr", "n/a", "n/a", "0 %", "ca 449 kr*", "–", "0 kr"),
}

_FEE_MAX = max(RANK_OBJECTS, key=lambda o: o["avgift_kvm_ar"])

_FEE_MIN = min(RANK_OBJECTS, key=lambda o: o["avgift_kvm_ar"])

def _name_list(objects):
    """The names in a list, with the Swedish "och" before the last."""
    n = [o["name"] for o in objects]
    if not n:
        return "inget objekt"
    if len(n) == 1:
        return n[0]
    return ", ".join(n[:-1]) + " och " + n[-1]

# ================================================================ DOKUMENT

def cover(A):
    """The cover page."""
    A(Spacer(1, 12 * mm))
    A(Paragraph("Lägenhetsanalys", ParagraphStyle("t1", parent=S["titel"], textColor=colors.white)))
    A(Paragraph("Stockholm 2026", ParagraphStyle("t2", parent=S["titel"], textColor=ACCENT)))
    A(Spacer(1, 7 * mm))
    A(Paragraph("Från %s: %s bostadsrätter granskade, %s redovisade – risker, "
                "föreningsekonomi, bedömt slutpris och motiverat värde"
                % (START_TEXT, spell(len(OBJECTS)), spell(len(RANK_ALL))),
                ParagraphStyle("t3", parent=S["undertit"], textColor=colors.HexColor("#BFD8CB"), fontSize=12.5)))
    A(Spacer(1, 4 * mm))
    _GUARD_COVER_TEXT = ""
    if GUARD_WARNINGS:
        _GUARD_COVER_TEXT += " " + ". ".join(v[0].upper() + v[1:] for v in GUARD_WARNINGS) + "."
    if GUARD_OVERRIDDEN:
        _GUARD_COVER_TEXT += (" <b>Rapporten är byggd trots att underlagskontrollen sa ifrån:</b> "
                         + "; ".join(GUARD_STOPS) + ". Bygget kördes med --forbiga-vakt, alltså "
                         "som ett medvetet undantag. Åtgärda innan siffrorna används skarpt.")
    A(Paragraph(COVER_DATE_TEXT + _GUARD_COVER_TEXT,
                ParagraphStyle("t4", parent=S["pS"], textColor=colors.HexColor("#9FBAAB"),
                               fontSize=9)))
    # The cover used to print the ten highest ranked in a table here. It was
    # dropped: the same ranking stands a page later in section 1, complete and
    # with every column, and printing its top on the cover made the reader
    # meet the list twice and compare two cuts of it before the report had
    # said what it measures. What the cover answers is how much was examined,
    # as of when, and on what frame -- the ranking itself belongs in section 1.
    # Down past the dark band, which page_cover paints to a fixed 118 mm and
    # which now holds the title, the count and the dating and nothing else.
    # The two lines below it are the only thing left on the cover, and they
    # belong on the white the way they always did.
    A(Spacer(1, 47 * mm))
    A(Paragraph("Budgetram: 12,0 Mkr för bud och omedelbar renovering. Kontantinsats 5,7 Mkr.<br/>"
                "Analys framtagen av Claude (Opus 5). Läs förbehållet på sista sidan.", S["fot"]))

    A(NextPageTemplate("normal"))
    A(PageBreak())


S["formel"] = ParagraphStyle("formel", fontName=HEAD_BOLD, fontSize=9.6, leading=15.5,
                             textColor=DARK, alignment=TA_CENTER)
S["formel_s"] = ParagraphStyle("formel_s", fontName=F, fontSize=8.2, leading=12,
                               textColor=GREY, alignment=TA_CENTER)


def concepts(A):
    """Begreppssidan, onumrerad, mellan omslaget och avsnitt 1.

    Husanalysen har haft en sadan sida sedan lange och den ar hamtad darifran,
    men inte avskriven. Fram till 2026-09-24 hade den har rapporten en enda rad
    dar husets har tre: modellen producerade ett tal, budtaket var J_hog, och tre
    rader hade varit tva namn pa samma tal. Nu producerar den tva -- bedomt
    slutpris och motiverat varde, skilda at av foreningsavdraget och bostadens
    renovering -- och sidan har husets tre rader. Den tredje, maxbudet, ar samma
    tal som det motiverade vardets ovre grans. Det ar uppdragsgivarens val att
    trycka det anda, och darfor star det i dess definition var det kommer ifran.
    Husets budgetarm finns inte har: budtaket galler aven over ramen.

    Sidan ar en uppslagstavla och inte ett andra metodavsnitt. Den definierar;
    avsnitt 2 redovisar underlaget, skattningarna och deras svagheter. Darfor
    slapper ocksa fotnoten under rangordningen i avsnitt 1 sin egen definition
    av bedomt slutpris och hanvisar hit: samma mening pa tre stallen blir forr
    eller senare tre olika meningar.

    Talen hamtas ur modellen vid korning, precis som i avsnitt 2. En
    begreppsforklaring som beskriver en aldre version av modellen ar varre an
    ingen alls, eftersom den lases som ett besked om vad koden gor.
    """
    A(band_heading("Begrepp och hur de används"))
    A(Spacer(1, 5 * mm))
    A(P("Rapporten använder ett tiotal begrepp som betyder något bestämt och inte något ungefärligt. "
        "Här står vad de betyder och var de kommer ifrån. Siffrorna i den här tabellen är inte "
        "inskrivna utan räknas fram ur underlaget varje gång rapporten byggs — de beskriver alltså "
        "den modell som faktiskt producerat talen i resten av dokumentet. <b>Hur väl underbyggd "
        "varje term är</b>, och var materialet är tunt, står i avsnitt 2.", "lead"))
    A(Spacer(1, 3 * mm))

    _fg = FG.underlag()
    # Formeln en gang, i sin helhet men utan stegarna, taken och konstanterna --
    # de star som egna rader nedan och i avsnitt 2. Det lasaren ska kunna se har
    # ar vilka storheter som ingar och i vilken ordning de verkar.
    _box = Table([
        [Paragraph("Så räknas priset fram, i tre lager", S["h3"])],
        [Paragraph("justerat pris&nbsp;=&nbsp;[ slutpris + Δboarea + Δbyggnadsepok + "
                   "Δutrustning ]<br/>× tidsfaktor × våningsfaktor × avgiftsfaktor "
                   "× objektsfaktor", S["formel"])],
        [Paragraph("utgångsprisläsning&nbsp;=&nbsp;bostadens utgångspris × jämförelseobjektets "
                   "slutpris&nbsp;/&nbsp;dess utgångspris", S["formel"])],
        [Paragraph("Varje jämförbart slutpris räknas om till den här bostadens egenskaper, och de som har "
                   "ett utgångspris läses en gång till genom bostadens eget. "
                   "Bedömt slutpris&nbsp;=&nbsp;J_låg–J_hög, 25:e till 75:e percentilen av båda "
                   "läsningarna, som väger hälften var &nbsp;·&nbsp; median&nbsp;=&nbsp;förväntat slutpris", S["formel_s"])],
        [Paragraph("motiverat värde&nbsp;=&nbsp;J&nbsp;−&nbsp;föreningsavdrag&nbsp;−&nbsp;"
                   "(%s&nbsp;×&nbsp;akut + %s&nbsp;×&nbsp;värdehöjande renovering)"
                   % (num(VL.VIKT_AKUT, 1), num(VL.VIKT_VARDEHOJANDE, 1)), S["formel"])],
        [Paragraph("maxbud&nbsp;=&nbsp;det motiverade värdets övre gräns", S["formel_s"])],
    ], colWidths=[W])
    _box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.6, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 2), (-1, 2), 6),
    ]))
    A(_box)
    A(Spacer(1, 5 * mm))

    _rader = [
     ("Bedömt slutpris",
      "Vad marknaden sannolikt betalar: 25:e till 75:e percentilen av två läsningar av samma "
      "jämförelseobjekt, de justerade beloppen och utgångsprisläsningen, J_låg–J_hög. Medianen "
      "redovisas som <b>förväntat slutpris</b>. Det är det tal provet "
      "mot de sålda bostäderna mäter, och det innehåller bara termer som går att pröva mot "
      "vad som faktiskt betalats."),
     ("Motiverat värde",
      "Vad bostaden är värd <b>för er</b>: det bedömda slutpriset minus föreningsavdraget och "
      "bostadens egen renovering. Det är en utsaga om bostaden och ingenting annat — det tar "
      "ingen hänsyn till er ram, och får gärna ligga över både den och utgångspriset, som "
      "når det bara som en av det bedömda slutprisets två läsningar. "
      "<b>Motiverat mittvärde</b> är det förväntade slutpriset med samma avdrag, "
      "intervallets motsvarighet till medianen; det är talet rangordningen trycker, och det "
      "styr varken maxbudet eller någon flagga. "
      "Ligger det motiverade värdets övre gräns under det förväntade slutpriset blir ni "
      "sannolikt överbjudna, och det står i bandet under bilderna."),
     ("Maxbud",
      "Det motiverade värdets övre gräns, och ingenting annat: inget påslag för högt läge och "
      "ingen budgetspärr. Ligger det över er ram står det så i bandet, men taket sänks inte "
      "— ramen säger vad ni har råd med, maxbudet vad bostaden är värd."),
     ("Fin och grov pool",
      "Den fina poolen är kvarteret där bostaden faktiskt handlas och ger jämförelseobjekten; "
      "den grova är stadsdelen och används bara för att gruppera pooler när marginalvärden "
      "skattas. Underlaget är %s slutpriser i %s kvarter. Ett stadsdelssnitt döljer att "
      "enskilda stråk ligger tiotals procent över eller under det."
      % (num(_U["n"]), spell(_U["pooler"]))),
     ("Tidsfönster och storleksband",
      "Jämförelseobjekten tas ur bostadens eget kvarter inom %d månader och ±%d %% av boarean, "
      "med rumsantal inom ±1. Räcker det inte till %s objekt vidgas först tiden (%s månader) och "
      "därefter bandet (%s). Tid före storlek: ett äldre slutpris går att räkna upp, ett "
      "bredare band tar in bostäder som är något annat. Som mest används de %d närmaste. "
      "<b>Varje vidgning flaggas i objektets avsnitt.</b>"
      % (VL.WINDOW_LADDER[0], round(100 * VL.BAND_LADDER[0]), spell(VL.TARGET_COMPARABLES),
         " och ".join(str(f) for f in VL.WINDOW_LADDER[1:]),
         " och ".join("±%d %%" % round(100 * x) for x in VL.BAND_LADDER[1:]), VL.CAP)),
     ("Utgångsprisläsning",
      "Varje jämförelseobjekt som har både utgångspris och slutpris läses en gång till: bostadens "
      "eget utgångspris gånger vad objektet gick för mot sitt — <i>med den konkurrens det objektet "
      "fick går den här för så mycket</i>. Mäklaren har satt utgångspriset med bostaden framför sig "
      "och ser det jämförelserna inte kan se: ljus, utblick och skick. Läsningen justeras därför "
      "inte för någonting, och den behöver ingen tidsfaktor, eftersom båda priserna hör till samma "
      "affär. I materialet gick hälften av bostäderna mer än %s %% över utgångspriset. De två "
      "läsningarna <b>väger hälften var</b>, hur många värden var och en än har, och vikten är "
      "vald och inte skattad. Har färre än %s av jämförelseobjekten båda priserna läses "
      "marginalen över utgångspriset av hela materialet i stället, och saknar bostaden "
      "utgångspris vilar prisbilden på jämförelserna ensamma. Båda står i bandet."
      % (num(100 * (_OB["median"] - 1), 1), spell(VL.asking.MIN_RATIOS))),
     ("Datahorisont",
      "Tidsfönstret och tidsfaktorn räknas mot underlagets sista slutpris, %s, och aldrig mot "
      "dagens datum. Samma underlag ger därmed samma siffror oavsett när rapporten byggs — "
      "följde ankaret klockan skulle urvalet svälta när hämtningen blir gammal, och inaktualitet "
      "skulle synas som en marknadsrörelse."
      % _date_text(_U["horisont"].isoformat())[len("den "):]),
     ("Marginalvärde per kvm",
      "Vad en kvadratmeter till är värd: <b>%s kr</b>, skattat med minstakvadratmetod på en "
      "poolad regression över innerstadens %s kvarter — gemensam lutning, en konstant per "
      "kvarter (n = %s, R² = %s). Lutningen rör sig ±%s %% när ett kvarter i taget utelämnas. "
      "Kvarter utanför innerstaden har egna skattningar."
      % (num(round(_R["k_boa"], -2)), spell(_R["pooler"]), num(_R["n"]), num(_R["r2"], 2),
         num(_R["loo_spann_pct"], 1))),
     ("Byggnadsepok",
      "Avläst ur materialets egna medianer per epok och tillämpad i steg, inte som en rät linje "
      "genom åren: fallet är monotont men ojämnt. En linje hade lagt på värde för varje år bakåt "
      "även inom en epok där marknaden inte gör någon skillnad alls."),
     ("Utrustning",
      "Hiss, balkong och öppen spis, skattade ur de jämförelseobjekt där Booli redovisar dem. "
      "Justeringen görs bara när både bostaden och jämförelseobjektet har en redovisad lista: "
      "källan anger vad som finns, inte vad som saknas, så en tom lista betyder <i>vet ej</i> och "
      "inte <i>inget</i>."),
     ("Våningsfaktor",
      "Ett avdrag på %s %% för gatuplan och ingenting mer — medianpriset per kvadratmeter är "
      "platt från plan två och uppåt, så jämförelserna lägger inget på för höjd. Det marknaden "
      "ändå betalar för ljus och utblick högt upp når prisbilden genom utgångsprisläsningen och "
      "inte genom en våningsterm. Att högt läge är värt mycket för er vägs dessutom i "
      "rangordningen."
      % num(abs(100 * _V["niva"][0]), 1)),
     ("Avgiftsfaktor",
      "En låg månadsavgift är betald i priset. Kapitaliseras med %s kr i pris per krona avgift, "
      "kapat till ±%d %%. Siffran är <b>antagen och inte skattad</b>: regressionens egen "
      "avgiftskoefficient bär samvariationen och inte avgiftens egen verkan, och den byter tecken "
      "med underlaget."
      % (num(VL.FEE_CAPITALISATION), round(100 * VL.FEE_CAP))),
     ("Föreningsavdrag",
      "Föreningens ekonomi, som i en bostadsrätt är köparens, dragen i det motiverade värdet och "
      "inte i det bedömda slutpriset — provet mot de sålda ser ingen skillnad med och utan den, "
      "så marknaden betalar inte synbart för den. Två halvor: <b>skulden</b> mätt mot "
      "materialets median på %s kr/kvm över de %s föreningar vars underlag är läst, och "
      "<b>kommande underhåll</b> — stam, fasad, fönster, tak — mätt mot medianens %s kr/kvm i "
      "ofinansierat behov. Ett stambyte som ligger bakom föreningen ger alltså ett påslag och ett "
      "som ligger framför den ett avdrag. Båda slår igenom med %d %%, tillsammans kapade till "
      "±%d %% av det bedömda slutpriset. <b>Justeringen är ensidig</b> — jämförelseobjektens föreningar är okända för oss, "
      "så den går från <i>typisk förening i kvarteret</i> till <i>den här föreningen</i>. Det som "
      "inte är läst justeras inte alls och räknas som genomsnittligt, utskrivet i objektets avsnitt."
      % (num(_fg["referens"]), spell(_fg["n"]), num(_fg["u_referens"]),
         round(100 * FG.KAPITALISERING), round(100 * FG.TAK))),
     ("Renoveringsavdrag",
      "Bostadens egen renovering — ytskiktet och inåt, det enda en bostadsrättshavare äger. "
      "Akut arbete, som måste göras inom två år och inte köper något, väger %s; värdehöjande "
      "— kök, badrum, ytskikt — väger %s, eftersom det mesta kommer tillbaka i värde och ni gör "
      "arbetet själva. Bara ett prissatt utbyte av något befintligt räknas; ett tredje rum, en "
      "eldstad eller en terrass är möjligheter och inte brister. Tak, stammar och fasad är "
      "föreningens och ligger i föreningsavdraget. Där skicket inte går att bedöma räknas "
      "ingenting, och det står i bandet."
      % (num(VL.VIKT_AKUT, 1), num(VL.VIKT_VARDEHOJANDE, 1))),
     ("Föreningens betyg",
      "<b>Mycket stark, Stark, Medel, Svag eller Mycket svag</b> — föreningen som kriterium i "
      "rangordningen, inte i priset. Avdraget ovan är ett väntevärde och ligger redan i det "
      "motiverade värdet; betyget väger det värdet inte kan bära, alltså risken runt "
      "väntevärdet: hög skuld, underhåll framför sig som sparandet inte täcker, en räntechock "
      "inom ett år och en aviserad avgiftshöjning som inte syns i annonsen. Varje mått ger en "
      "styrka eller en svaghet mot materialets egna kvartiler. Fler styrkor än svagheter ger "
      "Stark, fler svagheter än styrkor Svag och lika många Medel; <i>Mycket</i> kräver minst "
      "%s åt samma håll. En förening vars skuld inte är läst får <b>Okänd</b>, som i "
      "rangordningen väger som Svag: ovisshet är en nackdel i sig. Bredvid betyget står en "
      "<b>poäng</b> från 0 till 10 som ordnar föreningarna inom samma betyg — Mycket svag "
      "ligger mellan 0 och 2, Svag mellan 2 och 4 och så vidare, så att poäng och betyg aldrig "
      "säger emot varandra. Den räknas på samma mått men tar med hur långt varje mått ligger "
      "från materialets mitt, också där det inte räcker till en styrka eller svaghet. I "
      "rangordningen skiljer poängen bara bostäder åt som står lika i allt som kommer före "
      "föreningen; summan räknas på betyget."
      % spell(FG.TROSKEL)),
     # The criteria are defined here and nowhere else; the table in section 1
     # and the fact boxes print the grades, and section 4 compares them.
     ("Rangordningens kriterier",
      "Rangordningen räknas fram ur fem kriterier. <b>Ljusinsläpp</b> (Utmärkt, Mycket god, God, "
      "Måttlig eller Mindre god) — först hur öppet det är framför fönstren, där vatten, park, "
      "fält och takåsar räknas som öppet och en gårdsfasad inte, sedan väderstrecken och "
      "fönsterytan; våningen räknas bara så långt den friar utsikten. <b>Natur i utsikten</b> "
      "(Utmärkt, Mycket god, God, Måttlig eller Svag). <b>Föreningens betyg</b>, ovan. "
      "<b>Uterum</b> (Stor terrass, Stor balkong, Balkong eller Ingen; en fransk balkong och en "
      "gemensam takterrass räknas inte, en egen uteplats på marken räknas som terrass). "
      "<b>Eldstad</b> (Fungerande, Möjlig eller Ingen; en eldstad annonsen inte nämner finns "
      "inte). Stegen på varje skala räknas som lika stora, och vikten är poängen för hela skalan, "
      "sämst till bäst: %s. Det ger att %s — en kort skala väger alltså inte mindre bara "
      "för att den har färre steg. %s Lika poäng skiljs åt kriterium för kriterium i den ordningen — "
      "vid föreningen först på betyget, sedan på dess poäng — "
      "och <b>ramen</b> avgör först när allt annat är lika. Natur som inte gått att bedöma räknas "
      "som Svag. Hiss väger inte. Graderna är satta för hand mot annonsens bilder och "
      "planritning, inte tagna ur Boolis utrustningslista."
      % (WEIGHTS_TEXT, STEP_TEXT, UNEVEN_TEXT)),
     ("Objektsfaktor",
      "En dokumenterad procentsats för namngivna, bestående egenskaper som modellen inte kan se — "
      "%s av objekten har en, och var och en är motiverad i klartext i objektets avsnitt. Det som "
      "ryms i någon annan term får inte räknas här igen. Den läggs bara på de justerade beloppen: "
      "utgångspriset bär redan egenskapen."
      % spell(len(VL.OBJECT_FACTOR))),
     ("Sålda i samma hus",
      "En affär i samma trapphus har samma läge, hus, förening, epok och hiss — bara lägenheten "
      "skiljer. Finns minst %s sådana väger de %s gånger så tungt som en rad ur kvarteret i "
      "övrigt. Finns bara en redovisas den vid sidan av prisbilden utan att styra den: en enskild "
      "affär kan lika gärna spegla en ovanligt fin bostad som en ovanligt ivrig köpare."
      % (spell(VL.SAME_BUILDING_MIN), spell(VL.SAME_BUILDING_WEIGHT))),
     ("Tunt underlag",
      "Räcker inte heller det vidaste steget till %s jämförelseobjekt används medianen ±%d %% i stället "
      "för percentilerna, och <b>rapporten skriver ut att underlaget är tunt</b>."
      % (spell(VL.MIN_COMPARABLES), round(100 * VL.THIN_SPREAD))),
     ("Träffsäkerhet",
      "%s av de analyserade bostäderna är sålda och är modellens facit. Räknat <b>utan bostadens "
      "egen försäljning</b> i underlaget hamnar modellens median i snitt inom %s %% av det som "
      "faktiskt betalades, och %s av affärerna hamnade inom J_låg–J_hög. Med jämförelserna "
      "ensamma, utan utgångsprisläsningen, är felet %s %%."
      % (spell(_B["n"]).capitalize(), num(_B["medelfel"], 1), spell(_B["inom"]),
         num(_B["medelfel_jmf"], 1))),
     ("Nedtonade objekt",
      "Bostäder i den sparade listan vars annons är borttagen. De redovisas med bilder, fakta "
      "och prisbedömning men <b>utan budstrategi</b>, och avsnitt som handlar om vad ni ska "
      "göra räknar inte över dem. En såld bostad redovisas inte alls; dess slutpris prövas "
      "mot modellen med de andra sålda."),
     ("Urval",
      "De bostäder i listan som inte har visats före %s analyseras, med eller utan planerad "
      "visning, snart till salu eller till salu. Av dem rangordnas och redovisas de "
      "vars förening har betyget Medel eller bättre – Okänd räcker inte; de övriga nämns med "
      "skälet. Källförteckningen omfattar alla analyserade, och provet mot de sålda hela "
      "materialet."
      % START_TEXT),
     ("Grundkrav och ram",
      "Föreningen ska äga marken: tomträtt placerar bostaden sist i rangordningen, med "
      "motiveringen utskriven där den redovisas. Ramen är %s Mkr för bud plus kritisk och "
      "omedelbar renovering, med %s Mkr i kontantinsats."
      % (num(BUDGET / 1e6, 1), num(CASH / 1e6, 1))),
    ]
    _t = Table([[Paragraph(a, S["cellB"]), Paragraph(b, S["cell"])] for a, b in _rader],
               colWidths=[38 * mm, W - 38 * mm], hAlign="LEFT")
    _t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -2), 0.35, RULE),
    ]))
    A(_t)
    A(PageBreak())


# The ranking row in section 1. The band under each property's pictures
# repeated it column for column until 2026-09-24; it now has two rows of its
# own (verdict_band), the grades in this table's order and the price in its
# three layers. The table keeps one price column, the justified value: it is
# what the property is worth to you, which is what a ranking of your own
# criteria is read beside, and every printed property has one -- the
# out-of-play have no maximum bid. It prints the middle figure and not the
# range, as the house analysis does: one number per row reads down the
# column, and the range stands under each property's pictures.
#
# The viewings stand next to the name (uppdragsgivarens beslut 2026-10-16):
# since the run has no end date, the table is also the calendar, and a flat
# with no date yet says so rather than leaving the cell blank.
RANK_COLUMNS = ["#", "Objekt", "Visning", "Motiverat mittvärde, Mkr",
                "Ljus", "Natur", "Uterum", "Eldstad", "Förening"]
RANK_WIDTHS = [0.040, 0.185, 0.140, 0.090, 0.100, 0.100, 0.110, 0.095, 0.120]


def request_mark(s_):
    """'Tillagd på begäran', '... – inte på Booli', or '' for a flat in the run by its viewing."""
    if s_ not in ON_REQUEST:
        return ""
    return "Tillagd på begäran" + ("" if visning.on_booli(BY_SLUG[s_]) else " – inte på Booli")


def rank_row(s_):
    """The property's row in the ranking table: the name and viewings as markup, the rest as text."""
    o = BY_SLUG[s_]
    _name = "<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>" % (
        o["name"], o["district"].split(",")[0])
    if request_mark(s_):
        _name += "<br/><font size=7 color='#5A6560'><i>%s</i></font>" % request_mark(s_)
    if is_out_of_play(s_):
        _name += "<br/><font size=7 color='#5A6560'>%s</font>" % outcome_short(s_)
    return [str(FEATURED.index(s_) + 1), _name,
            _viewing_text(s_, short=True) or _no_viewing_text(s_),
            mkr(o["v_med"]), o["light_rating"], _GREEN_RATING[s_],
            FACTS.UTERUM[s_][0], FACTS.ELDSTAD[s_][0], betyg_text(s_)]


def summary_and_ranking(A):
    """Section 1, printed as "Sammanfattning och rangordning"."""
    A(band_heading("Sammanfattning och rangordning", "1"))
    A(Spacer(1, 5 * mm))
    _viewed, _extra = BY_LIST, BY_REQUEST
    _off_booli = [o for o in _extra if o in OFF_BOOLI]
    _asked = [s_ for s_ in RANK_ALL if s_ in ON_REQUEST]
    A(P("<b>%s bostäder står i den sparade listan på Booli</b> den %s, och <b>%s av dem har "
        "inte visats före %s</b>, med eller utan planerad visning.%s Rapporten gäller de %s: "
        "de är analyserade hela vägen, och <b>%s klarar "
        "urvalet</b> — en förening med betyget Medel eller bättre — och redovisas här, "
        "rangordnade%s. De övriga står kort uppräknade under "
        "rangordningen, med skälet. "
        "%s%s <b>%s av de %s redovisade återstår att ta ställning till</b>."
        % (spell(len(IN_LIST) + len(FACTS.EJ_ANALYSERADE)).capitalize(), LIST_DATE_TEXT,
           spell(len(_viewed)), START_TEXT,
           ((" Därtill har ni bett om ytterligare en bostad, som analyseras oavsett visning "
             "och plats i listan%s." % (" och inte finns på Booli" if _off_booli else ""))
            if len(_extra) == 1 else
            (" Därtill har ni bett om ytterligare %s bostäder, som analyseras oavsett visning "
             "och plats i listan%s." % (spell(len(_extra)),
                                        "; %s av dem finns inte på Booli"
                                        % ("en" if len(_off_booli) == 1 else spell(len(_off_booli)))
                                        if _off_booli else ""))
            if _extra else ""),
           spell(len(OBJECTS)), spell(len(RANK_ALL) - len(_asked)),
           (", tillsammans med %s på er begäran, som redovisas oavsett föreningens betyg"
            % ("den" if len(_asked) == 1 else "de %s" % spell(len(_asked)))) if _asked else "",
           ("Av de redovisade står %s <b>nedtonade</b>, med bilder, fakta och prisbedömning "
            "men utan budstrategi: de står kvar i listan men går inte att köpa, och ett råd om "
            "ett bud som inte kan läggas är ingen uppgift. " % spell(len(FEATURED_OUT)))
           if FEATURED_OUT else "",
           SOLD_IN_LIST_SENTENCE, spell(len(RANK)).capitalize(),
           spell(len(FEATURED))), "lead"))
    A(P("%s%s I en bostadsrätt äger man ytskiktet och inåt, så de tunga posterna sitter i "
        "föreningen: tak, stammar, fasad och grund. Det är därför föreningens ekonomi och "
        "underhållsplan som bär den största risken i den här rapporten, inte bostadens skick."
        % (("Av de %s innehas %s med tomträtt — %s — och faller därmed på ert grundkrav. "
            % (spell(len(RANK)), spell(len(LEASEHOLD)),
               _name_list_of([dict(name="%s (%s)" % (o["association"], o["name"]))
                              for o in LEASEHOLD]))) if LEASEHOLD else "",
           _renovation_summary())))
    A(P(FRAME_SENTENCE))
    # Generated and not handwritten (2026-10-11): the selected set changes with
    # every viewing period, and a sentence naming properties by hand names the
    # wrong ones a week later.
    _grades = {}
    for s_ in RANK:
        _grades.setdefault(FG.betyg(s_)["betyg"], []).append(BY_SLUG[s_])
    A(P("<b>Föreningarna skiljer mer än bostäderna.</b> %s Skulden och de stambyten som ligger "
        "framför föreningarna prissätts av föreningsavdraget; upplåtelseformen, lånens villkor och "
        "det som inte är nedskrivet gör det inte, och de vägs i stället i föreningens betyg och i "
        "rangordningen. Betyget och vad det vilar på står per förening i avsnitt 5. %s saknar "
        "dessutom utgångspris helt."
        # Every grade and not only the passing ones: a flat on request is
        # printed whatever its association's grade.
        % (" ".join("Betyget %s har %s." % (g, _name_list(_grades[g]))
                    for g in FG.BETYG if g in _grades),
           NO_PRICE_SHARE.capitalize())))
    A(P("<b>Marknaden betalar inte för höjd, men för ljuset.</b> "
        "Medianpriset per kvadratmeter är i praktiken platt från plan två och uppåt i "
        + num(_V["n_tot"]) + " undersökta försäljningar, och det enda som syns är ett avdrag på "
        + num(abs(100 * _V["niva"][0]), 1) + " % för "
        "gatuplan. De sålda bostäderna säger ändå något annat om just det ni letar efter: "
        + _bright_sentence() + ". Ni konkurrerar alltså med en budgivarskara som jagar samma "
        "egenskap. Prisbilden tar in en del av det genom utgångspriset, som mäklaren satt med "
        "bostaden framför sig, men inte genom ett påslag för höjd — det finns ingen våningsterm, "
        "varken i värderingen eller i maxbudet. Ljuset väger dessutom i rangordningen, och "
        "våningen bara så långt den friar utsikten."))
    A(Spacer(1, 2 * mm))

    # The bid ceiling and the land tenure stood here until 2026-09-20. Both are
    # answered elsewhere and at greater length -- the ceiling in each property's own
    # section and in the bid strategy, the tenure in the association table in section
    # 5 -- and the tenure column besides said the same thing on every row that is
    # printed: the ranking puts the leaseholders in its tail, and none of them
    # reaches the featured fifteen. The association belongs in the overview, though:
    # the purchase price is paid once and the association is paid every month.
    #
    # It was shown as the solidity until 2026-09-23 and is now shown as the
    # association's grade. The solidity measures mostly when the association
    # bought its building, and in the overview it read as a verdict on strength
    # that it cannot carry; the grade is the ranking's own criterion, and a table
    # that shows what the order rests on should show that. The solidity stays in
    # the association table in section 5, with the footnotes it needs.
    #
    # The columns after the price are the ranking's five criteria, one column
    # each, so that the table shows everything the order is computed from.
    # Rooms/area and the asking price stood here until 2026-09-24: neither is a
    # criterion, both are in each property's own fact box, and the asking price
    # is an advertisement and not a price assessment.
    _r = [list(RANK_COLUMNS)]
    for s_ in FEATURED:
        _row = rank_row(s_)
        _row[1] = Paragraph(_row[1], cell_style(s_))
        # One viewing per line, at the table's own 7 pt: the cell has to be
        # markup for the line breaks, and a Paragraph keeps its style's size.
        _row[2] = Paragraph(_row[2], ParagraphStyle(
            "visning", parent=cell_style(s_), fontSize=7.0, leading=7.0 * tables.LEADING))
        _r.append(_row)
    A(table(_r, [W * w for w in RANK_WIDTHS],
             align={0: "CENTER", 3: "RIGHT"}, fontsize=7.0,
             damp=damped_rows(FEATURED),
             links={i: anchor(s_) for i, s_ in enumerate(FEATURED)}))
    A(Spacer(1, 3 * mm))
    A(Paragraph("Motiverat mittvärde, och de övriga begreppen i tabellen, är definierade under "
                "<i>Begrepp och hur de används</i> först i rapporten; bedömt slutpris, motiverat "
                "värde och maxbud står under varje bostads bilder, och budstrategin i avsnitt %s säger vad som "
                "bjuds på vägen mot maxbudet. "
                "Förening är föreningens betyg, rangordningens eget mått på den risk i föreningens ekonomi som "
                "föreningsavdraget i det motiverade värdet inte bär — skuld, underhåll, räntechock och aviserade "
                "höjningar — och vad det vilar på står per förening i avsnitt 5. Soliditeten "
                "ingår medvetet inte: den mäter mest när föreningen köpte sitt hus, och den står "
                "i föreningstabellen i avsnitt 5 med de förbehåll den behöver. "
                "Mot de %s sålda objekten träffar modellen i snitt inom %s %%."
                % (NR_RECOMMENDATION, spell(_B["n"]), num(_B["medelfel"], 1)), S["fot"]))
    A(Spacer(1, 4 * mm))

    A(P("Rangordningen räknas fram ur er egen kravlista. Tyngst väger mycket naturligt ljus, "
        "helst genom fönster mot något öppet – vatten, park, fält eller takåsar – och därefter "
        "natur i utsikten, föreningens betyg, alltså den risk i föreningens ekonomi som priset "
        "inte bär, balkong eller terrass och en eldstad: %s. Ramen på %s Mkr avgör bara mellan "
        "bostäder med samma poäng. En förening som äger marken är ett grundkrav, och "
        "renoveringsbehov räknas inte emot en bostad." % (STEP_TEXT, num(BUDGET / 1e6)), "h3"))
    for i, s_ in enumerate(FEATURED, 1):
        o = BY_SLUG[s_]
        _land = (" <font color='#5A6560'>(%s)</font>" % outcome_short(s_)) if is_out_of_play(s_) else ""
        # The whole entry links to the property's own section, as the row in
        # the table above does. No colour and no underline: the report is read
        # on paper as often as on a screen, and a tinted list would say "web
        # page" on both.
        A(Paragraph('<a href="#%s"><b>%d. %s, %s</b>%s — %s</a>'
                    % (anchor(s_), i, o["name"], o["district"].split(",")[0],
                       _land, RANK_REASONS[s_]),
                    S["li_d"] if is_out_of_play(s_) else S["li"], bulletText="\u25aa"))

    # The flats the start selects that did not make the selection. Named,
    # with the reason, because they are in the saved list: a flat the reader
    # knows is for sale and cannot find in the report reads as an oversight.
    if REJECTED:
        A(Spacer(1, 3 * mm))
        A(P("Analyserade men utanför urvalet", "h3"))
        A(P("De här bostäderna har inte visats före %s och är analyserade på samma sätt som "
            "de redovisade, men klarar inte urvalet och har därför inget eget avsnitt."
            % START_TEXT, "pS"))
        for o in OBJECTS:
            if o["slug"] in REJECTED:
                A(Paragraph("<b>%s, %s</b> — %s. %s"
                            % (o["name"], o["district"].split(",")[0],
                               " och ".join(REJECTED[o["slug"]]), _viewing_sentence(o["slug"])),
                            S["li_d"], bulletText="\u25aa"))

    A(PageBreak())


def method_and_sources(A):
    """Section 2, printed as "Metod, källor och förutsättningar"."""
    A(band_heading("Metod, källor och förutsättningar", "2"))
    A(Spacer(1, 5 * mm))
    _k = [["Objekt", "Årsredovisning", "Energideklaration", "Föreningsuppgifter", "Anmärkning"]]
    # The coverage table lives in facts.py: it is handwritten fact base, and
    # document_set.py checks it against docs/ without building the report.
    _sources = DOCUMENT_COVERAGE
    # The table and the totals concern the properties that can still be bought,
    # that is RANK and not the whole ranking.
    #
    # The reason is what the table is for. It answers what evidence an assessment of
    # the association rests on ahead of a bid -- and the out-of-play properties have
    # no such assessment in this version: their section is the short one, without key
    # figures, maintenance plan and risk list. Listing them in a coverage table for
    # evidence the report does not present would be promising a review that does not
    # exist.
    #
    # The entries in DOCUMENT_COVERAGE are kept all the same when a property falls
    # out of the list (see facts.py); it is the table's selection that is trimmed,
    # not the fact base.
    _COVERAGE = [s_ for s_ in RANK if s_ in _sources]
    # A new build has no accounts yet, and its first column names the cost
    # calculation instead (facts.DOCUMENT_COVERAGE). It is read, but it is not
    # a set of accounts, and counting it as one would say so.
    _CALCULATIONS = [s_ for s_ in _COVERAGE if _sources[s_][0].lower().startswith("kostnadskalkyl")]
    COUNT_ACCOUNTS = sum(1 for s_ in _COVERAGE
                         if "läst" in _sources[s_][0] and s_ not in _CALCULATIONS)
    COUNT_CALCULATIONS = sum(1 for s_ in _CALCULATIONS if "läst" in _sources[s_][0])
    COUNT_CERTIFICATES = sum(1 for s_ in _COVERAGE if "äst" in _sources[s_][1])
    A(P("Objektslistan är hämtad ur den sparade listan på Booli den %s, och av den analyseras "
        "de bostäder som inte har visats före %s, enligt annonsens visningskalender på "
        "Booli och de visningar som setts där tidigare: %s bostäder.%s "
        "För varje objekt har %s byråns egen annonssida lästs, inklusive de "
        "strukturerade objektsdata som byråernas system publicerar (Vitec, Fasad, Kowboy och "
        "motsvarande). Där föreningens årsredovisning och energideklaration funnits tillgängliga "
        "som öppna PDF-filer har de laddats ned och lästs i sin helhet; ett par av dem har hämtats "
        "från föreningens egen hemsida, eftersom byrån inte publicerar dem. Av "
        "årsredovisningarna är flera inskannade bilder utan textlager och har lästs sida för sida, "
        "och några är satta med teckensnitt utan teckentabell och har avkodats tecken för tecken; "
        "i båda fallen har talkolumnerna stämts av mot noterna. Där en förening saknar bokslut "
        "helt — nybildade föreningar och en bostad som ligger 'på förhand' — har den ekonomiska "
        "planen lästs i stället, och för nyproduktion som ännu inte har någon plan "
        "kostnadskalkylen. Båda är prognoser upprättade av styrelsen, inte utfall granskade av "
        "en revisor, och de bedömningarna ska läsas med den skillnaden i minnet; betyget säger "
        "det där det vilar på en av dem."
        % (LIST_DATE_TEXT, START_TEXT, spell(len(BY_LIST)),
           (" Därtill analyseras %s som ni bett om, oavsett visning och plats i listan."
            % ("en bostad" if len(BY_REQUEST) == 1 else "%s bostäder" % spell(len(BY_REQUEST))))
           if BY_REQUEST else "",
           # A flat known only from its agency has no Booli advert to have read.
           "både Booli-annonsen och" if not OFF_BOOLI else
           "Booli-annonsen, där det finns en, och"), "p"))
    # The selection, said once and in the one place a reader asks what decided
    # it. The figures are counted and never written down: a rule described by
    # hand goes on describing the old one after it moves.
    _asked = [s_ for s_ in RANK_ALL if s_ in ON_REQUEST]
    A(P("<b>Rapporten redovisar de %s av dem som klarar urvalet:</b> föreningens betyg ska vara "
        "Medel eller bättre. En förening vars "
        "ekonomi inte gått att läsa har betyget Okänd och klarar inte urvalet. De %s som faller "
        "bort är analyserade på samma sätt, med samma källor och samma kontroller, och står "
        "uppräknade med skälet under rangordningen i avsnitt 1 — men de har inget eget avsnitt, "
        "och de avsnitt som handlar om vad ni ska göra räknas inte över dem.%s Bostäder i listan "
        "som visats före %s är inte analyserade i den här rapporten%s."
        % (spell(len(RANK_ALL) - len(_asked)), spell(len(REJECTED)),
           # The selection is not applied to a flat on request: the point of
           # asking is to see it. Said here because this is where the rule is.
           (" En bostad ni bett om att få analyserad prövas inte mot urvalet: den redovisas "
            "och rangordnas oavsett föreningens betyg, och är föreningen inte läst står det "
            "en varning i dess avsnitt." if _asked else ""),
           START_TEXT, ", utom de ni bett om" if BY_REQUEST else ""), "p"))
    # Which years the accounts are from is read off the table and not written
    # down: the set of properties changes with every viewing period.
    _old_years = sorted({m_.group(0) for s_ in _COVERAGE
                         for m_ in [re.match(r"20\d\d", _sources[s_][0])]
                         if m_ and m_.group(0) < "2025"})
    A(P("<b>%s årsredovisningar%s och %s energideklarationer har kunnat granskas direkt</b> för de "
        "%s redovisade bostäder som går att köpa.%s"
        % (num(COUNT_ACCOUNTS),
           (", %s %s" % (num(COUNT_CALCULATIONS),
                         "kostnadskalkyl" if COUNT_CALCULATIONS == 1 else "kostnadskalkyler"))
           if COUNT_CALCULATIONS else "",
           num(COUNT_CERTIFICATES), spell(len(_COVERAGE)),
           (" Det som skiljer dem åt är årtalet: några av föreningarna har inte publicerat något "
            "nyare bokslut än %s, och det framgår av tabellen nedan." % _or_list(_old_years))
           if _old_years else " Samtliga bokslut avser 2025."), "p"))

    for s_ in _COVERAGE:
        o = BY_SLUG[s_]
        a, b_, c_, d_ = _sources[s_]
        _k.append([o["name"], a, b_, c_, d_])
    A(table(_k, [W * 0.19, W * 0.17, W * 0.16, W * 0.19, W * 0.29]))
    A(Spacer(1, 3 * mm))
    A(Paragraph("Tabellen omfattar de %s redovisade bostäder som går att köpa. De %s som inte "
                "går att köpa redovisas med ett kortare avsnitt utan föreningsbedömning, och står "
                "därför inte här — deras dokumentunderlag finns i faktabasen, men rapporten "
                "granskar det inte."
                % (spell(len(_COVERAGE)), spell(len(FEATURED_OUT))), S["fot"]))
    A(Spacer(1, 4 * mm))

    A(P("Slutpriser", "h3"))
    A(P("Booli och Hemnet spärrar automatiserad åtkomst till sina detaljerade slutprissidor i olika grad. "
        "Slutprisunderlaget bygger därför på två källor som båda är publika: Boolis öppna slutprislistor per "
        "område (som gick att läsa) och Svensk Mäklarstatistik, som bygger på kontraktsdata direkt ur "
        "mäklarföretagens affärssystem och bearbetas av SCB. Samtliga enskilda försäljningar som citeras i "
        "rapporten är noterade mellan mars och september 2026 om inget annat anges."))


    def _median_sqm(key):
        """Medianpris per kvm i en fin pool - materialets eget svar pa 'vad betalar kvarteret?'."""
        import statistics
        rows = VL.read_pools()[key]["rader"]
        return statistics.median(r["pris"] / r["boa"] for r in rows if r.get("boa"))


    _POOL_MEDIAN = {k: _median_sqm(k) for k in VL.read_pools()}
    _POOL_MAX = max(_POOL_MEDIAN, key=lambda k: _POOL_MEDIAN[k])
    _POOL_MIN = min(_POOL_MEDIAN, key=lambda k: _POOL_MEDIAN[k])
    _POOL_SPREAD = 100 * (_POOL_MEDIAN[_POOL_MAX] / _POOL_MEDIAN[_POOL_MIN] - 1)
    _POOL_MAX = VL.read_pools()[_POOL_MAX]["namn"]
    _POOL_MIN = VL.read_pools()[_POOL_MIN]["namn"]

    _m = [["Område", "kr/kvm, 3 mån", "Snittpris, 3 mån", "Antal, 3 mån", "Förändring 3 mån",
           "kr/kvm, 12 mån", "Förändring 12 mån"]]
    _m += [
     ["Södermalm", "114 207 kr", "6 440 000 kr", "849", "+0,3 %", "110 795 kr", "+8,6 %"],
     ["Vasastan / Norrmalm", "133 779 kr", "8 541 000 kr", "684", "+2,1 %", "127 966 kr", "+10,3 %"],
     ["Östermalm", "128 286 kr", "7 569 000 kr", "526", "-1,1 %", "125 962 kr", "+7,7 %"],
     ["Kungsholmen", "112 116 kr", "5 950 000 kr", "609", "+0,2 %", "109 272 kr", "+6,9 %"],
     ["– varav Lilla Essingen*", "ca 95 000 kr", "ca 8 000 000 kr", "17", "n/a", "ca 94 000 kr", "n/a"],
     ["Nacka kommun", "60 001 kr", "4 367 000 kr", "585", "+2,5 %", "58 741 kr", "+3,0 %"],
     ["Solna kommun", "64 886 kr", "3 970 000 kr", "605", "-0,7 %", "64 142 kr", "+3,8 %"],
    ]
    _m += [["%s†" % v["namn"], num(round(_median_sqm(k), -2)) + " kr", "–", num(len(v["rader"])),
            "–", "–", "–"]
           for k, v in sorted(VL.read_pools().items(), key=lambda t: -_median_sqm(t[0]))]
    A(table(_m, [W * 0.19, W * 0.14, W * 0.16, W * 0.10, W * 0.14, W * 0.13, W * 0.14],
             align={1: "RIGHT", 2: "RIGHT", 3: "RIGHT", 4: "RIGHT", 5: "RIGHT", 6: "RIGHT"}))
    A(Paragraph("De sju översta raderna är Svensk Mäklarstatistik, avläst 2026-09-01 respektive "
                "2026-09-02 och 2026-09-05, med redovisningsdatum 2026-08-07. Nacka avser hela "
                "kommunen; Kvarnholmen ligger klart över kommunsnittet. "
                "* Mäklarstatistik redovisar inte Lilla Essingen separat; raden är beräknad av oss "
                "ur Boolis öppna slutprislista för området. "
                "<b>† De därefter följande raderna är rapportens egna delmarknader</b>, med "
                "medianpriset per kvadratmeter räknat ur samtliga slutpriser i respektive pool och "
                "antalet rader som underlag. De är den viktigaste upplysningen i tabellen, och skälet "
                "är just att de inte liknar stadsdelssnitten: <b>%s ligger högst och %s lägst</b>, en "
                "skillnad på %s %% mellan två kvarter som båda kallas innerstad i den övre halvan av "
                "tabellen. Det är i stråken bostäderna handlas, inte i stadsdelarna, och det är "
                "därför varje objekt värderas mot sin egen pool och aldrig mot stadsdelen. "
                "Poolernas medianer är råa och inte omräknade till någon bestämd storlek eller "
                "epok — de beskriver vad som faktiskt betalats i kvarteret, medan modellen i nästa "
                "avsnitt räknar om varje enskild rad till den bostad som värderas."
                % (_POOL_MAX, _POOL_MIN, num(_POOL_SPREAD, 0)), S["fot"]))
    A(Spacer(1, 4 * mm))

    A(P("Så har priset räknats fram", "h3"))
    A(P("Prisbilderna kommer ur en modell och inte ur en handbedömning. "
        "Underlaget är <b>%s slutpriser</b> hämtade ur Boolis öppna slutprislistor, fördelade "
        "på %s delmarknader — inte stadsdelar utan kvarter: Mariatorget, Katarina/Sofia, "
        "Birkastan, Nedre Östermalm och så vidare. Ett stadsdelssnitt döljer att enskilda stråk "
        "ligger 15–40 %% över eller under det, och det är i stråken bostäderna faktiskt handlas."
        % (num(_U["n"]), spell(_U["pooler"]))))
    A(P("För varje bostad väljs jämförelseobjekt ur dess eget kvarter, inom sex månader och "
        "±15 % av boarean, med rumsantal inom ±1. Räcker det inte till fem jämförelseobjekt "
        "vidgas först tidsfönstret till 12 och sedan 18 månader, och därefter storleksbandet till "
        "±25 och ±35 %. Tid vidgas före storlek: ett äldre slutpris går att räkna upp och kostar "
        "bara precision, medan ett bredare band tar in bostäder som faktiskt är något annat. När "
        "bandet vidgas börjar tidsfönstret om på sex månader: när det är bandet som binder är ett "
        "smalt fönster på ett brett band att föredra framför tvärtom. Varje vidgning flaggas i "
        "objektets avsnitt. " + WIDENED_SENTENCE))
    A(P("Varje jämförelseobjekt räknas sedan om till bostadens egenskaper:", "pS"))
    A(P("<b>Boarea.</b> Marginalvärdet är skattat med minstakvadratmetod på en poolad regression "
        "över innerstadens %s delmarknader — gemensamma lutningar, en konstant per kvarter — och "
        "ger %s kr per kvadratmeter (n = %s, R² = %s). Lutningen rör sig mellan %s "
        "och %s när en delmarknad i taget utelämnas, alltså ±%s %%. Lilla Essingen, Kvarnholmen "
        "och Bergshamra har egna skattningar, eftersom deras prisnivå inte är innerstadens."
        % (spell(_R["pooler"]), num(round(_R["k_boa"], -2)),
           num(_R["n"]), num(_R["r2"], 2), num(round(_R["loo_min"], -3)),
           num(round(_R["loo_max"], -3)), num(_R["loo_spann_pct"], 1)), "pS"))
    A(P("<b>Byggnadsepok.</b> Avläst ur materialets egna medianer och inte antagen: %s. "
        "Fallet är monotont men ojämnt — nästan platt mellan 1900 och 1960, brant mellan 1930 och "
        "1990 — så justeringen görs i epoksteg. En rät linje genom samma punkter lägger på värde "
        "för varje år bakåt även inom en epok där marknaden inte gör någon skillnad alls."
        % ERA_SENTENCE, "pS"))
    A(P("<b>Utrustning.</b> Hiss %s kr, balkong %s och öppen spis %s, skattade "
        "ur de %s jämförelseobjekt där Booli redovisar utrustningen (R² %s till %s). Justeringen görs "
        "bara när både bostaden och jämförelseobjektet har en redovisad lista: Booli anger vad som "
        "finns, inte vad som saknas, så en tom lista betyder <i>vet ej</i> och inte <i>inget</i>. "
        "De tre termerna är däremot inte lika väl underbyggda: %s"
        % (plus(_T["koef"]["elevator"]), plus(_T["koef"]["balcony"]),
           plus(_T["koef"]["fireplace"]), num(_T["n"]),
           num(_T["r2_utan"], 3), num(_T["r2_med"], 3), FITTINGS_CAVEAT), "pS"))
    A(P("<b>Våningsplan.</b> Här säger materialet något oväntat. Medianpriset per kvadratmeter är "
        "platt från plan två och uppåt — %s kr/kvm för plan 2 till 6 — och det enda som syns är "
        "ett avdrag på %s %% för gatuplan. "
        "Jämförelserna lägger därför inget på för höjd: de drar av för gatuplan och lämnar resten "
        "platt. Men en median per våning säger ingenting om vad som syns från fönstren, och det är "
        "där provet mot de sålda pekar — %s. Det marknaden betalar för ljus och utblick når "
        "prisbilden genom utgångsprisläsningen nedan och inte genom en våningsterm, och att högt "
        "läge är värt mycket för er vägs dessutom i rangordningen."
        % (FLOOR_SENTENCE, num(abs(100 * _V["niva"][0]), 1), _bright_sentence()), "pS"))
    A(P("<b>Samma hus.</b> En försäljning i samma trapphus har samma läge, hus, förening, epok och "
        "hiss som bostaden vi värderar — bara lägenheten skiljer. Finns minst två sådana väger de "
        "fyra gånger så tungt som en rad ur kvarteret i övrigt. Finns bara en redovisas den vid "
        "sidan av prisbilden utan att styra den: en enskild affär kan lika gärna spegla en ovanligt "
        "fin bostad som en ovanligt ivrig köpare, och underlaget säger inte vilket.", "pS"))
    A(P("<b>Tid</b> räknas upp med %s %% per månad, mitt i Svensk Mäklarstatistiks spann för "
        "Stockholms innerstad, och räknas mot underlagets senaste slutpris och inte mot dagens "
        "datum — följer ankaret klockan svälter urvalsfönstret när hämtningen blir gammal, och "
        "inaktualitet syns då som en marknadsrörelse i stället för som det den är. "
        "<b>Avgiften</b> kapitaliseras med %s kr i pris per krona "
        "månadsavgift — en antagen siffra, inte en skattad. Regressionens egen avgiftskoefficient "
        "bär samvariationen (större och bättre lägenheter har högre avgift) och inte den effekt vi "
        "vill justera för. <b>Objektsfaktorn</b> finns bara på %s av "
        "objekten och bär namngivna, bestående "
        "egenskaper som modellen inte kan se; var och en är motiverad i klartext i objektets "
        "avsnitt."
        % (num(100 * VL.TREND, 1), num(VL.FEE_CAPITALISATION), spell(len(VL.OBJECT_FACTOR))), "pS"))
    A(P("<b>Utgångspriset</b> är modellens andra läsning av samma jämförelseobjekt. Det är satt för "
        "att dra folk till visning — i materialet gick hälften av försäljningarna mer än %s %% över "
        "utgångspriset och en fjärdedel mer än %s %% (n = %s) — men mäklaren har satt det med "
        "bostaden framför sig och ser det jämförelserna inte kan se: ljus, utblick och skick. Varje "
        "jämförelseobjekt med båda priserna ger därför också bostadens eget utgångspris gånger vad "
        "objektet gick för mot sitt, och percentilerna räknas på båda läsningarna tillsammans. "
        "Läsningen justeras inte för någonting — utgångspriset bär redan storlek, epok, våning, "
        "skick och upplåtelseform, och objektsfaktorn läggs därför bara på de justerade beloppen — "
        "och den behöver ingen tidsfaktor, eftersom båda priserna hör till samma affär. Säger "
        "läsningarna olika saker blir intervallet bredare, och det är en upplysning och inte ett "
        "brus: jämförelserna och mäklaren säger då olika saker om bostaden."
        % (num(100 * (_OB["median"] - 1), 1), num(100 * (_OB["p75"] - 1), 1), num(_OB["n"])),
        "pS"))
    _d = _B["delmangd"]
    _no_ask, _few, _pooled, _fixed = _without_asking(OBJECTS)
    _bt = _backtest_figures()
    A(P("Läsningarna <b>väger hälften var</b>, hur många värden var och en än har, och vikten är "
        "<b>vald och inte skattad</b>. Det större provet — varje berikad försäljning i materialet "
        "värderad mot resten av sitt kvarter, med svaret undanhållet — talar för den: på de %s som "
        "har en egen utgångsprisläsning hamnar medianen i snitt %s %% från slutpriset med halva "
        "vikten var, mot %s %% när varje värde räknas en gång och %s %% med jämförelserna ensamma. "
        "Mer vikt åt utgångspriset ger bara några tiondelar till, och en prisbild som följer "
        "utgångspriset tätare än jämförelserna kan inte längre säga att ett utgångspris är lågt. "
        "På de %s sålda bostäderna som har ett utgångspris hamnar medianen i snitt %s %% från "
        "slutpriset med båda läsningarna, %s %% med jämförelserna ensamma och %s %% med "
        "utgångspriset ensamt."
        % (num(_bt["local"]["n"]), num(100 * _bt["local"]["rule"], 1),
           num(100 * _bt["local"]["each_once"], 1), num(100 * _bt["local"]["comparables"], 1),
           spell(_B["n_utg"]), num(_d["kombinerat"], 1), num(_d["jmf"], 1), num(_d["utg"], 1)),
        "pS"))
    A(P("Har färre än %s av jämförelseobjekten båda priserna läses marginalen över utgångspriset "
        "i stället av <b>hela materialet</b>: alla försäljningar i alla kvarter som har båda "
        "priserna och gjordes de senaste sex månaderna, i dag %s stycken med medianen %s %% över "
        "utgångspriset. Det är en grövre siffra än den lokala — samma marginal för kvarter som "
        "budas olika — men på de %s försäljningar i provet där regeln gäller hamnar medianen i "
        "snitt %s %% från slutpriset med den och %s %% utan. Utgångspriset bär dessutom bostadens "
        "skick, så för den läsningen dras renoveringen i det motiverade värdet delvis två gånger; "
        "det felar åt det försiktiga hållet och står kvar med flit. Av de %s bostäderna i listan "
        "saknar %s utgångspris%s, och för dem vilar prisbilden på jämförelserna ensamma; %s läser "
        "marginalen ur hela materialet. Båda står i bandet under bilderna."
        % (spell(VL.asking.MIN_RATIOS), num(len(_bt["pooled"])),
           num(100 * (VL.percentiles(_bt["pooled"])[1] - 1), 1),
           num(_bt["fallback"]["n"]), num(100 * _bt["fallback"]["rule"], 1),
           num(100 * _bt["fallback"]["no_pooled"], 1),
           spell(len(OBJECTS)), spell(_no_ask),
           (" och %s har för få jämförelseobjekt med ett även i hela materialet" % spell(_few))
           if _few else "",
           spell(_pooled) if _pooled else "ingen"),
        "pS"))
    if _fixed:
        A(P("<b>Ett fast pris är inget utgångspris.</b> Nyproduktion som säljs till fast pris "
            "drar ingen budgivning, och priset bär ofta ett påslag för nyskicket som "
            "andrahandsmarknaden inte betalar tillbaka. Läst genom jämförelsernas marginal över "
            "utgångspriset skulle det räknas som ett lågt satt utgångspris, och läst till sitt "
            "eget värde skulle halva prisbilden vila på just det tal den ska pröva. %s av "
            "bostäderna säljs till fast pris, och för %s vilar prisbilden på jämförelserna "
            "ensamma: den är ett <b>bedömt andrahandsvärde</b>, vad bostaden sannolikt går för "
            "när den säljs vidare, och i stället för ett maxbud prövas det fasta priset mot det "
            "motiverade värdets övre gräns. Därmed når nyskicket, ljuset och utsikten prisbilden "
            "bara genom jämförelserna, och för ett nytt hus bland äldre kan den ligga lågt — det "
            "står här och rättas inte till."
            % (spell(_fixed).capitalize(), "den" if _fixed == 1 else "dem"), "pS"))
    _FG = FG.underlag()
    A(P("<b>Föreningens ekonomi.</b> I en bostadsrätt sitter de tunga posterna i föreningen, och "
        "avgiften visar bara vad skulden kostar i månaden i dag, inte hur stor den är. Två bostäder "
        "med samma yta, samma epok och samma avgift skulle därmed få samma prisbild, fast den ena "
        "föreningen är skuldfri och den andra ligger på %s kr/kvm. Modellen justerar därför för "
        "skillnaden mot materialets egen median, "
        "<b>%s kr/kvm</b>, räknad över de %s föreningar vars underlag faktiskt är läst — "
        "årsredovisning, ekonomisk plan, kostnadskalkyl eller styrelsens eget svar. %s av dem "
        "är skuldfria. "
        "Genomslaget är satt till %d %% av skillnaden och kapat till %d %% av det bedömda "
        "slutpriset."
        % (num(_FG["max"]), num(_FG["referens"]), spell(_FG["n"]), spell(_FG["skuldfria"]).capitalize(),
           round(100 * FG.KAPITALISERING), round(100 * FG.TAK)), "pS"))
    A(P("<b>Termen dras i det motiverade värdet och inte i det bedömda slutpriset.</b> Med den "
        "dragen hamnar modellens median i snitt %s %% från vad de sålda bostäderna faktiskt "
        "gick för, utan den %s %%. Marknaden i materialet betalar alltså inte synbart för "
        "föreningens skuld, och en term som inte förutsäger slutpriset hör inte hemma i ett tal "
        "som heter bedömt slutpris. Vad skulden är värd för den som tar över den är däremot "
        "precis vad motiverat värde är till för — och där står den."
        % (num(_B["medelfel_forening"], 2), num(_B["medelfel"], 2)), "pS"))
    A(P("Tre saker om den, som alla tre är begränsningar och inte detaljer. <b>Den är ensidig:</b> "
        "Boolis slutprissidor säger ingenting om jämförelseobjektens föreningar, så justeringen går "
        "från <i>typisk förening i kvarteret</i> till <i>den här föreningen</i>, och \"typisk\" är "
        "vår egen medianförening och inte poolens. <b>Genomslaget är antaget</b>, inte skattat: att "
        "skatta det skulle kräva just de föreningsdata vi saknar på jämförelseobjekten. Provet mot "
        "de sålda objekten kan varken bekräfta eller motbevisa siffran — medelfelet rör sig mindre "
        "än en tiondels procentenhet mellan 30 och 80 %% genomslag — men det har vetorätt: räknat "
        "på bruttoskuld blir provet sämre, och hela skillnaden ligger hos en enda förening som har "
        "lika mycket i kassan som i lån. <b>Skulden räknas därför netto</b> där årsredovisningen "
        "anger den, brutto i övrigt. "
        "%s Och för de %s bostäder vars föreningsunderlag inte är läst görs ingen justering alls: "
        "de räknas som genomsnittliga, vilket är det enda ärliga svaret när vi inte vet, och det "
        "står utskrivet i deras avsnitt."
        % (("%s föreningar redovisar nettoskulden: %s."
            % (spell(len(_FG["netto"])).capitalize(),
               _name_list_of([dict(name=_ALL_BY_SLUG[s_]["name"]) for s_ in _FG["netto"]]))),
           spell(len(_FG["utan"]))), "pS"))
    A(P("<b>Kommande underhåll</b> är termens andra halva. Ett stambyte som ligger framför "
        "föreningen är inte samma sak för priset som ett som ligger bakom den. Fyra tunga poster "
        "vägs — stam, fasad, fönster, tak — var och en mot sin cykel och mot vad föreningens egen "
        "underhållsplan säger, och det som ligger inom fem år väger fullt medan det som ligger "
        "tjugo år bort inte väger alls. Från beloppet dras vad föreningen hinner spara till dess: "
        "det är där föreningens styrka och inte bara dess ålder räknas in. Medianen är "
        "<b>%s kr/kvm</b> i ofinansierat behov över de %s objekt där historiken räcker för att "
        "räkna, och den som ligger under den får ett påslag."
        % (num(_FG["u_referens"]), spell(_FG["u_n"])), "pS"))
    A(P("Kostnaden är <b>en enda schablon</b> för en hel underhållsrunda, %s kr/kvm, fördelad på "
        "de fyra posterna — inte fyra skattade prislappar. Årsredovisningarna anger nästan aldrig "
        "vad ett kommande projekt ska kosta, och fyra påhittade tal ser mer vetenskapliga ut än "
        "ett. En post vars år vi inte känner utesluts, varpå resten skalas upp till en hel runda, "
        "och räcker inte det kända får bostaden ingen underhållsjustering alls — det gäller %s av "
        "objekten. En post som cykeln kallar förfallen utan att någon plan nämner den väger bara "
        "halvt: en förening som inte bytt stammar på nittio år har inte gjort det därför att den "
        "inte behövt det i den takt en schablon förutsätter."
        % (num(FG.RUNDA_KVM), spell(len(_FG["u_utan"]))), "pS"))
    A(P("Underhållshalvan har <b>det svagaste stödet i provet mot de sålda</b>: lagd i det "
        "bedömda slutpriset gör den provet något sämre. Försämringen ligger nästan helt på två "
        "bostäder som modellen redan underskattar kraftigt, och den mest talande av dem är "
        "Bellmansgatan 15: originalstammar i ett hus från 1929, och marknaden betalade %s "
        "procent <i>över</i> modellen. Det är för litet för att avgöra saken åt något håll — men "
        "det pekar åt ett håll, och det är underhållshalvan som ska omprövas först om fler objekt "
        "säljs och bilden står sig."
        % num(100 * (_B["per"]["bellmansgatan15"]["slutpris"]
                     / _B["per"]["bellmansgatan15"]["median"] - 1), 0), "pS"))
    _bu = FG.betyg_underlag()["kvartil"]
    _bn = {b: sum(1 for s_ in RANK_ALL if BETYG[s_]["betyg"] == b) for b in FG.BETYG}
    A(P("<b>Föreningen i rangordningen.</b> Avdraget är ett väntevärde: till sitt motiverade värde "
        "är en bostad i en lånetyngd förening ingen sämre affär i genomsnitt, och att straffa samma "
        "kronor en gång till i rangordningen vore att räkna skulden två gånger. Det rangordningen "
        "väger är det priset inte bär — spridningen runt väntevärdet, som ni bär och inte "
        "marknaden. Föreningens betyg bygger på fyra mått, och tre av dem mäts mot materialets "
        "egna kvartiler i stället för mot branschens tumregler: <b>skulden</b> (styrka under %s "
        "kr/kvm, svaghet över %s), <b>det ofinansierade underhållet</b> (styrka vid noll, svaghet "
        "över %s kr/kvm) och <b>räntechocken</b> — räntekänsligheten gånger den andel av lånen som "
        "får ny ränta inom tolv månader från bokslutet, alltså hur mycket avgiften måste höjas "
        "redan nästa år om räntan stiger en procentenhet (svaghet från %s %%). Är lånen ännu "
        "inte placerade, som i en nybildad förening före inflyttningen, får hela skulden sin "
        "ränta vid placeringen och räknas som ny. Det fjärde är en "
        "<b>aviserad avgiftshöjning</b> om minst %s %% som ännu inte ligger i annonsens avgift; en "
        "höjning som redan trätt i kraft ligger i avgiften och därmed i priset. Betyget har fem "
        "steg: Stark eller Svag när fler mått pekar åt det ena hållet än åt det andra, "
        "<i>Mycket</i> stark eller svag när minst %s gör det, och Medel när de tar ut varandra. "
        "Poängen inom betyget räknar varje mått som avståndet från materialets mitt i "
        "percentiler och summerar dem, så att två svagheter väger tyngre än en styrka som i "
        "betyget; räntechocken och avgiftshöjningen kan bara dra ned. Föreningen placeras i "
        "sitt betygs band efter sin rang bland dem med samma betyg, inte efter avståndet: "
        "underlaget är handavläst och underhållet en schablon, och två tiondelar i summan är "
        "ingen skillnad att läsa något i. "
        "Över hela rangordningen blir "
        "det %s Mycket stark, %s Stark, %s Medel, %s Svag, %s Mycket svag och %s Okänd."
        % (num(_bu["skuld"]["q1"]), num(_bu["skuld"]["q3"]), num(_bu["underhall"]["q3"]),
           num(_bu["rantechock"]["q3"], 1), num(FG.GRANS_HOJNING), spell(FG.TROSKEL),
           spell(_bn["Mycket stark"]), spell(_bn["Stark"]), spell(_bn["Medel"]),
           spell(_bn["Svag"]), spell(_bn["Mycket svag"]), spell(_bn["Okänd"])),
        "pS"))
    A(P("<b>Soliditeten ingår inte</b>, varken i priset eller i betyget. Den mäter i huvudsak när "
        "föreningen köpte sitt hus: en förening bildad med marknadsmässiga insatser får hög "
        "soliditet, en som köpte sitt hus för hundra år sedan och aldrig skrivit upp det får låg, "
        "och ingen av siffrorna säger något om styrkan. Den står kvar i föreningstabellen med sina "
        "fotnoter.",
        "pS"))
    A(P("<b>Rangordningen räknas fram.</b> Varje kriterium har en vikt, utskriven under "
        "<i>Begrepp och hur de används</i>, och placeringen är summan och ingen handbedömning. "
        "Vikterna är ert val och inte en skattning: de säger vad ni värderar, inte vad marknaden "
        "betalar. Att stegen på en skala räknas som lika stora är ett antagande, och håller det "
        "inte ska skalan göras om, inte vikten. Uterum och eldstad kontrolleras "
        "dessutom mot Boolis utrustningslista: säger de två emot varandra utan att faktabasen "
        "säger varför, varnar bygget.",
        "pS"))
    A(P("<b>Tre lager.</b> Det bedömda slutpriset är 25:e till 75:e percentilen av de justerade "
        "beloppen och utgångsprisläsningen tillsammans, och medianen redovisas som förväntat slutpris. Det motiverade värdet är samma "
        "intervall minus föreningsavdraget och bostadens egen renovering — akut arbete vägt %s, "
        "värdehöjande %s. <b>Maxbudet är det motiverade värdets övre gräns</b> och ingenting mer: "
        "inget påslag för höjd och ingen budgetspärr. Det trycks i en egen ruta bredvid "
        "intervallet och säger där var det kommer ifrån, så att de två inte läses som två svar."
        % (num(VL.VIKT_AKUT, 1), num(VL.VIKT_VARDEHOJANDE, 1))))
    A(P("<b>Hur väl träffar den?</b> %s av objekten är sålda, vilket ger ett facit modellen "
        "inte kunnat anpassa sig till. Räknat utan bostadens egen försäljning i underlaget hamnar "
        "modellens median i snitt inom %s %% av det som faktiskt betalades, mot %s %% med "
        "jämförelserna ensamma, och %s av %s affärer hamnade inom J_låg–J_hög%s. Varje siffra kan "
        "spåras till namngivna försäljningar, och modellen räknar om samtliga objekt likadant."
        % (spell(_B["n"]).capitalize(), num(_B["medelfel"], 1), num(_B["medelfel_jmf"], 1),
           spell(_B["inom"]), spell(_B["n"]),
           (" — de övriga gick samtliga över intervallet, ingen under" if _B["over"] and not _B["under"]
            else ""))))
    A(Spacer(1, 3 * mm))
    A(P("Riskklassning", "h3"))
    A(P("Varje risk är graderad i fyra steg. I en bostadsrätt äger man ytskiktet och inåt, så "
        "de tunga posterna sitter nästan alltid i föreningen och inte i bostaden. Trappan är "
        "därför satt efter vad risken kostar er eller fråntar er, inte efter var i huset den "
        "finns. <b>Kritisk</b> — bekräftad omständighet som antingen bryter mot ett av era "
        "grundkrav eller ensam kan flytta budet med sexsiffriga belopp inom två år; tomträtt, "
        "negativt eget kapital och ett stambyte som aldrig gjorts hamnar här. "
        "<b>Hög</b> — dokumenterad svaghet i föreningens ekonomi eller i byggnaden där "
        "kostnaden är sannolik men omfattningen oklar, eller en egenskap som inte går att "
        "renovera bort och som går emot er kravlista. <b>Medel</b> — känd risk för hustypen "
        "eller för upplägget, utan konstaterad skada: lokalberoende, energiklass, liten "
        "förening, avvikande areauppgifter. <b>Låg</b> — noteringar, mindre poster och sådant "
        "som ska kontrolleras på visningen snarare än räknas på."))
    A(Spacer(1, 3 * mm))

    if SOURCE_DEVIATIONS:
        A(fact_box("Avvikelser mot källan", [
            "; ".join(SOURCE_DEVIATIONS) + ". En sådan rad betyder att objektets fingerprint mot "
            "källan inte går att lita på, och ska åtgärdas innan siffrorna används skarpt."]))

    A(PageBreak())


def financial_frame(A):
    """Section 3, printed as "Er ekonomiska ram"."""
    A(band_heading("Er ekonomiska ram", "3"))
    A(Spacer(1, 5 * mm))


    def _interest_range():
        """The associations' own average interest rates, read off their table.

        The range used to be written as numbers in the text and aged with every
        new list: when the objects were swapped out, "2,52 % till 4,15 %" stood
        there still, although neither of those two associations was in the
        report any longer.
        """
        v = []
        for o in ACTIVE_OBJECTS:
            r = _FEE_ROWS.get(o["slug"])
            if not r:
                continue
            if "ca" in r[6]:
                continue            # vara egna harledningar, inte foreningens egen siffra
            t = r[6].replace("%", "").strip()
            t = "".join(c for c in t.split("‡")[0] if c.isdigit() or c == ",")
            try:
                v.append((float(t.replace(",", ".")), o["association"]))
            except ValueError:
                continue
        v = [x for x in v if 0 < x[0] < 15]
        if len(v) < 2:
            return ""
        lo, hi = min(v), max(v)
        return ("Föreningarnas egna redovisade snitträntor spänner från %s %% (%s) till %s %% (%s), "
                "vilket ger en känsla för spridningen."
                % (num(lo[0], 2), lo[1], num(hi[0], 2), hi[1]))


    INTEREST_RANGE = _interest_range()

    A(P("Ramen är 12,0 Mkr för bud plus kritisk och omedelbar renovering, med 5,7 Mkr i kontantinsats. "
        "Inget av objekten kräver omedelbar renovering för att kunna bebos, så hela ramen är i "
        "princip tillgänglig för budet. "
        "Vid ett köp på 12,0 Mkr blir lånet 6,3 Mkr, vilket motsvarar en belåningsgrad på 52,5 % – väl inom "
        "bolånetaket på 85 % och strax över gränsen för 1 % obligatorisk amortering. Vid ett köp under "
        "11,4 Mkr hamnar ni under 50 % belåningsgrad och därmed utanför det amorteringskrav som baseras på "
        "belåningsgrad.", "lead"))
    A(Spacer(1, 2 * mm))
    A(fact_box("Två saker som inte går att räkna på utifrån underlaget", [
        "<b>Skuldkvotsbaserat amorteringskrav.</b> Överstiger det totala bolånet 4,5 gånger er samlade "
        "bruttoårsinkomst tillkommer 1 procentenhets amortering utöver det belåningsgradsbaserade kravet. "
        "Med 6,3 Mkr i lån går gränsen vid cirka 1,4 Mkr i gemensam bruttoinkomst per år.",
        "<b>Räntenivån.</b> Kalkylerna nedan använder 3,75 % nominell ränta och 30 % ränteavdrag, "
        "vilket ger 2,63 % effektiv ränta. " + INTEREST_RANGE + " Banken räknar dessutom sitt eget "
        "kvar-att-leva-på med en betydligt högre kalkylränta.",
    ], colour=LIGHT))
    A(Spacer(1, 4 * mm))

    _MONTHLY_MAX = max(RANK_OBJECTS, key=lambda o: o["manad"])
    _MONTHLY_MIN = min(RANK_OBJECTS, key=lambda o: o["manad"])

    A(P("Månadskostnad vid vårt föreslagna maxpris", "h3"))
    _e = [["Objekt", "Föreslaget pris", "Lån", "Belån.", "Ränta netto", "Amort.", "Avgift",
           "Drift", "Totalt / mån"]]
    for s_ in RANK:
        o = BY_SLUG[s_]
        _e.append([o["name"], kr_model(o["v_hog"]), kr_model(o["lan"]), "%s %%" % num(o["belaningsgrad"], 1),
                   kr(round(o["ranta_netto"])), kr(round(o["amort"])), kr(o["fee"]),
                   kr(o["drift_eff"]) + ("*" if o["running_costs"] is None else ""),
                   Paragraph("<b>%s</b>" % kr(round(o["manad"])), S["cell"])])
    A(table(_e, [W * 0.170, W * 0.115, W * 0.105, W * 0.070, W * 0.100, W * 0.090, W * 0.090,
                  W * 0.080, W * 0.180],
             align={i: "RIGHT" for i in range(1, 9)}, fontsize=7.6))
    A(Paragraph("* Driftkostnaden är inte redovisad av alla byråer; där den saknas har 900 kr/mån "
                "antagits för två personer. Månadskostnaden räknas för <b>samtliga</b> objekt på "
                "maxbudet, alltså det motiverade värdets övre gräns, och aldrig på utgångspriset — även där ett "
                "utgångspris finns är det ett lockpris och inte det som kommer att betalas. "
                "Obligatoriska tillägg utöver årsavgiften ingår inte i kolumnen Avgift: de anges i "
                "varje objekts eget avsnitt och uppgår till mellan 100 och 300 kr/mån för de objekt "
                "som har dem.", S["fot"]))
    A(Spacer(1, 4 * mm))
    A(P("Spännvidden är stor, och den beror bara delvis på priset. I botten ligger de "
        "bostäder som kombinerar en låg avgift med ett pris som håller lånet under 50 %% "
        "belåningsgrad, så att amorteringskravet uteblir; i toppen de där antingen avgiften "
        "eller köpeskillingen — eller båda — drar iväg. Skillnaden mellan billigast och dyrast i "
        "tabellen är <b>%s per månad</b>, alltså omkring %s kronor om året. "
        "Avgiften är den del av boendekostnaden ni inte kan förhandla bort, och den speglar i sin "
        "tur föreningens belåning och intäktsstruktur: <b>%s</b> tar ut %s kr/kvm och år medan "
        "<b>%s</b> tar ut %s kr — nästan %s gånger så mycket för samma sorts kvadratmeter. "
        "Två observationer är värda att hålla isär. En låg avgift som vilar på lokalhyror är inte "
        "gratis utan en position i den kommersiella fastighetsmarknaden som ni tar utan att välja "
        "den."
        % (kr(round(_MONTHLY_MAX["manad"] - _MONTHLY_MIN["manad"])),
           num(round((_MONTHLY_MAX["manad"] - _MONTHLY_MIN["manad"]) * 12, -3)),
           _FEE_MIN["name"], num(_FEE_MIN["avgift_kvm_ar"]),
           _FEE_MAX["name"], num(_FEE_MAX["avgift_kvm_ar"]),
           num(_FEE_MAX["avgift_kvm_ar"] / _FEE_MIN["avgift_kvm_ar"], 1))))
    A(PageBreak())


def compare_properties(A):
    """Section 4, printed as "Jämförelse: bostäderna"."""
    A(band_heading("Jämförelse: bostäderna", "4"))
    A(Spacer(1, 5 * mm))

    def _energy_value(o):
        """The primary energy figure from the energy string, or None if not reported."""
        import re
        m = re.search(r"(\d[\d\s]*)\s*kWh", o["energy"])
        return int(m.group(1).replace(" ", "").replace(" ", "")) if m else None


    _MEDIAN_ENERGY = [(o["name"], o["energy"].split(" –")[0].split(" (")[0], _energy_value(o))
                   for o in RANK_OBJECTS if _energy_value(o)]
    _ENERGY_BEST = min(_MEDIAN_ENERGY, key=lambda t: t[2])
    _ENERGY_WORST = max(_MEDIAN_ENERGY, key=lambda t: t[2])
    _MEDIAN_PRICE = [o for o in RANK_OBJECTS if o["kvm_pris"]]
    _SQM_MIN = min(_MEDIAN_PRICE, key=lambda o: o["kvm_pris"])
    _SQM_MAX = max(_MEDIAN_PRICE, key=lambda o: o["kvm_pris"])

    _b = [["Objekt", "Rum", "Boarea", "Biarea", "Våning", "Byggår", "Utgångspris",
           "kr/kvm boa", "kr/kvm golv", "Avgift/mån", "Avg/kvm/år", "Klass"]]
    for o in ACTIVE_OBJECTS:
        _kl = o["energy"].split(" ")[0].rstrip("–").strip()
        _b.append([o["name"], o["rooms"], "%s kvm" % num(o["living_area"]),
                   ("%s kvm" % num(o["secondary_area"])) if o["secondary_area"] else "–",
                   o["floor"].split(" (")[0], o["build_year"].split(" ")[0], kr(o["asking_price"]),
                   num(o["kvm_pris"]), num(o["kvm_pris_golv"]),
                   kr(o["fee"]) + ("*" if o.get("fee_note") else ""),
                   num(o["avgift_kvm_ar"]), _kl if len(_kl) == 1 else "–"])
    A(table(_b, [W * 0.138, W * 0.040, W * 0.064, W * 0.058, W * 0.062, W * 0.052, W * 0.100,
                  W * 0.076, W * 0.076, W * 0.078, W * 0.084, W * 0.050],
             align={i: "RIGHT" for i in (2, 3, 6, 7, 8, 9, 10)}, fontsize=6.9))
    A(Spacer(1, 3 * mm))
    A(P("Några observationer. <b>Priset per kvadratmeter boarea</b> spänner från %s kr (%s) "
        "till %s kr (%s) — en skillnad på %s %%. Där en del av golvet är biarea skiljer sig "
        "kr/kvm boa och kr/kvm golv åt: det är golvytan ni bor på, och boarean modellen räknar "
        "på; båda kolumnerna står därför i tabellen. "
        "<b>Avgiftsnivån</b> skiljer mindre: från %s kr/kvm och år (%s) till %s kr (%s), alltså "
        "%s gånger. "
        "<b>Energiprestandan</b> går från %s (%s) till %s (%s). "
        "Klassningen är jämförbar, eftersom den alltid mäts mot byggnadens eget "
        "nybyggnadskrav. Där värmen ingår i avgiften syns skillnaden i föreningens resultat "
        "snarare än i er egen elräkning. "
        "%s"
        % (num(_SQM_MIN["kvm_pris"] or 0), _SQM_MIN["name"],
           num(_SQM_MAX["kvm_pris"] or 0), _SQM_MAX["name"],
           num(100 * ((_SQM_MAX["kvm_pris"] or 1) / (_SQM_MIN["kvm_pris"] or 1) - 1), 0),
           num(_FEE_MIN["avgift_kvm_ar"]), _FEE_MIN["name"],
           num(_FEE_MAX["avgift_kvm_ar"]), _FEE_MAX["name"],
           num(_FEE_MAX["avgift_kvm_ar"] / _FEE_MIN["avgift_kvm_ar"], 1),
           _ENERGY_BEST[1], _ENERGY_BEST[0], _ENERGY_WORST[1], _ENERGY_WORST[0],
           NO_PRICE_SENTENCE)))
    A(Spacer(1, 3 * mm))

    # Light comes first since 2026-09-23: Task.md made it the first criterion and
    # nature the second, so the section reads in the order the ranking weighs.
    # The paragraph used to end on "high floor WITH a lift is the combination the
    # ranking rewards"; the lift is no longer a criterion, and the floor counts
    # only through the light it buys.
    A(P("Ljusinsläpp", "h3"))
    _BOTTOM_TIER = sorted((o for o in RANK_OBJECTS if (VL.SUBJECTS[o["slug"]].get("floor") or 9) <= 1),
                    key=lambda o: VL.SUBJECTS[o["slug"]].get("floor") or 9)
    _NO_LIFT = [o for o in RANK_OBJECTS if o["lift"].lower().startswith("nej")]
    _BEST_LIGHT = [o for o in RANK_OBJECTS if o["light_rating"] == "Utmärkt"]

    _lj = [["Objekt", "Våning", "Vad ljuset kommer ifrån", "Ljusinsläpp"]]
    for o in ACTIVE_OBJECTS:
        _lj.append([o["name"], o["floor"].split(" (")[0], o["light_short"], o["light_rating"]])
    A(table(_lj, [W * 0.20, W * 0.10, W * 0.50, W * 0.20], align={1: "CENTER"}))
    A(Spacer(1, 3 * mm))
    A(P("Ert främsta kriterium – mycket naturligt ljus, helst genom fönster mot ett öppet "
        "landskap – är det rangordningen börjar med. <b>%s av %s har ljuset Utmärkt</b>: %s. "
        "Betyget sätts ur planritning och bilder, och det frågar i första hand efter vad som "
        "står framför fönstren: vatten, park, fält och takåsar räknas alla som öppet, en "
        "gårdsfasad eller en husfasad tvärs över gatan gör det inte. Därefter räknas "
        "väderstrecken. Våningen räknas bara så långt den "
        "friar utsikten, och därför står en hög våning mot en gårdsfasad inte högre än en låg mot "
        "vatten.%s "
        "%s "
        "Ljuset är också det enda av era kriterier som inte går att renovera fram: rum går att bygga "
        "om, våningsplan och väderstreck gör det inte. "
        "Notera slutligen baksidan av mycket ljus. I en vindsvåning eller takvåning med stora "
        "glasytor är sommarvärme och solavskärmning en verklig fråga att ställa vid visning. "
        "Se bostaden både i juli och i "
        "november innan ni bedömer ljuset."
        % (spell(len(_BEST_LIGHT)).capitalize(), spell(len(RANK)), _name_list(_BEST_LIGHT),
           (" I andra änden ligger <b>%s</b>, där våningsplanet i sig håller tillbaka ljuset."
            % _name_list(_BOTTOM_TIER)) if _BOTTOM_TIER else
           " Inget av de redovisade objekten ligger i gatuplan eller en halvtrappa upp — de "
           "lägena finns i materialet, men de faller på just det kriterium ni satte högst.",
           ("Hissen väger inte i rangordningen – %s saknar den – men den står i varje "
            "faktaruta." % _name_list(_NO_LIFT)) if _NO_LIFT else
           "Hissen väger inte i rangordningen, men den står i varje faktaruta.")))
    A(Spacer(1, 3 * mm))

    A(P("Natur i utsikten", "h3"))
    _g = [["Objekt", "Vad man ser genom fönstren", "Natur i utsikten"]]
    _green = {
     "alkemisten1904": ("Åt sydväst kvarterets egna gröna tak och Solnavägens trädrader, med "
                        "kontorshusen på andra sidan; åt nordväst den planterade gården och "
                        "gårdshusets tak, åt sydost torget och grannhusets fasad. Grönskan är "
                        "kvarterets och terrassens egen; spåren och Hagaparken bortom dem ligger "
                        "åt nordost, där bostaden saknar fönster",
                        "Måttlig – bedömt ur visualiseringar"),
     "havsfruvagen4": ("Radhustaken, trädkronorna och lekparken nedanför balkongen, med en glimt "
                       "av Mälaren och Mälarhöjdens stränder bortom",
                       "Mycket god – grönska och vatten i vyn"),
     "kvarnholmsvagen104a": ("Inloppet mot Saltsjön, båtlivet och Nackas skogklädda stränder från "
                             "terrassen och fönsterväggen", "Utmärkt – vatten i hela vyn"),
     "fleminggatan45": ("Trädkronorna utanför balkongen; Kronobergsparken runt hörnet",
                        "God – träd i ögonhöjd, ingen vy"),
     "folkskolegatan20": ("Södermalms takåsar och stadens skyline från terrassen; Högalidsparken i "
                          "kvarteren", "Svag – takåsar, ingen grönska i vyn"),
     "sanktgoransgatan78": ("Grönskande innergård och takåsar från köket och sovrummet; en skola tvärs "
                            "över gatan", "Måttlig – gårdsgrönska nedanför, ingen vy"),
     "tegelviksgatan14": ("Tvätt-Malins park från köket och ett sovrum; balkongen över föreningens "
                          "planterade innergård", "God – parken utanför fönstret"),
     "ingemarsgatan5": ("Vanadislunden, sekelskiftesfasader och takåsar genom hörnfönstren",
                        "God – parkens trädkronor i vyn"),
     "tralgrand1": ("Hammarbykanalen och Södermalms takåsar från båda balkongerna; Stora "
                    "Blecktornsparken i närheten", "Mycket god – vatten i vyn"),
     "torsgatan25": ("Vasaparkens gräsytor och träd från sovrummets balkong, med city och Norra "
                     "tornen bortom; Atlasområdet och Kungsholmen åt andra hållet",
                     "Mycket god – parken i hela vyn"),
     "badstrandsvagen26": ("Från vardagsrummets två västerfönster och övervåningens takfönster "
                           "ser man över grannhusens tak mot Äppelviken, Västerleds kyrktorn och "
                           "Brommas skogklädda stränder; föreningens stora trädgård ligger "
                           "nedanför",
                           "Mycket god – vatten och skogklädda stränder bortom takåsarna"),
     # --- tillkomna med listlasningen 8 oktober 2026
     "sigtunagatan5": ("Från terrassen och vardagsrummets fönster ser man ut över Vasastans "
                       "plåttak och takkupor; ett enda träd syns bland taken, och Vasaparken "
                       "vid huset syns inte",
                       "Svag – takåsar"),
     "smedsbacksgatan32": ("Från terrassen och köksbalkongen ser man över Frihamnens kontorshus "
                           "och hamn mot Värtan, Lidingös strand och Kaknästornet; trädkronorna "
                           "på Gärdet syns nedanför",
                           "God – vatten och strand, men bortom en hamn"),
     "volundsgatan3": ("Balkongen och sovrummet vetter mot en grön innergård med ett stort "
                       "lövträd i balkonghöjd och en nyanlagd pergola; vardagsrummet mot gatan",
                       "Måttlig – ett stort träd på gården"),
     "ludvigsbergsgatan33": ("Från vardagsrummet och det mindre sovrummet ser man över "
                             "Skinnarviksbergets trädkronor och kulturhus till Riddarfjärden, "
                             "Stadshuset och Kungsholmen; från balkongen en grön gård",
                             "Mycket god – vatten och grönska i samma blickfång"),
     # --- tillkommen med listlasningen 2 oktober 2026
     "storskarsgatan6": ("Från balkongen, som löper runt husets sydöstra hörn, och från "
                         "vardagsrummet ser man ned i Tessinparkens trädkronor och ut över "
                         "Gärdets tak; mäklaren beskriver utsikten från Breda Blick på Skansen "
                         "till Katarina kyrka",
                         "God – parkens trädkronor nedanför, Djurgården i fjärran"),
     # --- tillkomna med listlasningen 28 september 2026
     "sjobjornsvagen12": ("Från vardagsrummet och balkongen högst upp i Stjärnhusen ser man "
                          "över Mälaren mot Essingeöarnas och Långholmens trädklädda "
                          "stränder, med båttrafiken och badbryggan nedanför; sovrummen "
                          "vetter mot vattnet och mot parken intill huset",
                          "Utmärkt – öppet vatten och gröna stränder"),
     "tjarhovsgatan12": ("Från vardagsrummet, balkongen och terrassen ser man åt tre håll "
                         "över Södermalms takåsar; grönskan är enstaka trädkronor mellan "
                         "taken",
                         "Svag – takåsar och himmel"),
     "hogbergsgatan67": ("Från matplatsen och söderbalkongen ser man över takåsarna mot "
                         "Skanskaskrapan och trädkronorna i ett parkstråk; vardagsrummet har "
                         "takfönster",
                         "Måttlig – tak med trädkronor i fjärran"),
     "surbrunnsgatan16": ("Från terrassen ser man över Vasastans och Östermalms takåsar mot "
                          "kyrktorn; rummen får sitt ljus genom takfönster",
                          "Svag – takåsar"),
     "riddargatan28b": ("Båda sidorna vetter mot innergårdar med putsade fasader på nära "
                        "håll; det gröna är krukväxterna på uteplatsen",
                        "Svag – gårdsfasader"),
     "folkungagatan81": ("Mot gatan trädkronor och en fri vy mot Folkungakyrkan, mot gården "
                         "träd i en lugn innergård",
                         "God – trädkronor åt båda håll"),
     "folkungagatan102": ("Från köket och balkongen ser man rakt in i gårdens stora "
                          "körsbärsträd och buskage; vardagsrummet vetter mot gatan",
                          "God – en lummig gård nära fönstren"),
     "karlsviksgatan10": ("Kök, vardagsrum och balkong vetter mot en stor innergård med höga "
                          "lövträd; sovrummet mot gatan",
                          "God – lövträd på gården"),
     "rorstrandsgatan22a": ("Balkongen och båda sidorna vetter mot gårdar med höga fasader "
                            "och några planteringar",
                            "Svag – gårdsfasader"),
     "surbrunnsgatan4": ("Alla fönster mot gatan, med sekelskiftesfasader tvärs över och "
                         "trädkronor vid gatans slut",
                         "Svag – gatuvy"),
     "hokensgata8": ("Vardagsrum och sovrum mot fasaderna tvärs över en smal gata, köket "
                     "och balkongen mot gården",
                     "Svag – gata och gård"),
     "renstiernasgata28": ("Över takåsarna mot Sofia kyrkas torn åt ena hållet och ned i en "
                           "stor, grön innergård åt det andra",
                           "Måttlig – tak, kyrktorn och en grön gård"),
     "tomtebogatan46": ("Vardagsrummet mot husen tvärs över gatan; från sovrummets balkong "
                        "över grannhusens tak mot Norra Tornen",
                        "Svag – fasader och tak"),
     "angskarsgatan6": ("Annonsen har inga bilder ur bostaden; huset ligger invid "
                        "Tessinparken, men vad fönstren ser är inte visat",
                        "Ej bedömd – inga bilder"),
     "assessorsgatan14": ("Från balkongen i väster över takåsarna; gatan kantas av syrener "
                          "och ligger nära Helgalunden",
                          "Svag – takåsar"),
     # --- tillkommen med listlasningen 24 september 2026
     "fabrikorvagen20": ("Från köket, matplatsen och den stora balkongen ser man ut över "
                         "Stockholms inlopp – farleden, Waxholmsbåtarna och den skogklädda "
                         "stranden på andra sidan – med tallar i förgrunden. Vardagsrummets "
                         "fönstervägg vetter mot grönska, och Nyckelvikens naturreservat "
                         "ligger tio minuter bort",
                         "Utmärkt – vatten och tallar från tre håll"),
     # --- tillkommen med listlasningen 23 september 2026, senare samma dag
     "pipersgatan16": ("Från terrassen och balkongen på nionde våningen ser man åt alla håll "
                       "över Kungsholmens och Norrmalms takåsar mot city, och rakt ned på "
                       "Rådhuset med den anlagda trädgården framför. Utöver den och enstaka "
                       "trädkronor är det stad",
                       "Måttlig – stadsvy med Rådhusets trädgård nedanför"),
     # --- tillkommen med listlasningen 23 september 2026
     "formansvagen21": ("Från den långa söderbalkongen och hörnrummets fönster ser man "
                        "rakt ut över en skogsklädd bergsknalle, och ned mot en planterad "
                        "innergård med uppvuxna träd. Åt andra hållet syns Liljeholmskajens "
                        "nya bostadskvarter. Mälaren och Årstavikens strandpromenad ligger "
                        "ett kvarter bort",
                        "Mycket god – skogsklädd höjd i vyn från översta våningen"),
     # --- tillkomna med listlasningen 22 september 2026
     "upplandsgatan62": ("Den stora balkongen vetter ut över kvarterets innergård, och "
                         "flygbilden visar en riktig trädgård: uppvuxna buskar, träd och "
                         "gräs mellan husen, inte en asfaltsgård med krukor. Den andra "
                         "balkongen, den lilla smidesbalkongen, vetter mot Upplandsgatan "
                         "och de motstående sekelskiftesfasaderna. Vasaparken ligger två "
                         "kvarter bort",
                         "Mycket god – planterad gård som syns från den stora balkongen"),
     "mjolnarvagen4b": ("Från takterrassen och vardagsrummet ser man över grannhusens tak "
                        "mot Stockholms inlopp och stadssiluetten; från den inglasade "
                        "balkongen vattnet och Djurgårdens skog med Kaknästornet",
                        "Utmärkt – vatten och Djurgårdens skog"),
     "valhallavagen67": ("Från balkongen i sydvästläge ser man ut över ett sammanhängande "
                         "tak av trädkronor, med takåsar och ett kyrktorn bortom. Det är "
                         "grönska i själva vyn och inte grönska runt hörnet – en av få "
                         "bostäder i urvalet där det gäller. Gärdet och Lill-Jansskogen "
                         "ligger inom promenadavstånd",
                         "Utmärkt – trädkronor i vyn från fjärde våningen"),
     "tulegatan32a": ("Balkongen är rymlig och ligger mot gårdssidan, men det bilderna visar "
                      "är tak, skorstenar och putsade fasader. Någon grönska syns inte, "
                      "varken på gården eller i vyn. Vasaparken ligger några kvarter bort",
                      "Svag – tak och fasader, ingen grönska i vyn"),
     "sandhamnsgatan75c": ("Den enda publicerade bilden av omgivningen är innergården, och "
                           "den är genuint grön: planterade bäddar, uppvuxna träd och "
                           "sittplatser mellan de träklädda husen. Terrassen ligger åtta "
                           "våningar upp och vetter enligt annonsen mot Gärdets öppna fält, "
                           "men <b>någon bild därifrån finns inte</b> – och inte en enda "
                           "interiörbild heller. Betyget vilar därför på gårdsbilden",
                           "God – grön gård, men vyn från terrassen är obekräftad"),
     "fleminggatan105": ("Annonsen publicerar fasaden, gården och en rad kvartersbilder men "
                         "<b>ingen bild tagen inifrån bostaden</b> och ingen ur ett fönster. "
                         "Gården är stenlagd med planteringar i kruka och ett par unga träd. "
                         "Texten talar om fri sikt över takåsarna från hörnrummet; det går "
                         "inte att kontrollera. Kungsholms strand ligger ett par kvarter bort",
                         "Måttlig – gårdsgrönska i kruka, ingen vy visad"),
     # --- tillkomna med listlasningen 20 september 2026
     "norrastationsgatan62b": ("Balkongen vetter in mot kvarterets egen innergård – planterad, "
                               "med uppvuxna träd, växthus, grillplatser och sittbänkar – och "
                               "utanför porten ligger Norra Stationsparken. Grönskan finns, men "
                               "den är anlagd och ligger sex våningar nedanför; vad fönstren åt "
                               "gatusidan möter redovisar annonsen inte, och ingen interiörbild "
                               "är publicerad",
                               "God – anlagd grönska på gården och park utanför, men ingen vy"),
     "hagagatan14": ("Sällskapsrummet vetter mot Hagagatan och de motstående sekelskiftes"
                     "fasaderna; balkongen mot en sluten innergård med krukväxter, klängväxter "
                     "och uteplatser. Vasaparken och Observatorielunden ligger några minuters "
                     "promenad bort, men syns inte härifrån",
                     "Måttlig – gårdsgrönska i kruka, ingen grön vy"),
     "vastmannagatan22": ("Bostaden har en egen uteplats mot den gemensamma innergården, och "
                          "annonsen kallar gården lugn. <b>Någon bild av gården finns inte</b> – "
                          "det enda publicerade är fasaden och planritningen, så påståendet går "
                          "inte att kontrollera. Tegnérlunden ligger två kvarter bort",
                          "Ej bedömd – gården är beskriven men inte visad"),
     # --- tillkommet med listlasningen 19 september 2026
     "roslagsgatan32": ("Ingen grönska i vyn. Mäklaren skriver 'grönskande innergård', men "
                        "annonsens egen balkongbild visar en sluten gård av fasader, tak och "
                        "skorstenar – plus byggnadsställningarna för takprojektet. Från "
                        "gatusidan ses kvarterets takåsar. Vanadislunden ligger ett par kvarter "
                        "bort, Hagaparken och Lill-Jansskogen på promenadavstånd",
                        "Svag – utblicken är stad, och annonsordet motsägs av annonsens egen "
                        "bild; ljuset är däremot urvalets bättre"),
     # --- tillkomna med listlasningen 19 september 2026
     "skanegatan95": ("Sofia kyrka mitt i Vita Bergens trädkronor rakt framför fönstren på översta "
                      "våningen, med de gamla trähusen i sluttningen nedanför och Hammarby Sjöstad "
                      "och Avicii Arena i horisonten; Vitabergsparken runt hörnet och Nytorget ett "
                      "kvarter bort",
                      "Utmärkt – en hel park i vyn, och kyrkobacken som skyddar den"),
     "nybodaringen89": ("Årstaskogens trädkronor rakt under terrassen och fönstren på det övre "
                        "planet, med Södermalms siluett i horisonten bakom; Nyboda gård och "
                        "Årstabergsparken inom några minuters promenad och Årstaviken strax bortom",
                        "Utmärkt – skog i förgrunden och stad i horisonten, från ett hus som står "
                        "fritt på en höjd"),
     "amarantergrand1": ("Piperska murens barockträdgård på andra sidan gatan, med klippta "
                         "buxbomsparterrer, fontäner och stora lövträd – annonsens enda publicerade "
                         "bild och därmed sannolikt det fönstren vetter mot; Rålambshovsparken och "
                         "Kungsholms strand en kort promenad bort",
                         "Mycket god – en formell trädgård i vyn, men bostaden saknar balkong att "
                         "se den ifrån och annonsen bekräftar inte utblicken i ord"),
     "bravallagatan9b": ("Vasastans tak och fasader från balkongen på femte våningen; ingen grönska "
                         "i själva vyn, men Rörstrandsgatan, Karlbergs slottspark och Vasaparken "
                         "ligger inom fem till tio minuters promenad",
                         "Svag – utblicken är stad, inte natur; grönskan finns i kvarteret men inte "
                         "i fönstret"),
     "kungsgatan86": ("Ingen utblick är redovisad – annonsen har inte en enda interiörbild. Gården "
                      "har en gräsyta med uteplats och gatan är trädkantad, men våning 2 av 5 i ett "
                      "slutet kvarter ger normalt fasad mot fasad; Kungsholmstorg och Rålambshovs"
                      "parken finns i närområdet",
                      "Svag – och osäker: betyget vilar på gårdsbilden eftersom inga fönster visas"),
     "sanktpaulsgatan18": ("Maria Magdalena kyrkogårds trädkronor som ett sammanhängande grönt tak "
                           "rakt under fönstren på femte våningen, med kyrkans torn och Södermalms "
                           "takåsar bakom; Mariatorget runt hörnet och Mariaberget, Monteliusvägen "
                           "och Söder Mälarstrand några minuter bort",
                           "Utmärkt – en hel parkbild i vyn, och kyrkomark som skyddar den"),
     "sandelsgatan23a": ("Trädkronor utanför den franska balkongens pardörrar mot gatan, och båda "
                         "sovrummen mot den lummiga gården bakom huset som gränsar till en lekplats; "
                         "Tessinparken strax intill, Ladugårdsgärdet, Lill-Jansskogen och Norra "
                         "Djurgården på promenadavstånd",
                         "Mycket god – grönt åt båda hållen, och Tessinparken runt hörnet"),
     "kvarnholmsvagen126": ("Svindersviken rakt söderut med den skogsklädda sluttningen på andra "
                            "sidan, och Stockholms inlopp åt det andra hållet – vatten och skog "
                            "från samtliga rum och från söderbalkongen; strandpromenad under "
                            "utbyggnad runt hela halvön",
                            "Utmärkt – urvalets mest utpräglade naturutblick"),
     "hornsbergsstrand21": ("Trädkronor och kvartersgrönska från fönstren på våning 2; Ulvsundasjöns "
                            "badbryggor, Hornsbergs strandpromenad och Kristinebergs strandpark "
                            "utanför porten, men de syns inte inifrån",
                            "God – grönt men inte fritt; läget är bättre än utblicken"),
     "roslagsgatan37": ("Grönskande Vanadislunden rakt i blickfånget från terrassen i sydvästläge, "
                        "fri från insyn, ovanför takåsarna",
                        "Utmärkt – parken ligger i vyn, inte runt hörnet"),
     "disponentgatan6": ("Mälarens glittrande vatten, trädkronor och färgglada takåsar från balkongen "
                         "och från fönster i två väderstreck; strandpromenad, badbryggor och "
                         "Essingeparken hundra meter från porten",
                         "Mycket god – vatten och grönska i samma blickfång"),
     "fleminggatan70": ("Kungsholmens takåsar från vindsvåningen; sovrummen mot en lugn innergård. "
                        "Norr Mälarstrand och Rålambshovsparken på kort promenad, men syns inte",
                        "Svag – stadsvy, grönskan ligger en promenad bort"),
     "heleneborgsgatan38": ("Riddarfjärden, Norr Mälarstrand och Stadshuset åt ett håll; Långholmens "
                            "skogsklädda klippor, Pålsundet och trädkronor i balkonghöjd åt det andra",
                            "Utmärkt – vatten och skog i samma blickfång"),
     "gotgatan69": ("Södermalms takåsar från den privata terrassen högst upp, utan insyn; "
                    "Götgatans stadsmyller nedanför",
                    "Svag – urvalets mest urbana utblick"),
     "bellmansgatan15": ("Två balkonger åt skilda håll: lummig grönska med Maria Magdalena kyrka som "
                         "fond från vardagsrummet, Van der Nootska palatset från 1600-talet och "
                         "Södermalms takåsar från sovrummet",
                         "Mycket god – trädkronor i räckeshöjd åt ett håll"),
     "eknasvagen8b": ("Fri sjöutsikt över Mälaren och omgivande grönska från gavelläget högst upp, "
                      "fönster i tre väderstreck; badplats, båthamn och klippor på gångavstånd",
                      "Utmärkt – vatten och grönska, skärgårdskänsla innanför tullarna"),
     "kvarngatan22": ("Södermalms takåsar och trädkronor från takterrass och två balkonger på "
                      "Kvarnberget",
                      "Mycket god – grönskan når upp i terrasshöjd"),
     "pipersvag165": ("Föreningens egen trädgård med fruktträd, pergola och gräsytor rakt under "
                      "balkongen; Brunnsviken, Bergianska trädgården, Hagaparken och "
                      "Nationalstadsparken runt knuten",
                      "Utmärkt – park och natur, inte gata och gård"),
     "teknologgatan7c": ("Vasastans tak från terrassen; balkong och terrass mot en lugn innergård. "
                         "Tegnérlunden, Observatorielunden och Vasaparken ligger några minuter bort "
                         "åt tre håll",
                         "Måttlig – lugn gård, parkerna finns runt om men inte i vyn"),
     "ekhagsvagen12": ("Fri utsikt rakt över Lilla Värtan från det mest sjönära huset i Ekhagen; "
                       "Nationalstadsparkens ekskogar, stränder och klippor utanför porten",
                       "Utmärkt – vatten och naturreservat i samma blickfång"),
     "artillerigatan85": ("Hörnbalkong med sol från tidig morgon till sen kväll över kvarteret; "
                          "innergård med sittgrupp, planteringar och grill. Ladugårdsgärdet och "
                          "Djurgården några minuters promenad bort, men utanför synfältet",
                          "Måttlig – planterad gård, inte natur"),
     "valhallavagen172": ("Balkong i högt, insynsskyddat läge med trädkronor rakt utanför; "
                          "Karlaplan, Gärdet och Djurgården inom kort promenad",
                          "Mycket god – grönskan står i balkonghöjd"),
     "lindvallsgatan2": ("Stor balkong mot en grönskande innergård med föreningens växthus; "
                         "Pålsundet, Långholmen och Årstaviken inom gångavstånd men utanför vyn",
                         "God – uppvuxen gårdsgrönska, inte natur"),
     "karlbergsvagen78": ("Söderbalkong mot innergården i gårdshuset; grönskande förgård med "
                          "sittgrupp. Vasaparken, Karlbergs slottspark och Karlbergssjön nära, men "
                          "inte synliga",
                          "Måttlig – välskött gård utan fri sikt"),
     "alstromergatan35": ("Tak, gårdar och himmel genom takfönster i två riktningar; huset ligger "
                          "indraget mitt i kvarteret Ankaret. Hornsbergs strand och "
                          "Rålambshovsparken på promenadavstånd",
                          "Svag – himmel och tak, ingen grönska i vyn"),
     "bellmansgatan19": ("Rymlig balkong mot en stor gård som angränsar till Van der Nootska "
                         "palatset och är lummig sommartid; grönskande träd och buskar samt takåsar "
                         "enligt mäklaren",
                         "Mycket god – trädkronor och 1600-talspalats i samma vy"),
     "tulegatan25": ("Vasastans tak, kupor och skorstenar från terrassen i sydväst; grönskan finns på "
                     "föreningens ombyggda innergård men syns inte från våning 4",
                     "Svag – stadsvy, grönskan ligger på gården"),
     "atlasgatan20": ("Atlasområdets takåsar genom den franska balkongen, med sol från morgon till "
                      "eftermiddag; det andra sovrummet mot en lugn innergård. Vasaparken runt hörnet",
                      "Svag – takåsar, och uteplats saknas helt"),
     "mjolnarvagen26": ("Fri utsikt över Saltsjön och Djurgården – vatten och skog i samma blickfång",
                        "Utmärkt"),
     "ostgotagatan19": ("Genomgående öst–väst mitt emellan Mosebacke och Nytorget; balkong med "
                        "morgonsol mot gården. Katarina kyrkogård som grön oas i kvarteret",
                        "Svag – stadsläge, grönskan ligger utanför fönstret"),
     "danderydsgatan28b": ("Egen uteplats mot en grönskande, ostörd innergård i Lärkstaden – och "
                           "eftersom bostaden ligger en halvtrappa upp står grönskan i ögonhöjd",
                           "God – gårdsgrönska nära, men ingen vy"),
     "dobelnsgatan87": ("Stenlagd uteplats omgiven av uppvuxen grönska mot innergården i sydvästläge, "
                        "nådd genom pardörrar från sovrummet; vardagsrum och ett sovrum mot "
                        "Döbelnsgatan. Vanadislunden några minuter bort",
                        "God – eget uterum i grönskan, men ingen utblick"),
     "riddargatan54": ("Himmel och takåsar från balkongen i sydvästläge, på en enkelriktad gata där "
                       "huset mitt emot används som kontor; Djurgårdens grönska ett kvarter bort",
                       "Svag – tak och himmel, ingen grönska i vyn"),
     "narkesgatan2": ("Underlaget anger varken våningsplan eller väderstreck; adressen ligger i "
                      "SoFo-kvarteren vid Nytorget",
                      "Ej bedömd – annonsen är borttagen"),
     "katarinabangata33": ("Södermalms takåsar och Katarina kyrka från takterrassen",
                           "Svag – takåsar och en kyrka, ingen grönska i vyn"),
    }
    for o in ACTIVE_OBJECTS:
        a, b_ = _green.get(o["slug"], ("–", _GREEN_RATING[o["slug"]]))
        _g.append([o["name"], a, b_])
    A(table(_g, [W * 0.20, W * 0.58, W * 0.22]))
    A(Spacer(1, 3 * mm))
    # Generated and not handwritten (2026-10-11): the selected set changes with
    # every viewing period, and a sentence naming properties by hand names the
    # wrong ones a week later.
    _by_nature = {}
    for o in RANK_OBJECTS:
        _by_nature.setdefault(_GREEN_RATING[o["slug"]], []).append(o)
    A(P("Ert andra kriterium är natur i utsikten. " + " ".join(
        "<b>%s</b>: %s." % (g, _name_list(v))
        for g, v in sorted(_by_nature.items(),
                           key=lambda kv: -rank_check.SKALA["natur"].get(kv[0], -1)))))
    A(Spacer(1, 3 * mm))

    # Outdoor space and fireplace, the two criteria Task.md added on 2026-09-23.
    # Read by hand into facts.UTERUM / facts.ELDSTAD and not taken from Booli's
    # list of fittings -- see facts.py for why. The model prices a balcony and a
    # fireplace as yes/no fittings; the ranking reads the size and the state,
    # which the model does not see.
    A(P("Balkong, terrass och eldstad", "h3"))
    _ue = [["Objekt", "Uterum", "Eldstad"]]
    for o in ACTIVE_OBJECTS:
        _ue.append([o["name"], uterum_text(o["slug"]), eldstad_text(o["slug"])])
    A(table(_ue, [W * 0.20, W * 0.46, W * 0.34]))
    A(Spacer(1, 3 * mm))
    _TERRACE = [o for o in RANK_OBJECTS if FACTS.UTERUM[o["slug"]][0] == "Stor terrass"]
    _NO_OUTDOOR = [o for o in RANK_OBJECTS if FACTS.UTERUM[o["slug"]][0] == "Ingen"]
    _FIRE = [o for o in RANK_OBJECTS if FACTS.ELDSTAD[o["slug"]][0] == "Fungerande"]
    _FIRE_POSSIBLE = [o for o in RANK_OBJECTS if FACTS.ELDSTAD[o["slug"]][0] == "Möjlig"]
    A(P("Er kravlista vill ha balkong eller terrass, och helst stor, och föredrar en eldstad eller "
        "möjlighet till en. %s %s "
        "%s%s "
        "En fransk balkong räknas inte som uterum, och inte heller en gemensam takterrass; en "
        "egen uteplats på marken räknas som terrass. En eldstad som annonsen inte nämner finns "
        "inte i bedömningen, och en som den nämner utan förbehåll räknas som fungerande tills "
        "sotaren sagt något annat – intyget står i checklistan. Modellen prissätter balkong och "
        "öppen spis som utrustning ur Boolis uppgifter; storleken och skicket ser den inte, och "
        "det är bara i rangordningen de väger."
        % (("<b>%s av %s har en stor terrass</b>: %s."
            % (spell(len(_TERRACE)).capitalize(), spell(len(RANK)), _name_list(_TERRACE)))
           if _TERRACE else "<b>Ingen av dem har en stor terrass.</b>",
           ("Bara %s saknar uterum helt." % _name_list(_NO_OUTDOOR)) if _NO_OUTDOOR
           else "Alla har något slags uterum.",
           ("<b>%s har en eldstad</b> som annonsen redovisar utan förbehåll: %s."
            % (spell(len(_FIRE)).capitalize(), _name_list(_FIRE)))
           if _FIRE else "<b>Ingen har en eldstad</b> som annonsen redovisar utan förbehåll.",
           (" Hos %s är den möjlig men inte i bruk." % _name_list(_FIRE_POSSIBLE))
           if _FIRE_POSSIBLE else "")))
    A(PageBreak())


def compare_associations(A):
    """Section 5, printed as "Jämförelse: föreningarnas ekonomi"."""
    A(band_heading("Jämförelse: föreningarnas ekonomi", "5"))
    A(Spacer(1, 5 * mm))
    A(P("Detta är rapportens viktigaste tabell. Köpeskillingen betalar ni en gång; föreningens ekonomi "
        "betalar ni varje månad så länge ni bor kvar – och den avgör hur stor risken är att avgiften "
        "fördubblas den dag stammarna eller fasaden ska bytas.", "lead"))
    A(Spacer(1, 2 * mm))
    _f = [["Förening / objekt", "År", "Skuld per kvm", "Soliditet", "Sparande /kvm", "Ränte-\nkänslighet",
           "Årsavgift /kvm", "Snitt-\nränta", "Lån totalt", "Mark"]]
    for o in ACTIVE_OBJECTS:
        r = _FEE_ROWS[o["slug"]]
        mark = "Äger" if o["owns_land"] else "Tomträtt"
        _f.append([Paragraph("<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>" %
                             (o["association"], o["name"]), S["cell"]),
                   r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7],
                   Paragraph(("<font color='#9B2C2C'><b>%s</b></font>" % mark) if not o["owns_land"] else mark,
                             S["cell"])])
    A(table(_f, [W * 0.165, W * 0.062, W * 0.104, W * 0.082, W * 0.088, W * 0.094, W * 0.090,
                  W * 0.075, W * 0.094, W * 0.102],
             align={i: "RIGHT" for i in (2, 3, 4, 5, 6, 7, 8)}, fontsize=7.4))
    # One note per marker, printed only when a row that is actually in the
    # table carries it. The notes used to be one paragraph written for
    # whichever associations were featured when it was written, and went on
    # explaining markers for properties the table no longer showed.
    _NOTES = [
     ("*",
      "Beräknat av oss ur årsredovisningens balansräkning respektive ur indirekt nettoskuld"
      " och andelstal, eftersom nyckeltalen inte redovisas i samma form."),
     ("**",
      "Soliditeten vilar helt eller delvis på en uppskrivningsfond och är därför inte "
      "jämförbar rakt av: Brf Hvilan (Roslagsgatan 37) redovisar en uppskrivningsfond om "
      "50,4 Mkr mot ett balanserat resultat på −18,8 Mkr. En uppskrivning är inte fusk, men"
      " den ger föreningen varken likviditet eller pantutrymme — och det är de två sakerna "
      "som avgör om ett underhållsprojekt kan finansieras utan avgiftshöjning."),
     ("§§",
      "Bf Höken n:o 20 u.p.a. (Götgatan 69) är en bostadsförening och redovisar "
      "<i>andelsyta</i>, inte bostadsrättsyta. Siffran är jämförbar i storleksordning men "
      "inte definitionsmässigt identisk med de övriga."),
     ("¶¶",
      "Lånesumman går inte att läsa ut ur den inskannade årsredovisningen; skulden per "
      "kvadratmeter är däremot redovisad och är det tal jämförelsen bygger på."),
     ("¶",
      "Brf Magdalena 4 (Sankt Paulsgatan 18) redovisar skulden per kvadratmeter "
      "<i>upplåten</i> bostadsrätt, och i den ytan ingår föreningens fem "
      "bostadsrättslokaler; räknat enbart på bostadsytan blir skulden 2 266 kr/kvm."),
     ("◊",
      "Årsredovisningen avser ett tidigare räkenskapsår än 2025, därför att föreningen inte"
      " publicerat något nyare: Brf Herden 5 (Fleminggatan 105) 2024, "
      "BF Trygg u.p.a. (Tulegatan 32A) och Brf Nykterheten 3 "
      "(Kungsgatan 86) 2023. Talen är läsbara men ett till tre år gamla, och skulden kan ha"
      " rört sig sedan dess."),
     ("◊◊",
      "Soliditeten redovisas inte bland föreningens egna nyckeltal. För Brf Sjöhästen 12 "
      "(Amarantergränd 1) vilar dessutom hela det egna kapitalet på en uppskrivningsfond om"
      " 8,8 Mkr mot en ansamlad förlust om −5,6 Mkr, vilket gör talet missvisande även om "
      "det hade redovisats."),
     ("◊◊◊",
      "Soliditeten ligger nära noll därför att fastigheten står kvar till ett historiskt "
      "anskaffningsvärde — BF Eken nr 2 (Hagagatan 14) köpte sitt hus 1909 och redovisar 8 "
      "% mot ett taxeringsvärde på 79,9 Mkr och en skuld på 5,6 Mkr. Talet mäter "
      "bokföringen och inte styrkan; läs skulden per kvadratmeter i stället."),
     ("‡",
      "Föreningen har ännu inte redovisat något räkenskapsår i drift; talen är den "
      "ekonomiska planens eller kostnadskalkylens, räntan är kalkylräntan, och "
      "räntekänsligheten är läst eller räknad ur känslighetsanalysen."),
     ("‡‡",
      "Brf Montebello 1:s snittränta på 1,72 % är urvalets lägsta men en ögonblicksbild: "
      "hela skulden om 9,0 Mkr var bunden till 2026-01-23 respektive 2026-01-28 och "
      "redovisas som kortfristig. Räkna med att den har stigit väsentligt när ni budar — "
      "men också med att räntekänsligheten på 6,1 % och 2025 års överskott på 1,03 Mkr gör "
      "höjningen hanterbar utan avgiftshöjning."),
     ("‡‡‡",
      "Den ekonomiska planen eller kostnadskalkylen redovisar ingen soliditet; talet är "
      "belåningsgraden mot anskaffningskostnaden, som mäter något annat."),
    ]
    _used = set()
    for _row in _f[1:]:
        for _c in _row[1:9]:
            _m = re.search(r"[*§¶◊‡]+$", str(_c))
            if _m:
                _used.add(_m.group(0))
    A(Paragraph(" ".join("%s %s" % (m_, t_) for m_, t_ in _NOTES if m_ in _used), S["fot"]))
    A(Spacer(1, 4 * mm))

    # The grade, with what it rests on. Written out per association because a
    # single word in the overview table is a verdict, and a verdict without its
    # grounds cannot be checked by the reader.
    A(P("Föreningens betyg", "h3"))
    A(P("Tabellen visar det betyg varje förening får i rangordningen och vad det vilar på. "
        "Betyget väger den risk som föreningsavdraget i priset inte bär; hur måtten är satta "
        "står i avsnitt 2. Ett tomt fält betyder att inget mått sticker ut åt det hållet — "
        "inte att föreningen saknar styrkor eller svagheter. Poängen ordnar föreningarna inom "
        "samma betyg och väger in hur långt varje mått ligger från materialets mitt, också där "
        "det inte räcker till en styrka eller svaghet.", "pS"))
    def _points(items):
        s = "; ".join(items)
        return s[:1].upper() + s[1:]

    _bt = [["Förening / objekt", "Betyg", "Poäng", "Styrkor", "Svagheter"]]
    for o in ACTIVE_OBJECTS:
        b = BETYG[o["slug"]]
        _bt.append([Paragraph("<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>"
                              % (o["association"], o["name"]), S["cell"]),
                    Paragraph(b["betyg"] + ("<br/><font size=6.5 color='#5A6560'>%s</font>"
                                            % prognos_text(o["slug"]) if b["prognos"] else ""),
                              S["cell"]),
                    num(b["poang"], 1) if b["poang"] is not None else "–",
                    Paragraph(_points(b["styrkor"]) or "–", S["cell"]),
                    Paragraph(_points(b["svagheter"])
                              or ("Föreningens skuld är inte läst ur ett bokslut"
                                  if b["betyg"] == "Okänd" else "–"), S["cell"])])
    A(table(_bt, [W * 0.22, W * 0.09, W * 0.07, W * 0.28, W * 0.34], fontsize=7.4))
    A(Spacer(1, 4 * mm))

    A(P("Så ska nyckeltalen läsas", "h3"))
    # Generated and not handwritten (2026-10-11): the selected set changes with
    # every viewing period, and a sentence naming properties by hand names the
    # wrong ones a week later.
    A(P("<b>Skuld per kvm bostadsrättsyta</b> är det mest använda måttet på hur belånad en "
        "förening är. Under ungefär 2 000 kr/kvm räknas som lågt, 2 000–5 000 kr/kvm som normalt och "
        "över 8 000–10 000 kr/kvm som högt. Det är skillnaderna i skuld som föreningsavdraget "
        "prissätter. Två saker är värda att läsa ut ur tabellen. Den ena är att <b>nivån säger "
        "mindre än riktningen</b>: en förening som amorterar eller just halverat skulden står "
        "starkare än samma nivå på väg uppåt. Den andra är att <b>en låg skuld i dag inte är "
        "detsamma som en låg skuld i morgon</b>: stammar utan plan eller en tomträttsavgäld som "
        "ska omförhandlas syns inte i skulden ännu."))
    A(P("<b>Räntekänsligheten</b> anger hur många procent årsavgiften behöver höjas för att "
        "kassaflödet ska bibehållas om snitträntan stiger en procentenhet. Läs den alltid "
        "tillsammans med <b>snitträntan och dess villkorsändringsdatum</b>: en låg snittränta "
        "på lån som snart ska villkorsändras beskriver ett läge som inte längre finns."))
    A(P("<b>Sparandet</b> visar hur många kronor per kvadratmeter föreningen får över till framtida "
        "underhåll, och det är det nyckeltal som skiljer en välskött förening från en som bara ser "
        "välskött ut. Ett lågt eller negativt sparande betyder att kommande underhåll måste "
        "finansieras med nyupplåning eller avgiftshöjning i stället för ur egen kassa, och det är "
        "därför underhållsplanen är den handling ni ska begära."))
    A(P("<b>Soliditeten ska läsas med försiktighet</b>. Den vilar mest på medlemmarnas insatser "
        "när föreningen bildades, eller på hur en stor renovering bokförts, snarare än på hur "
        "stark föreningen är i dag."))
    A(Spacer(1, 3 * mm))

    A(P("Intäktsstruktur – den underskattade risken", "h3"))
    # Read by hand from the accounts, one row per property; a property without
    # a row is left out of the table rather than given a guess.
    _revenue = {
     "disponentgatan6": ("52,9 %", "En lokal om 332 kvm uthyrd till ICA-handlaren bär nästan "
                         "hälften av intäkterna. En stabil hyresgäst, men en enda – och varje "
                         "omförhandling av hyran märks i avgiften."),
     "sigtunagatan5": ("66,5 %", "Två lokaler och åtta garageplatser bär en tredjedel. Den ena "
                       "lokalens hyra höjdes från 2026."),
     "volundsgatan3": ("67,1 %", "Två lokaler och en hyreslägenhet bär en tredjedel, och hyrorna "
                       "höjdes kraftigt 2025."),
     "storskarsgatan6": ("71,2 %", "En lokal om 112 kvm och andra intäkter bär knappt en "
                         "tredjedel."),
     "ludvigsbergsgatan33": ("75 %", "Fyra hyresrätter, en lokal och 61 parkeringsplatser bär "
                             "en fjärdedel. På kostnadssidan väger tomträttsavgälden tyngre än "
                             "någon intäkt."),
     "smedsbacksgatan32": ("79,1 %", "Två hyresrätter och tre förrådslokaler; liten exponering."),
     "lindvallsgatan2": ("80,2 %", "Liten exponering mot lokalhyresmarknaden."),
    }
    _i = [["Förening / objekt", "Årsavgifternas andel", "Innebörd"]]
    _i += [["%s<br/><font size=7>%s</font>" % (o["association"], o["name"]),
            _revenue[o["slug"]][0], _revenue[o["slug"]][1]]
           for o in ACTIVE_OBJECTS if o["slug"] in _revenue]
    if len(_i) > 1:
        A(table(_i, [W * 0.26, W * 0.20, W * 0.54]))
        A(Spacer(1, 3 * mm))
    A(P("En låg avgift som vilar på lokalhyror är inte gratis – den är en position i den "
        "kommersiella fastighetsmarknaden som ni tar utan att välja den. En förening som hämtar "
        "nästan allt från medlemmarna har i stället nästan ingen vakansrisk, men varje "
        "kostnadsökning landar direkt på avgiften. Ingen av strukturerna är bättre än den andra i "
        "sig; poängen är att veta vilken man köper."))


def verdict_band(o):
    """The dark band under each property's pictures: the grades, then the prices.

    What the section exists to produce, directly under the pictures and above
    the facts it is drawn from -- the same place the house report puts its own.
    It used to close the section, which meant the reader met the price reasoning
    before the price and had to read the section twice.

    Two rows since 2026-09-24. The first is the ranking's five criteria, in the
    order of the table in section 1. The second is the price in its three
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

    A property out of play gets its outcome in the last cell and no maximum
    bid: advice on a bid that cannot be placed is no advice.
    """
    s_ = o["slug"]
    mv = o["mv"]
    small = "<br/><font size=6.5 color='#C9D6CF'>%s</font>"

    def cells(pairs):
        return [Paragraph("<font size=6.5 color='#C9D6CF'>%s</font><br/>"
                          "<font color='#FFFFFF'>%s</font>" % (label.upper(), value), S["cell"])
                for label, value in pairs]

    grades = cells([("Ljus", o["light_rating"]), ("Natur", _GREEN_RATING[s_]),
                    ("Uterum", FACTS.UTERUM[s_][0]), ("Eldstad", FACTS.ELDSTAD[s_][0]),
                    ("Förening", betyg_text(s_)
                     + (small % prognos_text(s_) if BETYG[s_]["prognos"] else ""))])

    v_notes = []
    if not mv["forening"]["last"]:
        v_notes.append("föreningen ej läst")
    if mv["renovering"]["okand"]:
        v_notes.append("skicket delvis okänt" if mv["renovering"]["poster"] else "skicket okänt")
    if is_out_of_play(s_):
        last = ("Utfall", outcome_short(s_))
    elif o.get("fast_pris"):
        # No bid to place: the cell tests the fixed price against the value.
        gap = o["asking_price"] - o["v_hog"]
        last = ("Fast pris mot värdet",
                ("<b>%s Mkr över</b>" % mkr(gap) if gap > 0 else "<b>Inom värdet</b>")
                + small % "mot motiverat värdes övre gräns · ingen budgivning")
    else:
        b_notes = ["= övre gränsen för motiverat värde"]
        if o["v_hog"] < o["pris_med"]:
            b_notes.append("under förväntat slutpris")
        if o["v_hog"] > BUDGET:
            b_notes.append("över er ram")
        last = ("Maxbud", "<b>%s Mkr</b>" % mkr(o["v_hog"]) + small % " · ".join(b_notes))
    prices = cells([
        # The seller's own figure, to the krona: it is not a model amount.
        ("Fast pris" if o.get("fast_pris") else "Utgångspris",
         kr(o["asking_price"]) if o["asking_price"] else "Ej angivet"),
        ("Bedömt andrahandsvärde" if o.get("fast_pris") else "Bedömt slutpris",
         "%s–%s Mkr" % (mkr(o["pris_lag"]), mkr(o["pris_hog"]))
         + small % ("förväntat %s Mkr" % mkr(o["pris_med"])
                    + ("" if o["meta"]["utg"]["used"] else " · bara jämförelser"))),
        ("Motiverat värde", "%s–%s Mkr" % (mkr(o["v_lag"]), mkr(o["v_hog"]))
         + small % " · ".join(["mittvärde %s Mkr" % mkr(o["v_med"])] + v_notes)),
        last])

    def row(cs):
        t = Table([cs], colWidths=[W / len(cs)] * len(cs))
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

    band = Table([[row(grades)], [row(prices)]], colWidths=[W])
    band.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, ACCENT),
    ]))
    return band


def property_sections(A):
    """Sections 6 onwards: one section per object, in ranking order."""
    def object_section(o, nr):
        out = []
        out.append(PageBreak())
        out.append(band_heading("%s — %s" % (o["name"], o["district"].split(",")[0]), str(nr)))
        out.append(Spacer(1, 3.5 * mm))

        flag = ""
        if not o["owns_land"]:
            flag = ("<font color='#9B2C2C'><b>Uppfyller inte kravet på att föreningen ska äga marken – "
                      "redovisas kortfattat.</b></font><br/>")
        # Why the flat is here when it is not here by its viewing, and the one
        # warning the selection used to give by leaving it out: an association
        # nobody has read is not one to bid into.
        if request_mark(o["slug"]):
            flag += "<font color='#5A6560'><b>%s.</b></font><br/>" % request_mark(o["slug"])
            if FG.betyg(o["slug"])["betyg"] == "Okänd":
                flag += ("<font color='#9B2C2C'><b>Föreningens ekonomi är inte läst – lägg inget "
                         "bud innan årsredovisningen är läst.</b></font><br/>")
        out.append(Paragraph("%s<b>%s</b> &nbsp;·&nbsp; %s &nbsp;·&nbsp; Mäklare: %s" %
                             (flag, o["heading"], o["association"], o["agent"]), S["pS"]))
        out.append(Spacer(1, 2.5 * mm))
        out.append(image_row(o["slug"], CAPTIONS[o["slug"]]))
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
             ["Uterum", uterum_text(o["slug"])],
             ["Eldstad", eldstad_text(o["slug"])]]
        h = [["Byggår", o["build_year"]],
             ["Energiprestanda", o["energy"]],
             ["Förening", o["association"]],
             ["Org.nr", o["org_number"]],
             ["Markupplåtelse", o["land"]],
             ["Föreningens storlek", o["association_size"]],
             ["Annons (byrå)", o["agent"]],
             ["Underlagets årtal", o["accounts_year"]],
             ["Natur i utsikten", _GREEN_RATING[o["slug"]]],
             ["Föreningens betyg", betyg_text(o["slug"])]]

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
            _text = ", ".join("%s, %s kvm, %s" % (r["datum"], num(r["boa"]), kr(r["pris"]))
                             for r in _h[:4])
            if m["hus_viktat"]:
                out.append(fact_box("Sålda i samma hus – väger tyngre än övriga", [
                    "%s. Omräknade till den här bostadens storlek och skick motsvarar de "
                    "<b>%s</b>, mot %s för jämförelseobjekten i stort."
                    % (_text, kr_model(m["hus_med"]), kr_model(o["pris_med"])),
                    "En försäljning i samma trapphus har samma läge, hus, förening, epok och "
                    "hiss som bostaden vi värderar – bara lägenheten skiljer. Med %d sålda i "
                    "huset väger de därför fyra gånger så tungt som en rad ur poolen i övrigt, "
                    "och prisbilden ovan är räknad med den vikten." % m["hus_n"]]))
            else:
                out.append(fact_box("Såld i samma hus – redovisad vid sidan av", [
                    "%s. Omräknad till den här bostadens storlek och skick motsvarar den "
                    "<b>%s</b>, mot %s för jämförelseobjekten i stort – en skillnad på %+.0f %%."
                    % (_text, kr_model(m["hus_med"]), kr_model(o["pris_med"]),
                       100 * (m["hus_med"] / o["pris_med"] - 1)),
                    "Det är den mest närliggande jämförelsen som finns, men det är en enda "
                    "försäljning, och underlaget säger inte om den speglar en ovanligt fin "
                    "bostad, en ovanligt ivrig köpare eller marknadsnivån. Den får därför inte "
                    "styra prisbilden ovan – den redovisas så att avvikelsen syns."]))
            out.append(Spacer(1, 2.5 * mm))
        out.append(P(fill_placeholders(o["price_reason"], o) + " " + conclusion(o)))
        out.append(P("Från bedömt %s till motiverat värde"
                     % ("andrahandsvärde" if o.get("fast_pris") else "slutpris"), "h3"))
        out.append(P(_association_sentence(o), "pS"))
        out.append(P(_renovation_sentence(o), "pS"))
        out.append(P(_value_steps(o), "pS"))
        out.append(P("<b>Renoveringsbehov.</b> " + fill_placeholders(o["renovation"], o)))
        out.append(Spacer(1, 2 * mm))
        out.append(Paragraph("Booli: %s &nbsp;|&nbsp; %s: %s" %
                             (o["url_booli"] or "finns inte på Booli", o["agent"],
                              o["url_agency"]), S["fot"]))
        return out


    def out_of_play_section(o, nr):
        """A short section for a property in the list that can no longer be bought.

        Sold, or with its advert withdrawn. The images come along. What is
        dropped is everything that is an instruction: the risk list, the
        renovation assessment, the comparison table, the price box. Those are
        written for someone about to attend a viewing and place a bid, and that
        viewing will not happen. What stays is what makes the property
        comparable -- the images, the fact box, the price assessment and what
        happened. A property that has left the list gets no section at all.
        """
        s_ = o["slug"]
        f = _BOOLI.get(s_) or {}
        out = []
        out.append(PageBreak())
        out.append(band_heading("%s — %s" % (o["name"], o["district"].split(",")[0]), str(nr)))
        out.append(Spacer(1, 3.5 * mm))
        # Vad bostaden ar, inte vad som hande med den: rapporten har ingen historik.
        if f.get("sald"):
            state = "SÅLD"
        elif s_ in WITHDRAWN:
            state = "ANNONSEN ÄR BORTTAGEN"
        else:
            state = "INTE TILL SALU"
        out.append(Paragraph(
            "<font color='#5A6560'><b>%s</b></font><br/>"
            "<b>%s</b> &nbsp;·&nbsp; %s &nbsp;·&nbsp; Mäklare: %s"
            % (state, o["heading"], o["association"], o["agent"]), S["pS"]))
        out.append(Spacer(1, 2.5 * mm))
        out.append(image_row(s_, CAPTIONS.get(s_, [])))
        out.append(Spacer(1, 3.5 * mm))
        out.append(verdict_band(o))
        out.append(Spacer(1, 3.5 * mm))

        # What happened, in plain words.
        if f.get("sald"):
            _error = 100.0 * (o["pris_med"] - f["slutpris"]) / f["slutpris"]
            what = ("Bostaden såldes för <b>%s</b>%s och avpublicerades. Slutpriset är källans "
                   "eget och inte vår bedömning, vilket gör affären till ett prov på modellen: "
                   "den landade på %s, alltså %s %% %s. Medianen är räknad <i>utan</i> den här "
                   "affären i jämförelseunderlaget — annars hade modellen fått se facit innan "
                   "den gissade."
                   % (kr(f["slutpris"]),
                      (" den " + _date_text(f["borttagen"])[len("den "):]) if f.get("borttagen") else "",
                      kr_model(o["pris_med"]), num(abs(_error), 1),
                      "för högt" if _error > 0 else "för lågt"))
        else:
            what = ("Annonsen är borttagen utan att bostaden är såld. Den står kvar i den "
                   "sparade listan, men det finns ingen annons att buda genom, och därför "
                   "räknas den inte med i jämförelserna och budråden. Prisbedömningen ovan "
                   "gäller om den läggs ut igen.")
        out.append(fact_box("Såld" if f.get("sald") else "Annonsen är borttagen",
                            [what], colour=DAMPBG))
        out.append(Spacer(1, 3.5 * mm))

        # The fact box stays in full. It is the property's characteristics, and those
        # are exactly what make the comparison with the remaining ones meaningful.
        v = [["Pris per kvm boarea", (num(o["kvm_pris"]) + " kr") if o["kvm_pris"] else "–"],
             ["Boarea / biarea", "%s kvm%s" % (num(o["living_area"]),
                                               (" + %s kvm" % num(o["secondary_area"])) if o["secondary_area"] else "")],
             ["Rum", o["rooms"] + " rum och kök"],
             ["Månadsavgift", "%s (%s kr/kvm/år)" % (kr(o["fee"]), num(o["avgift_kvm_ar"]))],
             ["Våning", o["floor"]],
             ["Hiss", o["lift"]],
             ["Ljusinsläpp", "%s – %s" % (o["light_rating"], o["light_short"])],
             ["Uterum", uterum_text(o["slug"])],
             ["Eldstad", eldstad_text(o["slug"])]]
        h = [["Byggår", o["build_year"]],
             ["Energiprestanda", o["energy"]],
             ["Förening", o["association"]],
             ["Markupplåtelse", o["land"]],
             ["Natur i utsikten", _GREEN_RATING[s_]],
             ["Föreningens betyg", betyg_text(s_)],
             ["Annons (byrå)", o["agent"]]]

        def mini_table(rows, width):
            d = [[Paragraph("<b>%s</b>" % a, S["cell"]), Paragraph(str(b_), S["cell"])]
                 for a, b_ in rows]
            t = Table(d, colWidths=[width * 0.42, width * 0.58])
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
        out.append(Spacer(1, 2 * mm))
        out.append(Paragraph("Booli: %s &nbsp;|&nbsp; %s: %s" %
                             (o["url_booli"] or "finns inte på Booli", o["agent"],
                              o["url_agency"]), S["fot"]))
        return out


    for s_ in FEATURED:
        _section = out_of_play_section if is_out_of_play(s_) else object_section
        for fl in _section(BY_SLUG[s_], SECTION_NUMBER[s_]):
            A(fl)
            # Straight after the page break the section opens with, so that a
            # row in section 1 lands on the top of the page the property
            # starts on and not somewhere down it.
            if isinstance(fl, PageBreak):
                A(tables.Anchor(anchor(s_)))


def sold_properties(A):
    """The sold objects -- the report's own test against outcomes."""
    #
    # The table shows every sold object we have evidence for, not only those in the
    # current list. The reason is that the backtest in method_figures is computed
    # over exactly that set: were the table to show only the sold ones that happen
    # to remain in the list it would say "one object" while the sentence beside it
    # said "eight sold", and the reader would have no way of seeing that these were
    # two different sets. It is also the one place, beside the source list, where a
    # property that has left the list is still named: as evidence behind the
    # figure, not as an object of the report (decided 2026-10-01).
    A(band_heading("Sålda objekt – rapportens eget prov", str(NR_SOLD)))
    A(Spacer(1, 5 * mm))
    _SOLD_ALL = sorted(_B["per"], key=lambda k: sold.facts_of(k)["borttagen"] or "")
    _SOLD_OUT = [k for k in _SOLD_ALL if k not in _ACTIVE]
    A(P("%s bostäder i underlaget är sålda, och %s. Ingen av dem går att köpa, men de är "
        "<b>det enda facit vi har</b> på hur väl bedömningarna faktiskt träffar, och deras "
        "slutpriser ingår i jämförelseunderlaget för de bostäder som är kvar. Därför står de "
        "alla här, också de som lämnat listan och i övrigt inte redovisas i rapporten."
        % (spell(len(_SOLD_ALL)).capitalize(),
           ("ingen av dem står i den sparade listan" if len(_SOLD_OUT) == len(_SOLD_ALL) else
            "%s av dem står i den sparade listan och %s inte"
            % ((lambda n: "en" if n == 1 else spell(n))(len(_SOLD_ALL) - len(_SOLD_OUT)),
               spell(len(_SOLD_OUT))))), "lead"))
    _sa = [["Objekt", "Rang", "I listan", "Utgångspris", "Slutpris", "Mot utgång",
            "Modellens median", "Modellfel", "Såld"]]
    for s_ in _SOLD_ALL:
        f = VL.SUBJECTS[s_]
        b = _B["per"][s_]
        _facts = sold.facts_of(s_)
        _sa.append([f["name"],
                    # The rank for a sold property still in the list, which keeps its place in
                    # the order; a dash for one that has left the list and is no longer ranked.
                    str(RANK_ALL.index(s_) + 1) if s_ in RANK_ALL else "–",
                    "Ja" if s_ in _ACTIVE else "Nej",
                    kr(f["asking_price"]), kr(f["slutpris"]),
                    _facts["diff"] or "–", kr(b["median"]),
                    "%+.0f %%" % b["fel"], _facts["borttagen"] or "–"])
    A(table(_sa, [W * 0.18, W * 0.06, W * 0.09, W * 0.115, W * 0.115, W * 0.09, W * 0.13,
                   W * 0.10, W * 0.11],
             align={1: "CENTER", 3: "RIGHT", 4: "RIGHT", 5: "RIGHT", 6: "RIGHT", 7: "RIGHT",
                    8: "CENTER"},
             fontsize=7.6))
    A(Spacer(1, 3 * mm))
    A(P("Kolumnen <i>Modellfel</i> är rapportens eget prov, och medianen i kolumnen bredvid är "
        "räknad <i>utan</i> bostadens egen affär i poolen — annars hade modellen fått se facit "
        "innan den gissade, och provet vore inget prov. %s Det säger två saker. Att prisbilden i "
        "de här kvarteren går att räkna fram med rimlig träffsäkerhet, och att en enskild "
        "budgivning ändå kan sluta var som helst: %s. Ett intervall är en förväntan om ett "
        "normalutfall, inte ett tak för vad någon annan är beredd att betala."
        % (BACKTEST_SENTENCE, OUTLIER_SENTENCE), "p"))
    A(Spacer(1, 2 * mm))
    A(P("%s Utgångspriserna i det här segmentet är satta för att dra folk till visning, inte för "
        "att beskriva vad bostaden kostar. Räkna med att betala över utgång, och läs modellens "
        "intervall och inte annonsen som utgångspunkt för vad som är rimligt."
        % OVER_ASKING_SENTENCE, "p"))
    A(PageBreak())

    A(PageBreak())


def recommendation(A):
    """The recommendation and bid strategy."""
    A(band_heading("Rekommendation och budstrategi", str(NR_RECOMMENDATION)))
    A(Spacer(1, 5 * mm))
    A(P("Ljuset är ert främsta kriterium och naturen i utsikten det andra, följda av "
        "föreningen, balkong eller terrass och eldstad; hissen väger inte. Ordningen räknas "
        "fram: varje kriterium har en vikt, och placeringen är summan av dem och inte en "
        "handbedömning. "
        "%s av de %s bostäder rapporten redovisar går att köpa och återstår att ta ställning till.%s"
        % (spell(len(RANK)).capitalize(), spell(len(FEATURED)),
           (" Av dem faller %s på formell grund: %s innehas med tomträtt, vilket bryter mot ert "
            "grundkrav." % (spell(len(LEASEHOLD)), _name_list(LEASEHOLD))) if LEASEHOLD else ""),
        "lead"))
    A(P("Prisbilderna nedan kommer ur modellen och inte ur en handbedömning. Den räknar om "
        "jämförbara slutpriser i bostadens eget kvarter till dess storlek, byggnadsepok, "
        "våningsplan och utrustning, läser dem en gång till genom bostadens utgångspris där det "
        "finns ett, och redovisar intervallet som 25:e till 75:e percentilen av båda läsningarna. "
        "Mot de %s sålda objekten träffar den i snitt inom %s %%, och varje siffra går att spåra "
        "tillbaka till namngivna försäljningar. Modellen ser däremot inte allt: den prissätter "
        "varken en förenings balansräkning, ett beslutat reliningprojekt eller det förhållandet att "
        "ett köp formellt avser två bostadsrätter. Sådant står i objektets eget avsnitt och ska "
        "vägas in <i>vid sidan av</i> intervallet, inte i det."
        % (spell(_B["n"]), num(_B["medelfel"], 1))))
    A(Spacer(1, 2 * mm))

    # Generated and not handwritten (2026-10-11): the selected set changes with
    # every viewing period, and a sentence naming properties by hand names the
    # wrong ones a week later.
    def _ram(s_):
        return ("inom er ram" if BY_SLUG[s_]["pris_med"] <= BUDGET
                else "över er ram på %s Mkr" % num(BUDGET / 1e6, 1))

    def _pitch(s_):
        o = BY_SLUG[s_]
        return ("<b>%s</b> (plats %d) — %s Modellen landar på %s, %s. %s"
                % (o["name"], RANK_ALL.index(s_) + 1, RANK_REASONS[s_],
                   kr_model(o["pris_med"]), _ram(s_), _viewing_sentence(s_)))

    _buyable = [s_ for s_ in RANK if BY_SLUG[s_]["owns_land"]]
    if _buyable:
        A(P("Om ni bara ska lägga bud på ett objekt", "h2"))
        A(P(_pitch(_buyable[0])))
        A(Spacer(1, 2 * mm))
    if len(_buyable) > 1:
        A(P("Om ni vill lägga bud på flera", "h2"))
        for s_ in _buyable[1:]:
            A(P(_pitch(s_)))
        A(Spacer(1, 2 * mm))
    if LEASEHOLD:
        A(P("Gränsfall", "h2"))
        for o in LEASEHOLD:
            A(P(_pitch(o["slug"]) + " <b>Föreningen står på tomträtt</b>, vilket bryter mot "
                "ert grundkrav."))

    A(P("Budstrategi i praktiken", "h2"))
    _bs = [["Objekt", "Startbud", "Riktbud", "Maxbud", "Kommentar"]]
    _came = {
     "alkemisten1904": "Fast pris – ingen budgivning. Begär lägenhetsbeskrivningen för C-1904 "
                       "av mäklaren, och fråga när byggstartsbeslutet väntas och hur stor "
                       "del av bostäderna som är sålda mot anbudets krav på hälften.",
     "havsfruvagen4": "Begär årsredovisningen 2025 av mäklaren – den ligger bakom inloggning – "
                      "och se vad belåningen och resultatet blev efter fönsterrenoveringen. "
                      "Fråga hur lånen är bundna i dag.",
     "kvarnholmsvagen104a": "Fråga hur lånen till slut placerades – planen räknar med 87,9 "
                            "Mkr på två, tre och fyra år till 3,30 % – och vad avgiften blir "
                            "när det första lånet villkorsändras.",
     "torsgatan25": "Fråga vad Fastighetsägarnas bedömning av stamrenoveringen säger om "
                    "omfattning och kostnad, hur styrelsen tänker finansiera den, och om "
                    "badrummen ingår. Lägg inte om badrummet förrän det är klart.",
     "badstrandsvagen26": "Snart till salu, utan pris och utan visningsdatum. Anmäl intresse hos "
                          "mäklaren nu. Fråga hur stort lånet för fönstren och gårdsbjälklaget "
                          "blev och till vilken ränta, innan ni lägger första budet.",
     # --- tillkomna med listlasningen 8 oktober 2026
     "smedsbacksgatan32": "Visning söndag 11 oktober. <b>Begär bygglov och slutbesked för "
                          "vindsinredningen 2025</b>, en aktuell underhållsplan – den gällande är "
                          "från 2002 – och kostnad och finansiering för takomläggningen 2026. "
                          "Fråga vilken ränta de 4,65 Mkr fick i februari och mars.",
     "sigtunagatan5": "Visning söndag 11 och måndag 12 oktober. Utgångspriset ligger över "
                      "modellens median; bjud inte efter annonsen. Begär besked om när "
                      "stammarna från 1984 ska åtgärdas, bekräftelse på att ombyggnaden till "
                      "trea är godkänd av föreningen, och sotarintyg för eldstaden från 2021.",
     "volundsgatan3": "Budgivning pågår; visning söndag 11 oktober. Fråga vilken ränta lånet "
                      "om 3,3 Mkr som låg på 0,92 % fick i februari, och om avgiftssänkningen "
                      "om 14 % står sig. Fråga hur gammalt badrummet är – annonsen beskriver det "
                      "inte.",
     "ludvigsbergsgatan33": "Utgår formellt: tomträtt. Visning söndag 11 och måndag 12 "
                            "oktober. Går ni ändå vidare: begär styrelsens plan för hur "
                            "avgäldstrappan till 2028 ska betalas, och vad den betyder för "
                            "avgiften.",
     # --- tillkommen med listlasningen 2 oktober 2026
     "storskarsgatan6": "Budgivning pågår; visning söndag 11 oktober. Fråga mäklaren vilken "
                        "ränta de 3,3 Mkr som villkorsändrades i juni fick, vad som återstår av "
                        "försäkringsersättningen för branden, och om styrelsen räknar med en "
                        "höjning till 2027 – avgiften har höjts 10 % två år i rad.",
     # --- tillkommen med listlasningen 28 september 2026
     "sjobjornsvagen12": "Visning söndag 4 oktober och måndag 5 oktober. Utgångspriset "
                         "9 000 000 kr är budstart. Fråga mäklaren vilken ränta de 64 Mkr "
                         "som villkorsändras under 2026 har fått, och hur styrelsen ser på "
                         "avgiften för 2027, innan ni lägger första budet.",
     # --- tillkommen med listlasningen 24 september 2026
     "fabrikorvagen20": "Snart till salu, utan pris och utan visningsdatum. Anmäl intresse "
                        "hos mäklaren nu, så att ni får prisindikationen och visningen innan "
                        "annonsen går ut brett. Fråga vad Nacka kommuns detaljplan för Berget "
                        "tillåter framför huset innan ni lägger ett bud – det är den enda "
                        "uppgift som kan ändra utsikten ni betalar för.",
     # --- tillkommen med listlasningen 23 september 2026, senare samma dag
     "pipersgatan16": "Visning söndag 27 september. Budet är på bostaden, men det "
                      "avgörande beskedet gäller föreningen: fråga mäklaren hur mycket "
                      "föreningen räknar med att låna till stambytet i de övriga husen "
                      "2026–2028, och om styrelsen redan har en bild av avgiftsbeslutet i "
                      "november. Fråga också om inglasningen av terrassen är godkänd av "
                      "föreningen.",
     # --- tillkommen med listlasningen 23 september 2026
     "formansvagen21": "Inget utgångspris är satt än – bostaden är i skedet Snart till "
                       "salu. <b>Fråga mäklaren om rumsantalet</b>: föreningens register "
                       "säger 2 rok, och det bör vara klart att det andra sovrummet är "
                       "godkänt av styrelsen innan ni budar. Begär också besked om vad "
                       "lånet på 16 Mkr lades om till vid konverteringen 2026-09-30, och "
                       "om förskolans uppsagda lokal är uthyrd på nytt.",
     # --- tillkomna med listlasningen 22 september 2026
     "upplandsgatan62": "Utgångspriset ligger över takbudet, så utrymmet är litet och "
                        "beskedet enkelt: bjud inte över modellen därför att Boolis "
                        "maskinvärdering säger mer. <b>Begär föreningens plan för "
                        "amorteringen</b> – 9,93 Mkr på sexton bostadsrätter, och "
                        "föreningens egen prognos säger 9,64 Mkr om fem år. Begär också "
                        "besked om varför varken radonmätning eller OVK är utförd, och när "
                        "de ska göras. Kontrollera väderstrecken för de två balkongerna på "
                        "visningen: annonsen säger olika håll men inte vilka.",
     "mjolnarvagen4b": "Snart till salu, utan pris och utan visningsdatum. Anmäl intresse "
                       "hos mäklaren nu. Fråga vilken ränta de 49,1 Mkr som låg på 0,85 % fick "
                       "i juni, och vad styrelsen räknar med för avgift 2027, innan ni lägger "
                       "första budet.",
     "valhallavagen67": "Fråga vilken ränta lånet om 2,63 Mkr som förföll i maj 2026 fick. "
                        "Kontrollera bullret från Valhallavägen på visningen, och vilka rum som "
                        "vetter mot gatan.",
     # --- tillkomna med listlasningen 20 september 2026
     "norrastationsgatan62b": "Allt här handlar om föreningen, inte om bostaden. <b>Räkna om "
                              "avgiften för december 2026</b>: 86,7 av 130,9 Mkr villkorsändras "
                              "då, och 44,2 Mkr av dem löper i dag på 2,21 %. Be styrelsen om "
                              "sin egen kalkyl för utfallet och om beslut om avgiftsnivå för "
                              "2027. <b>Begär protokollet från tvåårsbesiktningen och "
                              "åtgärdsplanen</b> – det är den enda handling som säger något om "
                              "byggkvaliteten i ett hus från 2022, och årsredovisningen "
                              "redovisar varken fynden eller kostnaden. Fråga när föreningen "
                              "avser att upprätta en underhållsplan; den saknas. Fråga också "
                              "vad som gäller för den tomma lokalen – Brillo Pizzas inflyttning "
                              "är framskjuten till 2026 – och om garagebolaget Haga Boulevard "
                              "parkering AB, som föreningen är delägare i. Och begär "
                              "interiörbilder eller en visning innan bud: ingen bild inifrån "
                              "bostaden är publicerad.",
     "hagagatan14": "<b>Ring banken först.</b> Upplåtelseformen är andel i bostadsförening, inte "
                    "bostadsrätt, och alla långivare belånar inte andelsrätter på samma villkor "
                    "– får ni nej är resten överflödigt. Därefter stammarna: el och VA byttes "
                    "1990–91, och föreningen spolade och filmade avloppen 2025. <b>Begär "
                    "filmningsprotokollet</b> och styrelsens skriftliga bedömning av när ett "
                    "stambyte behövs; posten finns inte i underhållsplanen fram till 2030 och är "
                    "den enda stora som återstår. Fråga efter <b>kökets ålder</b> – badrummet är "
                    "daterat till 2025 i annonsen, köket är inte daterat alls – och efter "
                    "lokalhyresavtalens löptider, eftersom två lokaler bär en tredjedel av "
                    "intäkterna. Gå på visningen vid en tid då ni ser hur mycket dagsljus som "
                    "når in en och en halv trappa upp mot gatan.",
     "vastmannagatan22": "<b>Utgå från att avgiften höjs minst tio procent 2026</b> – det står i "
                         "årsredovisningen, inte i annonsen – och be styrelsen om beslutet och "
                         "om nivån. Fråga sedan om stammarna: rörstambytet är från 1997–98 och "
                         "vid filmningen 2014 bedömdes tio till femton år återstå, alltså fram "
                         "till någonstans mellan 2024 och 2029. <b>Be om en färsk filmning</b>; "
                         "i en förening med elva lägenheter och inga lokalintäkter är det den "
                         "enskilt viktigaste uppgiften. Begär interiörbilder eller en "
                         "objektsbeskrivning – skicket beskrivs som mycket fint renoverat men är "
                         "varken daterat eller visat – och be om besked om arean, som är 78 kvm "
                         "enligt mätning och 76 enligt lägenhetsregistret. Kontrollera slutligen "
                         "att uteplatsen är upplåten till bostaden och inte bara nyttjad.",
     # --- tillkommet med listlasningen 19 september 2026
     "roslagsgatan32": "<b>Ring banken innan visningen.</b> Upplåtelseformen är andel i en "
                       "bostadsförening, inte bostadsrätt, och alla långivare belånar inte "
                       "andelsrätter på samma villkor – får ni nej är resten av frågorna "
                       "överflödiga. Därefter tidplanen: <b>begär entreprenadkontraktet för "
                       "vinds-, tak- och hissprojektet</b>, med färdigdatum och vitesklausul, "
                       "samt styrelseprotokollen från avtalstvisten 2025. Hissen är inbakad i "
                       "prisbilden men finns inte ännu. Fråga också efter lokalhyresavtalens "
                       "löptider – fem lokaler bär mer av intäkterna än medlemmarna gör – och "
                       "efter radonresultatet från 2025. Slutligen: gå ut på balkongen. Annonsen "
                       "säger grönskande innergård, bilden visar fasader och ställningar.",
     # --- tillkomna med listlasningen 19 september 2026
     "skanegatan95": "Årsredovisningen besvarar de två tyngsta frågorna: <b>stambytet är "
                     "komplett och gjort 2007–2008</b>, och föreningens bokslut för 2025 är "
                     "läst. Kvar att begära "
                     "före bud: <b>kostnadsbedömningen för innergårdens bjälklag</b>, som "
                     "enligt underhållsplanen rivs och läggs om 2028, energideklarationens "
                     "åtgärdsförslag, samt andelstal och våtrumsintyg för renoveringen 2021. "
                     "Bjud i nivå med modellen – utgångspris saknas, så budgivningen börjar "
                     "från ingenting.",
     "bravallagatan9b": "Föreningen är redan kontrollerad och stark – här handlar frågorna om "
                        "bostaden. Begär <b>årtal och våtrumsintyg för köks- och "
                        "badrumsrenoveringen</b>; bilderna visar hög standard men annonsen daterar "
                        "ingenting. Fråga vilka väderstreck fönstren och balkongen vetter mot, "
                        "eftersom ljuset från två håll är en stor del av det ni betalar för. Och "
                        "räkna kallt på kvadratmeterpriset: 142 778 kr/kvm är Östermalmsnivå för en "
                        "tvåa i Birkastan.",
     "amarantergrand1": "Begär <b>styrelsens tidplan och finansieringsbesked för de 10–12 stammar "
                        "som återstår</b> – 6–7 Mkr på 28 lägenheter är omkring 230 000 kr styck, "
                        "och frågan är om det tas som avgift, lån eller uttaxering. Begär de fyra "
                        "lokalhyreskontraktens löptider och hyresnivåer; de bär 43 % av intäkterna "
                        "och restaurangen har redan kostat föreningen pengar. Fråga slutligen om "
                        "avgiften ska höjas en tredje gång 2026 efter de två på 15 %. Balkong går "
                        "inte att få – stämmobeslutet undantar översta våningen.",
     "kungsgatan86": "<b>Utgår: tomträtt.</b> Årsredovisningen 2023 svarade på frågan som "
                     "annonsen aldrig ställde, och svaret var tomträtt sedan 1993 med en avgäld "
                     "avtalad att stiga från 164 till 368,5 tkr om året. Skulle ni ändå gå "
                     "vidare: begär <b>årsredovisningen för 2025</b> – den vi har är två år "
                     "gammal och visar redan ett resultat på −567 tkr – och styrelsens besked "
                     "om vad avgäldstrappan gör med årsavgiften. Begär också underhållsplanen, "
                     "vad renoveringen 1994–95 omfattade, bostadens eget skick rumsvis med "
                     "köks- och badrumsålder, våtrumsintyg, andelstal och sotningsprotokoll för "
                     "kakelugnen. Annonsen har inte en enda interiörbild.",
     "nybodaringen89": "Utgår: tomträtt. Om ni ändå går vidare är det en enda fråga som avgör allt "
                       "annat – <b>begär föreningens underlag inför omförhandlingen av "
                       "tomträttsavtalet 2027</b>, stadens senaste avgäldsförslag och styrelsens "
                       "egen beräkning av vad det gör med avgiften. Avgälden är redan uppe i "
                       "198 600 kr, 8,3 % av samtliga intäkter, och föreningen har inga lokaler att "
                       "fördela den på.",
     "sanktpaulsgatan18": "Begär andelstalet – det avgör vad ett stambyte kostar er, och det är "
                          "den enda siffra om bostaden som saknas helt. Be därefter om "
                          "filmningsprotokollet från stamspolningen 2025 och styrelsens skriftliga "
                          "besked om när stammarna bedöms behöva bytas. Bekräfta den öppna spisens "
                          "status och sotningsprotokollet: den syns på bilderna men står inte i "
                          "annonsen, och modellen har därför inte prissatt den.",
     "sandelsgatan23a": "Lokalerna är föreningens halva ekonomi – begär de elva hyreskontraktens "
                        "löptider, hyresnivåer och vakansläge innan något annat. Fråga därefter när "
                        "underhållsplanen, som tar slut 2030, ska förlängas, och begär "
                        "energideklarationens åtgärdsförslag med styrelsens ställningstagande. "
                        "Kontrollera att vindsstammarna från 2008–2009 gåtts igenom efter "
                        "läckaget 2025.",
     "kvarnholmsvagen126": "<b>Begär föreningens första årsredovisning</b>, eller om den inte är "
                           "klar, styrelsens senaste ekonomiska rapport och lånespecifikation med "
                           "faktiska räntor och bindningstider. Be om budgeten för 2027 och stäm av "
                           "mot den ekonomiska planens år 2 – avgiftshöjningen om cirka 20 % till "
                           "år 5 ligger redan i planen och ska synas i budgeten. Fråga när JM:s "
                           "räntegaranti upphör för varje lån, när garantibesiktningen är eller var, "
                           "och begär energideklarationen, som saknas i annonsen.",
     "hornsbergsstrand21": "<b>Tre skriftliga besked innan något annat: anslutningsgraden vid "
                           "tillträdet i januari 2026, föreningens faktiska lånespecifikation, och "
                           "om Skatteverket bedömt föreningen som äkta.</b> Utan dem är föreningens "
                           "ekonomi inte bedömd – planens egen känslighetsanalys spänner från "
                           "71,9 till 234,3 Mkr i skuld beroende på anslutningsgrad. Begär också "
                           "Stockholms stads besked om avgäldsunderlaget inför omräkningen "
                           "2030-01-01. Objektet innehas med tomträtt och bryter därmed mot ert "
                           "grundkrav; det redovisas ändå, eftersom bostaden i övrigt är den "
                           "billigaste per kvadratmeter i urvalet.",
     "sandhamnsgatan75c": "<b>Begär föreningens besked om kraven mot underentreprenörerna</b> – "
                          "vad som är fel i badrum och takbeläggning, vad det beräknas kosta och "
                          "vem som bär kostnaden nu när byggherren är i konkurs. Fråga när "
                          "uppvärmningssystemet ska driftsättas och när en underhållsplan ska "
                          "upprättas, och begär interiörbilder eller en visning: annonsen har "
                          "bara en gårdsbild och en planritning.",
 "roslagsgatan37": "Begär underhållsplanen och styrelsens besked om vad som ligger framför – "
                       "sparandet är noll två år i rad och ingenting är budgeterat. Begär också "
                       "bygglov, slutbesked och besiktningsprotokoll för vindsombyggnaden 2007 samt "
                       "besked om vem som ansvarar för terrassens tätskikt.",
     "disponentgatan6": "Snart till salu, utan pris; visning söndag 11 oktober. Begär "
                        "besked om vad de 9,0 Mkr sattes om till i januari 2026, "
                        "underhållsplanen i sin helhet och ICA-kontraktets löptid. Radonmätning "
                        "saknas helt och bör begäras före bud.",
     "fleminggatan70": "Reda ut balkongfrågan: Booli anger balkong, mäklarens faktaruta bara ett "
                       "tidigare bygglov för terrass. Begär kostnadsbedömningen för hissrenoveringen "
                       "2029, besked om vad som finansierades av skuldökningen 2025, och att "
                       "ombyggnaden till 3 rok är godkänd av föreningen.",
     "heleneborgsgatan38": "Budtaket ligger över er ram – det är budgeten som binder, inte "
                           "värderingen. Begär underhållsplanen 2022–2071 i original och "
                           "styrelsens besked om fasad, källarrör och värmesystem.",
     "gotgatan69": "<b>Stäm av med er bank först.</b> Bf Höken n:o 20 u.p.a. är en bostadsförening, "
                   "inte en bostadsrättsförening, vilket kan begränsa belåningen och därmed hur "
                   "mycket av ramen som är tillgänglig. Begär också besked om vattenskadan 2025 och "
                   "om styrelsens plan för den helt rörliga lånestocken.",
     "bellmansgatan15": "Be mäklaren förklara försäljningen i huset på 182 600 kr/kvm i juni 2026 – "
                        "den frågan avgör om bostaden är värd modellens nivå eller väsentligt mer. "
                        "Begär också filmningsprotokollet från stamspolningen och finansieringen av "
                        "fasadrenoveringen 2027.",
     "eknasvagen8b": "Begär underhållsplanen – årsredovisningen redovisar inga beslutade projekt, "
                     "och med sexton medlemmar och 31 % soliditet är det den viktigaste handlingen. "
                     "Räkna in ett kök (250–450 tkr) vid sidan av budet.",
     "kvarngatan22": "Inget utgångspris efter {dagar} dagar. Begär säljarens prisförväntan skriftligen, "
                     "elkostnaden för ett helt år, radonprotokoll efter saneringen 2022 och "
                     "styrelsens tidplan för relining.",
     "pipersvag165": "Inte till salu. Anmäl intresse och begär privat visning. Lägg inget bud innan "
                     "årsredovisning och energideklaration är inhämtade – underlaget är urvalets "
                     "tunnaste och hela bedömningen kan förskjutas av dem.",
     "teknologgatan7c": "Begär besked om vattenskadorna: var, vad de kostat, vad som återstår 2026 "
                        "och om försäkringen täckte. Begär rumsbeskrivning – mäklaren anger "
                        "'visst renoveringsbehov' utan att precisera. Fråga också om priset på "
                        "grannbostaden, om ni överväger de 180 kvm.",
     "ekhagsvagen12": "<b>Reda ut de två bostadsrätterna före bud.</b> Begär skriftligt besked från "
                      "styrelsen om sammanslagningen är godkänd och dokumenterad, och besked från "
                      "banken om två panter. Begär också budget och finansiering för fönsterprojektet "
                      "hösten 2026.",
     "artillerigatan85": "Begär samfällighetens senaste redovisning, löptider och indexklausuler för "
                         "de tre lokalkontrakten, samt kostnaden för avloppsspolningen 2026. "
                         "Kontrollera ljuset på plats – våning 2 av 5.",
     "valhallavagen172": "Begär underhållsplanen med kostnader: fem poster ligger inom fem år mot ett "
                         "sparande på 29 kr/kvm. Bekräfta att avgiften i annonsen redan innehåller "
                         "höjningen på 8 % från 1 juli, och begär besked om kostnaden för att bygga "
                         "den öppna spis mäklaren anger som möjlig.",
     "lindvallsgatan2": "Budgivning pågår; visning söndag 11 oktober. "
                        "<b>Begär årsredovisningen för 2025</b> – den senaste publicerade avser 2024 "
                        "och visar 4,3 % snittränta och ett sparande som fallit fyra år i rad. "
                        "Kontrollera balkongens läge på plats (mäklaren anger norr) och vad den "
                        "retroaktiva avgiften om 130 kr/mån avser.",
     "karlbergsvagen78": "Begär besked om hur många stammar som återstår i det löpande "
                         "reliningarbetet och om den här lägenhetens kök- och badrumsstammar är "
                         "åtgärdade. Fråga också om räntesatsen kassören ännu inte lämnat, och om "
                         "planen för avgiftshöjningar efter 2026.",
     "alstromergatan35": "<b>Föreningen är urvalets svagaste.</b> Begär amorteringsplanen och "
                         "styrelsens besked om hur 14 390 kr/kvm ska betalas ned, samt vad fasad och "
                         "hisstorg 2027/2028 beräknas kosta. Begär också elförbrukningen för ett helt "
                         "år – vindsplanet värms med el som ni betalar.",
     "bellmansgatan19": "Begär besked om vilken avgift som gäller: mäklaren säger oförändrad, "
                        "årsredovisningen att den höjdes 10 % i april 2026. Begär också "
                        "underhållsplanen och besked om vad renoveringen av avloppsledningarna 2021 "
                        "faktiskt omfattade – stammarna i kök och bad är inte utbytta.",
     "tulegatan25": "Pris på begäran. Begär räntebesked för de tre lånen som sätts om under 2026 "
                    "innan bud, samt vad vattenskadan i december 2025 kostade.",
     "atlasgatan20": "<b>Begär hela underlaget för stam- och reliningprojektet 2027</b> innan bud: "
                     "upphandling, kostnadsbedömning, hur mycket lånen ökar och vilken avgiftseffekt "
                     "styrelsen räknar med. Arbetet börjar med det här huset, och badrumstaket tas "
                     "ned i lägenheten. Begär också stämmoprotokollets punkt 18 i sin helhet.",
     "mjolnarvagen26": "Bjud i nivå med modellen och var beredd att gå därifrån. Begär "
                       "energideklaration, som saknas helt i underlaget.",
     "ostgotagatan19": "Begär kostnadsbedömningen för fönsterrenoveringen 2026/2027 – grönklassning "
                       "gör fönsterarbeten dyrare – och besked om hur många stammar som återstår i "
                       "de partiella stambytena. Kontrollera ljuset på plats: våning 1 av 3 utan hiss.",
     "danderydsgatan28b": "<b>Begär en fullständig objektsbeskrivning.</b> Mäklarens underlag saknar "
                          "rumsbeskrivning, utfört och planerat underhåll och besked om "
                          "avgiftsförändringar. Begär också föreningens underhållsplan – fyra "
                          "förlustår i rad mot ett sparande på 52 kr/kvm.",
     "dobelnsgatan87": "Räkna renoveringen först: 0,6–1,1 Mkr ligger bredvid budet, inte i det. "
                       "Begär sotarintyg för kakelugnen, styrelsens besked om stamspolningen 2026 "
                       "och om ett nytt badrum måste samordnas med den, samt underhållsplanen – "
                       "sparandet är noll.",
     "riddargatan54": "Begär föreningens underhållsplan med kostnader: fasad, fönster, el och "
                      "ventilation har 15–16 år kvar enligt föreningens egen bedömning, i en "
                      "förening med tolv lägenheter och negativt sparande. Begär också "
                      "lokalkontraktens löptid – de bär 62,5 % av intäkterna.",
     "katarinabangata33": "Utgår: tomträtt.",
    }
    for s_ in RANK:
        o = BY_SLUG[s_]
        if o.get("fast_pris"):
            # Nothing to bid: the row says the price and how it stands to the value.
            gap = o["asking_price"] - o["v_hog"]
            _bs.append([o["name"], "–", "–", "–",
                        Paragraph("%s <b>Fast pris %s – ingen budgivning</b>, %s motiverat värdes "
                                  "övre gräns. %s"
                                  % (_viewing_sentence(s_), kr(o["asking_price"]),
                                     ("%s över" % kr(round(gap, -3))) if gap > 0
                                     else ("%s under" % kr(round(-gap, -3))),
                                     fill_placeholders(_came.get(s_, ""), o)), S["cell"])])
            continue
        start = o["pris_lag"] - 400000
        if o["asking_price"]:
            start = max(o["asking_price"], start)
        _note = re.sub(r"(Budgivning pågår; )?[Vv]isning [^.]*?\d{1,2} "
                       r"(augusti|september|oktober|november|december)[^.]*\.\s*", "",
                       _came.get(s_, ""))
        _note = re.sub(r";\s*([A-ZÅÄÖ])", lambda m_: ". " + m_.group(1), _note)
        _bs.append([o["name"], kr_model(start), kr_model(o["pris_med"]), kr_model(o["v_hog"]),
                    Paragraph("%s %s" % (_viewing_sentence(s_),
                                         fill_placeholders(_note, o)), S["cell"])])
    A(table(_bs, [W * 0.185, W * 0.115, W * 0.115, W * 0.115, W * 0.47],
             align={1: "RIGHT", 2: "RIGHT", 3: "RIGHT"}))
    A(Paragraph("Startbud är det högre av utgångspriset och riktbudet minus 400 tkr; "
                + NO_PRICE_SHARE + " objekt saknar utgångspris helt. "
                "Riktbudet är modellens median, alltså det förväntade slutpriset. Maxbudet är "
                "det motiverade värdets övre gräns – inget läggs ovanpå det, och ligger det under "
                "riktbudet blir ni sannolikt överbjudna. "
                "Medianpriset per kvadratmeter är platt från plan två och uppåt, och det enda som "
                "syns är ett avdrag på " + num(abs(100 * _V["niva"][0]), 1) + " % för gatuplan — "
                "men ljuset betalas ändå: " + _bright_sentence() + ". Räkna med en budgivarskara "
                "som jagar samma egenskap som ni. Alla belopp avser köpeskilling.", S["fot"]))

    A(PageBreak())


def pre_bid_checklist(A):
    """What to check before bidding."""
    A(band_heading("Att kontrollera före bud", str(NR_CHECKLIST)))
    A(Spacer(1, 5 * mm))
    A(P("Gemensamt för alla objekt", "h2"))
    for _b in [
     "Begär den senaste årsredovisningen och stadgarna om de inte redan är publicerade, och "
     "2025 års bokslut där bara ett äldre finns publicerat.",
     "Fråga styrelsen skriftligen om beslutade eller diskuterade avgiftshöjningar de kommande tre åren, och "
     "vilka projekt som ligger i underhållsplanen 2026-2031 med uppskattad kostnad.",
     "Begär hyreskontraktens löptid, hyresnivå och hyresgästernas verksamhet för föreningens "
     "lokaler, särskilt där lokalhyror bär en stor del av intäkterna.",
     "Fråga när föreningens lån villkorsändras och till vilken ränta de är bundna. En snittränta på 2,5 % som "
     "ska villkorsändras nästa år är en dold kostnadsökning.",
     "Kontrollera energideklarationens datum. Flera i urvalet närmar sig tioårsgränsen.",
     "Be om senaste OVK-protokoll och eventuella radonmätningar.",
     "Kontrollera lägenhetsförteckningen: andelstal, pantsättningar och att ytan stämmer med mätbeviset.",
     "Be om föreningens underhållsplan i sin helhet, inte bara sammanfattningen i årsredovisningen.",
     "Gå på visning vid två olika tider på dygnet och kontrollera ljuset på plats: vilka väderstreck "
     "fönstren vetter mot, hur högt grannhusen når, hur långt in i rummen solen kommer och om något rum "
     "saknar eget fönster, och vad som står framför fönstren – ett öppet landskap eller en fasad. Ljus är "
     "ert främsta kriterium och det enda som inte går att renovera fram i efterhand.",
     "Begär sotarens intyg för varje eldstad ni räknar med. En eldstad som annonsen redovisar utan "
     "förbehåll räknas i rangordningen som fungerande, men att den får eldas avgörs först av "
     "sotaren. Där eldstaden i stället är möjlig – en kakelugn som inte är i bruk, en skorsten att "
     "ansluta till – fråga föreningen om den godkänner installationen och vad skorstensstocken klarar.",
     "Mät balkongen eller terrassen på visningen, och fråga om den är upplåten till bostaden eller "
     "bara nyttjad. Annonserna anger sällan storleken, och det är storleken som skiljer en stor "
     "balkong från en vanlig.",
     "För vindsvåningar och stora glaspartier: fråga om solavskärmning, markiser, kylning och om "
     "takfönstren är av lågenergityp. Mycket ljus innebär också sommarvärme.",
    ]:
        A(Paragraph(_b, S["li"], bulletText="□"))

    A(P("Objektsspecifikt", "h2"))
    _c = [["Objekt", "Kontrollera särskilt"]]
    _check = {
     "alkemisten1904": "<b>Den ekonomiska planen</b> när den upprättas: lånens placering och "
                       "räntor mot kalkylens 4,00 %, och om avgiften står sig. "
                       "<b>Förhandsavtalet</b>: vad som händer med förskottet om projektet inte "
                       "blir av eller tillträdet skjuts. Lägenhetsbeskrivningen för C-1904, "
                       "solavskärmningen av takfönstren och glaspartierna, och vad som ska "
                       "byggas på grannkvarteren framför fönstren.",
     "havsfruvagen4": "<b>Årsredovisningen 2025</b>: belåningen, som mäklaren anger till 1 837 "
                      "kr/kvm, och om förlusterna vänt efter avgiftshöjningarna. Underhållsplanen "
                      "från 2024. Sotarens intyg för den öppna spisen. Tätningen av burspråken – "
                      "vad den kostar och om den rör den här lägenheten.",
     "kvarnholmsvagen104a": "<b>Lånens slutliga placering</b>: belopp, bindningstider och "
                            "räntor mot den ekonomiska planens kalkyl. Garagesamfällighetens lån, "
                            "där föreningens andel är 3,17 Mkr. Tvåårsbesiktningen. Ljuset i "
                            "sovrummen, som har takfönster.",
     "torsgatan25": "<b>Stamrenoveringen</b>: konsulternas bedömning, kostnad, tidplan och "
                    "finansiering, och om föreningen bygger om badrummen. Underhållsplanen – "
                    "årsredovisningen säger att den finns, mäklaren att den ska tas fram 2026. "
                    "Arean: 80 kvm enligt föreningen, uppmätt till 78 kvm 2026. Annonsens "
                    "AI-möblerade bilder – se bostaden omöblerad. Balkongernas tätskikt från 2013.",
     # --- tillkomna med listlasningen 8 oktober 2026
     "smedsbacksgatan32": "<b>Bygglov och slutbesked för etaget</b>, som byggdes på föreningens "
                          "upplåtna råvind 2025, och vem som ansvarar för terrassens tätskikt. "
                          "Takomläggningen 2026: kostnad, tidplan och om den påverkar terrassen. "
                          "En aktuell underhållsplan – den gällande är från 2002 och uppdaterades "
                          "2016. Vilken ränta de 4,65 Mkr fick i februari och mars 2026. Sotarens "
                          "intyg för eldstaden. Sommarvärmen under snedtaket och de 16 kvm som inte "
                          "räknas som boarea. Ljudet från Frihamnen.",
     "sigtunagatan5": "När stammarna från 1984 ska åtgärdas – de är spolade 2020 men inte "
                      "bytta – och vad den nya underhållsplanen 2026–2076 säger om kostnaden. "
                      "Att ombyggnaden till trea är godkänd av föreningen, som har lägenheten "
                      "registrerad som en tvåa om 65 kvm. Sotarens intyg för eldstaden från "
                      "2021. Terrassens area, upplåtelse och tätskikt. Sommarvärmen under "
                      "snedtaket. Energideklarationen är inskannad – kontrollera klassen.",
     "volundsgatan3": "Vilken ränta lånet om 3,3 Mkr fick när bindningen på 0,92 % gick ut i "
                      "februari 2026, och om avgiftssänkningen om 14 % står sig därefter. "
                      "Badrummets ålder – annonsen beskriver det inte. Sotarens intyg för den "
                      "öppna spisen. Trapphusrenoveringen 2026 och dess kostnad. Hur mycket ljus "
                      "som når in på andra våningen, mot gata respektive gård.",
     "ludvigsbergsgatan33": "<b>Tomträtten</b>, före allt annat: avtalet gäller till 2044 och "
                            "avgälden stiger till 2,03 Mkr om året 2028. Begär styrelsens plan för "
                            "hur ökningen ska täckas och vad den betyder för avgiften. Fasaden, "
                            "utemiljön och relining av inkommande vatten, som ligger inom tio år. "
                            "Köket i original: vad ett nytt kök kostar. Hyresrätterna och vad "
                            "föreningen planerar med dem.",
     "badstrandsvagen26": "Bygglov, slutbesked och föreningens godkännande för övervåningen, som "
                          "byggdes på vinden för omkring två år sedan. Sotarens intyg för den "
                          "öppna spisen. Lånet som föreningen planerade till första kvartalet "
                          "2026: belopp, ränta och bindningstid. Duschrummets våtrumsmatta på "
                          "övervåningen.",
     # --- tillkommen med listlasningen 2 oktober 2026
     "storskarsgatan6": "Slutkostnaden för fasaden och branden, och hur mycket försäkringen "
                        "ersätter under 2026. Sotarens intyg för den öppna spisen. Badrummets "
                        "ålder, som annonsen inte anger. Att matplatsen får byggas om till ett "
                        "tredje sovrum, och att gasledningen i köket är avstängd och besiktad.",
     # --- tillkommen med listlasningen 28 september 2026
     "sjobjornsvagen12": "Vad kulturskyddet tillåter i kök och planlösning, och att "
                         "övervåningens toalett och tvättstuga är godkända av föreningen. "
                         "Mätbeviset – 102 kvm mot föreningens 94 – och frågelistan, som är "
                         "inskannad. Sotarens intyg för den öppna spisen. Energiklass F: vad "
                         "värmen kostar föreningen och om något är planerat.",
     # --- tillkommen med listlasningen 24 september 2026
     "fabrikorvagen20": "Detaljplanen för Berget och ombyggnaden av Fabrikörvägen: vad som "
                        "får byggas i sluttningen och när. Föreningens underhållsplan, som "
                        "årsredovisningen inte redovisar, och när fasad, fönster och tak "
                        "står på tur. Om den borttagna väggen mellan vardagsrummet och det "
                        "fjärde rummet är anmäld till föreningen. Vilka väderstreck fönstren "
                        "vetter mot – planritningen saknar nordpil.",
     # --- ny bland de redovisade 2026-09-23, med den omgjorda rangordningen
     "sandhamnsgatan75c": "Vad föreningens krav mot underentreprenörerna gäller – badrum och "
                          "takbeläggning – och vem som bär kostnaden när byggherren Oscar "
                          "Properties är i konkurs. När uppvärmningssystemet driftsätts och "
                          "en underhållsplan upprättas. Avgiften efter höjningen den 1 augusti "
                          "2026 och styrelsens plan för det negativa sparandet. Terrassens "
                          "storlek och om den är upplåten till bostaden, och interiörbilder – "
                          "annonsen har inga.",
     # --- tillkommen med listlasningen 23 september 2026, senare samma dag
     "pipersgatan16": "Föreningens låneplan för stambytet i de övriga husen och vad den "
                      "betyder för avgiften från 2027. Att inglasningen av terrassen – 7 kvm "
                      "biarea enligt mätbeviset – är godkänd; föreningen kräver godkännande "
                      "för ingrepp i fasad och på balkonger. Elkostnaden, som debiteras i "
                      "efterskott utöver avgiften. Hur lägenheten håller värmen på nionde "
                      "våningen med tvåglasfönster och energiklass G.",
     # --- tillkommen med listlasningen 23 september 2026
     "formansvagen21": "Att det andra sovrummet är godkänt av styrelsen – föreningens "
                       "register anger 2 rok. Vilken ränta lånet på 16 Mkr fick vid "
                       "omläggningen 2026-09-30. Om förskolans uppsagda lokal är uthyrd på "
                       "nytt. Balkongens väderstreck och solen på visningen, och "
                       "trafikljudet från Förmansvägen.",
     # --- tillkomna med listlasningen 22 september 2026
     "upplandsgatan62": "Föreningens plan för amorteringen: 9,93 Mkr på sexton bostadsrätter, "
                        "och enligt föreningens egen prognos 9,64 Mkr om fem år. Varför "
                        "varken radonmätning eller OVK är utförd – båda anges som ej utförda "
                        "i energideklarationen från 2020 – och när de ska göras. Vilka "
                        "åtgärdsförslag energideklarationen lämnade. De två balkongernas "
                        "väderstreck, som annonsen inte anger. Stämmoprotokollen för 2024 och "
                        "2025, och besked om vad de fyra lokalerna om 73 kvm hyrs ut för och "
                        "på vilka löptider.",
     "mjolnarvagen4b": "Styrelsens budget för 2027 och besked om vilken ränta lånen som "
                       "villkorsändrades i juni och september 2026 fick – 97,1 av 239,6 Mkr. "
                       "Underhållsplanen från 2026. Om terrassen är upplåten med bostadsrätten "
                       "eller med nyttjanderätt, och vem som svarar för tätskiktet under den. "
                       "Protokollet från garantibesiktningen.",
     "valhallavagen67": "Besked om vilken ränta lånet om 2,63 Mkr som förföll i maj 2026 fick, "
                        "och om avgiften för 2027. Vad föreningen avser göra åt energiprestandan "
                        "– 130 kWh/kvm mot kravets 51 – och om ventilationen ligger i "
                        "underhållsplanen. Kökets och badrummets ålder. Hyreskontrakten för de "
                        "tre lokalerna, som bär halva intäkterna. Bullernivån från Valhallavägen, "
                        "och vilka rum som vetter mot gatan.",
     # --- tillkomna med listlasningen 20 september 2026
     "norrastationsgatan62b": "Styrelsens kalkyl för villkorsändringen i december 2026 – 86,7 av "
                              "130,9 Mkr sätts om samma månad, varav 44,2 Mkr från 2,21 % – och "
                              "besked om avgiftsnivån för 2027. Protokollet från "
                              "tvåårsbesiktningen 2025 och den åtgärdsplan som hör till den; "
                              "varken fynd eller kostnader framgår av årsredovisningen. När en "
                              "underhållsplan ska upprättas – föreningen har ingen. Vad som "
                              "gäller för den tomma lokalen och för garagebolaget Haga Boulevard "
                              "parkering AB. Interiörbilder eller visning: ingen bild inifrån "
                              "bostaden är publicerad. Bostadsrättstillägg och vad "
                              "bredbandstillägget om 132 kr/mån omfattar.",
     "hagagatan14": "<b>Er banks besked om andel i bostadsförening</b> – ställ frågan innan ni "
                    "lägger tid på resten. Filmningsprotokollet från stamspolningen 2025 och "
                    "styrelsens skriftliga bedömning av när stambyte behövs; el- och VA-stammarna "
                    "är från 1990–91 och posten finns inte i underhållsplanen till 2030. Kökets "
                    "ålder – badrummet är daterat till 2025, köket är odaterat. Lokalhyres"
                    "avtalens löptider; två lokaler bär en tredjedel av intäkterna. "
                    "Energideklarationens åtgärdsförslag. Andelstalet 4,93975 % och "
                    "nettoskuldsättningen 217 653 kr, samt vad bredbandstillägget om 219 kr/mån "
                    "omfattar.",
     "vastmannagatan22": "Styrelsens beslut om avgiftshöjningen 2026 – årsredovisningen säger "
                         "minst tio procent, annonsen säger ingenting – och vilken nivå den "
                         "landar på. En <b>färsk filmning av avloppsstammarna</b>: rörstambytet "
                         "är från 1997–98 och bedömdes 2014 ha tio till femton år kvar. "
                         "Underhållsplanen 2016–2033 i sin helhet, och vad takarbetet 2026 "
                         "beräknas kosta. Interiörbilder eller objektsbeskrivning – skicket är "
                         "beskrivet men inte visat och inte daterat. Areabeskedet: 78 kvm enligt "
                         "mätning mot 76 enligt lägenhetsregistret. Att uteplatsen är upplåten "
                         "till bostaden och inte bara nyttjad, och vilket väderstreck den har.",
     # --- tillkommet med listlasningen 19 september 2026
     "roslagsgatan32": "Bankens skriftliga besked om att den belånar en andel i en "
                       "bostadsförening, och på vilken belåningsgrad – detta först av allt. "
                       "Entreprenadkontraktet för vinds-, tak- och hissprojektet med färdigdatum "
                       "och vitesklausul, samt styrelseprotokollen från avtalstvisten under 2025. "
                       "Besked om hissen går ända upp till plan 4. De fem lokalhyresavtalens "
                       "löptider och hyresnivåer – de bär mer av intäkterna än årsavgifterna gör. "
                       "Vilken yta som gäller: mätbevisets 69 kvm eller föreningens registrerade "
                       "66 kvm, och vilken andelstalet 3,89 % är räknat på. Resultatet av "
                       "radonmätningen 2025 och senaste OVK-protokoll. Om eldstaden i tornrummet "
                       "får installeras och om skorstensstocken är brukbar – sotarintyg. "
                       "Väderstreck för de fem fönstren, och balkongens faktiska utblick.",
     # --- tillkomna med listlasningen 19 september 2026
     "skanegatan95": "<b>Underhållsplanens kostnadsbedömning för 2028</b>, då innergårdens "
                     "bjälklag rivs och läggs om med nytt tätskikt och ny markbeläggning – "
                     "den tyngsta daterade posten, och den ligger över garaget. Därefter "
                     "posterna 2029 och 2030: balkongernas fönsterpartier, trapphusmålning, "
                     "målning av takplåten och byte av ventilationsstyrning. Vilka "
                     "åtgärdsförslag energideklarationen lämnade – huset ligger på klass E. "
                     "De nya andelstalen som den extra stämman antog i september 2025. "
                     "Våtrumsintyg och kvitton för totalrenoveringen 2021. Om garageplatsen "
                     "för 1 600 kr/mån följer med eller ligger i kö. Balkongens väderstreck "
                     "bekräftat, och om markisen och infravärmen ingår i köpet.",
     "bravallagatan9b": "Årtal för köks- och badrumsrenoveringen, och våtrumsintyg för de två "
                        "våtrummen – bilderna visar hög standard men annonsen daterar ingenting. "
                        "Väderstreck för fönstren åt de två hållen och för balkongen. Kakelugnens "
                        "status och senaste sotningsprotokoll. Andelstalet. Styrelsens bedömning av "
                        "när stammarna från 1996 behöver bytas, och vad underhållsplanen till 2045 "
                        "säger om kostnaden. Vad det obligatoriska balkongtillägget på 50 kr/mån "
                        "täcker.",
     "amarantergrand1": "Tidplan, kostnad och finansiering för de 10–12 stammar som återstår – "
                        "avgift, lån eller uttaxering? Om lägenhetens egen stam är renoverad eller "
                        "står i kö, och vad det innebär för ett eventuellt nytt badrum. De fyra "
                        "lokalhyreskontraktens löptider, hyresnivåer och vakansläge; de bär 43 % av "
                        "intäkterna. Om en tredje avgiftshöjning planeras för 2026. Bostadens eget "
                        "skick rumsvis, och köks- och badrumsålder – annonsen har inte en enda "
                        "interiörbild. Vad fönstren faktiskt vetter mot, och om någon del av "
                        "bostaden har takfönster. Bekräftelse på att balkong inte är möjlig.",
     "kungsgatan86": "<b>Årsredovisningen för 2025</b> – den vi läst avser 2023, och sedan dess "
                     "har tomträttsavgälden stigit 90 tkr om året. Styrelsens besked om vad "
                     "avgäldstrappan till 368 500 kr gör med årsavgiften, och om något beslut "
                     "redan är fattat. Underhållsplanen, som finns men inte är publicerad. Vad "
                     "renoveringen 1994–95 omfattade och vad som lämnades. Lokalhyresavtalet, "
                     "som löper ut 2026-08-31. Bostadens eget skick: köksålder, badrumsålder, "
                     "våtrumsintyg – det finns inte en enda interiörbild att gå på. Väderstreck "
                     "för rummen och för balkongen. Kakelugnens status och sotningsprotokoll. "
                     "Andelstal. Och ett prisindikativ, eftersom modellen landar över er "
                     "budget.",
     "nybodaringen89": "Föreningens underlag inför omförhandlingen av tomträttsavtalet 2027: "
                       "stadens senaste avgäldsförslag, föreningens egen beräkning och styrelsens "
                       "besked om vad det gör med årsavgiften. Vilka räntebindningar som förfaller "
                       "och när – snitträntan är 3,14 % och räntekänsligheten 7,95 %. Vad "
                       "samfällighetsavgiften på 122 tkr täcker och hur den kan förändras. Hur "
                       "stora de obligatoriska tilläggen för el, värme, vatten och fast driftsdel "
                       "är i kronor per månad. Terrassens skick och ansvarsfördelning. "
                       "Energideklarationen är från 2019 – be om den senaste.",
     "sanktpaulsgatan18": "Bostadens andelstal, som avgör vad ett kommande stambyte kostar er. "
                          "Filmningsprotokollet från stamspolningen 2025 och styrelsens besked om "
                          "stammarnas kvarvarande livslängd. Den öppna spisens status – "
                          "eldningsbar eller dekor – och när skorstenen senast sotades och "
                          "besiktigades; annonsen redovisar den inte. Väderstreck för fönstren och "
                          "hur solen vandrar över dagen. Vad som finns på våningen ovanför och om "
                          "något skymmer. Badrummets ålder och om det finns våtrumsintyg. "
                          "Finansieringen av fasadrenoveringen mot Bellmansgatan 2027, och om fler "
                          "avgiftshöjningar är beslutade efter de 6 % som togs ut i maj 2026. "
                          "Begär också ett utgångspris – annonsen är en 'Kommande'-publicering "
                          "och har inget.",
     "sandelsgatan23a": "De elva lokalhyreskontraktens löptider, hyresnivåer, indexklausuler och "
                        "vakansläge – de bär nästan sextio procent av föreningens intäkter. När "
                        "underhållsplanen, som slutar 2030, ska förlängas, och vad styrelsen ser "
                        "efter den. Energideklarationens åtgärdsförslag och styrelsens "
                        "ställningstagande; huset är grönklassat, så vad som faktiskt får göras "
                        "utvändigt behöver klargöras. Om övriga vindsstammar från 2008–2009 "
                        "kontrollerats efter läckaget 2025. Väderstrecken för gatu- respektive "
                        "gårdssidan. Om den franska balkongen någonsin prövats byggas ut, och vad "
                        "Stadsmuseets grönklassning tillåter. Hissens ålder och skick – "
                        "hisskorgen i 23A renoverades 2024, men dörrarna byttes 2018.",
     "kvarnholmsvagen126": "Föreningens första årsredovisning, eller styrelsens senaste ekonomiska "
                           "rapport om den inte är klar. Lånespecifikationen: faktiska räntor, "
                           "bindningstider och villkorsändringsdagar för de fyra bottenlånen om "
                           "26,3 Mkr vardera. När JM:s räntegaranti upphör för varje lån. Budgeten "
                           "för 2027 mot den ekonomiska planens år 2 – höjningen om 5,7 % per år "
                           "ligger i planen och ska synas. Hur många av de 64 bostadsrätterna som "
                           "fortfarande ägs av JM. Om förskolelokalen och de två uthyrningslokalerna "
                           "är uthyrda, och till vilka villkor. Datum för garantibesiktningen och "
                           "vad som anmälts. Energideklarationen, som saknas i annonsen. "
                           "Solavskärmning och hur sommarvärmen varit i söderläge högst upp under "
                           "2026, den första sommaren efter inflyttning.",
     "hornsbergsstrand21": "<b>Anslutningsgraden vid ombildningen i januari 2026</b> – allt "
                           "annat i föreningens ekonomi hänger på den siffran. Föreningens faktiska "
                           "lånespecifikation med belopp, räntor och bindningstider, och en "
                           "avstämning mot den ekonomiska planens 71,87 Mkr. Skatteverkets besked "
                           "eller föreningens egen beräkning av om föreningen är skattemässigt äkta, "
                           "och hur många hyresrätter som är kvar. Stockholms stads underlag inför "
                           "avgäldsomräkningen 2030-01-01 och styrelsens bedömning av utfallet. Om "
                           "OVK och radonmätningen, som pågick när planen skrevs, är avslutade och "
                           "med vilket resultat. Väderstreck för fönstren, och vad som ligger "
                           "framför på våning 2. Om bostaden har balkong eller uteplats – "
                           "annonsen redovisar ingen. Kylbafflarnas driftkostnad och vem som betalar "
                           "det gemensamma kylaggregatet.",
     "roslagsgatan37": "Föreningens sparande, före allt annat: 0 kr/kvm två år i rad, i praktiken "
                       "ingen amortering (7 409 → 7 321 kr/kvm på tre år) och inga beslutade "
                       "projekt. Begär underhållsplanen med kostnader och styrelsens bedömning av "
                       "när fasad (2017), hissar (2006–2007) och tak (2007) behöver göras om. "
                       "Soliditeten på 61 %: be om besked om uppskrivningsfonden om 50,4 Mkr och "
                       "vad det egna kapitalet är utan den – balanserat resultat är −18,8 Mkr. "
                       "Vindsombyggnaden 2007: bygglov, slutbesked och besiktningsprotokoll, samt "
                       "fuktkontroll kring takfönster och terrassdörr. Terrassens tätskikt: vem "
                       "ansvarar, och när kontrollerades det senast? Terrassens exakta läge och "
                       "area, och om den är upplåten med ensamrätt i upplåtelseavtalet. Sommarvärme "
                       "och solavskärmning under snedtak med takfönster i sydvästläge.",
     "disponentgatan6": "Ränteomsättningen, före allt annat: de två Swedbanklånen om 5,0 Mkr till "
                        "1,130 % och 4,0 Mkr till 2,458 % var bundna till 2026-01-23 och 2026-01-28 "
                        "och hela skulden redovisas som kortfristig – begär skriftligt besked om vad "
                        "de sattes om till och på vilken bindningstid. Underhållsplanen på 50 år som "
                        "upprättades 2025: stammarna byttes 1986 och är 40 år gamla. Radonmätning – "
                        "energideklarationen anger uttryckligen att föreningen inte har mätt. "
                        "ICA-hyreskontraktets löptid, hyresnivå och indexklausul, samt var butikens "
                        "kyl- och ventilationsaggregat sitter. Väderstrecken för de två "
                        "fönsterpartierna. Hur stor del av ytan som ligger under snedtak, samt "
                        "sommarvärme och solavskärmning. Interiörbilder eller egen visning innan ni "
                        "bedömer skicket.",
     "fleminggatan70": "Balkongen: Booli anger att den finns, mäklarens faktaruta nämner ingen – "
                       "reda ut vilket som gäller, och vad det tidigare bygglovet för terrass från "
                       "sovrummet omfattade och om det går att söka på nytt. Skuldökningen 2025 från "
                       "2 076 till 2 724 kr/kvm: vad finansierades? Hissrenoveringen 2029: "
                       "kostnadsbedömning och finansieringsplan, mot en yttre fond på 2,62 Mkr och "
                       "tjugoen lägenheter. Att ombyggnaden till 3 rok är godkänd av föreningen – "
                       "den ekonomiska planen anger 2 rok. De två lokalernas hyreskontrakt, som bär "
                       "knappt 40 % av intäkterna. Takfönstrens väderstreck samt sommarvärme och "
                       "solavskärmning. Stammarna från 1986: styrelsens bedömning av när nästa byte "
                       "ligger.",
     "heleneborgsgatan38": "Väderstrecken, före allt annat: mäklaren anger norr och öster, och de "
                           "rum som har utsikten vetter mot norr. Se bostaden på förmiddagen och "
                           "sent på eftermiddagen. Motstridiga uppgifter om underhållet: "
                           "årsredovisningen anger bara ventilation och fönstermålning 2026, "
                           "mäklarens frågedokument anger fasad, källarrör och värmesystem inom två "
                           "år med reservation för avgiftshöjning vid ny upplåning – begär "
                           "underhållsplanen 2022–2071 i original. Styrelsens tidplan och "
                           "kostnadsbedömning för badrumsstammarna från 1991. Avgiften: 3 893 kr "
                           "stämmer inte med andelstalet 3,40819 %. Mätbeviset: annonsen anger "
                           "85 kvm, föreningens register 83 kvm. OVK-protokollet från 2018, där "
                           "kontrollen bara var delvis utförd.",
     "gotgatan69": "<b>Er banks villkor för lån mot andel i en bostadsförening u.p.a.</b>, före allt "
                   "annat – det avgör hur mycket av ramen som faktiskt är tillgänglig här, och det "
                   "går inte att reda ut efter budgivningen. Stadgarna i sin helhet: vad de säger om "
                   "överlåtelse, nyttjanderätt, andrahandsuthyrning och styrelsens godkännande, "
                   "eftersom bostadsrättslagen inte gäller fullt ut. Lånestocken: samtliga lån ligger "
                   "på ett år till Stibor + 0,8 % – begär styrelsens plan för räntebindning. "
                   "Vattenskadan 2025 på Götgatan 69, vänster: vilken lägenhet, är den åtgärdad och "
                   "vad kostade den? De sex lokalernas hyreskontrakt, som bär två tredjedelar av "
                   "intäkterna. Terrassens väderstreck, area, tätskikt och vem som ansvarar för det. "
                   "Ljudnivån från Götgatan, både dag och kvällstid. Byte av fjärrvärmeväxlare 2026: "
                   "kostnad och finansiering.",
     "bellmansgatan15": "Stammarna, före allt annat: begär filmningsprotokollet från stamspolningen "
                        "2025 och styrelsens skriftliga bedömning av när stambyte eller relining "
                        "behövs samt vad det väntas kosta – huset är från 1929. Fasadrenoveringen "
                        "2027: kostnadsbedömning, tidplan och finansiering, mot ett sparande på "
                        "243 tkr per år och 54 tkr i kassa. Avgiften: bekräfta att 3 658 kr redan "
                        "innehåller den 6 %-höjning som gäller från 2026-05-01. Villkoren på de "
                        "2,5 Mkr som sattes om 2026-03-28. Ombyggnaden omkring 2013: styrelsens "
                        "godkännande, våtrumsintyg och att den alternativa planlösningen till trea "
                        "faktiskt godkänns. Väderstrecken för de två balkongerna. "
                        "Lägenhetsförteckningen mot Boolis notering om en 2,5:a om 69 kvm i huset "
                        "såld för 12,6 Mkr den 2026-06-03.",
     "eknasvagen8b": "Föreningens underhållsplan, före allt annat – årsredovisningen redovisar inga "
                     "beslutade projekt alls, och med sexton medlemmar och 31 % soliditet är det "
                     "den handling som avgör risken. Begär också lånens villkorsändringsdatum: "
                     "samtliga omförhandlades 2025 till 2,48 %, vilket är nära golvet. Stambytet: "
                     "när gjordes det, och omfattade det både kök och bad? Fasadrenoveringens år. "
                     "Garaget som hyrs ut som lager: kontraktets löptid och hyresnivå. Köket och "
                     "ytskikten: ta in en egen kostnadsbedömning innan bud. Väderstrecken för de tre "
                     "fasaderna och när balkongen får sol. Trapporna: huset saknar hiss och bostaden "
                     "ligger på våning 3 av 3 – prova dem med matkassar.",
     "kvarngatan22": "Säljarens prisförväntan – inget utgångspris är publicerat. Andelstalet och "
                     "senaste avgiftsavin: avgiften motsvarar 749 kr/kvm mot föreningens redovisade "
                     "573 kr/kvm. Vad som ligger ovanför bostaden – annonsen anger våning 3 av fyra "
                     "våningsplan. Faktisk elkostnad för direktverkande el över ett helt år. "
                     "Radonmätning efter saneringen 2022. Underhållsplanen och styrelsens tidplan "
                     "för relining eller stambyte.",
     "pipersvag165": "Allt, i praktiken – detta är urvalets tunnaste underlag. Begär i tur och "
                     "ordning: föreningens senaste årsredovisning, den faktiska månadsavgiften med "
                     "andelstal, energideklarationen från 2020-12-18 i sin helhet, samt "
                     "underhållsplanen. Därutöver: slutbesiktnings- och garantibesiktningsprotokoll "
                     "från ombyggnaden 2016–2018, särskilt för tak, takfönster och de två våtrummen. "
                     "Styrelsens plan för tvåglasfönstren. Vad den extra ytterdörren på övervåningen "
                     "innebär formellt. Sommarvärmen under snedtaket. Och säljarens prisförväntan "
                     "skriftligen – objektet ligger inte ute till salu.",
     "teknologgatan7c": "Vattenskadorna, före allt annat: årsredovisningen anger stora kostnader som "
                        "även belastar 2026 utan att precisera. Begär besked om var de uppstod, vad "
                        "de kostat, vad som återstår, om försäkringen täckte och om något rör den här "
                        "lägenheten. Mäklarens 'visst renoveringsbehov': begär rumsbeskrivning och "
                        "bedöm kök och badrum på plats – badrummen är från stambytet 2005. "
                        "Trapporna: tre trappor utan hiss plus intern trappa i etaget. "
                        "Takmålning, fönsterrenovering och stamspolning 2026: kostnad och "
                        "finansiering. Terrassens tätskikt och vem som ansvarar för det. "
                        "Grannbostaden: pris och villkor, om ni överväger de 180 kvm. "
                        "Sommarvärme under takvåningens glasytor.",
     "ekhagsvagen12": "<b>De två bostadsrätterna</b>, före allt annat: lägenhet 2011 och 2021 är "
                      "separata objekt i lägenhetsförteckningen med 3,84 % insatsandel vardera. "
                      "Begär skriftligt besked från styrelsen om sammanslagningen är godkänd och "
                      "dokumenterad, hur avgiften debiteras, och vad som gäller vid framtida "
                      "försäljning. Begär också er banks besked om två panter. "
                      "Fönsterprojektet hösten 2026: budget, finansiering och avgiftseffekt, mot "
                      "8 350 kr/kvm i befintlig skuld. Lånens villkorsändringsdatum – snitträntan "
                      "på 2,82 % är nära golvet och räntekänsligheten 9,52 %. Balkongens och "
                      "burspråkets väderstreck och soltimmar. Gasen som togs bort 2024: att "
                      "installationen är helt avvecklad. Garageplats: kö och hyra (1 760 kr/mån).",
     "artillerigatan85": "Lokalerna: löptid, hyresnivå och indexklausul för de tre kontrakten som "
                         "ger 484 tkr per år, samt för hyresrätten om 43 kvm – tillsammans en dryg "
                         "tredjedel av intäkterna. Samfälligheten: Artilleribergets "
                         "samfällighetsförening, andel 10,02 %, begär dess senaste redovisning och "
                         "vad den kostar föreningen. Avloppsspolningen 2026: kostnad och om den ryms "
                         "i driften. Energiklass F: vad föreningen planerar, och vad värmekostnaden "
                         "blir framåt. Ljuset på plats: våning 2 av 5 i hörnläge – se bostaden både "
                         "mitt på dagen och sent på eftermiddagen och mät hur högt grannhusen når. "
                         "Öppna spisen: senaste sotning och trycktest. Gasen i köket, som inte "
                         "använts på senare tid.",
     "valhallavagen172": "Underhållsplanen med kostnader, före allt annat: balkongrenovering, "
                         "omputsning av fasader, stamspolning, sotning och fönstermålning inom fem "
                         "år, tak och stuprännor inom tio – mot ett sparande på 29 kr/kvm och "
                         "300 tkr i yttre fond. Fråga vad styrelsen räknar med att det kostar och om "
                         "det ska lånefinansieras. Bekräfta att 3 290 kr redan innehåller höjningen "
                         "på 8 % från 1 juli. Lokalernas och hyreslägenhetens kontrakt, som bär 40 % "
                         "av intäkterna. Rumsantalet: bostaden är registrerad som 2 rok men "
                         "marknadsförs som 3. Den öppna spisen mäklaren anger som möjlig: "
                         "styrelsens godkännande, skorstensstatus och kostnad. Balkongens "
                         "väderstreck och soltimmar. Självdragsventilationen och senaste OVK.",
     "lindvallsgatan2": "<b>Årsredovisningen för 2025</b>, före allt annat – den senaste publicerade "
                        "avser 2024 och är ett år äldre än underlaget för alla andra objekt. Utan "
                        "den vet ni varken vad snitträntan blev efter omläggningen (4,3 % 2024, "
                        "urvalets högsta) eller om något projekt beslutats. Begär också "
                        "underhållsplanen: sparandet har fallit fyra år i rad till 63 kr/kvm och "
                        "planerat underhåll var noll under 2024. Balkongens läge: mäklaren anger "
                        "norrläge – kontrollera på plats när och om den får sol. Vardagsrummets "
                        "fönster: mot gata eller gård? Den retroaktiva avgiften om 130 kr/mån: vad "
                        "avser den och hur länge löper den? Rumsantalet: 3 rok i annonsen mot 2 rok "
                        "i lägenhetsförteckningen, och att arean kommer ur föreningens register och "
                        "inte ur uppmätning.",
     "karlbergsvagen78": "Stammarna i just den här lägenheten: föreningen relinar och byter "
                         "successivt när medlemmar renoverar – en köksstam i gårdshuset 2025, en i "
                         "gathuset 2026, plus ett stambyte i en lägenhet. Begär besked om den här "
                         "bostadens kök- och badrumsstammar är åtgärdade och hur många som återstår. "
                         "Räntesatsen som kassören ännu inte lämnat när mäklaren kontrollerade i "
                         "juni 2026. Avgiftsutvecklingen: 564 → 695 → 845 kr/kvm på tre år plus 5 % "
                         "2026 – be om styrelsens plan framåt. Hissrenoveringen 2025 som "
                         "lånefinansierades, och de fyra posterna 2028–2035 (fönstermålning, "
                         "tegeltak, fasadputs). Ljuset i gårdshuset: hur högt står omgivande hus, "
                         "och när får söderbalkongen sol? Att slå ihop separat wc och duschrum: "
                         "styrelsens godkännande och samordning med stamarbetet.",
     "alstromergatan35": "Föreningens skuld, före allt annat: 14 390 kr/kvm, soliditet 11 %, "
                         "räntekänslighet 15,51 % och fyra förlustår i rad. Begär amorteringsplanen "
                         "och styrelsens beräkning av hur lång tid nedbetalningen tar, samt lånens "
                         "villkorsändringsdatum – snitträntan på 2,08 % är nära golvet. Fasad och "
                         "hisstorg 2027/2028: styrelsen anger att det ska betalas ur befintlig kassa "
                         "– begär kassaställning och kostnadsbedömning. Elförbrukningen för ett helt "
                         "år: vindsplanet värms med eldrivna element som ni betalar, och mäklaren "
                         "anger ett snitt på cirka 1 000 kr/mån. Andelstalet och vad det baseras på, "
                         "mot 55 kvm boarea och 26 kvm biarea där bostaden är registrerad som 1 rok. "
                         "Kaminens installationsintyg och skorstenens besiktning. Takfönstrens "
                         "väderstreck, sommarvärme och solavskärmning.",
     "bellmansgatan19": "Avgiften, före allt annat: mäklaren anger inga beslutade ändringar "
                        "(2026-09-13) medan årsredovisningen skriver att avgifterna höjdes 10 % från "
                        "1 april 2026. Be styrelsen bekräfta vilken avgift som gäller och om fler "
                        "höjningar diskuteras. Stammarna: avloppsledningarna totalspolades och "
                        "renoverades 2021 – begär besked om vad det omfattade och om stammarna i kök "
                        "och bad är utbytta eller bara renoverade i ett hus från 1896. Sparandet på "
                        "23 kr/kvm: begär underhållsplanen och budgeten för 2026 med "
                        "fasadrenoveringen inräknad. Det egna kapitalet: balkongfonden om 4,29 Mkr "
                        "och uppskrivningsfonden om 388 tkr mot ett balanserat resultat på "
                        "−4,92 Mkr. Kakelugnens senaste sotning och trycktest. Balkongens "
                        "väderstreck och soltimmar – mäklaren anger morgon- och förmiddagssol. "
                        "Trapporna: huset saknar hiss.",
     "tulegatan25": "Fasadrenoveringen mot gatan: upphandlingsunderlag, kostnadsbedömning, tidplan "
                    "och finansiering – föreningen sparar 405 tkr per år och har 845 tkr i likvida "
                    "medel. Ränteomsättningen: vilka villkor de tre Nordealånen sätts om till. "
                    "Vattenskadan i december 2025 – var, vad kostar den, och har den samband med "
                    "terrassrenoveringen 2024? Terrassens area, om den är upplåten med ensamrätt, "
                    "vem som ansvarar för tätskiktet. Vad som ligger ovanför bostaden: annonsen "
                    "anger våning 4 av 4, energideklarationen fem våningsplan ovan mark. "
                    "Sommarvärme och solavskärmning under snedtaket. Underhållsplanen från 2022 i "
                    "sin helhet.",
     "atlasgatan20": "<b>Stam- och reliningprojektet 2027</b>, före allt annat: begär "
                     "stämmoprotokollets punkt 18 i sin helhet, upphandlingsunderlaget, "
                     "kostnadsbedömningen, exakt hur mycket lånen ökar inom spannet 6–10 Mkr, och "
                     "vilken avgiftseffekt styrelsen räknar med. Arbetet börjar med Atlasgatan 20: "
                     "begär tidplan, hur länge vatten och avlopp är avstängt, och vad som gäller för "
                     "en nyrenoverad lägenhet vars badrumstak ska tas ned. Avgiftshöjningarna: "
                     "bekräfta den tredje om 8 % från 2027-01-01 och om fler diskuteras. Lokalerna "
                     "som bär 62 % av intäkterna: löptid, hyresnivå och vakanshistorik – två "
                     "tomställda lokaler byggdes om under 2025. Energiklass F från 2018: begär en ny "
                     "deklaration efter fönsterrenoveringen. Rumsantalet: registrerad som 1 rok, "
                     "marknadsförd som 2,5–3 rok. Att den franska balkongen är vad den är – ingen "
                     "uteplats. Atlastrappans reparation 2026.",
     "mjolnarvagen26": "Energideklaration (saknas i underlaget). Solavskärmning och sommarvärme "
                       "under vindstaket. Terrassens tätskikt och takanslutningar. Servitutsavtalet "
                       "mot Silo III. Samfällighetens ekonomi och garagekostnaden. Föreningens "
                       "likviditetsplan – 227 tkr i kassa är mycket lite för sju medlemmar. "
                       "Skolplaceringar hos Nacka kommun.",
     "ostgotagatan19": "Fönsterrenoveringen 2026/2027: kostnadsbedömning och finansiering – "
                       "fastigheten är grönklassad, vilket gör fönsterarbeten dyrare och mer "
                       "reglerade. Energiklass G: vad styrelsen planerar utöver fönstren, och vad "
                       "det betyder om EU:s krav skärps. De partiella stambytena: hur många stammar "
                       "återstår, och vad gäller för den här lägenheten som stambyttes 2020? "
                       "Avgiften på 1 004 kr/kvm och år plus 276 kr i obligatoriska tillägg: "
                       "styrelsens plan framåt, och vad höjningen av tv och bredband vid årsskiftet "
                       "landar på. Lokalernas hyreskontrakt (166 tkr/år). Ljuset på plats: våning 1 "
                       "av 3 utan hiss, genomgående öst–väst – se bostaden både förmiddag och sen "
                       "eftermiddag. Den andra kakelugnen, som inte är i bruk.",
     "danderydsgatan28b": "<b>En fullständig objektsbeskrivning</b>, före allt annat: mäklarens "
                          "annons saknar rumsbeskrivning, uppgift om utfört och planerat underhåll, "
                          "energideklarationens detaljer och besked om avgiftsförändringar. Utan dem "
                          "går varken skick eller renoveringsbehov att bedöma. Begär också "
                          "föreningens underhållsplan: 8 852 kr/kvm i skuld, fyra förlustår i rad och "
                          "ett sparande på 52 kr/kvm. Lokalernas hyreskontrakt: den större fick ny "
                          "hyresgäst i september 2025 – begär löptid och hyresnivå. Lånen: 10 Mkr "
                          "till 2,66 % (3 år), 10 Mkr till 2,83 % (4 år) och 8 Mkr till 2,38 % "
                          "(1 år) – det sista sätts om snart. Ljuset: våning 0,5 av 4 – se bostaden "
                          "både förmiddag och sen eftermiddag, och kontrollera hur högt gården och "
                          "grannfasaderna når. Uteplatsens upplåtelseform och om den är exklusiv.",
     "dobelnsgatan87": "En egen kostnadsbedömning av renoveringen, före allt annat: kök, duschrum "
                       "och samtliga ytskikt är av äldre standard och posten på 0,6–1,1 Mkr avgör om "
                       "objektet ryms i ramen. Stamspolningen 2026 med okulärbesiktning: begär "
                       "resultatet, och besked om ett nytt badrum måste samordnas med den – "
                       "stammarna är från 1979. Kakelugnen: sotarintyg och trycktest, mäklaren anger "
                       "att funktionen inte undersökts. Sparandet på 0 kr/kvm och förlusten på "
                       "239 tkr: begär underhållsplanen och styrelsens plan. Lånet om 300 tkr som "
                       "togs för OVK-arbetet. Ljuset: våning 0,5 av 5 utan hiss – se bostaden både "
                       "förmiddag och sen eftermiddag och kontrollera hur mycket sol uteplatsen får. "
                       "Terrassavgiften om 150 kr/mån: vad avser den? Råvindarna i gat- och "
                       "gårdshus: finns beslut eller utredning om konvertering?",
     "riddargatan54": "Föreningens underhållsplan med kostnader, före allt annat: föreningens egen "
                      "bedömning lägger ventilation (15 år), fasad, fönster och el (16 år vardera) "
                      "inom samma decennium, i en förening med tolv lägenheter, negativt sparande "
                      "och −153 tkr i resultat. Lokalerna som bär 62,5 % av intäkterna: löptid, "
                      "hyresnivå, verksamhet och vakanshistorik – med tolv medlemmar får ett "
                      "bortfall omedelbart genomslag. De oförutsedda VVS-kostnaderna 2025 som ökade "
                      "239 tkr mot 2024: vad avsåg de, och är arbetet klart? Det partiella stambytet "
                      "i källaren 2025 och vad som återstår – stambytet gjordes 1980. Kakelugnen, "
                      "som inte fungerar: vad krävs för att ta den i bruk och vad tillåter "
                      "föreningen? Den alternativa planlösningen för ett tredje rum: styrelsens "
                      "godkännande, kostnad, och att inget rum blir utan eget fönster. Mätbeviset: "
                      "76 kvm uppmätt mot 71 kvm i föreningens register. Trapporna – ingen hiss.",
     "katarinabangata33": "Tomträttsavtalet i sin helhet, nuvarande avgäld i kronor, markens "
                          "taxeringsvärde och stadens beräkningsunderlag inför omförhandlingen 2028. "
                          "Mätbeviset – tre olika areauppgifter förekommer i underlaget. Att det "
                          "fönsterlösa rummet inte räknas som sovrum – och hur stor del av övre "
                          "planet som ligger under snedtak.",
    }
    for s_ in RANK:
        _c.append([BY_SLUG[s_]["name"], _check.get(s_, "–")])
    A(table(_c, [W * 0.22, W * 0.78]))

    A(PageBreak())


def sources_section(A):
    """The source list, generated from docs/kallor.json."""
    A(band_heading("Källor", str(NR_SOURCES)))
    A(Spacer(1, 5 * mm))
    # Over every analysed property and not only the presented ones. The source
    # list is the ledger over what was read, and a document that was fetched,
    # read and kept should be accounted for whether or not its property earned
    # a section -- otherwise docs/ and kallor.json hold files the report never
    # admits to having.
    A(P("Förteckningen omfattar <b>samtliga %s analyserade bostäder</b>, alltså också de som inte "
        "klarade urvalet. Underlaget för dem är hämtat, läst och bevarat på samma "
        "sätt som för de övriga; det är presentationen som är begränsad, inte analysen."
        % spell(len(OBJECTS)), "p") if REJECTED else Spacer(0, 0))
    A(P("Annonser", "h3"))
    _ka = [["Objekt", "Booli", "Byråns annonssida"]]
    for o in OBJECTS:
        _ka.append([o["name"], o["url_booli"] or "–", o["url_agency"]])
    A(table(_ka, [W * 0.20, W * 0.24, W * 0.56], fontsize=7))

    A(P("Föreningsdokument som lästs i original", "h3"))
    # The list is generated from docs/kallor.json and not written by hand. The
    # reason is the same as for everything else computed in this report: a
    # handwritten list of files in a folder ages without anything breaking, and the
    # next time the list changes it stands there claiming documents were read that
    # do not exist.
    import source_manifest as _KALLOR  # noqa: E402

    _DOKTYP = {"arsredovisning": "Årsredovisning", "energideklaration": "Energideklaration",
               "stadgar": "Stadgar", "matbevis": "Mätbevis", "underhallsplan": "Underhållsplan",
               "objektsbeskrivning": "Objektsbeskrivning", "fragelista": "Frågelista",
               "besiktning": "Besiktningsprotokoll", "ekonomiskplan": "Ekonomisk plan",
               "kostnadskalkyl": "Kostnadskalkyl"}
    _MANIFEST = _KALLOR.read_manifest() or _KALLOR.build()[0]
    _ASSOCIATION_OF = {o["slug"]: (o["association"], o["name"]) for o in OBJECTS}
    _source_rows = []
    for _file, _entry in sorted(_MANIFEST.items()):
        _slug = _entry.get("objekt")
        if _slug not in _ASSOCIATION_OF:
            continue
        _year = "".join(c for c in _file.rsplit("_", 1)[-1] if c.isdigit())[:4]
        _name = _DOKTYP.get(_entry.get("typ"), _entry.get("typ") or "Dokument")
        if _year:
            _name += " " + _year
        _source_rows.append([_name, "%s" % _ASSOCIATION_OF[_slug][0], _ASSOCIATION_OF[_slug][1],
                        _entry.get("hamtad") or "–"])
    _kd = [["Dokument", "Förening", "Objekt", "Hämtad"]]
    _kd += sorted(_source_rows, key=lambda r: (r[1], r[0]))
    A(table(_kd, [W * 0.22, W * 0.32, W * 0.28, W * 0.18], fontsize=7.2))
    A(Paragraph("Dokumenten ligger sparade i <i>src/docs</i> och förtecknas i "
                "<i>src/docs/kallor.json</i> tillsammans med den adress de hämtades från, där den "
                "gått att bevara. Tabellen ovan genereras ur det manifestet och skrivs inte för "
                "hand. Adresserna är i flera fall färskvara: mäklarnas dokumentvalv ligger bakom "
                "ogenomskinliga nycklar knutna till en aktiv annons och stängs när affären är klar, "
                "så manifestet är i första hand en bokföring över vad vi har och varifrån – inte ett "
                "löfte om att det går att hämta igen. Vilket underlag varje redovisad bostad vilar "
                "på står i täckningstabellen i avsnitt 2.", S["fot"]))

    A(P("Pris- och marknadsstatistik", "h3"))
    _kp = [["Källa", "Vad som hämtats"]]
    _kp += [
     ["Svensk Mäklarstatistik (maklarstatistik.se)", "Kvadratmeterpris, snittpris, antal försäljningar och "
      "prisutveckling för Södermalm, Vasastan/Norrmalm, Östermalm, Kungsholmen, Nacka kommun och "
      "Solna kommun. Redovisningsdatum 2026-08-07, för Kungsholmen 2026-09-08."],
     ["Booli, öppna slutprislistor per område", "Enskilda slutpriser med adress, yta, rum, pris, "
      "kr/kvm, våning och försäljningsdatum för rapportens %s delmarknader: %s. Sammanlagt %s "
      "rader." % (spell(_U["pooler"]), ", ".join(sorted(v["namn"] for v in VL.read_pools().values())),
                  num(_U["n"]))],
     ["Booli, föreningssida, och allabrf.se", "Låneskuld, antal lägenheter, totalyta, markinnehav och "
      "avgiftsnivå för BRF Brunnsvikens Park, som inte publicerar någon årsredovisning."],
     ["Stockholms stad samt HSB och Bostadsrätterna", "Underlag om tomträttsavgäld: beräkningsprincip "
      "3,25 % av 30 % av markens taxeringsvärde, infasning över fem år och dokumenterade höjningar upp till "
      "126 % från december 2025."],
     ["Nacka kommun, planprogram Kvarnholmen", "Utbyggnad av skola och förskola samt kommunikationer "
      "(Kvarnholmsförbindelsen och Sjövägen linje 80)."],
    ]
    A(table(_kp, [W * 0.30, W * 0.70]))

    A(Spacer(1, 5 * mm))


def disclaimer(A):
    """The closing disclaimer."""
    A(band_heading("Förbehåll", str(NR_SOURCES + 1)))
    A(Spacer(1, 5 * mm))
    A(P("Rapporten är en sammanställning och tolkning av offentligt tillgängligt material. "
        "Objektslistan är hämtad ur den sparade listan på Booli den %s, och "
        "annonser, föreningsdokument och jämförelseunderlag har hämtats under september och "
        "oktober 2026. "
        "Den är inte en värdering enligt god värderarsed, inte en besiktning och "
        "inte finansiell rådgivning." % LIST_DATE_TEXT))
    A(P("Prisintervallen är bedömningar grundade på jämförbara försäljningar och på föreningarnas "
        "redovisade ekonomi. Enskilda budgivningar avviker regelbundet både uppåt och nedåt från "
        "sådana intervall, särskilt för unika objekt som vindsvåningar och lägenheter med utsikt, "
        "där köparunderlaget är litet och betalningsviljan spretig."))
    A(P("<b>Modellen ser inte allt.</b> Den prissätter storlek, rumsantal, byggnadsepok, hiss, "
        "balkong, öppen spis, gatuplan, avgift, tid och föreningens skuld och kommande underhåll "
        "— och ingenting annat. Den ser alltså varken lånens villkor, vart skulden är på väg, att "
        "en förening är en bostadsförening u.p.a. i stället för en bostadsrättsförening, eller hur "
        "sårbar en liten förening är. Där sådana förhållanden finns beskriver intervallet "
        "bostaden men inte hela affären. En del av det vägs i föreningens betyg och därmed i "
        "rangordningen; resten står i objektets eget avsnitt och ska vägas in vid sidan av "
        "intervallet, inte i det."))
    A(P("Där siffror är beräknade av oss – en räntekänslighet eller snittränta ur skulden och "
        "räntekostnaden, och energiklassens bokstav för de föreningar vars deklaration bara anger "
        "primärenergitalet, räknad ur primärenergitalet mot nybyggnadskravet – är detta markerat i texten. Dessa tal är storleksordningar avsedda "
        "att stödja ett beslut om vad som ska kontrolleras, inte exakta belopp."))
    A(P("<b>Underlagets kvalitet varierar.</b> Flera av årsredovisningarna är inskannade bilder "
        "utan textlager och har lästs sida för sida, och några är satta med teckensnitt utan "
        "teckentabell och har avkodats tecken för tecken. I båda fallen har de citerade talen "
        "stämts av mot noterna och mot balansräkningens egna summeringar. Där en bostad "
        "saknar utgångspris vilar prisbilden på jämförelserna ensamma."))
    A(P("Uppgifter om budnivåer, marknadstid och sidvisningar är ögonblicksbilder från "
        "hämtningsdagen och förändras dagligen. Detsamma gäller flera av snitträntorna: en ränta "
        "som redovisas per bokslutsdagen kan vara historisk redan när rapporten läses, och de "
        "föreningar där hela eller större delen av lånestocken villkorsändras inom tolv månader är "
        "utskrivna i sina respektive avsnitt."))
    A(Spacer(1, 4 * mm))
    A(Paragraph("Analys framtagen av Claude (Opus 5) den %s." %
                datetime.date.today().strftime("%Y-%m-%d"), S["fot"]))


    # ================================================================ BYGG


def story():
    """The sections in printing order.

    Each section takes A and leaves nothing behind. This used to be 2 300 lines
    straight down at module level, where every temporary stayed alive through
    the rest of the file and one section could read another's variable with
    nobody seeing it. The order here is now the only thing binding them
    together.
    """
    ut = []
    A = ut.append
    cover(A)
    concepts(A)
    summary_and_ranking(A)
    method_and_sources(A)
    financial_frame(A)
    compare_properties(A)
    compare_associations(A)
    property_sections(A)
    sold_properties(A)
    recommendation(A)
    pre_bid_checklist(A)
    sources_section(A)
    disclaimer(A)
    return ut

def missing_per_property():
    """What a selected flat still lacks before its section can be printed.

    The selection changes with every period, so a flat can be ranked for the
    first time in a run that has analysed it but never printed it: its
    pictures, captions and the association's key-figure row are written only
    for flats that get a section. Said as a list before the build starts,
    rather than as a KeyError halfway through it.
    """
    out = []
    for s_ in RANK_ALL:
        lack = [name for name, table_ in (("CAPTIONS", CAPTIONS), ("_FEE_ROWS", _FEE_ROWS),
                                          ("RANK_REASONS", RANK_REASONS),
                                          ("_GREEN_RATING", _GREEN_RATING))
                if s_ not in table_]
        lack += ["images/%s/sel%d.jpg" % (s_, i) for i in (1, 2, 3)
                 if not os.path.exists(os.path.join(IMAGE_DIR, s_, "sel%d.jpg" % i))]
        if lack:
            out.append("%s: %s" % (s_, ", ".join(lack)))
    return out


def main():
    """Builds the report and writes the cache.

    Everything with a side effect lives here. The module used to be impossible
    to import -- an import rendered a PDF, wrote the cache and could terminate
    the process through the guard's sys.exit -- and fingerprints.py came about
    precisely because document_set.py --kvittera needed to reach the cache
    without building. That reason is gone; fingerprints.py stays because being
    the cache file's single owner is its own and better reason.

    The cache is written only after a successful build. If the rendering
    breaks, the next run should see the same situation this one did, not
    believe everything is already analysed.
    """
    if prebuild_check.report(GUARD_STOPS, GUARD_WARNINGS, OVERRIDE_GUARD):
        return 1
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
