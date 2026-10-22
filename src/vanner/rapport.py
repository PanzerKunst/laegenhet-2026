# -*- coding: utf-8 -*-
"""An English one-property report, built on the main analysis's model.

Written for another couple than the main report's clients, about a flat that
is not on their saved list. Two things follow from that, and both are
deliberate:

  - The quantitative model is the main report's, unchanged: same comparables
    rule, same ladders, same association term, same bid ceiling = J_high
    (AGENTS.md step 6). Nothing here prices anything by hand, and the prose
    carries no price range of its own -- every figure in kronor that competes
    with the model comes from modell.varde().
  - The four qualitative preferences of the main clients are left out on
    instruction: green view and light, appetite for renovation, leasehold as a
    hard requirement, and their budget and cash. Leasehold would still have
    been priced as a cost had it applied; here the association owns its land.

The strings are English because the readers are; the comments follow the
repository's convention for new files in vanner/ and are also English, as the
file is the report.

Run:  python vanner/rapport.py   ->  ../Analysis Sannadalsvägen 12.pdf
"""
import os, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
sys.stdout.reconfigure(encoding="utf-8")

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image as RLImage, PageBreak,
                                NextPageTemplate, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import modell
import objekt as O
import valuation as V
import method_figures as MF
import association as FO

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "Analysis Sannadalsvägen 12.pdf")
IMG = os.path.join(HERE, "images")

# ------------------------------------------------------------------ the model
PD = modell.las_pooler()
ROWS, LO, MED, HI, META = modell.varde(PD)
# Printed to the nearest 10 000: the model misses by several per cent on
# average, and a figure to the krona would claim a precision it does not have.
LO, MED, HI = (round(x, -4) for x in (LO, MED, HI))
REG = modell.regression(PD)
BACK = MF.backtest()
UNDERLAG = FO.reference()
SUBJ = V.SUBJECTS[O.SLUG]
POOL_ROWS = PD[O.FIN]["rader"]
FA = META["forening"]
BID = O.OBJECTS["bud"]
ASK = O.OBJECTS["asking_price"]
TODAY = datetime.date.today()


# ------------------------------------------------------------------ formatting
def kr(x):
    return "{:,}".format(int(round(x))).replace(",", "\u202f") + " SEK"


def mkr(x):
    return "SEK %.2fm" % (x / 1e6)


def pct(x, d=1):
    return ("%+." + str(d) + "f %%") % (100 * x)


def num(x):
    return "{:,}".format(int(round(x))).replace(",", "\u202f")


def spell(n):
    words = "zero one two three four five six seven eight nine ten eleven twelve".split()
    return words[n] if 0 <= n < len(words) else str(n)


def date_en(iso):
    d = datetime.date(*[int(v) for v in iso[:10].split("-")])
    return "%d %s %d" % (d.day, d.strftime("%B"), d.year)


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
S["cellB"] = ParagraphStyle("cellB", parent=S["cell"], fontName=FB)
S["cellH"] = ParagraphStyle("cellH", fontName=HB, fontSize=8.1, leading=10.8, textColor=colors.white)
S["cellHR"] = ParagraphStyle("cellHR", parent=S["cellH"], alignment=TA_RIGHT)
S["cap"] = ParagraphStyle("cap", fontName=FI, fontSize=7.2, leading=9, textColor=GREY, alignment=TA_CENTER)
S["foot"] = ParagraphStyle("foot", fontName=F, fontSize=7.4, leading=10, textColor=GREY)
S["big"] = ParagraphStyle("big", fontName=HB, fontSize=15, leading=19, textColor=DARK, alignment=TA_CENTER)
S["lead"] = ParagraphStyle("lead", parent=S["p"], fontSize=10, leading=15, textColor=DARK)
S["bigl"] = ParagraphStyle("bigl", fontName=F, fontSize=7.8, leading=10, textColor=GREY, alignment=TA_CENTER)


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
    c.drawString(M, 9 * mm, "Sannadalsvägen 12, Gröndal   |   evidence read %s" % date_en(O.LAST))
    c.drawRightString(PW - M, 9 * mm, "Page %d" % c.getPageNumber())
    c.restoreState()


