# -*- coding: utf-8 -*-
"""An English one-property report on Sjobjornsvagen 12, cut out of the main analysis.

Written for friends of the main report's clients. Unlike Sannadalsvagen 12
(rapport.py next to this file), the flat *is* on the clients' saved list, so
nothing has to be fetched or re-estimated on the side: every figure is read
from the main model exactly as build_report.py reads it -- valuation.value_of()
for the estimated final price, valuation.justified_value() for the justified
value, association.deduction() for the association term, method_figures for the
constants and the backtest. Nothing here prices anything by hand, and the prose
carries no price of its own.

build_report.py cannot be imported (the whole module is a build), so the two
lines of model() that matter are repeated in model() below. If model() in
build_report.py changes, this file must follow.

What is left out, on purpose: the main clients' ranking and its five weighted
criteria, their budget and cash, and the monthly cost computed from them. The
light, the view, the balcony and the fireplace are still described -- as facts
about the flat, not as grades on someone else's wish list.

The report is built from the model's output at run time, so it can be rebuilt
after the main material is refreshed and will say what the model then says.

Run:  python vanner/rapport_sjobjornsvagen.py   ->  ../Analysis Sjöbjörnsvägen 12.pdf
"""
import os, sys, datetime, copy
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
sys.path.insert(0, SRC)
sys.stdout.reconfigure(encoding="utf-8")

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image as RLImage, PageBreak,
                                NextPageTemplate, KeepTogether, CondPageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import valuation as V
import association as FO
import method_figures as MF
import pool_regression as PR
import pools as POOLS
import sold
from facts import ALL as ALL_OBJECTS, MAINTENANCE

SLUG = "sjobjornsvagen12"
ROOT = os.path.dirname(SRC)
OUT = os.path.join(ROOT, "Analysis Sjöbjörnsvägen 12.pdf")
IMG = os.path.join(SRC, "images", SLUG)

# ------------------------------------------------------------------ the model
# The same two calls as build_report.model(). The flat has not sold, so its own
# sale is not in the pool and valuation.without_own() is not needed.
O = next(o for o in ALL_OBJECTS if o["slug"] == SLUG)
LISTING = sold.all_of([SLUG]).get(SLUG) or {}
assert not LISTING.get("sald"), "the flat has sold -- model() would clear its own sale first"
PD = V.read_pools()
ROWS, LO, MED, HI, META = V.value_of(SLUG, PD)
MV = V.justified_value(SLUG, LO, HI, MED)
FA = MV["forening"]
RN = MV["renovering"]
SUBJ = V.SUBJECTS[SLUG]
UTG = META["utg"]
K_BOA = META["k_boa"]
EV = MF.evidence()
BACK = MF.backtest()
OVERBID = MF.overbid()
UNDERLAG = FO.reference()
GRADE = FO.grade(SLUG)
GRADE_Q = FO.grade_basis()["kvartil"]
POOL_KEY = SUBJ["pool"]
POOL = PD[POOL_KEY]
ASK = SUBJ["asking_price"]
BOA = SUBJ["boa"]
HORIZON = V.HORIZON
LISTING_FETCHED = datetime.date.fromtimestamp(
    os.path.getmtime(os.path.join(SRC, "raw", "obj", "%s.html" % SLUG)))

# Which regression the size term actually comes from. pool_regression.k_for_group()
# takes the first fine pool of the district in pools.OBJECT_POOL order, which for
# Hagersten-Liljeholmen is not Grondal. The report says which one it is rather
# than claiming Grondal's own.
_FIN = [POOLS.OBJECT_POOL[s][0] for s in POOLS.OBJECT_POOL
        if POOLS.OBJECT_POOL[s][1] == SUBJ["grov"]]
K_SOURCE_KEY = _FIN[0]
_RAW_POOLS = __import__("json").load(open(V.SOURCE_FILE, encoding="utf-8"))
K_SOURCE = PR.regression([K_SOURCE_KEY], _RAW_POOLS)
K_OWN = PR.regression([POOL_KEY], _RAW_POOLS)
assert abs(K_SOURCE["k_boa"] - K_BOA) < 1, "k_boa no longer comes from the first pool of the district"


def _sensitivity_era(address, year):
    """J re-run with one comparable's building year replaced -- the model's own answer."""
    pd = copy.deepcopy(PD)
    for r in pd[POOL_KEY]["rader"]:
        if r["adress"] == address:
            r["byggar"] = year
    _r, lo, med, hi, _m = V.value_of(SLUG, pd)
    return lo, med, hi


# Sjobjornsvagen 10 carries building year 1907 on Booli, but it is one of the
# Stjarnhusen (1944-46): same street, same fee to the krona, same balcony and
# fireplace, same floor. The era term therefore takes 10 % off it. The model is
# left as it is -- the year comes from the source -- and the report shows what the
# figure would be with the building's real era.
SUSPECT = next((r for r in ROWS if r["adress"] == "Sjöbjörnsvägen 10" and r.get("byggar") == 1907), None)
SUSPECT_J = _sensitivity_era("Sjöbjörnsvägen 10", 1946) if SUSPECT else None


# ------------------------------------------------------------------ formatting
def kr(x):
    return "SEK\u00a0" + "{:,}".format(int(round(x)))


def krm(x):
    """A model amount: rounded to the nearest 10 000, as the main report prints it."""
    return kr(round(x, -4))


def mkr(x):
    return "SEK %.2fm" % (x / 1e6)


def num(x):
    return "{:,}".format(int(round(x)))


def signed(x):
    if abs(x) < 0.5:
        return "0"
    return ("+" if x > 0 else "\u2212") + num(abs(x))


def factor(x):
    return "%.3f" % x


def pct(x, d=1):
    return ("%+." + str(d) + "f\u00a0%%") % (100 * x)


def spell(n):
    words = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
             "fourteen fifteen sixteen seventeen eighteen nineteen twenty").split()
    return words[n] if 0 <= n < len(words) else str(n)


def date_en(d):
    if isinstance(d, str):
        d = datetime.date(*[int(v) for v in d[:10].split("-")])
    return "%d %s %d" % (d.day, d.strftime("%B"), d.year)


def short_date(iso):
    d = datetime.date(*[int(v) for v in iso[:10].split("-")])
    return "%d %s" % (d.day, d.strftime("%b"))


# ------------------------------------------------------------------ styles
DARK = colors.HexColor("#1F3A2E")
ACCENT = colors.HexColor("#2E6B4F")
LIGHT = colors.HexColor("#EAF1ED")
LIGHT2 = colors.HexColor("#F6F8F7")
GREY = colors.HexColor("#5A6560")
RULE = colors.HexColor("#C9D6CF")
RED = colors.HexColor("#9B2C2C")
AMBER = colors.HexColor("#8A6D1F")
LEVEL_COLOUR = {"High": RED, "Medium": AMBER, "Low": ACCENT}


def font(name, files):
    try:
        for i, suf in enumerate(("", "-B", "-I")):
            pdfmetrics.registerFont(TTFont(name + suf, os.path.join(r"C:\Windows\Fonts", files[i])))
        from reportlab.pdfbase.pdfmetrics import registerFontFamily
        registerFontFamily(name, normal=name, bold=name + "-B", italic=name + "-I",
                           boldItalic=name + "-B")
        return True
    except Exception:
        return False


if font("Body", ["georgia.ttf", "georgiab.ttf", "georgiai.ttf"]):
    F, FB, FI = "Body", "Body-B", "Body-I"
