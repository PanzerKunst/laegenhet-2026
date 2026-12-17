# -*- coding: utf-8 -*-
"""Builds Analys <bostad>.pdf: the analysis of one flat, for a friend.

The flat is the one showings.py stores (objekt.json), and the report is that
flat's section with a short Kort svar before it and the sold flats against the
model after it. There is no ranking, no selection and no monthly cost: the
friend's criteria and cash deposit are not known. The price comes in two
layers -- bedomt slutpris J_low-J_high and the maximum bid, which is J_high --
and the build stops if the flat is not analysed, is sold or has its listing
removed.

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
  The sections spanning several objects are always regenerated. The state machine itself lives in common/incremental.py.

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

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image, PageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

IMAGE_DIR = os.path.join(HERE, "images")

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
    """J_low, median, J_high and the selection metadata.

    The maximum bid is J_high (pris_hog) and is not carried apart: on this
    branch the justified value is out of the report, and with it the bid that
    could lie above J_high. A fixed price has no maximum bid.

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
    return dict(jmf=rows, pris_lag=lo, pris_med=median, pris_hog=hi, meta=meta)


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
    f = _BOOLI.get(o["slug"]) or {}
    o["publicerad"] = f.get("publicerad")
    o["dagar_ute"] = ((datetime.date.today()
                       - datetime.date(*[int(x) for x in o["publicerad"].split("-")])).days
                      if o["publicerad"] else None)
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


# The one flat the report is of (showings.py). Everything below -- the guard,
# the fingerprints, the section -- is asked of it and no other. A flat that is
# sold or whose listing is removed has nothing left to bid on, and the build
# stops without the guard's override: a report on it would be advice about a
# flat nobody can buy. A removed /bostad/ advert falls back to the residence
# page, which carries the flat's earlier sale, so it stops here as sold.
IN_RUN = showings.selection(ACTIVE)
if not IN_RUN:
    raise SystemExit("%s är inte analyserad - lägg in posten i facts.ALL och analysera den "
                     "hela vägen" % showings.url())
_STATE = _BOOLI.get(IN_RUN[0]["slug"]) or {}
if _STATE.get("sald") or _STATE.get("borttagen"):
    raise SystemExit("%s är %s - ingen rapport byggs"
                     % (IN_RUN[0]["name"], "såld" if _STATE.get("sald") else "borttagen från Booli"))
check_prose(IN_RUN)

OBJECTS = [enrich(o) for o in IN_RUN]
OUT = os.path.join(ROOT, "Analys %s.pdf" % OBJECTS[0]["name"])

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
_LISTING_FILES = [p for p in (showings.source_file(o) for o in OBJECTS) if p]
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

OVERRIDE_GUARD = "--override-guard" in sys.argv
import fetch_sold_prices  # noqa: E402
import enrich as _enrich  # noqa: E402
_ENRICHED = _enrich.read()
GUARD_STOPS, GUARD_WARNINGS = prebuild_check.check(
    SOURCE_DEVIATIONS, _FETCH_DATE, datetime.date.today(),
    # The guard stops only on objects whose status is actually "nya dokument".
    # NEW_DOCUMENTS is broader: what was downloaded and transcribed in the same run
    # appears there too, and a stop on an object where the transcription has already
    # caught up would not be a safeguard but a false alarm.
    new_documents={_NAME_OF[s_]: document_set.describe(NEW_DOCUMENTS[s_])
           for s_ in NEW_DOCUMENTS if STATUS[s_] == "nya dokument"},
    document_contradictions=DOCUMENT_CONTRADICTIONS,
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
                      title="Analys %s" % OBJECTS[0]["name"],
                      author="Claude (Opus 5)",
                      subject="Risk- och prisanalys av en bostadsrätt")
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
 "katrinebergsbacken36": ["Utsikten från balkongen i väster över tak och trädtoppar", "Vardagsrummet med det stora spröjsade fönstret", "Köket med balkongdörren"],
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
 "katrinebergsbacken36": "God",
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
                 for o in OBJECTS}