def page_cover(c, d):
    c.saveState()
    c.setFillColor(DARK)
    c.rect(0, PH - 105 * mm, PW, 105 * mm, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, PH - 109 * mm, PW, 4 * mm, stroke=0, fill=1)
    c.restoreState()
    _footer(c, d)


frame = Frame(M, 18 * mm, W, PH - 34 * mm, leftPadding=0, rightPadding=0,
              topPadding=0, bottomPadding=0)
doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M,
                      topMargin=16 * mm, bottomMargin=18 * mm,
                      title="Analysis – Sannadalsvägen 12, Gröndal",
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


def table(rows, widths, header=True, right=()):
    data = []
    for i, r in enumerate(rows):
        out = []
        for j, c in enumerate(r):
            if header and i == 0:
                st = "cellHR" if j in right else "cellH"
            else:
                st = "cellR" if j in right else "cell"
            out.append(c if not isinstance(c, str) else P(c, st))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), ACCENT))
    for i in range(1 if header else 0, len(rows)):
        if (i % 2 == 0) == header:
            st.append(("BACKGROUND", (0, i), (-1, i), LIGHT2))
    t.setStyle(TableStyle(st))
    return t


def cropped(src, ratio=1.5):
    """A 3:2 crop next to the original, as build_report.image_row() does."""
    dst = src.replace(".jpg", "_c.jpg")
    if not os.path.exists(dst):
        im = Image.open(src).convert("RGB")
        w, h = im.size
        if w / h > ratio:
            nw = int(h * ratio)
            im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else:
            nh = int(w / ratio)
            im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        im.save(dst, quality=88)
    return dst


CAPTIONS = ["Living and dining room, windows in two directions",
            "Kitchen, extended and refitted 2017",
            "One of the two south-facing balconies built 2024, over the courtyard"]


def image_row():
    w = (W - 8 * mm) / 3
    imgs = [RLImage(cropped(os.path.join(IMG, "sel%d.jpg" % i)), width=w, height=w / 1.5)
            for i in (1, 2, 3)]
    t = Table([imgs, [P(c, "cap") for c in CAPTIONS]], colWidths=[w + 4 * mm] * 3)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def keybox(cells):
    """A row of large figures with a label under each."""
    w = W / len(cells)
    t = Table([[P(v, "big") for v, _ in cells], [P(l, "bigl") for _, l in cells]],
              colWidths=[w] * len(cells))
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                           ("LINEAFTER", (0, 0), (-2, -1), 0.6, colors.white),
                           ("TOPPADDING", (0, 0), (-1, 0), 9), ("BOTTOMPADDING", (0, -1), (-1, -1), 8)]))
    return t


# ------------------------------------------------------------------ derived facts
HORIZON = V.HORIZON
HOUSE = META["hus"]
BID_VS_HI = BID["belopp"] / HI - 1
BID_VS_ASK = BID["belopp"] / ASK - 1
WINDOW = META["window"]
BAND = META["band"]
ENRICHED = sum(1 for r in ROWS if r.get("amenities") is not None)
NO_BALCONY = sum(1 for r in ROWS if r.get("amenities") is not None and "balcony" not in r["amenities"])
FLOOR1 = V.FLOOR_LEVELS.get(1, 0.0)
POOL_N = len(POOL_ROWS)
POOL_OLDEST = min(r["datum"] for r in POOL_ROWS)
ASSOC_SALES = sorted([r for r in POOL_ROWS if r["adress"].startswith("Sannadalsvägen")
                      and any(r["adress"] == "Sannadalsvägen %d" % n for n in range(4, 31, 2))],
                     key=lambda r: r["datum"], reverse=True)
NEWER = [r for r in ROWS if (r.get("byggar") or 0) >= 1990]
TOP = max(ROWS, key=lambda r: r["just"] - r["pris"])
ASSOC_RECENT = [r for r in ASSOC_SALES if V.months_since(r["datum"]) <= 6]