else:
    F, FB, FI = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"
if font("Head", ["seguisb.ttf", "segoeuib.ttf", "segoeuii.ttf"]):
    HB = "Head-B"
else:
    HB = FB

S = {}
S["title"] = ParagraphStyle("title", fontName=HB, fontSize=28, leading=33, textColor=colors.white)
S["title2"] = ParagraphStyle("title2", parent=S["title"], textColor=colors.HexColor("#8FC3A8"))
S["sub"] = ParagraphStyle("sub", fontName=F, fontSize=12, leading=17, textColor=colors.HexColor("#BFD8CB"))
S["h1"] = ParagraphStyle("h1", fontName=HB, fontSize=16, leading=20, textColor=colors.white)
S["h2"] = ParagraphStyle("h2", fontName=HB, fontSize=12, leading=16, textColor=DARK, spaceBefore=9, spaceAfter=4)
S["p"] = ParagraphStyle("p", fontName=F, fontSize=9.2, leading=13.4, textColor=colors.HexColor("#1B211E"),
                        alignment=TA_JUSTIFY, spaceAfter=5)
S["pS"] = ParagraphStyle("pS", parent=S["p"], fontSize=8.3, leading=11.8)
S["li"] = ParagraphStyle("li", parent=S["p"], leftIndent=10, bulletIndent=1, spaceAfter=3.5)
S["liS"] = ParagraphStyle("liS", parent=S["li"], fontSize=8.3, leading=11.8, spaceAfter=2.5)
S["cell"] = ParagraphStyle("cell", fontName=F, fontSize=8.1, leading=10.8)
S["cellR"] = ParagraphStyle("cellR", parent=S["cell"], alignment=TA_RIGHT)
S["cellH"] = ParagraphStyle("cellH", fontName=HB, fontSize=8.1, leading=10.8, textColor=colors.white)
S["cellHR"] = ParagraphStyle("cellHR", parent=S["cellH"], alignment=TA_RIGHT)
S["small"] = ParagraphStyle("small", fontName=F, fontSize=7.2, leading=9.4)
S["smallR"] = ParagraphStyle("smallR", parent=S["small"], alignment=TA_RIGHT)
S["smallH"] = ParagraphStyle("smallH", fontName=HB, fontSize=7.2, leading=9.4, textColor=colors.white)
S["smallHR"] = ParagraphStyle("smallHR", parent=S["smallH"], alignment=TA_RIGHT)
S["cap"] = ParagraphStyle("cap", fontName=FI, fontSize=7.2, leading=9, textColor=GREY, alignment=TA_CENTER)
S["foot"] = ParagraphStyle("foot", fontName=F, fontSize=7.4, leading=10, textColor=GREY)
S["boxL"] = ParagraphStyle("boxL", fontName=HB, fontSize=7.4, leading=9.5, textColor=GREY, alignment=TA_CENTER)
S["boxV"] = ParagraphStyle("boxV", fontName=HB, fontSize=14, leading=18, textColor=DARK, alignment=TA_CENTER)
S["boxS"] = ParagraphStyle("boxS", fontName=F, fontSize=7.4, leading=9.5, textColor=GREY, alignment=TA_CENTER)
S["lead"] = ParagraphStyle("lead", parent=S["p"], fontSize=10, leading=15, textColor=DARK)
S["formula"] = ParagraphStyle("formula", fontName=F, fontSize=8.8, leading=13, textColor=DARK,
                              alignment=TA_CENTER)


def P(t, st="p"):
    return Paragraph(t, S[st])


def bullets(A, items, st="li"):
    for t in items:
        A(Paragraph(t, S[st], bulletText="\u2022"))


# ------------------------------------------------------------------ pages
PW, PH = A4
M = 17 * mm
W = PW - 2 * M


def _footer(c, d):
    c.saveState()
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.line(M, 13 * mm, PW - M, 13 * mm)
    c.setFont(F, 7.4)
    c.setFillColor(GREY)
    c.drawString(M, 9 * mm, "Sjöbjörnsvägen 12, Gröndal   |   final prices to %s, listing read %s"
                 % (date_en(HORIZON), date_en(LISTING_FETCHED)))
    c.drawRightString(PW - M, 9 * mm, "Page %d" % c.getPageNumber())
    c.restoreState()


def page_cover(c, d):
    c.saveState()
    c.setFillColor(DARK)
    c.rect(0, PH - 100 * mm, PW, 100 * mm, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, PH - 104 * mm, PW, 4 * mm, stroke=0, fill=1)
    c.restoreState()
    _footer(c, d)


frame = Frame(M, 18 * mm, W, PH - 34 * mm, leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0)
doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M,
                      topMargin=16 * mm, bottomMargin=18 * mm,
                      title="Analysis – Sjöbjörnsvägen 12, Gröndal",
                      author="Claude (Opus 5.5)",
                      subject="Valuation and risk review of a tenant-owned flat")
doc.addPageTemplates([PageTemplate(id="cover", frames=[frame], onPage=page_cover),
                      PageTemplate(id="normal", frames=[frame], onPage=_footer)])


def band(txt, number=None):
    inner = txt if number is None else "%s\u00a0\u00a0\u00a0%s" % (number, txt)
    t = Table([[P(inner, "h1")]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), DARK),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t


def table(rows, widths, header=True, right=(), small=False, bold_last=False):
    base, head = ("small", "smallH") if small else ("cell", "cellH")
    data = []
    for i, r in enumerate(rows):
        out = []
        for j, c in enumerate(r):
            if header and i == 0:
                st = head + ("R" if j in right else "")
            else:
                st = base + ("R" if j in right else "")
            out.append(c if not isinstance(c, str) else P(c, st))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
          ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), ACCENT))
    for i in range(1 if header else 0, len(rows)):
        if (i % 2 == 0) == header:
            st.append(("BACKGROUND", (0, i), (-1, i), LIGHT2))
    if bold_last:
        st.append(("LINEABOVE", (0, -1), (-1, -1), 0.9, DARK))
    t.setStyle(TableStyle(st))
    return t


CAPTIONS = ["The view over Lake Mälaren towards the shores of Essingeöarna",
            "The living room's built-in open fireplace",
            "The living room under the roof ridge, with windows and balcony door to the water"]


def image_row():
    w = (W - 8 * mm) / 3
    imgs = [RLImage(os.path.join(IMG, "sel%d_c.jpg" % i), width=w, height=w / 1.5)
            for i in (1, 2, 3)]
    t = Table([imgs, [P(c, "cap") for c in CAPTIONS]], colWidths=[w + 4 * mm] * 3)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def verdict_band():
    """The four boxes of the main report's band under the pictures, in English."""
    cells = [("ASKING PRICE", kr(ASK), "%s per m²" % num(ASK / BOA)),
             ("ESTIMATED FINAL PRICE", "SEK %.2f–%.2fm" % (LO / 1e6, HI / 1e6),
              "expected SEK %.2fm" % (MED / 1e6)),
             ("JUSTIFIED VALUE", "SEK %.2f–%.2fm" % (MV["v_lag"] / 1e6, MV["v_hog"] / 1e6),
              "estimated final price less association and renovation"),
             ("MAXIMUM BID", "SEK %.2fm" % (MV["v_hog"] / 1e6), "= upper bound of the justified value")]
    w = W / 4
    t = Table([[P(a, "boxL") for a, _, _ in cells],
               [P(b, "boxV") for _, b, _ in cells],
               [P(c, "boxS") for _, _, c in cells]], colWidths=[w] * 4)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                           ("LINEAFTER", (0, 0), (-2, -1), 0.8, colors.white),
                           ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t