for _s, _a in NEIGHBOURHOOD.items():
    if {"tunnelbana", "befolkning"} & set(_a["okant"]):
        print("OBS: %s - Områdets framtid saknar %s" % (_s, ", ".join(_a["okant"])))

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


def _viewing_text(slug):
    """'tisdag 13/10 17:30' -- the flat's next viewing, or ''."""
    days = ("måndag", "tisdag", "onsdag", "torsdag", "fredag", "lördag", "söndag")
    # A viewing announced by date only comes through as midnight, and "00:00"
    # would read as a time the agent never gave.
    return "".join(
        "%s %d/%d%s" % (days[t.weekday()], t.day, t.month,
                        "" if (t.hour, t.minute) == (0, 0) else t.strftime(" %H:%M"))
        for t in showings.upcoming(slug)[:1])


def _no_viewing_text(slug):
    """What the report says of a flat with no dated viewing."""
    return ("Visning enligt överenskommelse" if showings.by_appointment(slug)
            else "Ingen visning planerad")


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


BY_SLUG = {o["slug"]: o for o in OBJECTS}


def outdoor_text(slug):
    """'Stor terrass (vasterterrass om cirka 25 kvm ...)' -- the grade and what it rests on."""
    grade, _kvm, note, _booli = FACTS.OUTDOOR_SPACE[slug]
    return "%s (%s)" % (grade, note) if note else grade


def fireplace_text(slug):
    grade, note, _booli = FACTS.FIREPLACE[slug]
    return "%s (%s)" % (grade, note) if note else grade


# The association's grade per property, with the strengths and weaknesses it
# rests on -- the ranking reads only the grade, the tables print the rest.
GRADES = {s_: association.grade(s_) for s_ in BY_SLUG}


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
# saying why, the guard says so.
for _s, _what, _grade in rank_check.amenity_contradictions(
        FACTS.OUTDOOR_SPACE, FACTS.FIREPLACE, {s_: VL.SUBJECTS[s_].get("amenities") for s_ in BY_SLUG}):
    GUARD_WARNINGS.append(prebuild_check.MESSAGES["fittings_contradiction"]
                          % (BY_SLUG[_s]["name"], _what, _grade, _what.upper()))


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