def position_text():
    b = BID["belopp"]
    if b > HI:
        return ("The current bid is <b>above the bid ceiling</b>, by %s. At this level a buyer is paying "
                "more than the comparable sales support, and the model's advice is to stop bidding."
                % kr(b - HI))
    if b >= MED:
        return ("The current bid is <b>between the model's median and the bid ceiling</b>: %s of room "
                "is left before the ceiling. This is the upper half of the reasonable range — "
                "every raise from here is paid for without the comparables' support growing."
                % kr(HI - b))
    return ("The current bid is <b>below the model's median</b>; %s of room is left to the ceiling."
            % kr(HI - b))


# ------------------------------------------------------------------ sections
def cover(A):
    A(Spacer(1, 10 * mm))
    A(P("Apartment analysis", "title"))
    A(P("Sannadalsvägen 12, Gröndal", "title2"))
    A(Spacer(1, 6 * mm))
    A(P("Four rooms, 97 m², first floor of three, in Brf Sannadalshöjden: price picture, "
        "the association's finances and the risks worth checking before the next bid", "sub"))
    A(Spacer(1, 4 * mm))
    A(Paragraph("Evidence read %s. Bidding was under way at %s (%s) when the listing was read, "
                "and the figure will have moved by the time this is read."
                % (date_en(O.LAST), kr(BID["belopp"]), BID["tid"][11:] + " on " + date_en(BID["tid"])),
                ParagraphStyle("c4", parent=S["pS"], textColor=colors.HexColor("#9FBAAB"), fontSize=9)))
    A(Spacer(1, 30 * mm))
    A(image_row())
    A(Spacer(1, 8 * mm))
    A(keybox([(mkr(LO), "Reasonable price, low end (J<sub>low</sub>)"),
              (mkr(MED), "Model median"),
              (mkr(HI), "Bid ceiling = J<sub>high</sub>"),
              (mkr(BID["belopp"]), "Current bid, %s" % BID["tid"][11:])]))
    A(Spacer(1, 6 * mm))
    A(P("Analysis produced by Claude (Opus 5.5) with the valuation model of a parallel purchase analysis. "
        "Read the reservations on the last page.", "foot"))
    A(NextPageTemplate("normal"))
    A(PageBreak())


def summary(A):
    A(band("Summary", 1))
    A(Spacer(1, 4 * mm))
    A(P("The flat is a large, recently renovated four-room in a 1938 functionalist block, sold by "
        "Notar with an asking price of %s. Bidding opened at %s on %s and had reached %s from six "
        "bidder numbers and %d bids by %s on %s — %s over the asking price. In Stockholm an asking price "
        "is a starting point for bidding and not an estimate, so that gap by itself says nothing."
        % (kr(ASK), kr(BID["forsta"][0]), date_en(BID["forsta"][1]), kr(BID["belopp"]),
           BID["antal"], BID["tid"][11:], date_en(BID["tid"]), pct(BID_VS_ASK, 0).lstrip("+")), "lead"))
    A(P("The model — %d comparable sales in Gröndal over the last %d months, each restated onto this "
        "flat — puts the reasonable price between <b>%s and %s</b>, with the median at %s. "
        "<b>The bid ceiling is %s</b>, the upper end of that range and nothing else. %s"
        % (META["n"], WINDOW, kr(LO), kr(HI), kr(MED), kr(HI), position_text())))
    A(P("Three things carry the result, and they are worth knowing before trusting it:"))
    hs = ", ".join("%s m² for %s (%s)" % (num(h["boa"]), kr(h["pris"]), date_en(h["datum"]))
                   for h in HOUSE)
    bullets(A, [
        "<b>The same stairwell has sold %s times recently</b> — %s. Where two or more such sales exist "
        "the model weights each as %d ordinary comparables, because location, building, association, "
        "era and stairwell are identical and only the flat differs. They are all smaller three-rooms, "
        "so they are restated upwards by about %s per m² of difference — the price of an extra square "
        "metre estimated from Gröndal's own %d sales."
        % (spell(len(HOUSE)), hs, V.SAME_BUILDING_WEIGHT, kr(REG["k_boa"]), REG["n"]),
        "<b>The association is in better shape than the typical one in the reference material</b>: "
        "%s of debt per m² against a median of %s, and the heavy items (pipes and façade 2009, roof "
        "2019) are behind it. That lifts the price picture by %s — see section 5."
        % (kr(FA["skuld_kvm"]).replace(" SEK", " SEK"), kr(FA["referens"]), kr(-FA["kr"])),
        "<b>The model adjusts for building era</b>, and newer buildings trade lower per m² in its "
        "reference material. %s of the comparables are from %d or later and are lifted "
        "accordingly. That adjustment is estimated from the full reference material, not from Gröndal "
        "alone, and it is the part of the result the reader should hold most loosely."
        % (spell(len(NEWER)).capitalize(), min(r["byggar"] for r in NEWER)),
    ])
    A(P("<b>Recommendation.</b> Treat %s as a hard ceiling for the bid. Before bidding further, get "
        "two answers from the broker or the board: whether the flat was formed by joining two flats in "
        "2016/2017, and if so that the change is approved and registered, and what the 2026 pipe inspection found. Both are in the "
        "checklist in section 6." % kr(HI)))
    A(PageBreak())