def formula_box(lines):
    t = Table([[P(l, "formula")] for l in lines], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                           ("TOPPADDING", (0, 0), (-1, 0), 7), ("BOTTOMPADDING", (0, -1), (-1, -1), 7),
                           ("TOPPADDING", (0, 1), (-1, -1), 1.5)]))
    return t


# ------------------------------------------------------------------ derived facts
ROWS_BY_DATE = sorted(ROWS, key=lambda r: r["datum"], reverse=True)
HOUSE = META["hus"]
N_ASK = UTG["n_ratios"]
RATIO_MED = UTG["ratio_median"]
JMF_LO, JMF_MED, JMF_HI = META["jmf"]
ASK_LO, ASK_MED, ASK_HI = UTG["asking"]
NEWER = [r for r in ROWS if (r.get("byggar") or 0) >= 1960]
TOP = max(ROWS, key=lambda r: r["just"])
WITH_LIFT = sum(1 for r in ROWS if "elevator" in (r.get("amenities") or []))
WITH_BALCONY = sum(1 for r in ROWS if "balcony" in (r.get("amenities") or []))
WITH_FIRE = sum(1 for r in ROWS if "fireplace" in (r.get("amenities") or []))
ERA_OF = V.era_level(SUBJ["build_year"])
NAMED_EXAMPLE = next(r for r in ROWS if r["adress"] == "Ormbergsvägen 9")
N_VALUES = len(UTG["values"])
DEBT_Q1, DEBT_Q3 = GRADE_Q["skuld"]["q1"], GRADE_Q["skuld"]["q3"]

# The maintenance half, item by item, as association._maintenance_need() weighs it.
_U = MAINTENANCE[SLUG]
_YEAR = EV["horisont"].year
MAINT = []
for typ, label in (("stam", "Pipes (stammar)"), ("fasad", "Façade"),
                   ("fonster", "Windows"), ("tak", "Roof")):
    done = _U.get(typ)
    due = done + FO.CYCLE[typ]
    left = due - _YEAR
    w = 1.0 if left <= FO.NEAR else 0.0 if left >= FO.MAINTENANCE_HORIZON else \
        (FO.MAINTENANCE_HORIZON - left) / float(FO.MAINTENANCE_HORIZON - FO.NEAR)
    MAINT.append((label, done, FO.CYCLE[typ], due, left, w, FO.SHARE[typ]))
SHARE_LEFT = sum(w * a for *_x, w, a in MAINT)
YEARS_SAVED = min(FO.SAVING_YEARS, max(m[4] for m in MAINT if m[5] > 0))
GROSS = SHARE_LEFT * FO.ROUND_PER_SQM * BOA
SAVED = O["forening"]["sparande_kvm"] * BOA * YEARS_SAVED
assert abs(max(0, GROSS - SAVED) - FA["u_kr"]) < 1, "the maintenance arithmetic no longer matches association.py"


# ------------------------------------------------------------------ sections
def cover(A):
    A(Spacer(1, 6 * mm))
    A(P("Apartment analysis", "title"))
    A(P("Sjöbjörnsvägen 12, Gröndal", "title2"))
    A(Spacer(1, 5 * mm))
    A(P("Four rooms, %d m², top floor of three, as a two-level flat under the roof of one of "
        "Backström &amp; Reinius's Stjärnhusen, with a balcony and a view over Lake Mälaren — "
        "the price picture, how it is built, and the association's finances" % BOA, "sub"))
    A(Spacer(1, 3 * mm))
    A(Paragraph("Final prices up to %s; the listing was read on %s. Listed by %s on %s."
                % (date_en(HORIZON), date_en(LISTING_FETCHED), O["agent"],
                   date_en(LISTING.get("publicerad") or O["added_on"])),
                ParagraphStyle("c4", parent=S["pS"], textColor=colors.HexColor("#9FBAAB"), fontSize=9)))
    A(Spacer(1, 24 * mm))
    A(image_row())
    A(Spacer(1, 7 * mm))
    A(verdict_band())
    A(Spacer(1, 6 * mm))
    A(P("Analysis produced by Claude (Opus 5.5) with the valuation model of a parallel purchase "
        "analysis of %d Stockholm flats; this flat is one of them, and every figure here is that "
        "model's. Read the reservations on the last page." % len([o for o in ALL_OBJECTS
                                                               if o.get("active", True)]), "foot"))
    A(NextPageTemplate("normal"))
    A(PageBreak())


def summary(A):
    A(band("Summary", 1))
    A(Spacer(1, 4 * mm))
    A(P("The flat is a four-room, %d m² two-level flat on the top floor of the Stjärnhus furthest "
        "out towards Lake Mälaren, with windows in three directions, a balcony over the water and a "
        "built-in open fireplace in a living room open to the roof ridge. It is listed by %s at %s, "
        "or %s per m². In Stockholm an asking price is the start of bidding and not an estimate; "
        "in this material %d %% of all flats sold over their asking price, half of them by more "
        "than %.1f %%."
        % (BOA, O["agent"].split(" (")[0], kr(ASK), num(ASK / BOA),
           round(100 * OVERBID["over"]), 100 * (OVERBID["median"] - 1)), "lead"))
    A(P("The model gives three numbers, each built on the one before (section 2):"))
    bullets(A, [
        "<b>Estimated final price SEK %s–%s, expected %s</b> — what the market is likely to pay. It "
        "rests on %d sales in Gröndal over the last %d months, each restated onto this flat, and "
        "on the asking price read through what those same sales went for over their own asking "
        "price (section 4)." % (num(round(LO, -4)), num(round(HI, -4)), krm(MED), META["n"], META["window"]),
        "<b>Justified value SEK %s–%s</b> — the estimated final price less what this association's "
        "finances cost a buyer compared with a typical one, and less any renovation the flat needs. "
        "The association costs %s, mainly because its debt is high; the flat needs no renovation "
        "(section 5)." % (num(round(MV["v_lag"], -4)), num(round(MV["v_hog"], -4)), kr(round(MV["d_forening_hog"], -3))),
        "<b>Maximum bid %s</b> — the upper bound of the justified value and nothing else: above it, "
        "a buyer pays for competition rather than for the flat." % krm(MV["v_hog"]),
    ])
    A(P("<b>What carries the result.</b> The two readings of the comparables agree closely — the "
        "restated sales alone give a median of %s, the asking price alone %s — and a flat of the "
        "same size in the same building sold in March for %s, which restates to %s. The "
        "price picture is therefore well supported for a flat that is otherwise hard to compare: "
        "there are few top-floor four-rooms with a fireplace and a lake view in any one quarter."
        % (krm(JMF_MED), krm(ASK_MED), kr(HOUSE[0]["pris"]) if HOUSE else "–",
           krm(HOUSE[0]["just"]) if HOUSE else "–")))
    A(P("<b>What pulls it down.</b> The association, Brf Stjärnhusen Stockholm, carries %s of "
        "debt per m² — above three quarters of the %d associations read in the material — and "
        "SEK 64m of its SEK 104.5m in loans has had new rates set during 2026. Its heavy "
        "maintenance is largely done, it has SEK 14.4m in its maintenance fund, and no fee "
        "increase is planned. The building has no lift and is under heritage protection."
        % (kr(FA["skuld_kvm"]), GRADE_Q["skuld"]["n"])))
    A(P("<b>Two things to read before trusting the numbers</b>, both in section 4: one comparable "
        "in the neighbouring Stjärnhus is registered on Booli with the wrong building year, which "
        "lowers the bottom of the range, and the flat is measured at %d m² where the association's "
        "register says 94. The first matters little; the second matters if the register is right."
        % BOA))
    A(PageBreak())