def summary(A):
    """The first section, printed as "Kort svar": the dating and what the price rests on.

    The dating and the guard's verdict open it: a build made past the guard
    has to say so where the reader starts.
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
    A(P("I en bostadsrätt äger man ytskiktet och inåt, så de tunga posterna sitter i "
        "föreningen: tak, stammar, fasad och grund. Det är därför föreningens ekonomi och "
        "underhållsplan som bär den största risken i den här rapporten, inte bostadens skick. "
        "Renoveringsbehovet står i bostadens avsnitt: renoveringar är inget hinder för er."))
    A(P("<b>Marknaden betalar inte för höjd, men för ljuset.</b> "
        "Medianpriset per kvadratmeter är i praktiken platt från plan två och uppåt i "
        + num(_V["n_tot"]) + " undersökta försäljningar, och det enda som syns är ett avdrag på "
        + num(abs(100 * _V["niva"][0]), 1) + " % för gatuplan och "
        + num(abs(100 * _V["niva"][1]), 1) + " % för första våningen, mot plan två och uppåt i "
        "samma kvarter. De sålda bostäderna säger ändå något annat om just det ni letar efter: "
        + _bright_sentence() + ". Ni konkurrerar alltså med en budgivarskara som jagar samma "
        "egenskap. Prisbilden tar in en del av det genom utgångspriset, som mäklaren satt med "
        "bostaden framför sig, men inte genom ett påslag för höjd — det finns ingen våningsterm, "
        "varken i värderingen eller i maxbudet."))


def verdict_band(o):
    """The dark band under each property's pictures: the grades, then the prices.

    What the section exists to produce, directly under the pictures and above
    the facts it is drawn from -- the same place the house report puts its own.
    It used to close the section, which meant the reader met the price reasoning
    before the price and had to read the section twice.

    Two rows. The first is the grades the couple's analysis ranks on, kept as
    a description of the flat. The second is the price, read left to right:
    what the seller asks, what the market will probably pay, and what we bid
    up to.

    The maximum bid is the upper bound of bedomt slutpris beside it, to the
    krona, and it is printed anyway: the reader bidding needs one number, not a
    range, and the cell says where it comes from, so that the two cannot be
    read as two answers.
    """
    s_ = o["slug"]
    small = "<br/><font size=6.5 color='#C9D6CF'>%s</font>"

    def cells(pairs):
        return [Paragraph("<font size=6.5 color='#C9D6CF'>%s</font><br/>"
                          "<font color='#FFFFFF'>%s</font>" % (label.upper(), value), S["cell"])
                for label, value in pairs]

    grades = cells([("Ljus", o["light_rating"]), ("Natur", _GREEN_RATING[s_]),
                    ("Uterum", FACTS.OUTDOOR_SPACE[s_][0]), ("Eldstad", FACTS.FIREPLACE[s_][0]),
                    ("Förening", grade_text(s_)
                     + (small % forecast_text(s_) if GRADES[s_]["prognos"] else "")),
                    ("Område", NEIGHBOURHOOD[s_]["betyg"])])

    if o.get("fast_pris"):
        # No bid to place: the cell tests the fixed price against the market.
        gap = o["asking_price"] - o["pris_hog"]
        last = ("Fast pris mot värdet",
                ("<b>%s Mkr över</b>" % mkr(gap) if gap > 0 else "<b>Inom värdet</b>")
                + small % "mot bedömt andrahandsvärdes övre gräns · ingen budgivning")
    else:
        last = ("Maxbud", "<b>%s Mkr</b>" % mkr(o["pris_hog"])
                + small % "= övre gränsen för bedömt slutpris")
    prices = cells([
        # The seller's own figure, to the krona: it is not a model amount.
        ("Fast pris" if o.get("fast_pris") else "Utgångspris",
         kr(o["asking_price"]) if o["asking_price"] else "Ej angivet"),
        ("Bedömt andrahandsvärde" if o.get("fast_pris") else "Bedömt slutpris",
         "%s–%s Mkr" % (mkr(o["pris_lag"]), mkr(o["pris_hog"]))
         + small % ("förväntat %s Mkr" % mkr(o["pris_med"])
                    + ("" if o["meta"]["utg"]["used"] else " · bara jämförelser"))),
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
    """The flat's own section."""
    def object_section(o):
        out = []
        section_start(out.append, "%s — %s" % (o["name"], o["district"].split(",")[0]),
                      "bostad")

        # The flat is printed whatever its association's grade, and an
        # association nobody has read is not one to bid into.
        flag = ("<font color='#9B2C2C'><b>Föreningens ekonomi är inte läst – lägg inget "
                "bud innan årsredovisningen är läst.</b></font><br/>"
                if GRADES[o["slug"]]["betyg"] == "Okänd" else "")
        nxt = _viewing_text(o["slug"])
        out.append(Paragraph("%s<b>%s</b> &nbsp;·&nbsp; %s &nbsp;·&nbsp; Mäklare: %s &nbsp;·&nbsp; %s" %
                             (flag, o["heading"], o["association"], o["agent"],
                              "Nästa visning: %s" % nxt if nxt
                              else _no_viewing_text(o["slug"])), S["pS"]))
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
        out.append(P("<b>Renoveringsbehov.</b> " + fill_placeholders(o["renovation"], o)))
        return out


    for o in OBJECTS:
        for fl in object_section(o):
            A(fl)