def method(A):
    A(band("How the analysis works", 2))
    A(Spacer(1, 4 * mm))
    A(P("This report uses the valuation model built for a separate purchase analysis of about fifty "
        "Stockholm flats. That model was written for another couple with preferences of their own. "
        "<b>Their four qualitative preferences are left out here</b>: a green view and plenty of light "
        "(top floor or attic), their appetite for renovating, leasehold (tomträtt) as an absolute "
        "exclusion, and their budget and cash deposit. Nothing below ranks the flat against a wish list "
        "or checks it against a budget. Everything that is a question of price stays exactly as in "
        "the model."))
    A(P("Price comparison", "h2"))
    bullets(A, [
        "<b>Comparable sales.</b> Final prices from Booli for flats of 45–125 m² in Booli's area "
        "<i>Gröndal</i> — %d sales from %s to %s. The area is the neighbourhood, not the street: "
        "a street alone is too thin, a whole district too mixed."
        % (POOL_N, date_en(POOL_OLDEST), date_en(HORIZON.isoformat())),
        "<b>Selection.</b> Sales within ±%d %% of the flat's size and at most one room apart, from the "
        "last six months. If fewer than %d qualify, the time window widens first (12, then 18 months) "
        "and only then the size band — an older sale can be brought forward in time, whereas a flat of a "
        "different size is a different flat. At most %d are kept, the closest in size. Here the first "
        "step was enough: %d of %d qualifying sales were used."
        % (round(V.BAND_LADDER[0] * 100), V.TARGET_COMPARABLES, V.CAP, META["n"], META["n_within"]),
        "<b>Restating each comparable onto this flat.</b> Every sale is adjusted for the differences: "
        "size (the value of one extra m², estimated by regression on Gröndal's own sales: %s, R² %.2f), "
        "building era, ground floor, monthly fee (%d SEK of price per SEK of monthly fee, capped at "
        "±%d %%), lift, balcony and fireplace, and time (%.1f %% per month, brought forward to the "
        "latest sale in the material)."
        % (kr(REG["k_boa"]), REG["r2"], V.FEE_CAPITALISATION, round(V.FEE_CAP * 100), V.TREND * 100),
        "<b>Sales in the same stairwell</b> weigh %d times as much as an ordinary comparable when there "
        "are at least %d of them." % (V.SAME_BUILDING_WEIGHT, V.SAME_BUILDING_MIN),
        "<b>The range.</b> The 25th and 75th percentiles of the restated prices give the reasonable "
        "range, J<sub>low</sub> to J<sub>high</sub>, and the median is the central estimate.",
    ])
    A(P("The association as a term in the price", "h2"))
    A(P("In a tenant-owned flat (bostadsrätt) the heavy costs sit in the association: its loans and "
        "its coming maintenance end up in the monthly fee. The model therefore adds one term the "
        "comparables cannot provide, since their associations are unknown: <b>how this association "
        "differs from a typical one</b>. \"Typical\" is the median of the %d associations whose annual "
        "reports have actually been read in the reference material. Two halves:"
        % UNDERLAG["n"]))
    bullets(A, [
        "<b>Debt</b>: interest-bearing debt per m² of tenant-owned floor area against the median "
        "(%s), taken at %d %% of the difference — the market does not price association debt krona for "
        "krona, and the rate is an assumption, not an estimate." % (kr(UNDERLAG["referens"]),
                                                                    round(FO.CAPITALISATION * 100)),
        "<b>Maintenance not yet paid for</b>: pipes, façade, windows and roof, each on a standard "
        "cycle, weighted by how close the next round is and net of what the association saves in the "
        "meantime, against the median unfunded need (%s per m²)." % kr(UNDERLAG["u_referens"]),
    ])
    A(P("The combined term is capped at ±%d %% of each comparable's price." % round(FO.CAP * 100)))
    A(P("The bid ceiling, and how good the model is", "h2"))
    A(P("<b>The bid ceiling is J<sub>high</sub> and no other number.</b> It is the top of what the "
        "comparable sales support; above it, a buyer pays for competition rather than for the flat. "
        "Tested on the %d flats in the reference material that have since sold — each valued with its "
        "own sale removed from the comparables — the model's median missed the actual price by "
        "<b>%.1f %% on average</b>. On a flat at this price that is roughly %s either way, which is the "
        "honest width of any single figure in this report."
        % (BACK["n"], BACK["medelfel"], kr(round(MED * BACK["medelfel"] / 100, -4)))))
    A(PageBreak())