def layers(A):
    A(band("How the price is built: three layers", 2))
    A(Spacer(1, 4 * mm))
    A(P("The main analysis uses a handful of terms that mean something exact. They are defined "
        "here, and every figure in the definitions is computed from the material each time the "
        "report is built — none of them is typed in."))
    A(formula_box([
        "restated price = [ final price + Δsize + Δbuilding era + Δfittings ] "
        "× time factor × floor factor × fee factor",
        "asking-price reading = this flat's asking price × comparable's final price / its asking price",
        "<b>Estimated final price</b> = J<sub>low</sub>–J<sub>high</sub>: the 25th to 75th percentile "
        "of both readings together; the median is the expected final price",
        "<b>Justified value</b> = J − association term − (0.7 × urgent + 0.2 × value-adding renovation)",
        "<b>Maximum bid</b> = the upper bound of the justified value",
    ]))
    A(Spacer(1, 3 * mm))
    rows = [
        ["Estimated final price",
         "What the market is likely to pay: the 25th to 75th percentile of two readings of the same "
         "comparable sales — the restated amounts and the asking-price reading. The median is the "
         "expected final price. It is the figure the test against sold flats measures, and it "
         "contains only terms that can be checked against what was actually paid."],
        ["Justified value",
         "What the flat is worth to a buyer: the estimated final price less the association term and "
         "the flat's own renovation. It says nothing about anyone's budget. If it lies below the "
         "expected final price, a buyer who respects it will probably be outbid."],
        ["Maximum bid",
         "The upper bound of the justified value, and nothing else — no premium for a high floor, "
         "no budget limit."],
        ["Comparable pool",
         "Final prices from Booli in the flat's own quarter, here Booli's area <i>Gröndal</i>: %d sales "
         "from %s to %s. A whole district hides that single streets trade tens of per cent above or "
         "below its average." % (len(POOL["rader"]), date_en(min(r["datum"] for r in POOL["rader"])),
                                 date_en(max(r["datum"] for r in POOL["rader"])))],
        ["Selection",
         "Sales within %d months, ±%d %% of the living area and at most one room apart. If fewer than "
         "%d qualify, time widens first (12, then 18 months) and only then size — an older price can "
         "be brought forward, whereas a flat of a different size is a different flat. At most the %d "
         "closest in size are kept." % (V.WINDOW_LADDER[0], round(100 * V.BAND_LADDER[0]),
                                        V.TARGET_COMPARABLES, V.CAP)],
        ["Data horizon",
         "The time window and time factor are counted from the material's latest final price, "
         "%s, never from today's date: the same material gives the same figures whenever the "
         "report is built." % date_en(HORIZON)],
        ["Asking-price reading",
         "Every comparable with both an asking and a final price is read a second time: this flat's "
         "asking price times what that sale went for over its own. The broker set the asking price "
         "with the flat in front of them and sees what the comparables cannot — light, outlook, "
         "condition. The reading takes no adjustment and needs no time factor. The two readings "
         "weigh equally; the weight is assumed, not estimated."],
        ["Association term",
         "The association's finances, which in a tenant-owned flat are the buyer's, measured "
         "against the typical association in the material and taken off in the justified value — "
         "not in the estimated final price, because the test against sold flats cannot see it. "
         "Two halves: debt, and maintenance not yet paid for. Section 5 does the arithmetic."],
        ["Renovation",
         "The flat's own renovation, from the surfaces inwards — the only part a tenant-owner owns. "
         "Urgent work weighs 0.7, value-adding work (kitchen, bathroom, surfaces) 0.2, because most "
         "of it comes back in value. Roofs, pipes and façades belong to the association and sit in "
         "the association term."],
        ["Same building",
         "A sale in the same stairwell shares location, building, association and era. Two or more "
         "weigh %d times an ordinary comparable; a single one is reported alongside without "
         "steering the figure, because it may reflect an unusual flat or an unusually keen buyer."
         % V.SAME_BUILDING_WEIGHT],
    ]
    A(table([[P("<b>%s</b>" % a, "cell"), P(b, "cell")] for a, b in rows],
            [36 * mm, W - 36 * mm], header=False))
    A(Spacer(1, 3 * mm))
    A(P("<b>How good it is.</b> %d flats in the main analysis have sold and serve as the answer "
        "key. Valued with their own sale removed from the material, the model's median missed the "
        "price actually paid by <b>%.1f %% on average</b>, and %s of the %s landed inside "
        "J<sub>low</sub>–J<sub>high</sub>. Every miss was on the same side: %s sold above "
        "J<sub>high</sub> and none below it. With the comparables alone, without the asking-price "
        "reading, the error is %.1f %%. On a flat at this price %.1f %% is about %s either way — "
        "the honest width of any single number in this report."
        % (BACK["n"], BACK["medelfel"], spell(BACK["inom"]), spell(BACK["n"]), spell(BACK["over"]),
           BACK["medelfel_jmf"], BACK["medelfel"], kr(round(MED * BACK["medelfel"] / 100, -4)))))
    A(P("<b>What is left out.</b> The main analysis was written for another couple and also ranks "
        "the flats against their wishes and checks them against their budget. None of that is "
        "here; everything that is a question of price is exactly as in the model.", "pS"))
    A(PageBreak())


def the_flat(A):
    A(band("The flat and the building", 3))
    A(Spacer(1, 4 * mm))
    rows = [
        ["Address", "Sjöbjörnsvägen 12, 117 67 Stockholm (Gröndal, Hägersten-Liljeholmen)"],
        ["Size and rooms", "%d m² living area by measurement certificate (the association's register "
                           "says 94 m²); 4 rooms and kitchen, three of them bedrooms" % BOA],
        ["Floor", "3rd of 3, as a two-level flat with the upper level under the roof ridge; no lift"],
        ["Monthly fee", "%s (%s per m² and year), heating and water included; broadband SEK 300/month "
                        "on top" % (kr(O["fee"]), num(O["fee"] * 12 / BOA))],
        ["Running costs", "%s per month (broker's figure)" % kr(O["running_costs"])],
        ["Asking price", "%s (%s per m²)" % (kr(ASK), num(ASK / BOA))],
        ["Listed", "%s by %s" % (date_en(LISTING.get("publicerad") or O["added_on"]), O["agent"])],
        ["Balcony", "From the living room towards Lake Mälaren, sun from midday to sunset"],
        ["Fireplace", "Built-in open fireplace of yellow brick in the living room"],
        ["Building", "1945–1946 by Backström &amp; Reinius; blue-classified by the City Museum "
                     "(its highest class) and K-märkt, which protects the plan, the original "
                     "kitchen and the original details"],
        ["Energy", "Class F: 191 kWh/m² per year against 85 for a new building; district heating; "
                   "declaration valid to 2 April 2029"],
        ["Association", "Brf Stjärnhusen Stockholm (769606-6930); owns its land (freehold), the "
                        "properties Akterspegeln 20 and 23"],
        ["Association size", "214 tenant-owned flats (12,963 m²), eight rental flats, 18 commercial "
                             "units and three tenant-owned premises; formed 2001, bought the "
                             "buildings 2005"],
    ]
    A(table([[P("<b>%s</b>" % a, "cell"), P(b, "cell")] for a, b in rows],
            [34 * mm, W - 34 * mm], header=False))
    A(P("The flat", "h2"))
    A(P("Well kept, with protected original details: the built-in fireplace, rough-plastered walls, "
        "built-in wardrobes, wall cupboards in the kitchen and a wooden staircase between the levels. "
        "The kitchen has Puustelli cabinets and a granite worktop; the bathroom downstairs is fully "
        "tiled with shower and underfloor heating, and the upper level has a second WC with washing "
        "machine and dryer. New oak parquet was laid in 2023–2024. According to the seller's answers "
        "in the standard question list, the upper level's walk-in closet was converted into that WC "
        "and laundry, and no damp, faults or chimney cracks are known."))
    A(P("<b>Renovation needed: none.</b> Nothing in the kitchen, bathroom or surfaces is worn and "
        "priced, and the kitchen is protected in any case — so the renovation term in the justified "
        "value is zero."))
    A(P("View and light", "h2"))
    A(P("At the top of the Stjärnhus that sits furthest out on the rocky edge next to the bathing "
        "jetty. From the living room and the balcony the view runs over the water towards "
        "Essingeöarna, Kungsholmen, Långholmen and Reimersholme, with wooded shores and boat "
        "traffic below; the bedrooms face the water and the park. Nothing stands in front of the "
        "windows, which face three directions, and the living room is open up to the roof ridge."))
    A(P("Nothing in the price model sees the view or the light directly. They reach the price "
        "picture through the asking-price reading — the broker priced them — and through the "
        "same-building sale, which shares them."))
    A(PageBreak())