def final_price_section(A):
    """The closing section: every sold flat against the model.

    The figures are the backtest's own, so that this table and the mean error
    above cannot say different things. A flat sold at a fixed price is marked,
    because its J is a second-hand value and not an expected final price. A
    fixed price has no maximum bid (MODELL.md), so that column stays empty. No
    sold flat: no section.

    The justified value is out of the report on this branch, so its two
    columns are left out of the shared table (common/final_prices.py, which is
    mirrored with the house analysis and not edited here).
    """
    per = _B["per"]
    if not per:
        return
    section_start(A, final_prices.TITLE, "slutpriser")
    A(P((final_prices.INTRO % "bostäder").replace("De tre sista", "De två sista"), "pS"))
    _num = ParagraphStyle("slutpris_tal", parent=S["cell"], alignment=2, fontSize=7.5,
                          leading=7.5 * tables.LEADING)
    _by_slug = {o["slug"]: o for o in FACTS.ALL}
    _bid = {s_: None if _by_slug[s_].get("fast_pris") else b_["hog"] for s_, b_ in per.items()}
    # Motiverat värde and Över motiverat förväntat.
    _dropped = (final_prices.HEADERS[1], final_prices.HEADERS[4])
    _means = [m_ for m_ in final_prices.averages([(b_["slutpris"], b_["median"], None, _bid[s_])
                                                  for s_, b_ in per.items()])
              if m_[0] not in _dropped]
    _t = table([["", "Genomsnitt"]] + [[label, Paragraph(cell, _num)] for label, cell in _means],
               [W * 0.28, W * 0.14], align={1: "RIGHT"}, fontsize=7.5)
    _t.hAlign = "LEFT"  # this report's tables are centred, which only shows on a narrow one
    A(_t)
    A(Spacer(1, 4 * mm))
    _r = [["Bostad"] + [h_ for h_ in final_prices.HEADERS if h_ not in _dropped]]
    for slug in final_prices.most_over_first(list(per), lambda s_: per[s_]["slutpris"], _bid.get):
        b, o = per[slug], _by_slug[slug]
        place = o["district"].split(",")[0] + (" – fast pris" if o.get("fast_pris") else "")
        _r.append([Paragraph("<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>"
                             % (o["name"].split(",")[0], place), S["cell"]),
                   Paragraph(final_prices.estimate_cell(mkr(b["lag"]), mkr(b["median"]), mkr(b["hog"])), _num),
                   Paragraph(kr(b["slutpris"]), _num),
                   Paragraph(final_prices.over_cell(b["slutpris"], b["median"]), _num),
                   Paragraph(final_prices.over_cell(b["slutpris"], _bid[slug]), _num)])
    A(table(_r, [W * 0.28, W * 0.21, W * 0.17, W * 0.17, W * 0.17],
            align={1: "RIGHT", 2: "RIGHT", 3: "RIGHT", 4: "RIGHT"},
            fontsize=7.5))


    # ================================================================ BYGG


def story():
    """The sections in printing order.

    Three: Kort svar, the flat's own section, and every sold flat against the
    model. Each starts on a page of its own with a top-level heading and
    a top-level entry in the PDF outline. The cover, the concepts page, the
    method, the comparisons, the sold test, the bid strategy, the checklist and
    the source list were dropped the same day: the report is read for what to
    view and what to bid, and the rest is in the code and in AGENTS.md.
    """
    ut = []
    A = ut.append
    summary(A)
    property_sections(A)
    final_price_section(A)
    return ut

def _listing_images(slug):
    """How many pictures the flat must have: three, or fewer when the listing has fewer.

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
    """Every listing photograph of the flat, in images/<slug>/gallery/.

    Before the check for the three printed pictures, so that a flat printed
    for the first time already has its whole gallery on disk to choose them
    from. See common/gallery.py; nothing here can stop the build.
    """
    entries = []
    for o in OBJECTS:
        s_ = o["slug"]
        snapshot = showings.source_file(o) if showings.on_booli(o) else None
        entries.append((s_, os.path.join(IMAGE_DIR, s_, "gallery"), snapshot, o.get("url_booli")))
    gallery.save_all(entries, datetime.date.today().isoformat())


def missing_per_property():
    """What the flat still lacks before its section can be printed.

    Said as a list before the build starts, rather than as a KeyError halfway
    through it.
    """
    out = []
    for s_ in BY_SLUG:
        lack = [name for name, table_ in (("CAPTIONS", CAPTIONS),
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
        print("Bostaden saknar det dess avsnitt trycks ur:")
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