def the_flat(A):
    A(band("The flat and the building", 3))
    A(Spacer(1, 4 * mm))
    rows = [["", ""],
            ["Address", "Sannadalsvägen 12, 117 65 Stockholm (Gröndal, Hägersten-Liljeholmen)"],
            ["Size and rooms", "97 m² by surveyor's measurement; 4 rooms, a fifth can be created"],
            ["Floor", "1st of 3; no lift"],
            ["Monthly fee", "%s, including heating, water, cable TV and 250/250 fibre" % kr(O.OBJECTS["fee"])],
            ["Own electricity", "About 500 SEK/month for four people (seller's figure)"],
            ["Asking price", "%s (%s per m²)" % (kr(ASK), kr(ASK / 97))],
            ["Current bid", "%s (%s per m²), %s" % (kr(BID["belopp"]), kr(BID["belopp"] / 97),
                                                    BID["tid"])],
            ["Listed", "%s by %s" % (date_en(O.OBJECTS["published"]), O.OBJECTS["broker"])],
            ["Association", "%s; owns its land (freehold)" % O.OBJECTS["association"]],
            ["Building", "Built 1938, 113 flats of which 11 rented out, 10 commercial units; "
                         "district heating; energy class F (158 kWh/m² per year, declared 2019)"],
            ["Share of association (andelstal)", "1.9151 %, set by the board at the \"merger\" 2016/2017"]]
    A(table(rows[1:], [42 * mm, W - 42 * mm], header=False))
    A(P("What has been done", "h2"))
    A(P("The listing says the flat's share of the association was calculated \"in connection with the "
        "merger 2016/2017\", and that electrics were renewed in 2017 \"in the flat's newly built parts\". "
        "At 97 m², in an association where the %d sales on record in the material are %s–%s m², that "
        "reads as <b>two flats "
        "joined into one</b> — but no document says so outright. In 2017 the kitchen was extended, the "
        "floors were laid and a security door fitted. The "
        "bathroom was fully renovated in 2017 with quality documentation under the industry wet-room "
        "rules (BBV). A new cooker hood followed in 2021, and the two south-facing balconies came with "
        "the association's balcony project in 2024. Nothing in the listing points to work the buyer "
        "must do; the model's balcony term already credits the balconies."
        % (len(ASSOC_SALES), num(min(r["boa"] for r in ASSOC_SALES)), num(max(r["boa"] for r in ASSOC_SALES)))))
    A(P("What the association has done", "h2"))
    A(table([["Year", "Work", "Counts in the maintenance term as"],
             ["1991", "Pipe replacement (stambyte), electrical risers", "—"],
             ["2009", "Pipe renovation; new façades and entrance doors", "pipes 2009, façade 2009"],
             ["2018", "Drain flushing; stairwell surfaces", "— (flushing is not pipe renewal)"],
             ["2019", "Roof renovation, new roofing felt and roof safety", "roof 2019"],
             ["2024", "Balconies built", "—"],
             ["2025", "Gable repairs, playground, basement lighting", "— (running maintenance)"],
             ["2026", "Flushing and camera inspection of all drain stacks (planned)", "—"],
             ["?", "Windows: not dated in any source", "left unknown, not assumed new"]],
            [16 * mm, 88 * mm, W - 104 * mm]))
    A(Spacer(1, 3 * mm))
    A(P("Sources: the association's annual report 2025 and Notar's association page (checked against the "
        "association's website 26 August 2026). The two agree where they overlap.", "pS"))
    A(PageBreak())