def estimated(A):
    A(band("The estimated final price, step by step", 4))
    A(Spacer(1, 4 * mm))
    A(verdict_band())
    A(Spacer(1, 4 * mm))
    A(P("1. The comparables", "h2"))
    A(P("Of the %d sales in Gröndal, %d fall within %d months of the data horizon, ±%d %% of %d m² "
        "and one room either way. That is more than the %d needed, so neither time nor size had to "
        "widen; the %d closest in size are kept. They are listed below with what is known about "
        "each — size, rooms and floor from Booli, building year, fee and asking price from each "
        "sale's own listing page."
        % (len(POOL["rader"]), META["n_within"], META["window"], round(100 * META["band"]), BOA,
           V.TARGET_COMPARABLES, META["n"])))
    head = ["Comparable", "Sold", "m²", "Rooms", "Floor", "Built", "Fee/mo", "Asking", "Final price",
            "Final/ask"]
    rows = [head]
    for r in ROWS_BY_DATE:
        rows.append([r["adress"], r["datum"], num(r["boa"]),
                     ("%g" % r["rum"]) if r.get("rum") is not None else "–",
                     num(r["vaning"]) if r.get("vaning") is not None else "–",
                     str(r.get("byggar") or "–"), num(r["avgift"]) if r.get("avgift") else "–",
                     num(r["utgangspris"]) if r.get("utgangspris") else "–", num(r["pris"]),
                     pct(r["kvot"] - 1, 0) if r.get("kvot") else "–"])
    A(table(rows, [35 * mm, 17 * mm, 9 * mm, 11 * mm, 10 * mm, 11 * mm, 14 * mm, 21 * mm, 23 * mm,
                   W - 151 * mm], right=(2, 3, 4, 5, 6, 7, 8, 9), small=True))
    A(Spacer(1, 2 * mm))
    A(P("For comparison, this flat: %d m², %d rooms, floor %d of %d, built %d, fee %s, asking %s; "
        "it has a balcony and a fireplace and no lift. Of the comparables, %d have a lift, %d a "
        "balcony and %d a fireplace."
        % (BOA, SUBJ["rooms"], SUBJ["floor"], SUBJ["plan"], SUBJ["build_year"], num(SUBJ["fee"]),
           num(ASK), WITH_LIFT, WITH_BALCONY, WITH_FIRE), "pS"))

    A(CondPageBreak(70 * mm))
    A(P("2. Restating each sale onto this flat", "h2"))
    A(P("Each final price is adjusted for every difference the material can measure. The amounts "
        "are in SEK; the factors multiply."))
    head = ["Comparable", "Final price", "Δ size", "Δ era", "Δ fittings", "Time ×", "Fee ×",
            "Restated", "Via asking"]
    rows = [head]
    for r in ROWS_BY_DATE:
        rows.append([r["adress"], num(r["pris"]), signed(r["d_boa"]), signed(r["d_byggar"]),
                     signed(r["d_utr"]), factor(r["f_tid"]), factor(r["f_avg"] * r["f_van"]),
                     "<b>%s</b>" % num(r["just"]),
                     num(r["via_utg"]) if r.get("via_utg") else "–"])
    A(table(rows, [35 * mm, 19 * mm, 18 * mm, 19 * mm, 18 * mm, 13 * mm, 13 * mm, 20.5 * mm,
                   W - 155.5 * mm], right=(1, 2, 3, 4, 5, 6, 7, 8), small=True))
    A(Spacer(1, 2 * mm))
    A(P("Fee × includes the floor factor, which only moves a sale on the ground or first floor and "
        "here never by more than 0.03 %.", "pS"))
    A(P("What each column does", "h2"))
    era_rows = []
    lower = None
    for limit, level in V.ERAS:
        rng = ("before %d" % limit) if lower is None else \
            ("%d–%d" % (lower, limit - 1)) if limit < 9999 else ("%d and later" % lower)
        era_rows.append("%s: %.3f" % (rng, level))
        lower = limit
    bullets(A, [
        "<b>Δ size</b>: %s per m² of difference — the value of one extra square metre, estimated by "
        "regression on %d final prices in Booli's area <i>%s</i> (R² %.2f). That is the pool the "
        "model's code takes for every flat in Hägersten-Liljeholmen; on Gröndal's own %d sales the "
        "same regression gives %s, a difference that moves no row here by more than %s."
        % (kr(K_BOA), K_SOURCE["n"], _RAW_POOLS[K_SOURCE_KEY]["namn"], K_SOURCE["r2"], K_OWN["n"],
           kr(K_OWN["k_boa"]), kr(round(abs(K_BOA - K_OWN["k_boa"]) * max(abs(r["boa"] - BOA) for r in ROWS), -3))),
        "<b>Δ era</b>: the building's era, read in steps from the material's own medians per era "
        "(relative price level %s). This flat's building is from %d, level %.3f; a sale in a "
        "newer building is lifted by the ratio, an older one lowered, capped at ±%d %%."
        % ("; ".join(era_rows), SUBJ["build_year"], ERA_OF, round(100 * V.ERA_CAP)),
        "<b>Δ fittings</b>: lift %s, balcony %s, open fireplace %s — each estimated from the "
        "comparables where Booli lists them. A row is adjusted only where both it and this flat "
        "have a list, since Booli lists what is there, not what is missing. This flat has no lift "
        "but has a fireplace, so most rows get −lift +fireplace = %s."
        % (kr(V.FITTINGS["elevator"]), kr(V.FITTINGS["balcony"]), kr(V.FITTINGS["fireplace"]),
           signed(V.FITTINGS["fireplace"] - V.FITTINGS["elevator"])),
        "<b>Time ×</b>: %.1f %% per month from the sale to the data horizon (Svensk "
        "Mäklarstatistik's twelve-month rise for central Stockholm, mid-range)." % (100 * V.TREND),
        "<b>Fee ×</b>: a low fee is paid for in the price. Each SEK of monthly fee difference is "
        "worth SEK %d of price, capped at ±%d %%; the rate is assumed, not estimated, because the "
        "regression's own fee coefficient changes sign with the material."
        % (V.FEE_CAPITALISATION, round(100 * V.FEE_CAP)),
        "<b>Floor</b>: only the ground floor carries a deduction in this material; from the second "
        "floor up the median price per m² is flat, so the model gives no premium for height. What "
        "the market pays for a top floor and a view reaches the figure through the asking price.",
        "<b>Via asking</b>: this flat's asking price × the comparable's final price / its asking "
        "price. No other adjustment and no time factor — both prices belong to the same sale.",
    ], "liS")

    e = NAMED_EXAMPLE
    A(KeepTogether([
        P("A worked example: %s" % e["adress"], "h2"),
        P("Sold %s for %s, %d m², built %d, with a lift and a balcony but no fireplace, fee %s."
          % (date_en(e["datum"]), kr(e["pris"]), e["boa"], e["byggar"], kr(e["avgift"]))),
        table([["Step", "Amount"],
               ["Final price", num(e["pris"])],
               ["One m² larger than this flat: −1 × %s" % num(K_BOA), signed(e["d_boa"])],
               ["Same era (%d and %d are both 1930–59)" % (e["byggar"], SUBJ["build_year"]),
                signed(e["d_byggar"])],
               ["It has a lift (−%s); it lacks a fireplace (+%s)"
                % (num(V.FITTINGS["elevator"]), num(V.FITTINGS["fireplace"])), signed(e["d_utr"])],
               ["Subtotal", num(e["pris"] + e["d_boa"] + e["d_byggar"] + e["d_utr"])],
               ["× time: %d months at %.1f %%" % (V.months_since(e["datum"]), 100 * V.TREND),
                factor(e["f_tid"])],
               ["× fee: its fee is %s higher, × SEK %d, over the subtotal"
                % (num(e["avgift"] - SUBJ["fee"]), V.FEE_CAPITALISATION), factor(e["f_avg"])],
               ["<b>Restated onto Sjöbjörnsvägen 12</b>", "<b>%s</b>" % num(e["just"])],
               ["Asking-price reading: %s × %s / %s" % (num(ASK), num(e["pris"]), num(e["utgangspris"])),
                "<b>%s</b>" % num(e["via_utg"])]],
              [W - 40 * mm, 40 * mm], right=(1,)),
    ]))

    A(CondPageBreak(60 * mm))
    A(P("3. From two readings to a range", "h2"))
    A(P("The %d restated amounts and the %d asking-price readings — %s of the %d comparables carry "
        "both an asking and a final price — go into one set of %d values. Its 25th percentile is "
        "J<sub>low</sub>, its median the expected final price and its 75th percentile "
        "J<sub>high</sub>."
        % (META["n"], N_ASK, spell(N_ASK), META["n"], N_VALUES)))
    A(table([["Reading", "Values", "25th percentile", "Median", "75th percentile"],
             ["Restated comparables alone", str(META["n"]), num(JMF_LO), num(JMF_MED), num(JMF_HI)],
             ["Asking price alone (median ratio %.3f)" % RATIO_MED, str(N_ASK), num(ASK_LO),
              num(ASK_MED), num(ASK_HI)],
             ["<b>Both together = estimated final price</b>", str(N_VALUES), "<b>%s</b>" % num(LO),
              "<b>%s</b>" % num(MED), "<b>%s</b>" % num(HI)]],
            [W - 104 * mm, 16 * mm, 30 * mm, 28 * mm, 30 * mm], right=(1, 2, 3, 4), bold_last=True))
    A(Spacer(1, 2 * mm))
    A(P("The comparables in Gröndal went in median %s over their asking price; read through this "
        "flat's asking price that gives %s. The two medians land within %s of each other: the "
        "broker and the comparables say much the same thing, and the asking-price readings, "
        "which cluster tightly, pull the wide spread of restated values in towards the middle."
        % (pct(RATIO_MED - 1), krm(ASK_MED), kr(round(abs(JMF_MED - ASK_MED), -4)))))

    if HOUSE:
        h = HOUSE[0]
        A(CondPageBreak(40 * mm))
        A(P("4. Sold in the same building — reported alongside", "h2"))
        A(P("%s: %d m², %d rooms, floor %d, sold %s for %s against an asking price of %s (%s). Restated "
            "to this flat it is %s, against %s for the comparables as a whole — %s. It is the closest "
            "comparison there is, and it is already one of the fifteen rows above as an ordinary "
            "comparable. But it is a single sale, and it may reflect an unusually fine flat, an "
            "unusually keen buyer or the market level, so it does not get the extra weight two or "
            "more such sales would."
            % (h["adress"], h["boa"], h["rum"], h["vaning"], date_en(h["datum"]), kr(h["pris"]),
               kr(h["utgangspris"]), pct(h["pris"] / h["utgangspris"] - 1, 0), krm(h["just"]),
               krm(MED), pct(h["just"] / MED - 1, 0))))

    A(CondPageBreak(40 * mm))
    A(P("What to keep in mind", "h2"))
    items = []
    if SUSPECT:
        items.append(
            "<b>One building year is wrong.</b> Sjöbjörnsvägen 10 is registered on Booli as built in "
            "1907, but it is another of the Stjärnhusen from 1944–46: same street, a fee identical to "
            "the krona (%s), the same balcony and fireplace, the same floor. The era term therefore "
            "takes %s off it, and it restates to %s — exactly where J<sub>low</sub> lands. With its "
            "real era the model gives SEK %s–%s, expected %s. %s"
            % (num(SUSPECT["avgift"]), kr(-SUSPECT["d_byggar"]), krm(SUSPECT["just"]),
               num(round(SUSPECT_J[0], -4)), num(round(SUSPECT_J[2], -4)), krm(SUSPECT_J[1]),
               "The upper end, and with it the maximum bid, does not move."
               if abs(SUSPECT_J[2] - HI) < 5000 else
               "The maximum bid would move by %s." % kr(round(SUSPECT_J[2] - HI, -4))))
    items.append(
        "<b>The measured area.</b> The model values %d m², the measurement certificate's figure; "
        "the association's register says 94. At %s per m² the eight square metres are worth about "
        "%s in the restated reading (the asking-price reading is not affected). Ask the broker "
        "which figure the buyer's share of the association is set on."
        % (BOA, kr(K_BOA), kr(round(8 * K_BOA, -4))))
    items.append(
        "<b>Newer buildings are lifted hard.</b> %d of the comparables are from 1960 or later, and the "
        "era term lifts them by up to %d %%: %s (built %s) goes from %s to %s, the highest value in "
        "the set. The percentiles keep one such row from moving the range much, but the era levels "
        "are estimated across the whole Stockholm material, not in Gröndal."
        % (len(NEWER), round(100 * V.ERA_CAP), TOP["adress"], TOP["byggar"], mkr(TOP["pris"]),
           mkr(TOP["just"])))
    items.append(
        "<b>No lift.</b> The model deducts only %s for the missing lift — the lift coefficient is "
        "estimated from a handful of counter-examples, since nearly every enriched comparable has "
        "one. For a two-level flat on the third floor that may be on the low side for some buyers."
        % kr(V.FITTINGS["elevator"]))
    items.append(
        "<b>Condition is not in the restated reading</b>, in either direction: the flat is compared "
        "with sales whose condition is unknown. It reaches the figure only through the asking price.")
    bullets(A, items, "liS")
    A(PageBreak())