def valuation_section(A):
    A(band("The price picture", 4))
    A(Spacer(1, 4 * mm))
    A(keybox([(mkr(LO), "J<sub>low</sub> (25th percentile)"), (mkr(MED), "Median"),
              (mkr(HI), "J<sub>high</sub> = bid ceiling"),
              (kr(HI / 97).replace(" SEK", ""), "Ceiling per m², SEK")]))
    A(Spacer(1, 4 * mm))
    head = ["Comparable", "Sold", "m²", "Built", "Price", "Restated"]
    rows = [head]
    for r in sorted(ROWS, key=lambda r: -r["just"]):
        rows.append([r["adress"], r["datum"], ("%.1f" % r["boa"]).replace(".0", ""),
                     str(r.get("byggar") or "–"), num(r["pris"]), num(r["just"])])
    A(table(rows, [52 * mm, 22 * mm, 13 * mm, 15 * mm, 28 * mm, W - 130 * mm], right=(2, 3, 4, 5)))
    A(Spacer(1, 2 * mm))
    A(P("Restated = the sale's price after all adjustments, including the association term, in SEK. "
        "Built = building year from the comparable's listing; a dash means it was not available and the "
        "era adjustment is skipped for that row rather than guessed.", "pS"))
    A(P("Sales in the same stairwell", "h2"))
    rows = [["Address", "Sold", "m²", "Rooms", "Floor", "Price", "Per m²", "Restated"]]
    for h in HOUSE:
        rows.append([h["adress"], h["datum"], num(h["boa"]), num(h["rum"] or 0),
                     num(h["vaning"]) if h.get("vaning") is not None else "–",
                     num(h["pris"]), num(h["pris"] / h["boa"]), num(h["just"])])
    A(table(rows, [34 * mm, 21 * mm, 11 * mm, 13 * mm, 12 * mm, 24 * mm, 20 * mm, W - 135 * mm],
            right=(2, 3, 4, 5, 6, 7)))
    A(Spacer(1, 2 * mm))
    A(P("Weighted %d times each in the range. The rest of the association — Sannadalsvägen 4–30 — has "
        "had %d further sales in the last six months, from %s to %s per m²; they are in the pool as "
        "ordinary comparables where their size qualifies."
        % (V.SAME_BUILDING_WEIGHT, len([r for r in ASSOC_RECENT if r["adress"] != "Sannadalsvägen 12"]),
           num(min(r["pris"] / r["boa"] for r in ASSOC_RECENT)),
           num(max(r["pris"] / r["boa"] for r in ASSOC_RECENT))), "pS"))
    A(P("What to keep in mind", "h2"))
    bullets(A, [
        "<b>The median rests on the stairwell.</b> The three sales in the same stairwell restate to "
        "%s–%s and count as %d of the %d values behind the range, so the median is one of them. The "
        "ceiling comes from the ordinary comparables above them. Both depend on scaling three smaller "
        "flats up by %d–%d m², at %s per m²."
        % (mkr(min(h["just"] for h in HOUSE)), mkr(max(h["just"] for h in HOUSE)),
           len(HOUSE) * V.SAME_BUILDING_WEIGHT, len(HOUSE) * V.SAME_BUILDING_WEIGHT + META["n"],
           round(97 - max(h["boa"] for h in HOUSE)), round(97 - min(h["boa"] for h in HOUSE)),
           kr(REG["k_boa"])),
        "<b>Building era.</b> %d of the comparables are from %d or later, and the model lifts them "
        "because newer buildings trade lower per m² in the reference material — the most extreme, "
        "%s (built %s), goes from %s to %s. The percentiles keep one such row from moving the range "
        "much, but the adjustment is estimated across Stockholm and not in Gröndal."
        % (len(NEWER), min(r["byggar"] for r in NEWER), TOP["adress"], TOP["byggar"],
           mkr(TOP["pris"]), mkr(TOP["just"])),
        "<b>Balcony.</b> The model values a balcony at %s, estimated across the reference material. "
        "%d of the %d comparables have no balcony in their listing and are lifted by that amount. "
        "Whether a balcony is worth that much in Gröndal has not been tested "
        "separately." % (kr(V.FITTINGS["balcony"]), NO_BALCONY, ENRICHED),
        "<b>Floor.</b> First floor carries a %s adjustment against floors two and up; the model has "
        "no premium for height." % pct(FLOOR1),
        "<b>Condition is not in the model</b>, in either direction: a renovated flat is compared with "
        "comparables whose condition is unknown. That is part of why the answer is a range.",
    ], "liS")
    A(PageBreak())


# The fact base keeps the association's key figures in Swedish, as facts.py
# does -- association.check() reads them there. The report prints them in
# English, value for value.
KEY_FIGURES_EN = [
    ("Interest-bearing debt per m² tenant-owned area", "2,292 SEK"),
    ("Loans in total", "10,839,010 SEK (2024: 16,000,000 SEK)"),
    ("Cash and bank", "2,590,633 SEK (2024: 8,154,955 SEK)"),
    ("Equity ratio (soliditet)", "91 %"),
    ("Savings per m² total area", "263 SEK (2024: 2,596 SEK; 2023: 974 SEK)"),
    ("Annual fee per m² tenant-owned area", "1,029 SEK"),
    ("Average interest rate on debt", "2.64 %"),
    ("Interest sensitivity", "2.23 %"),
    ("Result for the year", "−789,270 SEK (2024: +64,754 SEK)"),
    ("The flat's share (andelstal)", "1.9151 %"),
]
assert len(KEY_FIGURES_EN) == len(O.OBJECTS["key_figures"])


def association(A):
    A(band("The association's finances", 5))
    A(Spacer(1, 4 * mm))
    rows = [["Key figure (annual report 2025)", "Value"]] + [[a, b] for a, b in KEY_FIGURES_EN]
    A(table(rows, [80 * mm, W - 80 * mm]))
    A(Spacer(1, 3 * mm))
    A(P("<b>The association term for this flat is %s in the buyer's favour</b>: %s from the debt "
        "(%s per m² against the median %s) and %s from maintenance (the heavy items are recent, and "
        "only a small share of a full round — %d %% — falls due within the model's horizon). "
        "The annual report gives no net-debt figure, and the broker writes that the flat's share of "
        "net debt could not be calculated, so debt is counted gross; with the year-end cash of "
        "SEK 2.6m set off, it would have been about 1,740 SEK per m²."
        % (kr(-FA["kr"]), kr(-FA["d_skuld"]), num(FA["skuld_kvm"]), num(FA["referens"]),
           kr(-FA["d_underhall"]), round(100 * (FA["u_andel"] or 0)))))
    A(P("Reading the accounts", "h2"))
    bullets(A, [
        "<b>Low debt, falling.</b> Loans went from SEK 16.0m to 10.8m during 2025, including a "
        "SEK 2.15m repayment at the end of December. Interest sensitivity is 2.2 %: a one-point rise in "
        "rates would need a 2.2 % fee increase to cover. The board states it has no plans for new loans.",
        "<b>A loss year, explained.</b> The result for 2025 was −789 thousand SEK, and savings fell to "
        "263 SEK per m² from 2,596 the year before. The board attributes it to maintenance deferred "
        "during the balcony project (playground, basement lighting, gable repairs). It reads as a catch-up "
        "year rather than a trend, but cash fell from SEK 8.2m to 2.6m, and the buffer is now thin for a "
        "113-flat property.",
        "<b>All SEK 10.8m is reported as short-term debt.</b> Two loans had term dates in 2026 "
        "(19 January and 1 September); the third has none given, and the broker describes a mix of "
        "fixed and variable rates. At 2.6–2.9 % and this debt level it is a small exposure, but "
        "little of it is locked.",
        "<b>A new maintenance plan is being written in 2026.</b> The current one dates from 2018 and was "
        "updated 2025. The window status is unknown, and the 2026 camera inspection of the drains is "
        "what will show whether the 2009 pipe renovation has another decade in it.",
        "<b>Rental flats and premises</b> — 11 rented flats and 10 commercial units — bring in about "
        "SEK 1m a year. That is income, and a rented flat converted later is a potential source of "
        "capital.",
    ])
    A(PageBreak())