def justified(A):
    A(band("From estimated final price to justified value", 5))
    A(Spacer(1, 4 * mm))
    A(P("The estimated final price is what the market pays. The justified value takes off what the "
        "market in this material does not visibly price: how this association's finances differ "
        "from a typical one, and any renovation the flat itself needs. The comparables' own "
        "associations are unknown — Booli's final-price pages carry a link but no figures — so the "
        "term goes from <i>a typical association in the material</i> to <i>this one</i>. "
        "\"Typical\" is the median of the %d associations whose accounts have actually been read in "
        "the main analysis. Both halves pass through at %d %% (an assumed rate: the market does not "
        "price association debt krona for krona), and the total is capped at ±%d %% of the "
        "estimated final price."
        % (UNDERLAG["n"], round(100 * FO.CAPITALISATION), round(100 * FO.CAP))))
    A(P("The debt half", "h2"))
    A(table([["", "Amount"],
             ["Interest-bearing debt per m² of tenant-owned area (annual report %s, gross)"
              % O["accounts_year"], kr(FA["skuld_kvm"])],
             ["Median of the %d read associations" % UNDERLAG["n"], kr(FA["referens"])],
             ["Difference × %d m² × %.1f" % (BOA, FO.CAPITALISATION),
              "(%s − %s) × %d × %.1f" % (num(FA["skuld_kvm"]), num(FA["referens"]), BOA, FO.CAPITALISATION)],
             ["<b>Deduction for debt</b>", "<b>%s</b>" % kr(FA["d_skuld"])]],
            [W - 62 * mm, 62 * mm], right=(1,), bold_last=True))
    A(Spacer(1, 2 * mm))
    A(P("Debt is counted gross. The broker gives SEK 11m in cash and short-term investments, but the "
        "annual report states no net-debt figure, and the model counts net debt only where the "
        "accounts give it.", "pS"))
    A(P("The maintenance half", "h2"))
    A(P("Four heavy items — pipes, façade, windows, roof — each on a standard cycle and with a fixed "
        "share of one full round of maintenance, costed at %s per m². An item more than %d years "
        "away weighs nothing; within %d years it weighs fully; in between, linearly. Counted from %d:"
        % (kr(FO.ROUND_PER_SQM), FO.MAINTENANCE_HORIZON, FO.NEAR, _YEAR)))
    rows = [["Item", "Last done", "Cycle", "Next due", "Years left", "Weight", "Share of round",
             "Counts"]]
    for label, done, cyc, due, left, w, a in MAINT:
        rows.append([label, str(done), "%d yrs" % cyc, str(due), str(left), "%.2f" % w,
                     "%d %%" % round(100 * a), "%.1f %%" % (100 * w * a)])
    rows.append(["<b>Still ahead</b>", "", "", "", "", "", "",
                 "<b>%.1f %%</b>" % (100 * SHARE_LEFT)])
    A(table(rows, [42 * mm, 18 * mm, 16 * mm, 17 * mm, 18 * mm, 16 * mm, 24 * mm, W - 151 * mm],
            right=(1, 2, 3, 4, 5, 6, 7), bold_last=True))
    A(Spacer(1, 2 * mm))
    A(P("Pipes and electrical risers were replaced in 2001 and horizontal drains in 2018–19; the roof "
        "was insulated and relaid in 2019; the windows were renovated in four stages 2022–2025. The "
        "façade date, 1998, is the broker's.", "pS"))
    A(table([["", "Amount"],
             ["Gross need: %.1f %% × %s × %d m²" % (100 * SHARE_LEFT, num(FO.ROUND_PER_SQM), BOA), kr(GROSS)],
             ["Less what the association saves until then: SEK %d/m² × %d m² × %d years"
              % (O["forening"]["sparande_kvm"], BOA, YEARS_SAVED), "−" + kr(SAVED)],
             ["Unfunded need for this flat", kr(FA["u_kr"])],
             ["Median unfunded need in the material: SEK %d/m² × %d m²" % (FA["u_referens"], BOA),
              kr(FA["u_referens"] * BOA)],
             ["Difference × %.1f" % FO.CAPITALISATION,
              "(%s − %s) × %.1f" % (num(FA["u_kr"]), num(FA["u_referens"] * BOA), FO.CAPITALISATION)],
             ["<b>%s for maintenance</b>" % ("Deduction" if FA["d_underhall"] > 0 else "Addition"),
              "<b>%s</b>" % kr(abs(FA["d_underhall"]))]],
            [W - 62 * mm, 62 * mm], right=(1,), bold_last=True))
    A(Spacer(1, 2 * mm))
    A(P("The association is ahead of the typical one on maintenance, so this half gives a little "
        "back: only the façade falls inside the twenty-year horizon, and its savings cover most of it.",
        "pS"))

    A(CondPageBreak(70 * mm))
    A(P("Renovation, and the result", "h2"))
    A(P("<b>The flat's own renovation is zero</b>: no kitchen, bathroom or surface is worn and "
        "priced. The term is therefore 0.7 × 0 + 0.2 × 0 = 0."))
    cap_note = "" if not MV["forening_kapat"] else " (capped)"
    A(table([["", "Low end", "Upper end"],
             ["Estimated final price, J", num(LO), num(HI)],
             ["Association term: debt %s, maintenance %s%s"
              % (signed(-FA["d_skuld"]), signed(-FA["d_underhall"]), cap_note),
              signed(-MV["d_forening_lag"]), signed(-MV["d_forening_hog"])],
             ["Renovation", signed(-RN["r"]), signed(-RN["r"])],
             ["<b>Justified value</b>", "<b>%s</b>" % num(MV["v_lag"]), "<b>%s</b>" % num(MV["v_hog"])]],
            [W - 70 * mm, 35 * mm, 35 * mm], right=(1, 2), bold_last=True))
    A(Spacer(1, 3 * mm))
    A(P("The association term, %s, is %.1f %% of J<sub>high</sub> — well inside the ±%d %% cap. "
        "<b>The maximum bid is the upper end, %s.</b> It lies %s the expected final price of %s, so "
        "a buyer who stops there %s."
        % (kr(MV["d_forening_hog"]), 100 * MV["d_forening_hog"] / HI, round(100 * FO.CAP),
           krm(MV["v_hog"]), "above" if MV["v_hog"] >= MED else "below", krm(MED),
           "is still in the running if the flat goes at the expected price, but not if bidding "
           "reaches the top of the range"
           if MV["v_hog"] >= MED else "will probably be outbid")))
    A(P("Printed figures are rounded to the nearest SEK 10,000 where they are the model's own; the "
        "tables show the unrounded amounts so that the arithmetic can be followed.", "pS"))
    A(PageBreak())