def risks(A):
    A(band("Risks and what to ask", 6))
    A(Spacer(1, 4 * mm))
    R = [
        ("The 2016/2017 merger", "Medium",
         "The flat appears to have been formed by joining two flats in 2016/2017, when the board set its "
         "share of the association. Such a change needs the board's approval, a building permit or "
         "notification where load-bearing walls or wet rooms are touched, and a change to the "
         "association's register of flats. If any of it is missing, the problem transfers to the buyer."),
        ("Pipe inspection 2026", "Medium",
         "The drain stacks were renewed in 1991 and renovated in 2009, and all of them are being "
         "flushed and filmed in 2026. If the film shows wear, relining or replacement lands within a "
         "few years, and the model counts pipes as done in 2009. A result that says otherwise would "
         "lower the price picture."),
        ("Thin cash buffer", "Low",
         "SEK 2.6m in the bank at year-end 2025 after a loss year and a large repayment. Low debt means "
         "the association can borrow if needed, and the fee has no announced increase."),
        ("Energy class F", "Low",
         "158 kWh/m² per year. Heating is in the fee, so it reaches the buyer as future fee increases "
         "rather than as a bill; the fee per m² for this flat is already below the association's average."),
        ("No lift", "Low",
         "Fine on the first floor; the model already prices the absence of a lift."),
        ("Bidding momentum", "Medium",
         "Sixty bids in 30 hours, mostly two bidders at a time trading steps of 10,000 SEK. At that pace the "
         "ceiling is reached in a handful of rounds. Decide the last bid before the evening, not during it."),
    ]
    rows = [["Risk", "Level", "What it means"]]
    for r, lvl, t in R:
        rows.append([P("<b>%s</b>" % r, "cell"),
                     P('<font color="%s"><b>%s</b></font>' % (LEVEL_COLOUR[lvl].hexval().replace("0x", "#"), lvl), "cell"),
                     P(t, "cell")])
    A(table(rows, [36 * mm, 16 * mm, W - 52 * mm]))
    A(P("Checklist before the next bid", "h2"))
    bullets(A, [
        "What the 2016/2017 \"merger\" was; if two flats were joined, the board's approval and any "
        "building permit, and confirmation that the "
        "association's register lists the flat as one unit with share 1.9151 %.",
        "Result of the 2026 drain inspection, or when it will be ready; whether relining is foreseen.",
        "The new maintenance plan (2026), or its draft: what it says about windows and pipes.",
        "Budget for 2027 and whether a fee change is being considered after the loss year.",
        "The flat's net share of the association's debt — the broker could not calculate it; the "
        "board can.",
        "The wet-room certificate (BBV) for the 2017 bathroom, which the listing says exists.",
    ])
    A(Spacer(1, 4 * mm))
    A(P("Reservations", "h2"))
    A(P("This is an analysis of a single property with a statistical model and public documents, "
        "not a formal valuation, a survey or financial advice. The price figures are estimates with an "
        "average error of about %.1f %% on the flats they have been tested against. The bid shown was "
        "read at %s on %s and will have moved. The association's figures are from its annual report "
        "for 2025; anything that has happened since is not in them. Sources: Notar's listing, Booli "
        "(listing 6257496 and %d final prices in Gröndal), and the association's annual report 2025, "
        "statutes and energy declaration."
        % (BACK["medelfel"], BID["tid"][11:], date_en(BID["tid"]), POOL_N), "pS"))


def main():
    story = []
    A = story.append
    cover(A)
    summary(A)
    method(A)
    the_flat(A)
    valuation_section(A)
    association(A)
    risks(A)
    doc.build(story)
    print("wrote %s" % OUT)
    print("J_low %s  median %s  J_high %s  n=%d  window %d  band %.2f  house %d"
          % (kr(LO), kr(MED), kr(HI), META["n"], WINDOW, BAND, len(HOUSE)))


if __name__ == "__main__":
    main()