KEY_FIGURES_EN = [
    ("Interest-bearing debt per m² tenant-owned area", "SEK 8,208 (2022: SEK 8,403)"),
    ("Interest-bearing debt in total", "SEK 104.5m with Swedbank; SEK 64.0m with new terms during "
                                        "2026; SEK 1m repaid in 2025"),
    ("Average interest rate", "3.17 %"),
    ("Equity ratio (soliditet)", "65 %"),
    ("Interest sensitivity", "9.32 %"),
    ("Savings per m² total area", "SEK 247 (2024: SEK 226)"),
    ("Annual fee per m² tenant-owned area", "SEK 880 (2024: SEK 831)"),
    ("Fees as a share of income", "78 %"),
    ("Result for the year", "SEK −0.58m"),
    ("Fund for external maintenance", "SEK 14.4m"),
    ("Fee increase", "none planned (broker, September 2026)"),
    ("Energy performance", "191 kWh/m² per year, class F"),
]
# The fact base keeps the association's key figures in Swedish, as facts.py does
# -- association.check() reads them there. The report prints them in English,
# value for value, plus the average rate from the main report's comparison table.
assert len(KEY_FIGURES_EN) == len(O["key_figures"]) + 1


def association(A):
    A(band("The association's finances", 6))
    A(Spacer(1, 4 * mm))
    rows = [["Key figure (annual report %s)" % O["accounts_year"], "Value"]] + \
           [[a, b] for a, b in KEY_FIGURES_EN]
    A(table(rows, [78 * mm, W - 78 * mm]))
    A(Spacer(1, 3 * mm))
    A(P("Reading the accounts", "h2"))
    bullets(A, [
        "<b>The debt is high, and it is the one thing that stands out.</b> %s per m² is above three "
        "quarters of the %d associations read in the main analysis (the upper quartile starts at %s; "
        "the lower ends at %s). Under about SEK 2,000 per m² is usually called low and over "
        "SEK 8,000–10,000 high. The main analysis grades the association <b>%s</b> on a five-step scale "
        "for exactly that reason: none of its other measures is weak, and none is strong enough "
        "to offset it." % (kr(FA["skuld_kvm"]), GRADE_Q["skuld"]["n"], kr(DEBT_Q3), kr(DEBT_Q1),
                           {"Svag": "Weak", "Medel": "Medium", "Stark": "Strong",
                            "Mycket svag": "Very weak", "Mycket stark": "Very strong"}
                           .get(GRADE["betyg"], GRADE["betyg"])),
        "<b>Most of the loans have been repriced this year.</b> SEK 64.0m of the SEK 104.5m is "
        "reported as short-term because its terms changed during 2026, so the annual report's "
        "average rate of 3.17 %% is a snapshot. Interest sensitivity is 9.32 %%: one percentage "
        "point on the whole debt would need a 9.3 %% fee rise. With %.0f %% of the debt repricing "
        "within the year, the first-year effect is about %.1f %% — below the upper quartile of the "
        "material, so it is not counted as a weakness, but it is the first question to ask."
        % (100 * 64.0 / 104.5, GRADE["matt"]["rantechock"]),
        "<b>The maintenance fund is large and the heavy work is done.</b> SEK 14.4m in the fund, "
        "and the broker gives SEK 11m in cash and investments. Pipes, roof and windows are behind "
        "the association, which is why the maintenance half of the term gives money back.",
        "<b>A loss on paper, not in cash.</b> The result was SEK −0.58m, but savings — result "
        "plus depreciation plus planned maintenance — were a positive SEK 247 per m², up from 226. "
        "An association that bought its buildings in 2005 depreciates that purchase every year, "
        "and the depreciation is larger than the loss. In 2025 it also sold a former rental flat "
        "for a little over SEK 4m.",
        "<b>Income is broad.</b> Fees are 78 % of income; the rest comes from 18 commercial units, "
        "three tenant-owned premises and over a hundred parking spaces, spread across many tenants "
        "in an association of 214 flats. A marginal exposure.",
        "<b>Plan.</b> The maintenance plan runs to 2045 and was updated in 2024. The stairwells are "
        "renovated in 2027; otherwise ongoing renovation of horizontal drains in the basement. "
        "Ventilation was rebuilt in 2007.",
    ])
    A(PageBreak())


def risks(A):
    A(band("Risks and what to ask", 7))
    A(Spacer(1, 4 * mm))
    R = [
        ("No lift to the third floor", "Medium",
         "The building has no lift, and the flat is at the top on two levels. The model deducts only "
         "a small amount for it (section 4)."),
        ("Heritage protection limits change", "Medium",
         "Stjärnhusen are blue-classified and listed. The protection covers the plan, the original "
         "kitchen and original details. Larger changes need the board's approval."),
        ("Debt above the material's median", "Medium",
         "SEK 8,208 per m², though with SEK 14.4m in the maintenance fund and, according to the broker, "
         "SEK 11m in cash and investments. SEK 64m of the loans gets new rates during 2026; interest "
         "sensitivity is 9.32 %."),
        ("Energy class F", "Low",
         "191 kWh/m² per year. Heating is in the fee, so it reaches the owner as future fee changes "
         "rather than as a bill."),
        ("Söderort, outside the toll ring", "Low",
         "Gröndal is priced as a submarket of its own and not as the inner city. Hornstull is a "
         "quarter of an hour away over the bridge."),
    ]
    rows = [["Risk", "Level", "What it means"]]
    for r, lvl, t in R:
        rows.append([P("<b>%s</b>" % r, "cell"),
                     P('<font color="%s"><b>%s</b></font>'
                       % (LEVEL_COLOUR[lvl].hexval().replace("0x", "#"), lvl), "cell"),
                     P(t, "cell")])
    A(table(rows, [42 * mm, 16 * mm, W - 58 * mm]))
    A(P("Before the first bid", "h2"))
    A(P("Viewings were announced for Sunday 4 and Monday 5 October. The asking price of %s is "
        "where bidding starts." % kr(ASK)))
    bullets(A, [
        "What rates the SEK 64m repriced during 2026 got, and how the board sees the fee for 2027.",
        "What the heritage protection allows in the kitchen and the plan, and that the upper "
        "level's WC and laundry — converted from a walk-in closet — are approved by the association.",
        "The measurement certificate — %d m² against the association's 94 — and which area the "
        "flat's share of the association is set on." % BOA,
        "The chimney sweep's certificate for the open fireplace.",
        "Energy class F: what heating costs the association and whether anything is planned.",
    ])
    A(Spacer(1, 4 * mm))
    A(P("Reservations", "h2"))
    A(P("This is an analysis of a single property with a statistical model and public documents, "
        "not a formal valuation, a survey or financial advice. The price figures are estimates with "
        "an average error of about %.1f %% on the flats they have been tested against, and so far "
        "the misses have all been underestimates. The final prices run to %s and the listing was "
        "read on %s; bidding, if it has started, is not in them. The association's figures are from "
        "its annual report for %s; anything that has happened since — notably the new loan terms — "
        "is not. Sources: %s's listing; Booli (listing %s and %d final prices in Gröndal); the "
        "association's annual report %s, statutes and energy declaration; the measurement "
        "certificate; and the seller's question list."
        % (BACK["medelfel"], date_en(HORIZON), date_en(LISTING_FETCHED), O["accounts_year"],
           O["agent"].split(" (")[0], O["url_booli"].rstrip("/").rsplit("/", 1)[-1],
           len(POOL["rader"]), O["accounts_year"]), "pS"))


def main():
    story = []
    A = story.append
    cover(A)
    summary(A)
    layers(A)
    the_flat(A)
    estimated(A)
    justified(A)
    association(A)
    risks(A)
    doc.build(story)
    print("wrote %s" % OUT)
    print("J %s / %s / %s   V %s - %s   association %s   n=%d window %d"
          % (kr(LO), kr(MED), kr(HI), kr(MV["v_lag"]), kr(MV["v_hog"]), kr(MV["d_forening_hog"]),
             META["n"], META["window"]))
    if SUSPECT_J:
        print("with Sjobjornsvagen 10 at 1946: %s / %s / %s" % tuple(kr(x) for x in SUSPECT_J))


if __name__ == "__main__":
    main()
