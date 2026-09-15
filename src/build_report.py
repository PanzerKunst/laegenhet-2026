# -*- coding: utf-8 -*-
"""
Bygger Analys-Claude.pdf.

Inkrementell körning:
  Varje objekt får en fingerprint (SHA-256 över annonsens hårddata). Fingerprints lagras i
  Resources/cache/objekt_fingerprints.json. Vid ny körning jämförs fingerprint mot cachen:
    - oförändrad  -> objektsavsnittet återanvänds oförändrat från faktabasen (ingen ny research)
    - ändrad/ny   -> objektet markeras som uppdaterat och bör analyseras om
  Avsnitt som spänner över flera objekt (jämförelser, rangordning, budstrategi) genereras alltid om.
"""
import os, sys, json, hashlib, datetime, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from data_objekt import OBJEKT  # noqa: E402

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, Image, KeepTogether, PageBreak,
                                HRFlowable, NextPageTemplate)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

OUT = os.path.join(ROOT, "Analys Lägenheter.pdf")
CACHE_DIR = os.path.join(HERE, "cache")
CACHE_FILE = os.path.join(CACHE_DIR, "objekt_fingerprints.json")
IMG_DIR = os.path.join(HERE, "images")

BUDGET = 12_000_000
KONTANT = 5_700_000
RANTA = 0.0375          # antagen nominell bolåneränta
SKATTEREDUKTION = 0.30  # ränteavdrag upp till 100 tkr räntekostnad/person

# ---------------------------------------------------------------- färger / stilar
MORK   = colors.HexColor("#1F3A2E")
ACCENT = colors.HexColor("#2E6B4F")
LJUS   = colors.HexColor("#EAF1ED")
LJUS2  = colors.HexColor("#F6F8F7")
GRA    = colors.HexColor("#5A6560")
LINJE  = colors.HexColor("#C9D6CF")
ROD    = colors.HexColor("#9B2C2C")
GUL    = colors.HexColor("#8A6D1F")

# Riskniva -> farg. Samma trappa som husanalysen, sa att de tva rapporterna
# gar att lasa mot varandra.
RISKCOL = {"Kritisk": ROD, "Hög": ROD, "Medel": GUL, "Låg": ACCENT}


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
    F, FB, FI = "Body", "Body-B", "Body-I"
else:
    F, FB, FI = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

if font("Head", ["seguisb.ttf", "segoeuib.ttf", "segoeuii.ttf"]):
    H, HB = "Head", "Head-B"
else:
    H, HB = FB, FB

SS = getSampleStyleSheet()
S = {}
S["titel"]    = ParagraphStyle("titel", fontName=HB, fontSize=30, leading=35, textColor=MORK)
S["undertit"] = ParagraphStyle("undertit", fontName=F, fontSize=13, leading=18, textColor=ACCENT)
S["h1"]       = ParagraphStyle("h1", fontName=HB, fontSize=17, leading=21, textColor=colors.white,
                               spaceBefore=0, spaceAfter=0)
S["h2"]       = ParagraphStyle("h2", fontName=HB, fontSize=12.5, leading=16, textColor=MORK,
                               spaceBefore=9, spaceAfter=4)
S["h3"]       = ParagraphStyle("h3", fontName=HB, fontSize=10, leading=13, textColor=ACCENT,
                               spaceBefore=7, spaceAfter=3)
S["p"]        = ParagraphStyle("p", fontName=F, fontSize=9.2, leading=13.4, textColor=colors.HexColor("#1B211E"),
                               alignment=TA_JUSTIFY, spaceAfter=5)
S["pS"]       = ParagraphStyle("pS", parent=S["p"], fontSize=8.4, leading=12)
S["li"]       = ParagraphStyle("li", parent=S["p"], leftIndent=9, bulletIndent=1, spaceAfter=3.5)
S["cell"]     = ParagraphStyle("cell", fontName=F, fontSize=8.2, leading=11)
S["cellB"]    = ParagraphStyle("cellB", fontName=FB, fontSize=8.2, leading=11)
S["cellH"]    = ParagraphStyle("cellH", fontName=HB, fontSize=8.2, leading=11, textColor=colors.white)
S["bild"]     = ParagraphStyle("bild", fontName=FI, fontSize=7.2, leading=9, textColor=GRA,
                               alignment=TA_CENTER)
S["fot"]      = ParagraphStyle("fot", fontName=F, fontSize=7.4, leading=10, textColor=GRA)
S["lead"]     = ParagraphStyle("lead", parent=S["p"], fontSize=10, leading=15, textColor=MORK)


def P(t, st="p"):
    return Paragraph(t, S[st])


def kr(v):
    if v is None:
        return "–"
    return "{:,.0f}".format(v).replace(",", "\u00a0") + " kr"


def num(v, dec=0):
    if v is None:
        return "–"
    s = ("{:,.%df}" % dec).format(v).replace(",", "\u00a0")
    return s.replace(".", ",")


def bullets(items, style="li", color=None):
    out = []
    for it in items:
        out.append(Paragraph("%s" % it, S[style], bulletText="\u2022"))
    return out


# ---------------------------------------------------------------- modellen
# Prisintervallet kommer fran varde_lgh och inte fran handskrivna tal i
# data_objekt. Det ar samma grepp som husanalysen anvander: modellen ar enda
# kallan till J, sa att siffrorna i texten och siffrorna i modellen inte kan
# glida isar. Preferenspaslaget for hogt lage laggs pa budtaket och aldrig pa J
# - se Task.md steg 6.
import varde_lgh as VL  # noqa: E402
import salda  # noqa: E402
import vakt  # noqa: E402
import metod_fp  # noqa: E402

_POOL = VL.las_pool()
# Annonssidornas egna uppgifter. Behovs redan i berika() for dagar pa marknaden.
_BOOLI = salda.alla([o["slug"] for o in OBJEKT])


def modell(o):
    """J_lag, median, J_hog, budtak och urvalets metadata for ett objekt."""
    rows, lo, med, hi, meta = VL.varde(o["slug"], _POOL)
    pct, motiv = VL.preferenspaslag(VL.OBJ[o["slug"]])
    return dict(jmf=rows, pris_lag=lo, pris_med=med, pris_hog=hi,
                pris_tak=hi * (1 + pct), pref=pct, pref_motiv=motiv,
                meta=meta, lage=VL.lage(VL.OBJ[o["slug"]]))


# ---------------------------------------------------------------- härledda tal
def berika(o):
    o = dict(o)
    o.update(modell(o))
    up = o.get("utgangspris")
    o["golvyta"] = o["boarea"] + (o["biarea"] or 0)
    o["kvm_pris"] = (up / o["boarea"]) if up else None
    o["kvm_pris_golv"] = (up / o["golvyta"]) if up else None
    o["avgift_kvm_ar"] = o["avgift"] * 12 / o["boarea"]
    o["mid"] = (o["pris_lag"] + o["pris_hog"]) / 2
    o["avvikelse"] = ((o["mid"] - up) / up * 100) if up else None
    lan = max(0, o["pris_hog"] - KONTANT)
    o["lan"] = lan
    o["belaningsgrad"] = lan / o["pris_hog"] * 100 if o["pris_hog"] else 0
    o["ranta_brutto"] = lan * RANTA / 12
    o["ranta_netto"] = o["ranta_brutto"] * (1 - SKATTEREDUKTION)
    if o["belaningsgrad"] > 70:
        amort_pct = 0.02
    elif o["belaningsgrad"] > 50:
        amort_pct = 0.01
    else:
        amort_pct = 0.0
    o["amort_pct"] = amort_pct
    o["amort"] = lan * amort_pct / 12
    f = _BOOLI.get(o["slug"]) or {}
    o["publicerad"] = f.get("publicerad")
    o["dagar_ute"] = ((datetime.date.today()
                       - datetime.date(*[int(x) for x in o["publicerad"].split("-")])).days
                      if o["publicerad"] else None)
    o["drift_eff"] = o["drift"] if o["drift"] is not None else 900
    o["manad"] = o["ranta_netto"] + o["amort"] + o["avgift"] + o["drift_eff"]
    o["inom_budget"] = o["pris_hog"] <= BUDGET
    return o


# ---------------------------------------------------------------- vakt
# Faktabasen fick tidigare bara handskrivna prisintervall, och nar modellen
# raknade om gled de tva isar utan att nagot gick sonder: rapporten tryckte
# "Rimligt slutpris 9,4-9,9 Mkr" i objektets avsnitt och modellens 11,3 Mkr i
# budstrategin, i samma dokument. Det ar inte ett fel man ser vid genomlasning,
# sa det far inte vara mojligt att gora.
#
# Kostnader i Mkr star kvar - renovering, stambyte, underhall. De konkurrerar
# inte med modellen. Det som forbjuds ar formuleringar som pastar nagot om vad
# bostaden ar vard eller vad ni far bjuda.
FORBJUDNA = ("rimligt slutpris", "takbud", "vårt tak", "vi landar på",
             "vi sätter det till", "vårt intervall ger")


def vakta(objekt):
    fel = []
    for o in objekt:
        texter = [("pris_motiv", o.get("pris_motiv") or ""),
                  ("renovering", o.get("renovering") or "")]
        texter += [("risk/%s" % r[0], " ".join(x for x in r if isinstance(x, str)))
                   for r in o.get("risker") or []]
        for falt, txt in texter:
            lag = txt.lower()
            for f in FORBJUDNA:
                if f in lag:
                    fel.append("%s %s: '%s'" % (o["slug"], falt, f))
    if fel:
        raise SystemExit(
            "Prisslutsatser i faktabasen – modellen ska vara enda källan till J "
            "och budtaket:" + "".join(chr(10) + "  " + f for f in fel))


vakta(OBJEKT)

OBJ = [berika(o) for o in OBJEKT]
OBJ_MARK = [o for o in OBJ if o["mark_ok"]]

# ---------------------------------------------------------------- metodens tal
# Allt som beskriver materialet hamtas ur metod_tal och skrivs inte som tal har.
# Skalet star i den modulens inledning: skattas de pa ett stalle kan de inte
# langre saga olika saker pa tva.
import metod_tal as M  # noqa: E402

_U = M.underlag()
# Annonssidornas hamtdatum, last ur filerna sjalva. Slutpriserna och annonserna
# hamtas vid olika tillfallen, och omslaget ska inte pasta att de ar samma sak.
_OBJ_DIR = os.path.join(HERE, "raw", "obj")
# ALDSTA filen och inte den nyaste. En max() later en enda omhamtad annons pasta
# farskhet for hela underlaget: just nu ar sexton av sjutton sidor hamtade den
# 13:e och en den 14:e, och max() hade tryckt den 14:e pa omslaget. Skillnaden ar
# i dag ett dygn, men mekanismen ar obegransad - hamta om en annons och omslaget
# pastar att alla sjutton ar farska. Aldsta filen ar det som faktiskt ar sant:
# allt har kontrollerats atminstone sa sent.
_ANNONSFILER = [os.path.join(_OBJ_DIR, f) for f in os.listdir(_OBJ_DIR) if f.endswith(".html")]
_ANNONSDATUM = min(
    (datetime.date.fromtimestamp(os.path.getmtime(p)) for p in _ANNONSFILER),
    default=_U["horisont"]).isoformat()
_R = M.regr()
_E = M.epok()
_V = M.vaning()
_T = M.utrustning()
_B = M.backtest()

_RAKNEORD = ("noll", "ett", "två", "tre", "fyra", "fem", "sex", "sju", "åtta",
             "nio", "tio", "elva", "tolv", "tretton", "fjorton", "femton",
             "sexton", "sjutton", "arton", "nitton", "tjugo")


def plus(v):
    """Belopp med utskrivet tecken - en utrustningsterm ska synas som ett pålägg."""
    return ("+" if v >= 0 else "−") + num(abs(round(v, -3)))


def ORD(n):
    """Rakneord i bokstaver dar svenskan vill ha det, siffror over tjugo."""
    return _RAKNEORD[n] if 0 <= n < len(_RAKNEORD) else str(n)


def _epok_mening():
    namn = {1900: "≤1899 betalar", 1930: "1900–29", 1960: "1930–59",
            1990: "1960–89", 9999: "1990+"}
    delar = []
    for g, _niva in _E["tabell"]:
        med = _E["median"].get(g)
        if not med:
            continue
        delar.append("%s %s%s" % (namn[g], num(round(med, -2)),
                                  " kr/kvm" if g == 1900 else ""))
    return ", ".join(delar[:-1]) + " och " + delar[-1]


def _vaning_mening():
    return ", ".join(num(round(_V["median"][p], -2))
                     for p in range(2, 7) if p in _V["median"])


def _utrustning_forbehall():
    """Vilken av de tre termerna som vilar pa minst kontrast, och hur liten den ar."""
    a = _T["svagast"]
    namn = {"elevator": "hiss", "balcony": "balkong", "fireplace": "öppen spis"}
    utan = _T["n"] - _T["finns"][a]
    return ("%s finns i %s av de %s raderna, så den termen identifieras ur bara %s "
            "motexempel och rör sig kraftigt mellan körningar. De två övriga har jämnare "
            "kontrast och är stabilare."
            % (namn[a], num(_T["finns"][a]), num(_T["n"]), num(utan)))


def _vidgade_mening():
    """Vilka objekt som behovde vidga urvalet, avlast ur modellens egen metadata."""
    rader = []
    for o in OBJ:
        m = o["meta"]
        flagg = []
        if m["vidgat_tid"]:
            flagg.append("fönster %d mån" % m["fonster"])
        if m["vidgat_band"]:
            flagg.append("band ±%d %%" % round(m["band"] * 100))
        if m["fallback"]:
            flagg.append("median ±5 %")
        if flagg:
            rader.append("%s (%s)" % (o["namn"], ", ".join(flagg)))
    if not rader:
        return "Inget objekt behövde vidga urvalet."
    if len(rader) == 1:
        return "Endast %s behövde vidgas — delmarknaden är för tunn för sex månader." % rader[0]
    return "Vidgat urval: %s." % "; ".join(rader)


DAGAR_ANMARKNING = 30       # liggtid vard att namna i lopande text


def _utan_pris():
    """Objekten utan publicerat utgangspris, med skalet dar annonsen ger ett."""
    return [o for o in RANK_OBJ if not o["utgangspris"]]


def _utan_pris_andel():
    u = _utan_pris()
    return "%s av %s" % (ORD(len(u)), ORD(len(RANK_OBJ)))


def _utan_pris_mening():
    u = _utan_pris()
    if not u:
        return "Samtliga objekt har ett publicerat utgångspris."
    # Liggtiden namns bara nar den sager nagot. En annons som legat ute i en vecka
    # utan pris ar vantad; en som legat i tre manader ar en upplysning.
    namn = []
    for o in u:
        if o["dagar_ute"] and o["dagar_ute"] >= DAGAR_ANMARKNING:
            namn.append("%s efter %s dagar på marknaden" % (o["namn"], num(o["dagar_ute"])))
        else:
            namn.append(o["namn"])
    lista = ", ".join(namn[:-1]) + (" och " if len(namn) > 1 else "") + namn[-1]
    return ("<b>%s objekt saknar utgångspris</b> helt: %s. För dem är kolumnerna för pris och "
            "kr/kvm tomma eftersom varken Booli eller byrån anger något. Avgiften däremot är "
            "publicerad på Booli och hämtad därifrån."
            % (ORD(len(u)).capitalize(), lista))


EPOK_MENING = _epok_mening()
VANING_MENING = _vaning_mening()
UTRUSTNING_FORBEHALL = _utrustning_forbehall()
VIDGADE_MENING = _vidgade_mening()

# Underlagets alder. Under en manad gar den inte att skilja fran bruset; over den
# ska den sta i rapporten, for da ar en vaxande del av varje J ren extrapolation
# over manader ingen observerat.
DATA_FARSK = _U["alder_man"] < VL.DATA_ALDER_FLAGG
DATUMRAD = "underlag per %s" % _U["nyast"]
OMSLAGSDATUM = ("Slutprisunderlag till och med %s, annonsuppgifter hämtade %s, "
                "rapporten byggd %s. Därtill årsredovisningar, energideklarationer "
                "och publika slutprisregister."
                % (_U["nyast"], _ANNONSDATUM, _U["varderingsdag"]))
if not DATA_FARSK:
    DATUMRAD += " — %d mån gammalt" % _U["alder_man"]
    OMSLAGSDATUM += (" <b>Underlaget är %d månader gammalt.</b> Vid 0,6 %% per månad är en "
                     "växande del av varje prisbild ren framskrivning över månader som inte "
                     "finns i materialet — hämta om innan siffrorna används skarpt."
                     % _U["alder_man"])


# ---------------------------------------------------------------- fingerprint / cache
# Prosan far resonera; talen kommer harifran. Meningen sager kr/kvm, som rutan
# under inte visar, och upprepar darfor inte det som redan star dar.
def slutsats(o):
    """Modellens egen avslutningsmening till objektets prisresonemang."""
    lo = o["pris_lag"] / o["boarea"]
    hi = o["pris_hog"] / o["boarea"]
    return ("<b>Modellen landar på %s–%s kr/kvm boarea, med %s som förväntat slutpris.</b>"
            % (num(round(lo, -2)), num(round(hi, -2)), kr(round(o["pris_med"], -4))))


def fyll(text, o):
    """Byter ut platshallare i handskriven text mot raknade varden.

    En mening som "efter 75 dagar pa marknaden" aldras en dag i taget och kan
    inte hallas aktuell for hand. Talet raknas darfor fram vid bygget, och
    faktabasen bar bara pastaendet.

    {j_golv} finns av ett nara beslaktat skal. Task.md steg 5 sager att modellen
    ar enda kallan till J, och prosan far darfor inte bara egna prisintervall -
    men for en bostad med stor biarea sager kvadratmeterpriset pa golvytan nagot
    som priset pa boarean inte gor. Skillnaden mellan att raknas fram har och att
    skrivas for hand ar att det forsta foljer med nar modellen skattas om. Den
    handskrivna varianten gjorde inte det: Kvarngatan 22 bar "vart intervall
    100 000-110 000 kr/kvm" pa raden ovanfor modellens egna 120 500-139 600.
    """
    if "{" not in (text or ""):
        return text
    golv = o.get("golvyta") or o["boarea"]
    return (text.replace("{dagar}", num(o["dagar_ute"]) if o["dagar_ute"] else "?")
                .replace("{publicerad}", o["publicerad"] or "?")
                .replace("{golvyta}", num(golv))
                .replace("{j_golv}", "%s–%s kr/kvm" % (num(round(o["pris_lag"] / golv, -2)),
                                                       num(round(o["pris_hog"] / golv, -2)))))


def _sha(d):
    return hashlib.sha256(
        json.dumps(d, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()


# Tre fingerprints per objekt, som i husanalysens cache.py. Den ena over var egen
# avskrift i data_objekt.py, den andra over vad annonssidan sjalv sager, den
# tredje over metoden - se metod_fp.py.
#
# Skalet ar ett fel den har rapporten redan bar: sju av sjutton objekt hade
# salts - Folkungagatan 118 for 9,58 Mkr, Johannesplan 1 for 13,82 Mkr - och
# avsnittet "Salda sedan underlaget samlades in" listade dem med slutpris, medan
# metodrutan i samma dokument rapporterade dem "oforandrad". Bada pastaendena var
# formellt sanna: avskriften hade inte andrats. Men en summa enbart over
# avskriften jamfor tva versioner av samma sida av muren och kan aldrig upptacka
# att kallan rort sig. Det ar precis den sorts motsagelse vakten ovan sager inte
# far vara mojlig att gora.
#
# Den tredje summan stanger samma sorts lucka at andra hallet: bada de forsta
# fragar om underlaget rort sig, ingen av dem om metoden gjort det. Se metod_fp.py
# for varfor det behovdes och vad summan tacker.
def fp_underlag(o):
    """Var egen avskrift. Analysen ingar inte - den ska inte trigga sig sjalv."""
    return _sha({k: o[k] for k in ("utgangspris", "boarea", "biarea", "rum", "avgift",
                                   "drift", "vaning", "byggar", "energi", "forening",
                                   "orgnr", "mark")})


def fp_kalla(f):
    """Kallans egna falt. None nar annonssidan inte ar hamtad eller tolkbar.

    sald, slutpris och borttagen ar poangen: de ar det enda i underlaget som vet
    om bostaden fortfarande gar att kopa, och de star inte i var avskrift.
    """
    if f is None:
        return None
    d = {k: f.get(k) for k in ("typ", "sald", "slutpris", "utgangspris", "borttagen",
                               "publicerad", "avgift", "drift", "byggar", "boarea",
                               "biarea", "rum", "vaning")}
    d["amenities"] = sorted(f.get("amenities") or [])
    return _sha(d)


def _fp_gammal(o):
    """Faltuppsattningen fore uppdelningen. Se husanalysens cache.py: finns bara
    for att overgangen ska bli arlig, och kan tas bort nar alla poster skrivits
    om en gang."""
    return fp_underlag(o)


def _norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return "".join(c for c in s if c.isalnum())


def identitet(o, f):
    """Pekar kallan pa den bostad vi tror? None om allt stammer.

    En fingerprint over fel sida ar samre an ingen alls: den rapporterar troget
    att ingenting har andrats hos nagon annans bostad.
    """
    if f is None:
        return None
    namn = (o.get("namn") or "").split(",")[0]
    a, b = _norm(namn), _norm(f.get("adress"))
    if a and b and (a.startswith(b) or b.startswith(a)):
        return None
    return "%s pekar på %s" % (namn, f.get("adress") or "okänd adress")


def las_cache():
    if os.path.exists(CACHE_FILE):
        try:
            return json.load(open(CACHE_FILE, encoding="utf-8"))
        except Exception:
            return {}
    return {}


def skriv_cache(d):
    os.makedirs(CACHE_DIR, exist_ok=True)
    json.dump(d, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


CACHE = las_cache()
FORST_KORNING = not os.path.exists(OUT)
# Utgangna objekt behaller sina poster. Faller ett objekt ur listan ska dess
# fingerprint bevaras med det ovriga underlaget - annars raknas det som nytt om
# det kommer tillbaka. Tidigare startade den har raden som ett tomt dict och
# tappade dem tyst.
NY_CACHE = dict(CACHE)
STATUS = {}
KALLAVVIK = []
_IDAG_ISO = datetime.date.today().isoformat()
_FP_METOD = metod_fp.summa()
for o in OBJ:
    s_ = o["slug"]
    f_ = _BOOLI.get(s_)
    fu, fk = fp_underlag(o), fp_kalla(f_)
    g_ = CACHE.get(s_)
    if g_ and "fp_underlag" not in g_ and "fingerprint" in g_:
        g_ = dict(g_, fp_underlag=(fu if g_["fingerprint"] == _fp_gammal(o) else None),
                  fp_kalla=None)
    if FORST_KORNING or not g_:
        STATUS[s_] = "ny"
        analyserad, metod = _IDAG_ISO, _FP_METOD
    elif g_.get("fp_underlag") != fu:
        STATUS[s_] = "uppdaterad"
        analyserad, metod = _IDAG_ISO, _FP_METOD
    elif fk is not None and g_.get("fp_kalla") is not None and g_.get("fp_kalla") != fk:
        # Kallan har rort sig men ingen har fort in det. Analysen star kvar tills
        # nagon last om sidan, sa analyserad-datumet ror sig inte.
        STATUS[s_] = "källan ändrad"
        analyserad, metod = g_.get("analyserad", _IDAG_ISO), g_.get("fp_metod")
    elif g_.get("fp_metod") != _FP_METOD:
        # Texten ar skriven mot en annan modell an den som nu raknar. Den gamla
        # summan skrivs tillbaka och inte den nya: flaggan ska sta kvar tills
        # nagon last om texten och kvitterat, inte slackas av att rapporten
        # byggts en gang till. Saknas faltet helt - en post skriven innan den har
        # summan fanns - ar svaret okand metod, vilket ar samma sak som en annan:
        # vi vet inte vad texten skrevs mot.
        STATUS[s_] = "metoden ändrad"
        analyserad, metod = g_.get("analyserad", _IDAG_ISO), g_.get("fp_metod")
    else:
        STATUS[s_] = "oförändrad"
        analyserad, metod = g_.get("analyserad", _IDAG_ISO), _FP_METOD
    if f_ is None:
        KALLAVVIK.append("%s: ingen tolkbar annonssida i raw/obj/" % s_)
    else:
        _fel = identitet(o, f_)
        if _fel:
            KALLAVVIK.append("%s: %s" % (s_, _fel))
    NY_CACHE[s_] = {"fp_underlag": fu, "fp_kalla": fk, "fp_metod": metod,
                    "analyserad": analyserad}

# Underlagskontroll fore bygget - se vakt.py.
_HAMTDATUM = datetime.date(*[int(x) for x in _ANNONSDATUM.split("-")])
FORBIGA_VAKT = "--forbiga-vakt" in sys.argv
VAKT_STOPP, VAKT_VARNING = vakt.kontrollera(
    KALLAVVIK, _HAMTDATUM, datetime.date.today(),
    salda=[o["namn"] for o in OBJ if (_BOOLI.get(o["slug"]) or {}).get("sald")])
if vakt.rapportera(VAKT_STOPP, VAKT_VARNING, FORBIGA_VAKT):
    sys.exit(1)
VAKT_FORBIGANGEN = bool(VAKT_STOPP) and FORBIGA_VAKT


# ---------------------------------------------------------------- sidmallar
PW, PH = A4
M = 17 * mm


def _bakgrund(c, d):
    c.saveState()
    c.setFillColor(colors.HexColor("#FFFFFF"))
    c.rect(0, 0, PW, PH, stroke=0, fill=1)
    c.restoreState()


def _sidfot(c, d):
    c.saveState()
    c.setStrokeColor(LINJE)
    c.setLineWidth(0.5)
    c.line(M, 13 * mm, PW - M, 13 * mm)
    c.setFont(F, 7.4)
    c.setFillColor(GRA)
    c.drawString(M, 9 * mm, "Lägenhetsanalys Stockholm 2026   |   " + DATUMRAD)
    c.drawRightString(PW - M, 9 * mm, "Sida %d" % c.getPageNumber())
    c.restoreState()


def sida_normal(c, d):
    _bakgrund(c, d)
    _sidfot(c, d)


def sida_omslag(c, d):
    c.saveState()
    c.setFillColor(MORK)
    c.rect(0, PH - 118 * mm, PW, 118 * mm, stroke=0, fill=1)
    c.setFillColor(ACCENT)
    c.rect(0, PH - 122 * mm, PW, 4 * mm, stroke=0, fill=1)
    c.restoreState()
    _sidfot(c, d)


frame_full = Frame(M, 18 * mm, PW - 2 * M, PH - 18 * mm - 16 * mm, id="full",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
frame_omslag = Frame(M, 18 * mm, PW - 2 * M, PH - 18 * mm - 16 * mm, id="oms",
                     leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

doc = BaseDocTemplate(OUT, pagesize=A4,
                      leftMargin=M, rightMargin=M, topMargin=16 * mm, bottomMargin=18 * mm,
                      title="Analys Lägenheter – Stockholm 2026",
                      author="Claude (Opus 5)",
                      subject="Risk- och prisanalys av %d bostadsrätter" % len(OBJ))
doc.addPageTemplates([
    PageTemplate(id="omslag", frames=[frame_omslag], onPage=sida_omslag),
    PageTemplate(id="normal", frames=[frame_full], onPage=sida_normal),
])

W = PW - 2 * M


# ---------------------------------------------------------------- byggblock
def bandrubrik(txt, nummer=None):
    inner = txt if nummer is None else "%s\u00a0\u00a0\u00a0%s" % (nummer, txt)
    t = Table([[Paragraph(inner, S["h1"])]], colWidths=[W], rowHeights=[11.5 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), MORK),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 3, ACCENT),
    ]))
    return t


def tabell(rader, bredder, huvud=True, zebra=True, align=None, fontsize=8.2):
    st_cell = ParagraphStyle("cell%s" % fontsize, parent=S["cell"],
                             fontSize=fontsize, leading=fontsize * 1.34)
    st_head = ParagraphStyle("cellH%s" % fontsize, parent=S["cellH"],
                             fontSize=fontsize, leading=fontsize * 1.34)
    data = []
    for i, r in enumerate(rader):
        rad = []
        for c in r:
            if isinstance(c, Paragraph) or isinstance(c, Table):
                rad.append(c)
            else:
                rad.append(Paragraph(str(c), st_head if (huvud and i == 0) else st_cell))
        data.append(rad)
    t = Table(data, colWidths=bredder, repeatRows=1 if huvud else 0)
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINJE),
        ("BOX", (0, 0), (-1, -1), 0.6, LINJE),
    ]
    if huvud:
        cmds += [("BACKGROUND", (0, 0), (-1, 0), ACCENT),
                 ("LINEBELOW", (0, 0), (-1, 0), 0.8, MORK)]
    if zebra:
        start = 1 if huvud else 0
        for i in range(start, len(data)):
            if (i - start) % 2 == 1:
                cmds.append(("BACKGROUND", (0, i), (-1, i), LJUS2))
    if align:
        for col, a in align.items():
            cmds.append(("ALIGN", (col, 0), (col, -1), a))
    t.setStyle(TableStyle(cmds))
    return t


def faktaruta(titel, rader, bredd=None, farg=LJUS):
    bredd = bredd or W
    inner = [[Paragraph(titel, S["h3"])]]
    for r in rader:
        inner.append([Paragraph(r, S["pS"])])
    t = Table(inner, colWidths=[bredd])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), farg),
        ("BOX", (0, 0), (-1, -1), 0.6, LINJE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def bildrad(slug, bildtexter):
    filer = [os.path.join(IMG_DIR, slug, "sel%d.jpg" % i) for i in (1, 2, 3)]
    filer = [f for f in filer if os.path.exists(f)]
    if not filer:
        return Spacer(1, 1)
    from PIL import Image as PILImage
    bw = (W - 2 * 3 * mm) / 3.0
    bh = bw * 2.0 / 3.0
    celler, texter = [], []
    for i, f in enumerate(filer):
        beskuren = f.replace(".jpg", "_c.jpg")
        if not os.path.exists(beskuren):
            im = PILImage.open(f).convert("RGB")
            iw, ih = im.size
            mal = 3.0 / 2.0
            if iw / ih > mal:
                nw = int(ih * mal)
                im = im.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
            else:
                nh = int(iw / mal)
                topp = int((ih - nh) * 0.42)
                im = im.crop((0, topp, iw, topp + nh))
            im.thumbnail((1200, 800))
            im.save(beskuren, quality=88)
        celler.append(Image(beskuren, width=bw, height=bh))
        texter.append(Paragraph(bildtexter[i] if i < len(bildtexter) else "", S["bild"]))
    t = Table([celler, texter], colWidths=[bw] * len(filer))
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


BILDTEXT = {
 "folkungagatan118": ["Vardagsrum med utg\u00e5ng mot balkong", "Grönskan längs Folkungagatan",
                      "Bokningsbar takterrass"],
 "mjolnarvagen26": ["Vardagsrum och matplats under snedtak", "Utsikt över Saltsjön",
                    "Djurgården i blickfånget"],
 "atlasgatan11": ["Vardagsrum i genomgångslägenheten", "Söderbalkong mot grönskande gård",
                  "Fungerande öppen spis"],
 "robertalmstromsgatan10": ["Vardagsrum i vindsvåningen", "Platsbyggt kök i carraramarmor",
                            "Utsikt över Birkastans takåsar"],
 "katarinabangata33": ["Öppen social yta på entréplan", "Utsikt från takterrassen",
                       "Privat takterrass"],
 "johannesplan1": ["Matplats med 3,5 m takhöjd", "Söderbalkong över Stockholms tak",
                   "Vardagsrum med stuckatur"],
 "bastugatan55": ["Kök med köksö och synliga takbjälkar", "Vardagsrum med braskamin",
                  "Utsikt över Riddarfjärden"],
 "kvarngatan22": ["Vardagsrum med öppen spis under synliga takbjälkar",
                  "Takterrassen i trädkronehöjd", "Utsikt över Södermalms takåsar och grönska"],
 "frejgatan37": ["Vardagsrum med eldstad och ca 5 m takhöjd",
                 "Balkong i sydvästläge mot Vanadislunden", "Övre vindsplanet med takfönster"],
 "nybrogatan73a": ["Sällskapsrum med stuckatur, kakelugn och köksö", "Balkongen i soligt gårdsläge",
                   "Grönskan på innergården sedd från balkongen"],
 "heleneborgsgatan38": ["Utsikt från balkongen över Riddarfjärden och Stadshuset",
                        "Hörnrummet med fönster åt två väderstreck", "Fiskbensparkett och balkongdörr"],
 "tulegatan25": ["Matplats och vardagsrum under takstolarna",
                 "Terrassen i sydvästläge över Vasastans tak",
                 "Föreningens innergård med pergola"],
 "bellmansgatan15": ["Balkongen mot grönskan och Maria Magdalena kyrka",
                     "Vardagsrum och matplats i öppen planlösning",
                     "Sovrummets balkong över Van der Nootska och takåsarna"],
 "hantverkargatan81": ["Vardagsrummets burspråk mot Hantverkargatan",
                       "Köket med dörr ut till söderbalkongen",
                       "Balkongen mot den slutna innergården"],
 "torstenssonsgatan8": ["Matsalen med kakelugn och stuckatur",
                        "Vardagsrummet med det rundbågade fönstret",
                        "Innergården med trädet, dit bygglovet för uteplats går"],
 "pipersvag165": ["Entréplanets öppna planlösning med 2,90 m takhöjd",
                  "Balkongen ut mot föreningens trädgård",
                  "Övervåningen under snedtak med takfönster"],
 "disponentgatan6": ["Utsikten från balkongen över Mälaren och takåsarna",
                     "Huset från gatan, med ICA Essingen i bottenplanet",
                     "Strandpromenaden och badbryggorna hundra meter bort"],
}

# Rangordningen i sin helhet, i den ordning objekten bedomts. Sju av dem gick ur
# marknaden mellan den 2 och 9 september - efter att underlaget samlades in - och
# lyfts darfor ur den aktiva listan till ett eget avsnitt. Deras data behalls:
# de ar numera slutpriser i precis de kvarter vi jamfor mot, och de ar det enda
# facit vi har pa hur val bedomningarna traffar.
RANG_ALLA = ["folkungagatan118", "disponentgatan6", "heleneborgsgatan38", "bellmansgatan15",
             "robertalmstromsgatan10",
             "kvarngatan22", "pipersvag165", "atlasgatan11", "nybrogatan73a", "johannesplan1",
             "hantverkargatan81", "mjolnarvagen26", "tulegatan25", "torstenssonsgatan8",
             "bastugatan55", "frejgatan37", "katarinabangata33"]
SALD = [s_ for s_ in RANG_ALLA if VL.OBJ[s_]["sald"]]
RANK = [s_ for s_ in RANG_ALLA if not VL.OBJ[s_]["sald"]]


# ---------------------------------------------------------------- facit i tal
# Backtestet stod tidigare i rapporten pa tre stallen och med tre olika tal: 9,3 %
# raknat utan bostadens egen affar i poolen, 8 % raknat med den kvar, och 9 %
# skrivet for hand pa tva stallen. De tva forsta bar samma mening - "modellens
# median ligger i snitt X % fran det som faktiskt betalades" - sa lasaren kunde
# inte se att de matte olika saker, och de tva sista aldrades tyst. Talen kommer
# nu fran metod_tal.backtest() och ingen annanstans ifran.
_MANADER = ("januari", "februari", "mars", "april", "maj", "juni", "juli",
            "augusti", "september", "oktober", "november", "december")


def _datum_text(iso):
    """2026-09-02 -> 'den 2 september 2026'."""
    y, m, d = [int(x) for x in iso.split("-")]
    return "den %d %s %d" % (d, _MANADER[m - 1], y)


def _sald_period():
    """Nar de salda gick ur marknaden. En dag, ett spann eller ingenting alls."""
    datum = sorted(f["borttagen"] for f in (salda.fakta(s_) for s_ in SALD)
                   if f and f["borttagen"])
    if not datum:
        return "sedan underlaget till den förra versionen samlades in"
    if datum[0] == datum[-1]:
        return _datum_text(datum[0])
    a, b = datum[0].split("-"), datum[-1].split("-")
    if a[:2] == b[:2]:      # samma manad: skriv den bara en gang
        return "mellan den %d och den %s" % (int(a[2]), _datum_text(datum[-1])[4:])
    return "mellan %s och %s" % (_datum_text(datum[0]), _datum_text(datum[-1]))


def _backtest_mening():
    fel = [v["fel"] for v in _B["per"].values()]
    bada_hallen = any(f > 0 for f in fel) and any(f < 0 for f in fel)
    return ("Modellens median ligger i snitt %s %% från det som faktiskt betalades%s."
            % (num(_B["medelfel"], 1),
               ", och felen går åt båda håll" if bada_hallen else ""))


def _over_utgang():
    """(namn, procent over utgangspriset) for de salda som gick over utgang."""
    ut = []
    for s_ in SALD:
        f = VL.OBJ[s_]
        up, sp = f.get("utgangspris"), f.get("slutpris")
        if up and sp and sp > up:
            ut.append((VL.OBJ[s_]["namn"], (sp - up) / up * 100))
    return sorted(ut, key=lambda r: r[1])


def _over_utgang_mening():
    ut = _over_utgang()
    if not ut:
        return "Inget av de sålda objekten gick över utgångspriset."
    return ("Att %s av %s gick över utgångspriset med %s–%s %% är i sig en upplysning inför "
            "de bostäder som är kvar."
            % (ORD(len(ut)), ORD(len(SALD)), num(ut[0][1], 0), num(ut[-1][1], 0)))


def _ytterfall_mening():
    """Objektet som gick langst over utgangspriset, med modellens eget fel.

    Avvikelsen mot modellen raknas mot MEDIANEN och inte mot slutpriset: pastaendet
    ar hur mycket affaren gick over vad modellen trodde, och da ar det modellens
    tal som ar namnaren. Felkolumnen i tabellen bredvid matar at andra hallet - hur
    langt modellen lag fran facit - och de tva ar darfor inte samma procent.
    """
    ut = _over_utgang()
    if not ut:
        return "ingen av affärerna avvek påtagligt från utgångspriset"
    namn, pct = ut[-1]
    slug = next(s_ for s_ in SALD if VL.OBJ[s_]["namn"] == namn)
    b = _B["per"][slug]
    mot_modell = (b["slutpris"] - b["median"]) / b["median"] * 100
    return ("<b>%s</b> gick %s %% över utgångspriset och %s %% %s vad modellen trodde"
            % (namn, num(pct, 0), num(abs(mot_modell), 0),
               "över" if mot_modell >= 0 else "under"))


SALD_PERIOD = _sald_period()
BACKTEST_MENING = _backtest_mening()
OVER_UTGANG_MENING = _over_utgang_mening()
YTTERFALL_MENING = _ytterfall_mening()
RANK_MOTIV = {
 "folkungagatan118": "Bäst helhet. Riktiga tre rum, grönast utblick och högt, fritt ljus från "
                     "översta våningens hörnläge med stora spröjsade fönsterpartier. Urvalets tredje lägsta "
                     "avgift per kvadratmeter och en förening som äger marken med bara 1 294 kr/kvm i skuld. Energiklass F "
                     "och lokalberoendet är de enda verkliga invändningarna.",
 "heleneborgsgatan38": "Den enda kvarvarande bostaden som är bäst i urvalet på båda era "
                       "miljökriterier och på föreningens ekonomi samtidigt. Riddarfjärden och "
                       "Stadshuset åt ett håll, Långholmens skog åt det andra, våning 4 av 5 i hörnläge "
                       "med fönster åt två väderstreck, 85 kvm riktiga tre rum och 2,8 m takhöjd. "
                       "Föreningen är helt skuldfri, äger marken och har en soliditet på 97 % som "
                       "faktiskt är uppbackad av substans och inte av en uppskrivningsfond. Hamnar "
                       "ändå på andra plats av två skäl: priset förbrukar hela er ram på 12,0 Mkr och "
                       "lämnar inget till badrummet från 1991, och huvudutblicken vetter mot norr, "
                       "vilket ger mycket dagsljus men lite direkt sol.",
 "bellmansgatan15": "Klarar båda era miljökriterier utan att förbruka ramen – en av två som gör det. Två balkonger åt skilda håll ger två "
                    "utblickar: lummig grönska med Maria Magdalena kyrka åt ett håll, Van der Nootska "
                    "palatset och Södermalms takåsar åt det andra. Näst översta våningen med hiss i ett "
                    "kulturmärkt Birger Ljungar-hus, fönster åt mer än ett väderstreck, kök och badrum "
                    "gjorda 2013 och en förening som äger marken med 6,61 Mkr i lån, urvalets lägsta "
                    "räntekänslighet bland de belånade (2,59 %) och 97,3 % av intäkterna från "
                    "årsavgifter. Priset landar kring 9,2–9,9 Mkr och lämnar cirka 2 Mkr av ramen kvar. "
                    "Två saker håller tillbaka den från andraplatsen: stammarna har aldrig bytts i ett "
                    "hus från 1929, och bostaden ger i dag bara ett sovrum – trean finns som ritning, "
                    "inte som vägg.",
 "disponentgatan6": "Uppflyttad från fjärde till andra plats sedan årsredovisningen för 2025 kom "
                    "in. Bostaden var redan stark: den enda i urvalet som kombinerar vindsvåning "
                    "högst upp med hiss, fönster åt två väderstreck, en balkong rakt ut mot vattnet "
                    "och riktiga tre rum – utan att kräva en enda renovering. Utblicken förenar "
                    "Mälaren, trädkronor och takåsar, och strandpromenaden med badbryggorna ligger "
                    "hundra meter bort. Det som höll den tillbaka var att föreningen inte gick att "
                    "granska. Nu går den det, och den visar sig vara en av urvalets starkaste: "
                    "<b>sparande 626 kr/kvm – högst av alla sjutton</b> och stigande fyra år i rad, "
                    "resultat +1,03 Mkr, soliditet 83,7 % utan uppskrivningsfond, 1,0 Mkr amorterat "
                    "per år av egen kraft, skulden nedbetald från 6 490 till 4 710 kr/kvm sedan "
                    "2022, ren revisionsberättelse och friköpt mark. Stambytet visade sig vara "
                    "gjort – samtliga V/A-stammar och elledningar byttes vid ombyggnaden 1986 – och "
                    "styrelsen anger att inga större renoveringar planeras 2026. Den höga avgiften "
                    "visade sig vara förklaringen till, inte trots, allt detta. Kvar som "
                    "invändningar: avgiften i sig, som är urvalets fjärde högsta och inte går att "
                    "förhandla bort, och att hela lånestocken om 9,0 Mkr villkorsändras i januari "
                    "2026 från en snittränta på 1,72 %.",
 "atlasgatan11": "Tryggast av de belånade föreningarna – 1,675 Mkr i totala lån, 2,48 % räntekänslighet "
                 "och 91 % av "
                 "intäkterna från årsavgifter, och kan byggas om till tre rum. Faller till sjunde plats på "
                 "ljuset: våning 2 av 5 mot en sluten gård är urvalets svagaste ljusläge och det kan inte "
                 "renoveras bort.",
 "robertalmstromsgatan10": "Urvalets ljusaste bostad: panoramafönster, takkupor åt flera håll och en "
                           "sydvästterrass med sol från morgon till kväll. Därtill bäst skick, låg avgift, "
                           "hiss ända upp och stark förening. Dras ned av takutsikt utan grönska, 54 kvm "
                           "boarea och den generella risken i en nyinredd vindsvåning.",
 "nybrogatan73a": "Urvalets lägsta boendekostnad: noll kronor i lån, 0 % räntekänslighet, "
                  "1,55 Mkr i kassa och en avgift på 1 449 kr, vilket motsvarar 285 kr/kvm och år – urvalets "
                  "lägsta, 24 % under näst lägsta nivå. Kök och badrum är renoverade 2025 respektive 2026, "
                  "sekelskiftesstommen är intakt och det finns balkong och hiss. Faller till åttonde plats "
                  "på exakt det ni sagt väger tyngst: våning 1 med samtliga fönster åt ett enda "
                  "väderstreck mot gård. Lägg därtill 61 kvm som föreningens register kallar två rum och "
                  "kök, ett stambyte från 1997 som ännu inte är planerat, och att det formellt är en "
                  "bostadsförening och inte en bostadsrättsförening.",
 "johannesplan1": "Vackrast interiör, 3,5 m takhöjd och två högresta fönster mot söder – bra ljus "
                  "utan att ligga högst upp. Föreningen har amorterat 9 Mkr på ett år. Men bara två rum, "
                  "pågående radonsanering, 59 % av intäkterna från lokaler, urvalets näst högsta avgift "
                  "och den minst gröna adressen i urvalet.",
 "tulegatan25": "Urvalets ljusaste kvarvarande bostad, och den enda med en egen "
                "terrass i sydvästläge: vindsvåning 4 av 4 med hiss ända upp, fönster åt två "
                "väderstreck, takfönster och fungerande öppen spis. Bostaden i sig behöver "
                "ingenting. Den faller på tre saker som inte går att bygga bort. Utblicken är "
                "Vasastans tak – grönskan finns på den fina innergården, men den syns inte från "
                "våning 4. Föreningen har urvalets högsta skuld per kvadratmeter (8 421 kr) och "
                "urvalets högsta avgift per kvadratmeter, och hela lånestocken på 15,9 Mkr sätts om "
                "under 2026 samtidigt som fasaden mot gatan ska handlas upp. Och 63 kvm ger ett "
                "enda sovrum utan möjlighet till ombyggnad.",
 "mjolnarvagen26": "Överlägsen utsikt och ljusinsläpp i toppskiktet, men fel pris. Utgångspriset ligger "
                   "15–20 % över vad Kvarnholmen "
                   "betalar, föreningen har sju medlemmar, 227 tkr i kassa och högst skuld per kvm bland "
                   "de föreningar som äger marken.",
 "bastugatan55": "Spektakulär bostad – fönster i tre väderstreck, urvalets bästa ljus – men svag "
                 "förening. Negativt eget kapital, 4,15 % snittränta, urvalets "
                 "högsta avgift, återkommande vattenskador på takterrasser och en stambytesförstudie som "
                 "startar 2026. Budet har redan nått vårt tak.",
 "kvarngatan22": "En av de starkaste kombinationerna av era två miljökriterier: vindsvåning "
                 "med kupfönster åt flera håll, två balkonger och en takterrass där trädkronorna når upp "
                 "i räckeshöjd. Föreningen äger marken, har 1 775 kr/kvm i skuld och hämtar 99,1 % av "
                 "intäkterna från medlemmarna – ingen lokalexponering alls. Hålls tillbaka av att hiss "
                 "saknas, att 91 kvm bara ger två rum och att uppvärmningen är direktverkande el i ett "
                 "hus från 1840. Inget utgångspris är publicerat.",
 "frejgatan37": "Störst yta i urvalet och 5 meter i takhöjd, men faller på två punkter: fastigheten är "
                "upplåten med tomträtt med omförhandling 2028, och samtliga fönster vetter åt ett enda "
                "väderstreck. Budgivningen står redan på 11,54 Mkr, vilket lämnar under 0,5 Mkr av er "
                "ram till den renovering som annonsen själv efterlyser.",
 "pipersvag165": "Nykomlingen som scorar högst av alla på era två miljökriterier och lämnar störst "
                 "marginal mot ramen – och som samtidigt har urvalets tunnaste underlag. 112 + 12 kvm "
                 "över två plan med 2,90 m takhöjd, snedtak och takfönster på övervåningen, och en "
                 "balkong rakt ut i föreningens egen trädgård med fruktträd, med Brunnsviken, "
                 "Bergianska och Nationalstadsparken runt knuten. Bostaden är genomrenoverad "
                 "2017–2018 och behöver ingenting. Föreningen äger marken. Placeringen är villkorad: "
                 "objektet ligger som 'på förhand' utan pris, utan avgift och utan publicerad "
                 "årsredovisning, marknaden i Bergshamra är tunn, och energiklass E med "
                 "tvåglasfönster pekar mot ett fönsterprojekt som ingen har budgeterat.",
 "hantverkargatan81": "Nykomlingen med den näst starkaste föreningen i hela urvalet – 1 356 kr/kvm i "
                      "skuld, 71 % soliditet, 2,43 % ränta, positivt resultat – och en avgift på "
                      "2 637 kr för 84 kvm riktiga tre rum med söderbalkong, kakelugn och burspråk. "
                      "På meriter hör den hemma i topp fem. Den hamnar på tionde plats av en enda "
                      "anledning: utgångspriset är 12,0 Mkr, alltså exakt er ram, och det är satt på "
                      "marknadsnivå och inte som lockpris. Rimligt slutpris är 12,3–13,0 Mkr. Lägg "
                      "därtill att balkongen vetter mot en sluten gård utan grönska och att bostaden "
                      "inte ligger högst upp.",
 "torstenssonsgatan8": "Nykomlingen med urvalets mest intakta 1800-talsinteriör, en förening vars "
                       "nettoskuld i praktiken är noll (26,4 Mkr i lån mot 25,9 Mkr i kassa) och ett "
                       "utgångspris 20–35 % under vad kvarteret betalar. Faller ändå långt ned på "
                       "exakt det ni sagt väger tyngst: bostaden ligger i gatuplan – den var områdets "
                       "mjölkbutik – och varken annonsen eller Booli anger något våningsplan alls. "
                       "Därtill urvalets näst högsta avgift, urvalets högsta räntekänslighet (16,2 %), "
                       "en förening som är ett år gammal mitt i ett tvåårigt ombyggnadsprogram, och "
                       "en potential som kostar 0,8–1,5 Mkr att förverkliga.",
 "katarinabangata33": "Utgår på formell grund: fastigheten är upplåten med tomträtt och avgäldsperioden "
                      "löper ut 2028. Dessutom högst kr/kvm i urvalet, tre olika areauppgifter i underlaget "
                      "och ett rum helt utan fönster som räknas som boyta – raka motsatsen till ert ljuskrav.",
}
BY_SLUG = {o["slug"]: o for o in OBJ}
RANK_OBJ = [BY_SLUG[s_] for s_ in RANK]


def _ram_mening():
    """Vilka objekt vars budtak gar over ramen - raknat, inte skrivet.

    Budtaket ar J_hog plus preferenspaslaget aven nar det passerar ramen (Task.md):
    det sager vad bostaden kraver, inte vad ni har rad med. Vilka som passerar
    andras med varje omskattning och ska darfor inte sta som en handskriven lista.
    """
    over = [o for o in RANK_OBJ if o["pris_tak"] > BUDGET]
    if not over:
        return ("Ramen på %s Mkr binder inte i något fall – samtliga budtak ligger inom den."
                % num(BUDGET / 1e6, 1))
    namn = ["<b>%s</b> (%s Mkr)" % (o["namn"], num(o["pris_tak"] / 1e6, 1)) for o in over]
    lista = ", ".join(namn[:-1]) + (" och " if len(namn) > 1 else "") + namn[-1]
    return ("Ramen på %s Mkr binder i %s fall: %s. För övriga %s kan hela ramen användas till "
            "budet. Budtaken är satta till J_hög plus preferenspåslaget även där de passerar "
            "ramen — de säger vad bostaden kräver, inte vad ni har råd med."
            % (num(BUDGET / 1e6, 1), ORD(len(over)), lista, ORD(len(RANK_OBJ) - len(over))))


RAM_MENING = _ram_mening()
UTAN_PRIS_ANDEL = _utan_pris_andel()
UTAN_PRIS_MENING = _utan_pris_mening()
# Jamforelseavsnitten galler de bostader som gar att kopa. De salda har ett eget
# avsnitt; deras data ar kvar och de ingar fortfarande i kallforteckningen och i
# jamforelseunderlaget for de ovriga.
OBJ_AKTIV = [BY_SLUG[s_] for s_ in RANK]

# Avsnittsnumrering. Maste sta fore avsnitt 1, som hanvisar till avsnittet
# med de salda objekten.
OBJ_START = 6
AVSNITTSNR = {s_: OBJ_START + i for i, s_ in enumerate(RANK)}
NR_SALD = OBJ_START + len(RANK)
NR_REK = NR_SALD + 1
NR_CHECK = NR_REK + 1
NR_KALLOR = NR_REK + 2


# ================================================================ DOKUMENT
story = []
A = story.append

# ---- omslag
A(Spacer(1, 12 * mm))
A(Paragraph("Lägenhetsanalys", ParagraphStyle("t1", parent=S["titel"], textColor=colors.white)))
A(Paragraph("Stockholm 2026", ParagraphStyle("t2", parent=S["titel"], textColor=ACCENT)))
A(Spacer(1, 7 * mm))
A(Paragraph("Sjutton bostadsrätter granskade: risker, föreningsekonomi och rimligt pris",
            ParagraphStyle("t3", parent=S["undertit"], textColor=colors.HexColor("#BFD8CB"), fontSize=12.5)))
A(Spacer(1, 4 * mm))
_VAKT_OMSLAG = ""
if VAKT_VARNING:
    _VAKT_OMSLAG += " " + ". ".join(v[0].upper() + v[1:] for v in VAKT_VARNING) + "."
if VAKT_FORBIGANGEN:
    _VAKT_OMSLAG += (" <b>Rapporten är byggd trots att underlagskontrollen sa ifrån:</b> "
                     + "; ".join(VAKT_STOPP) + ". Bygget kördes med --forbiga-vakt, alltså "
                     "som ett medvetet undantag. Åtgärda innan siffrorna används skarpt.")
A(Paragraph(OMSLAGSDATUM + _VAKT_OMSLAG,
            ParagraphStyle("t4", parent=S["pS"], textColor=colors.HexColor("#9FBAAB"),
                           fontSize=9)))
A(Spacer(1, 42 * mm))

_oms = [["Objekt", "Utgångspris", "Rimligt pris", "Mark"]]
for s_ in RANK:
    o = BY_SLUG[s_]
    _oms.append([o["namn"], kr(o["utgangspris"]),
                 "%s – %s" % (num(o["pris_lag"] / 1e6, 1), num(o["pris_hog"] / 1e6, 1) + " Mkr"),
                 "Äger" if o["mark_ok"] else "Tomträtt"])
_t = tabell(_oms, [W * 0.34, W * 0.21, W * 0.27, W * 0.18],
            align={1: "RIGHT", 2: "RIGHT", 3: "CENTER"})
A(_t)
A(Spacer(1, 8 * mm))
A(Paragraph("Budgetram: 12,0 Mkr för bud och omedelbar renovering. Kontantinsats 5,7 Mkr.<br/>"
            "Analys framtagen av Claude (Opus 5). Läs förbehållet på sista sidan.", S["fot"]))

A(NextPageTemplate("normal"))
A(PageBreak())

# ---- 1. Sammanfattning
A(bandrubrik("Sammanfattning och rangordning", "1"))
A(Spacer(1, 5 * mm))
A(P("Sjutton bostäder har granskats. <b>Sju av dem såldes mellan den 2 och den 9 september "
    "2026</b>, efter att underlaget samlades in — däribland Folkungagatan 118, som låg först i "
    "den förra rangordningen. De redovisas i avsnitt %d med slutpris och utfall, och ingår "
    "fortfarande i jämförelseunderlaget för de bostäder som är kvar. Tio återstår att ta "
    "ställning till."
    % NR_SALD, "lead"))
A(P("Av de tio innehas en med tomträtt — Brf Bondetorpet 33 på Katarina Bangata 33 — och faller "
    "därmed på ert grundkrav; avgäldsavtalet omförhandlas dessutom 2028. Ingen av de tio kräver "
    "kritisk eller omedelbar renovering för att kunna bebos. I en bostadsrätt äger man ytskiktet "
    "och inåt, så de tunga posterna sitter i föreningen: tak, stammar, fasad och grund. Det är "
    "därför föreningens ekonomi och underhållsplan som bär risken i den här rapporten, inte "
    "bostadens skick."))
A(P(RAM_MENING))
A(P("<b>Tre slutsatser dominerar.</b> <b>För det första</b> varierar föreningarnas finansiella "
    "styrka kraftigt: från Brf Borren 350 på Heleneborgsgatan, som är helt skuldfri och äger "
    "marken, och Brf Montebello 1 på Disponentgatan, som amorterar 1,0 Mkr om året och har "
    "urvalets högsta sparande, till Brf Skinnarviksberget på Bastugatan med negativt eget "
    "kapital på -4,9 Mkr och en stambytesförstudie som startar 2026."))
A(P("<b>För det andra</b> är prissättningen ojämn på ett sätt som går att utnyttja. "
    "<b>Atlasgatan 11</b> är satt som lockpris och kommer att budas upp; <b>Bastugatan 55</b> "
    "och <b>Mjölnarvägen 26</b> är prissatta över vad marknaden betalar, och för Bastugatan "
    "står budet redan omkring 15 % över vad husets egen försäljning i april pekar på. "
    + UTAN_PRIS_ANDEL.capitalize() + " saknar utgångspris helt."))
A(P("<b>För det tredje</b>, och det är nytt i den här versionen: <b>marknaden betalar inte för "
    "höjd.</b> Medianpriset per kvadratmeter är i praktiken platt från plan två och uppåt i "
    + num(_V["n_tot"]) + " undersökta försäljningar, och det enda som syns är ett avdrag på "
    + num(abs(100 * _V["niva"][0]), 1) + " % för "
    "gatuplan. Högt läge är alltså värt mycket för er utan att kosta något extra — ni "
    "konkurrerar inte med en budgivarskara som jagar samma egenskap. Preferenspåslaget på 4 % "
    "för översta våningen och 2 % för näst översta ligger därför på budtaket och aldrig i "
    "värderingen: det är en beredskap ni sällan behöver använda, inte en kostnad att räkna med."))
A(Spacer(1, 2 * mm))

_r = [["#", "Objekt", "Rum / yta", "Utgångspris", "Rimligt pris, Mkr", "Budtak",
       "Mark", "Grön utblick", "Ljusinsläpp"]]
_gronbetyg = {"folkungagatan118": "Mycket god", "mjolnarvagen26": "Utmärkt", "atlasgatan11": "God",
              "kvarngatan22": "Mycket god", "frejgatan37": "God",
              "robertalmstromsgatan10": "Svag", "katarinabangata33": "Svag–måttlig",
              "johannesplan1": "Måttlig", "bastugatan55": "Utmärkt",
              "nybrogatan73a": "Måttlig", "heleneborgsgatan38": "Utmärkt",
              "tulegatan25": "Svag", "bellmansgatan15": "Mycket god",
              "hantverkargatan81": "Svag", "torstenssonsgatan8": "God",
              "pipersvag165": "Utmärkt", "disponentgatan6": "Mycket god"}
for i, s_ in enumerate(RANK, 1):
    o = BY_SLUG[s_]
    yta = "%s rok / %s kvm" % (o["rum"], num(o["boarea"]))
    if o["biarea"]:
        yta += " +%s" % num(o["biarea"])
    mk = "Äger" if o["mark_ok"] else "<font color='#9B2C2C'><b>Tomträtt</b></font>"
    _r.append([str(i), Paragraph("<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>" %
                                 (o["namn"], o["omrade"].split(",")[0]), S["cell"]), yta,
               kr(o["utgangspris"]),
               "%s–%s" % (num(o["pris_lag"] / 1e6, 1), num(o["pris_hog"] / 1e6, 1)),
               num(o["pris_tak"] / 1e6, 1),
               Paragraph(mk, S["cell"]), _gronbetyg[s_], o["ljus_betyg"]])
A(tabell(_r, [W * 0.035, W * 0.175, W * 0.105, W * 0.120, W * 0.125, W * 0.075,
              W * 0.095, W * 0.135, W * 0.135],
         align={0: "CENTER", 3: "RIGHT", 4: "RIGHT", 5: "RIGHT"}, fontsize=7.0))
A(Spacer(1, 3 * mm))
A(Paragraph("Rimligt pris är modellens 25:e till 75:e percentil av jämförbara slutpriser i "
            "bostadens eget kvarter, omräknade till dess storlek, byggnadsepok, våningsplan och "
            "utrustning. Budtaket är den övre gränsen plus preferenspåslaget för högt läge. "
            "Mot de %s sålda objekten träffar modellen i snitt inom %s %%."
            % (ORD(_B["n"]), num(_B["medelfel"], 1)), S["fot"]))
A(Spacer(1, 4 * mm))

A(P("Rangordningen väger er egen kravlista: grön eller naturlig utblick, mycket ljus – gärna "
    "via översta eller näst översta våningen eller en vindsvåning – en förening som äger "
    "marken, vilja att renovera själva och en total ram på 12 Mkr.", "h3"))
for i, s_ in enumerate(RANK, 1):
    o = BY_SLUG[s_]
    A(Paragraph("<b>%d. %s, %s</b> — %s" % (i, o["namn"], o["omrade"].split(",")[0], RANK_MOTIV[s_]),
                S["li"], bulletText="\u25aa"))

A(PageBreak())


A(bandrubrik("Metod, källor och förutsättningar", "2"))
A(Spacer(1, 5 * mm))
A(P("Underlaget är hämtat den 1 september 2026, kompletterat den 2 september med Nybrogatan 73A "
    "och Heleneborgsgatan 38, den 3 september med Tulegatan 25 och Bellmansgatan 15, den "
    "5 september med Hantverkargatan 81, Torstenssonsgatan 8 och Pipers väg 165, och den "
    "8 september 2026 med Disponentgatan 6. "
    "För varje objekt har både Booli-annonsen och byråns "
    "egen annonssida lästs, inklusive de strukturerade objektsdata som byråernas system publicerar "
    "(Vitec, Fasad och motsvarande). Där föreningens årsredovisning och energideklaration funnits "
    "tillgängliga som öppna PDF-filer har de laddats ned och lästs i sin helhet. Tretton "
    "årsredovisningar och tolv energideklarationer har kunnat granskas direkt. Ett objekt – "
    "Pipers väg 165 – saknar publicerad årsredovisning helt och redovisas därför med "
    "föreningsuppgifter från tredje part, tydligt markerade som sådana. För Disponentgatan 6 var "
    "årsredovisningen först otillgänglig (mäklarsystemets dokumentserver svarar 401 utan "
    "inloggning), men årsredovisningen för 2025 och energideklarationen tillfördes underlaget "
    "den 8 september 2026 och har lästs i original. Det ändrade bedömningen av objektet "
    "väsentligt, och avsnittet är omskrivet i sin helhet.", "p"))

_k = [["Objekt", "Årsredovisning", "Energideklaration", "Föreningsuppgifter", "Anmärkning"]]
_kall = {
 "folkungagatan118": ("2025, läst", "Läst", "Årsredovisning + annons", "Fullständigt underlag"),
 "mjolnarvagen26": ("2024, läst (inskannad)", "Saknas", "Årsredovisning + annons",
                    "Årsredovisningen är en skannad bild och har lästs sida för sida"),
 "atlasgatan11": ("2025, läst", "2020, läst", "Årsredovisning + annons", "Fullständigt underlag"),
 "kvarngatan22": ("2024, läst (inskannad)", "2020, läst", "Årsredovisning + stadgar + annons",
                  "Årsredovisningen är en skannad bild och har lästs sida för sida"),
 "frejgatan37": ("Ej publik (401 vid nedladdning)", "Ej publik (klass D anges)",
                 "Byråns objektsdata + styrelsens svar 2026-06-25",
                 "Nyckeltalen är byråns egna uppgifter, inte reviderade siffror"),
 "robertalmstromsgatan10": ("Ej publik", "Ej publik (klass E anges)", "Mäklarens objektsdata",
                            "Nyckeltal härledda ur indirekt nettoskuld och andelstal"),
 "katarinabangata33": ("Ej publik (kräver inloggning)", "Ej publik (klass E anges)",
                       "Mäklarens objektsdata + styrelsesvar 2026-03-23", "Tomträtt bekräftad av styrelsen"),
 "johannesplan1": ("2025, läst", "Läst", "Årsredovisning + annons", "Fullständigt underlag"),
 "bastugatan55": ("2025, läst", "Läst", "Årsredovisning + annons", "Fullständigt underlag"),
 "nybrogatan73a": ("2025, läst", "2018, läst", "Årsredovisning + energideklaration + annons",
                   "Fullständigt underlag. Stadgarna 2020 är inskannade och gick inte att läsa "
                   "maskinellt"),
 "heleneborgsgatan38": ("2025, läst", "2018, läst",
                        "Årsredovisning + energideklaration + frågedokument",
                        "Fullständigt underlag. Underhållsplanen och stadgarna är inskannade och gick "
                        "inte att läsa maskinellt"),
 "tulegatan25": ("2025, läst", "2020, läst", "Årsredovisning + energideklaration + annons",
                 "Fullständigt underlag. Årsredovisningens teckensnitt saknar teckentabell och har "
                 "avkodats tecken för tecken; stadgarna är inskannade och gick inte att läsa "
                 "maskinellt"),
 "bellmansgatan15": ("2025, läst", "2018, läst",
                     "Årsredovisning + energideklaration + mätbevis + annons",
                     "Fullständigt underlag. Flerårsöversiktens rader ligger förskjutna i PDF:en och "
                     "har radräknats om mot noterna; stadgarna är inskannade och gick inte att läsa "
                     "maskinellt"),
 "hantverkargatan81": ("2025, läst", "Läst (klass D, 104 kWh)",
                       "Årsredovisning + energideklaration + annons",
                       "Fullständigt underlag. Flerårsöversiktens fem kolumner ligger förskjutna mot "
                       "radrubrikerna i PDF:en och har stämts av mot noterna och balansräkningen"),
 "torstenssonsgatan8": ("2025, läst", "Läst (117 kWh, klass E)",
                        "Årsredovisning + energideklaration + annons",
                        "Fullständigt underlag. Årsredovisningens teckensnitt saknar teckentabell och "
                        "har avkodats tecken för tecken; talkolumnerna har stämts av mot noterna. "
                        "Stadgarna är inskannade och gick inte att läsa maskinellt"),
 "pipersvag165": ("Ej publicerad", "Ej publicerad (klass E, 2020-12-18 anges)",
                  "Byråns objektsdata + Booli + allabrf.se",
                  "Urvalets tunnaste underlag. Varken pris, driftkostnad eller årsredovisning är "
                  "publicerade; skuld, antal lägenheter, totalyta och avgift kommer från Boolis "
                  "uppgifter"),
 "disponentgatan6": ("2025, läst (inskannad)", "2019, läst",
                     "Årsredovisning + energideklaration + annons",
                     "Fullständigt underlag sedan 2026-09-08. Årsredovisningen är en skannad bild "
                     "och har lästs sida för sida; samtliga nyckeltal har stämts av mot "
                     "resultaträkning, balansräkning och noter"),
}
for s_ in [o["slug"] for o in OBJ]:
    o = BY_SLUG[s_]
    a, b_, c_, d_ = _kall[s_]
    _k.append([o["namn"], a, b_, c_, d_])
A(tabell(_k, [W * 0.19, W * 0.17, W * 0.16, W * 0.19, W * 0.29]))
A(Spacer(1, 4 * mm))

A(P("Slutpriser", "h3"))
A(P("Booli och Hemnet spärrar automatiserad åtkomst till sina detaljerade slutprissidor i olika grad. "
    "Slutprisunderlaget bygger därför på två källor som båda är publika: Boolis öppna slutprislistor per "
    "område (som gick att läsa) och Svensk Mäklarstatistik, som bygger på kontraktsdata direkt ur "
    "mäklarföretagens affärssystem och bearbetas av SCB. Samtliga enskilda försäljningar som citeras i "
    "rapporten är noterade mellan mars och september 2026 om inget annat anges."))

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
A(tabell(_m, [W * 0.19, W * 0.14, W * 0.16, W * 0.10, W * 0.14, W * 0.13, W * 0.14],
         align={1: "RIGHT", 2: "RIGHT", 3: "RIGHT", 4: "RIGHT", 5: "RIGHT", 6: "RIGHT"}))
A(Paragraph("Svensk Mäklarstatistik, avläst 2026-09-01 respektive 2026-09-02, redovisningsdatum "
            "2026-08-07. Nacka avser hela kommunen; Kvarnholmen ligger klart över kommunsnittet. "
            "Östermalms siffra är ett snitt över alla storlekar – mindre lägenheter i sekelskifteshus "
            "handlas där 15–35 % över snittet per kvadratmeter, vilket är avgörande för bedömningen av "
            "Nybrogatan 73A. Södermalmssiffran döljer på samma sätt stora skillnader mellan stråk: "
            "Heleneborgsgatan har under de senaste sex månaderna handlats på 127 800–161 900 kr/kvm "
            "för treor och fyror, alltså 25–40 % över stadsdelssnittet, vilket är avgörande för "
            "bedömningen av Heleneborgsgatan 38. Kvarteren runt Mariatorget – Bellmansgatan, "
            "Sankt Paulsgatan, Torkel Knutssonsgatan och Maria Prästgårdsgata – ligger på "
            "117 200–148 500 kr/kvm för tvåor och treor om 58–76 kvm under samma period, alltså "
            "15–20 % över snittet, vilket är utgångspunkten för Bellmansgatan 15. "
            "* Mäklarstatistik redovisar inte Lilla Essingen separat. Raden är beräknad av oss ur "
            "Boolis öppna slutprislista för området: sjutton försäljningar av treor och fyror om "
            "70–110 kvm mellan 2026-03-08 och 2026-08-28, med spridningen 72 000–125 400 kr/kvm "
            "och medianen kring 95 000. Ön ligger alltså cirka 15 % under Kungsholmens "
            "stadsdelssnitt, vilket är utgångspunkten för Disponentgatan 6. "
            "Kungsholmen och Solna hämtades den 5 september 2026 och Kungsholmen uppdaterades den "
            "8 september. Också där gäller att "
            "stadsdelssnittet döljer stora skillnader: centrala Kungsholmen kring Fridhemsplan, "
            "Kungsholmsgatan och Bergsgatan har betalat 141 500–149 400 kr/kvm för treor om "
            "75–84 kvm sedan juni, alltså 27–34 % över stadsdelssnittet, vilket är utgångspunkten "
            "för Hantverkargatan 81. Solnasiffran döljer den motsatta skillnaden: Bergshamras "
            "1940- och 1960-talsbestånd om 85–100 kvm har gått på 50 300–87 300 kr/kvm det senaste "
            "året, alltså kring och under kommunsnittet, medan enstaka nyrenoverade objekt på "
            "Pipers väg har betingat över 100 000 kr/kvm. "
            "Östermalmssiffran gäller på samma sätt inte kvarteren kring Torstenssonsgatan, "
            "Skeppargatan och Narvavägen, där treor har gått på 135 400–206 300 kr/kvm.", S["fot"]))
A(Spacer(1, 4 * mm))

A(P("Så har rimligt pris räknats fram", "h3"))
A(P("Prisbilderna i den här versionen kommer ur en modell och inte ur en handbedömning. "
    "Underlaget är <b>%s slutpriser</b> hämtade ur Boolis öppna slutprislistor, fördelade "
    "på %s delmarknader — inte stadsdelar utan kvarter: Mariatorget, Katarina/Sofia, "
    "Birkastan, Nedre Östermalm och så vidare. Ett stadsdelssnitt döljer att enskilda stråk "
    "ligger 15–40 %% över eller under det, och det är i stråken bostäderna faktiskt handlas."
    % (num(_U["n"]), ORD(_U["pooler"]))))
A(P("För varje bostad väljs jämförelseobjekt ur dess eget kvarter, inom sex månader och "
    "±15 % av boarean, med rumsantal inom ±1. Räcker det inte till fem jämförelseobjekt "
    "vidgas först tidsfönstret till 12 och sedan 18 månader, och därefter storleksbandet till "
    "±25 och ±35 %. Tid vidgas före storlek: ett äldre slutpris går att räkna upp och kostar "
    "bara precision, medan ett bredare band tar in bostäder som faktiskt är något annat. När "
    "bandet vidgas börjar tidsfönstret om på sex månader: när det är bandet som binder är ett "
    "smalt fönster på ett brett band att föredra framför tvärtom. Varje vidgning flaggas i "
    "objektets avsnitt. " + VIDGADE_MENING))
A(P("Varje jämförelseobjekt räknas sedan om till bostadens egenskaper:", "pS"))
A(P("<b>Boarea.</b> Marginalvärdet är skattat med minstakvadratmetod på en poolad regression "
    "över innerstadens %s delmarknader — gemensamma lutningar, en konstant per kvarter — och "
    "ger %s kr per kvadratmeter (n = %s, R² = %s). Lutningen rör sig mellan %s "
    "och %s när en delmarknad i taget utelämnas, alltså ±%s %%. Lilla Essingen, Kvarnholmen "
    "och Bergshamra har egna skattningar, eftersom deras prisnivå inte är innerstadens."
    % (ORD(_R["pooler"]), num(round(_R["k_boa"], -2)),
       num(_R["n"]), num(_R["r2"], 2), num(round(_R["loo_min"], -3)),
       num(round(_R["loo_max"], -3)), num(_R["loo_spann_pct"], 1)), "pS"))
A(P("<b>Byggnadsepok.</b> Avläst ur materialets egna medianer och inte antagen: %s. "
    "Fallet är monotont men ojämnt — nästan platt mellan 1900 och 1960, brant mellan 1930 och "
    "1990 — så justeringen görs i epoksteg. En rät linje genom samma punkter lägger på värde "
    "för varje år bakåt även inom en epok där marknaden inte gör någon skillnad alls."
    % EPOK_MENING, "pS"))
A(P("<b>Utrustning.</b> Hiss %s kr, balkong %s och öppen spis %s, skattade "
    "ur de %s jämförelseobjekt där Booli redovisar utrustningen (R² %s till %s). Justeringen görs "
    "bara när både bostaden och jämförelseobjektet har en redovisad lista: Booli anger vad som "
    "finns, inte vad som saknas, så en tom lista betyder <i>vet ej</i> och inte <i>inget</i>. "
    "De tre termerna är däremot inte lika väl underbyggda: %s"
    % (plus(_T["koef"]["elevator"]), plus(_T["koef"]["balcony"]),
       plus(_T["koef"]["fireplace"]), num(_T["n"]),
       num(_T["r2_utan"], 3), num(_T["r2_med"], 3), UTRUSTNING_FORBEHALL), "pS"))
A(P("<b>Våningsplan.</b> Här säger materialet något oväntat. Medianpriset per kvadratmeter är "
    "platt från plan två och uppåt — %s kr/kvm för plan 2 till 6 — och det enda som syns är "
    "ett avdrag på %s %% för gatuplan. "
    "<b>Marknaden betalar alltså inte för höjd.</b> Modellen gör därför inte det heller: den "
    "drar av för gatuplan och lämnar resten platt. Att högt läge ändå är värt mycket för er "
    "hanteras i budtaket och inte i värderingen."
    % (VANING_MENING, num(abs(100 * _V["niva"][0]), 1)), "pS"))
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
    "vill justera för, och hur opålitlig den är syns på att den byter tecken med underlaget: "
    "på förra materialet +237 kr/kr, på detta −238. <b>Objektsfaktorn</b> finns bara på %s av "
    "objekten och bär namngivna, bestående "
    "egenskaper som modellen inte kan se; var och en är motiverad i klartext i objektets "
    "avsnitt."
    % (num(100 * VL.TREND, 1), num(VL.AVGIFT_KAPITAL), ORD(len(VL.OBJEKTSFAKTOR))), "pS"))
A(P("Prisintervallet är 25:e till 75:e percentilen av de justerade beloppen, och medianen "
    "redovisas som förväntat slutpris. <b>Budtaket</b> är den övre gränsen plus "
    "preferenspåslaget för högt läge, och är en utsaga om vad ni är beredda att bjuda — inte "
    "om vad bostaden är värd."))
A(P("<b>Hur väl träffar den?</b> %s av objekten såldes under arbetets gång, vilket ger ett "
    "facit modellen inte kunnat anpassa sig till. Räknat utan bostadens egen försäljning i "
    "underlaget hamnar modellens median i snitt inom %s %% av det som faktiskt betalades. "
    "Den förra versionens handbedömning låg i samma storleksordning, men den siffran går inte "
    "att räkna om i dag — bedömningarna den byggde på finns inte längre kvar, och ett tal som "
    "bara går att skriva av och inte att räkna fram hör inte hemma i rapporten. Skillnaden "
    "som går att belägga är i stället att varje siffra här kan spåras till namngivna "
    "försäljningar, och att modellen räknar om samtliga objekt likadant."
    % (ORD(_B["n"]).capitalize(), num(_B["medelfel"], 1))))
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

A(faktaruta("Inkrementell körning", [
    "Varje objekt har <i>tre</i> fingerprints, och det är skillnaden mellan dem som bär signalen. Den "
    "första tas över vår egen avskrift (pris, ytor, rum, avgift, drift, våning, byggår, energiklass, "
    "förening, markupplåtelse). Den andra tas över vad annonssidan själv säger – i första hand om bostaden "
    "är såld, till vilket pris och när den togs bort. Den tredje tas över metoden: uppgiftsbeskrivningen "
    "utom annonslistan, modellen som räknar fram J, skattningarna av k_boa, epoknivåer och "
    "utrustningstermer, pooluppdelningen, och ramkonstanterna budget och kontantinsats. Alla tre sparas i "
    "<i>Resources/cache/objekt_fingerprints.json</i>.",
    "Uppdelningen finns därför att en fingerprint enbart över avskriften jämför två versioner av samma "
    "sida av muren. Den svarar sant på frågan <i>har faktabasen ändrats?</i> – men det är inte den fråga "
    "läsaren ställer. Ordet <i>oförändrad</i> läses som <i>kontrollerad</i>, och med bara den ena summan "
    "kunde ett objekt stå som oförändrat i den här rutan samtidigt som det låg med slutpris i avsnittet "
    "om sålda bostäder.",
    "Med alla tre betyder statusen det man tror att den betyder: <b>oförändrad</b> att källan, avskriften "
    "och metoden står still, <b>uppdaterad</b> att vi fört in något nytt, <b>källan ändrad</b> att "
    "annonssidan rört sig utan att avskriften följt med – det objektet behöver läsas om – och "
    "<b>metoden ändrad</b> att underlaget står still men att texten är skriven mot en annan modell än den "
    "som nu räknar.",
    "Riskbedömningar och renoveringsposter ingår inte i någon av summorna: de är vår bedömning av "
    "underlaget och ska inte utlösa en omanalys av sig själva. Det undantaget är samtidigt skälet till att "
    "den tredje summan behövs. Det skyddar texten från att flagga sig själv, men det skyddade den också "
    "från att flagga när marken under den rörde sig – och det är två olika saker. När urvalsreglerna och "
    "prisformeln skrevs om den 15 september stod samtliga sjutton objekt kvar som analyserade den "
    "1 september, och rutan rapporterade dem oförändrade.",
    "Avsnitt som spänner över flera fastigheter – sammanfattning, rangordning, jämförelsetabeller, "
    "budstrategi – genereras alltid om vid varje körning. Objekt som utgår ur listan behåller sin post i "
    "cachen, så att ett objekt som kommer tillbaka inte räknas som nytt.",
    "Status vid denna körning: " + ", ".join("%s = %s" % (BY_SLUG[s_]["namn"], STATUS[s_]) for s_ in
                                             [o["slug"] for o in OBJ]) + ".",
] + (["<b>%d objekt står som <i>metoden ändrad</i>.</b> Underlaget för dem är oförändrat och siffrorna i "
      "tabellerna är räknade med den nuvarande modellen – det som inte är kontrollerat är den löpande "
      "texten, som skrevs mot en tidigare version av den. Till skillnad från de övriga statusarna slocknar "
      "den här inte av att rapporten byggs en gång till: den står kvar tills texten lästs om och "
      "kvitterats med <i>python metod_fp.py --kvittera</i>. En flagga som släcker sig själv har inte sagt "
      "något." % sum(1 for s_ in STATUS.values() if s_ == "metoden ändrad")]
     if any(s_ == "metoden ändrad" for s_ in STATUS.values()) else [])
  + (["<b>Avvikelser mot källan:</b> " + "; ".join(KALLAVVIK) + ". En sådan rad betyder att objektets "
      "fingerprint mot källan inte går att lita på, och ska åtgärdas innan siffrorna används skarpt."]
     if KALLAVVIK else [])))

A(PageBreak())

# ---- 3. Ekonomisk ram
A(bandrubrik("Er ekonomiska ram", "3"))
A(Spacer(1, 5 * mm))
A(P("Ramen är 12,0 Mkr för bud plus kritisk och omedelbar renovering, med 5,7 Mkr i kontantinsats. "
    "Eftersom inget av objekten kräver omedelbar renovering är hela ramen tillgänglig för budet – med "
    "reservation för Torstenssonsgatan 8, där bostadens hela värdeargument bygger på en ombyggnad om "
    "0,8–1,5 Mkr som måste rymmas i samma summa. "
    "Vid ett köp på 12,0 Mkr blir lånet 6,3 Mkr, vilket motsvarar en belåningsgrad på 52,5 % – väl inom "
    "bolånetaket på 85 % och strax över gränsen för 1 % obligatorisk amortering. Vid ett köp under "
    "11,4 Mkr hamnar ni under 50 % belåningsgrad och därmed utanför det amorteringskrav som baseras på "
    "belåningsgrad.", "lead"))
A(Spacer(1, 2 * mm))
A(faktaruta("Två saker som inte går att räkna på utifrån underlaget", [
    "<b>Skuldkvotsbaserat amorteringskrav.</b> Överstiger det totala bolånet 4,5 gånger er samlade "
    "bruttoårsinkomst tillkommer 1 procentenhets amortering utöver det belåningsgradsbaserade kravet. "
    "Med 6,3 Mkr i lån går gränsen vid cirka 1,4 Mkr i gemensam bruttoinkomst per år.",
    "<b>Räntenivån.</b> Kalkylerna nedan använder 3,75 % nominell ränta och 30 % ränteavdrag, vilket ger "
    "2,63 % effektiv ränta. Föreningarnas egna snitträntor i 2025 års redovisningar spänner från 2,52 % "
    "till 4,15 %, vilket ger en känsla för spridningen. Banken räknar dessutom sitt eget kvar-att-leva-på "
    "med en betydligt högre kalkylränta.",
], farg=LJUS))
A(Spacer(1, 4 * mm))

A(P("Månadskostnad vid vårt föreslagna maxpris", "h3"))
_e = [["Objekt", "Föreslaget pris", "Lån", "Belåning", "Ränta netto", "Amortering", "Avgift",
       "Drift", "Totalt / mån"]]
for s_ in RANK:
    o = BY_SLUG[s_]
    _e.append([o["namn"], kr(o["pris_hog"]), kr(o["lan"]), "%s %%" % num(o["belaningsgrad"], 1),
               kr(round(o["ranta_netto"])), kr(round(o["amort"])), kr(o["avgift"]),
               kr(o["drift_eff"]) + ("*" if o["drift"] is None else ""),
               Paragraph("<b>%s</b>" % kr(round(o["manad"])), S["cell"])])
A(tabell(_e, [W * 0.155, W * 0.115, W * 0.105, W * 0.085, W * 0.10, W * 0.105, W * 0.09, W * 0.09, W * 0.155],
         align={i: "RIGHT" for i in range(1, 9)}))
A(Paragraph("* Varken Fastighetsbyrån (Atlasgatan 11), HusmanHagberg (Frejgatan 37), Edward &amp; "
            "Partners (Tulegatan 25) eller Bjurfors (Pipers väg 165) redovisar någon "
            "driftkostnad; 900 kr/mån har antagits för två personer. Robert Almströmsgatan 10 inkluderar "
            "obligatorisk balkongavgift om 493 kr/mån i avgiften. Mjölnarvägen 26 tillkommer garageplats i "
            "samfälligheten om 1 483 kr/mån om ni vill ha bil. Månadskostnaden räknas för "
            "<b>samtliga</b> objekt på J_hög, alltså modellens övre gräns, och aldrig på "
            "utgångspriset — även där ett utgångspris finns är det ett lockpris och inte det "
            "som kommer att betalas; för Disponentgatan 6 "
            "tillkommer 93 kr/mån för bredband (91 kr från 2026-10-01) och 20 kr/mån för balkongen "
            "utöver årsavgiften, och driftkostnaden på 583 kr/mån är byråns schablon för tre "
            "personer; för Kvarngatan 22 tillkommer "
            "dessutom hushållsel för direktverkande uppvärmning utöver den redovisade driftkostnaden, "
            "för Heleneborgsgatan 38 tillkommer 115 kr/mån för bredband och 70 kr/mån till "
            "balkongfonden utöver årsavgiften, för Tulegatan 25 tillkommer ett obligatoriskt "
            "bredbandstillägg om 159 kr/mån och för Bellmansgatan 15 ett om 129 kr/mån. "
            "För <b>Pipers väg 165</b> saknas avgiften på byråns sida men finns publicerad på Booli: "
            "6 721 kr/mån, alltså 720 kr/kvm och år. En tidigare version av den här rapporten "
            "härledde 5 100 kr ur uppgiften att en lägenhet om 50 kvm i samma förening betalar "
            "2 270 kr/mån; den härledningen var 32 % för låg och är ersatt. Till avgiften kommer "
            "ett obligatoriskt tillägg om 219 kr/mån för internet och tv samt 400 kr/mån om ni "
            "vill ha parkeringsplats. "
            "Torstenssonsgatan 8:s driftkostnad om 555 kr/mån är byråns beräkning för en person; "
            "för två blir den högre.",
            S["fot"]))
A(Spacer(1, 4 * mm))
A(P("Spännvidden är stor: från 11 900 kr i månaden för Nybrogatan 73A och 12 200 kr för Robert "
    "Almströmsgatan 10, till omkring 16 300–16 600 kr för Johannes Plan 1 och Bastugatan 55 och nära "
    "24 000–26 000 kr för Kvarngatan 22, Heleneborgsgatan 38, Hantverkargatan 81 och Frejgatan 37, "
    "där priset passerar "
    "50 % belåningsgrad så att amorteringskravet slår till. Hantverkargatan 81 är det renaste "
    "exemplet på att avgiften och månadskostnaden inte är samma sak: föreningen tar bara 2 637 kr, "
    "urvalets näst lägsta per kvadratmeter, men eftersom priset ligger på 13,0 Mkr blir lånet 7,3 Mkr "
    "och amorteringskravet slår till – månadskostnaden landar ändå högt. Pipers väg 165 visar det "
    "omvända: en avgift mitt i fältet, men ett pris som håller lånet under 50 % belåningsgrad. Skillnaden mellan billigast och dyrast är "
    "över 150 000 kr om året. Det beror nästan helt på avgiftsnivån, som i sin tur speglar föreningarnas "
    "belåning och intäktsstruktur. Avgiften är den del av boendekostnaden ni inte kan förhandla bort, "
    "och den är därför minst lika viktig som köpeskillingen. Heleneborgsgatan 38 är undantaget som "
    "bekräftar regeln: föreningen är skuldfri och avgiften på 550 kr/kvm och år är helt normal, men "
    "eftersom priset är urvalets högsta blir månadskostnaden ändå näst högst – här är det "
    "köpeskillingen, inte föreningen, som driver kostnaden. Tulegatan 25 är spegelbilden: urvalets "
    "högsta avgift per kvadratmeter, men ett pris som är lågt nog att lånet stannar under 50 % "
    "belåningsgrad och därmed utanför amorteringskravet, vilket landar månadskostnaden mitt i fältet "
    "kring 13 900 kr. Bellmansgatan 15 hamnar på samma sätt kring 13 400 kr: avgiften på 627 kr/kvm "
    "och år är helt normal, och priset stannar under 50 % belåningsgrad. Disponentgatan 6 landar "
    "på cirka 16 000 kr, och den siffran är helt och hållet avgiftens verk: belåningsgraden stannar "
    "på 44 % så amorteringskravet uteblir, men 5 613 kr i avgift plus 113 kr i obligatoriska "
    "tillägg är i sig mer än vad Folkungagatan 118 och Hantverkargatan 81 tar ut i avgift för lika "
    "stora eller större bostäder. Det är den enda posten i kalkylen ni inte kan påverka med budet – "
    "men det är också, som avsnitt 7 visar, den post som betalar av föreningens skuld med 1,0 Mkr "
    "om året. Ni sparar alltså en del av mellanskillnaden, ni gör det bara kollektivt i stället "
    "för på ert eget lån."))

A(PageBreak())

# ---- 4. Jämförelse: bostäderna
A(bandrubrik("Jämförelse: bostäderna", "4"))
A(Spacer(1, 5 * mm))
_b = [["Objekt", "Rum", "Boarea", "Biarea", "Våning", "Byggår", "Utgångspris", "kr/kvm boarea",
       "kr/kvm golvyta", "Avgift/mån", "Avgift kr/kvm/år", "Energi"]]
for o in OBJ_AKTIV:
    _b.append([o["namn"], o["rum"], "%s kvm" % num(o["boarea"]),
               ("%s kvm" % num(o["biarea"])) if o["biarea"] else "–",
               o["vaning"].split(" (")[0], o["byggar"].split(" ")[0], kr(o["utgangspris"]),
               num(o["kvm_pris"]), num(o["kvm_pris_golv"]),
               kr(o["avgift"]) + ("*" if o.get("avgift_anm") else ""),
               num(o["avgift_kvm_ar"]), o["energi"].split(" ")[0].rstrip("–").strip() or "–"])
A(tabell(_b, [W * 0.145, W * 0.045, W * 0.065, W * 0.055, W * 0.065, W * 0.055, W * 0.105,
              W * 0.085, W * 0.085, W * 0.075, W * 0.085, W * 0.085],
         align={i: "RIGHT" for i in (2, 3, 6, 7, 8, 9, 10)}))
A(Spacer(1, 3 * mm))
A(P("Fyra observationer. <b>Priset per kvadratmeter boarea</b> spänner från 100 962 kr (Frejgatan 37) "
    "till 179 688 kr (Bastugatan 55) – en skillnad på 78 %. En del av spridningen försvinner när biarean "
    "räknas in: Robert Almströmsgatan 10 går från urvalets näst dyraste till 124 900 kr/kvm golvyta, och "
    "Mjölnarvägen 26 från 124 938 till 86 900 kr/kvm. Störst effekt får det för Pipers väg 165, där "
    "vårt bedömda pris motsvarar 79 000 kr/kvm boarea men bara 71 000 kr/kvm golvyta – lägst i "
    "urvalet med bred marginal. <b>Avgiftsnivån</b> spänner ännu mer: från 285 till "
    "1 059 kr/kvm och år, alltså nästan fyra gånger. Disponentgatan 6 lägger sig fjärde högst i den "
    "skalan, 783 kr/kvm och år räknat på den här lägenhetens avgift och 767 kr räknat på "
    "föreningens hela bostadsrättsyta – anmärkningsvärt eftersom föreningen har både låg skuld och "
    "en ICA-lokal om 332 kvm, en kombination som normalt ger motsatt utfall. Årsredovisningen "
    "förklarar det: avgiften finansierar 1,0 Mkr i årlig amortering och urvalets högsta sparande. "
    "Det är den enda föreningen i urvalet där en hög avgift är ett tecken på styrka snarare än på "
    "belastning – men den är lika obeveklig att betala för det. Ytterligheten är Nybrogatan 73A på 1 449 kr i "
    "månaden för 61 kvm – den siffran är i sig ett kvitto på att föreningen är skuldfri och att drygt "
    "hälften av dess intäkter kommer från hyror i stället för från medlemmarna. I andra änden ligger "
    "Tulegatan 25 på 1 059 kr/kvm och år före det obligatoriska bredbandstillägget – urvalets högsta, "
    "och kvittot på motsatt förhållande: en förening utan en enda lokal och med 8 421 kr/kvm i skuld. "
    "<b>Energiprestandan</b> går från 95 kWh/kvm "
    "(Frejgatan 37, klass D) till 172 kWh/kvm (Folkungagatan 118, klass F). I femton av sexton fall "
    "ingår värmen i avgiften, vilket gör att skillnaden syns i föreningens resultat snarare än i er egen "
    "elräkning – undantaget är Kvarngatan 22, som värms med direktverkande el som ni betalar själva, och "
    "där energiprestandan därför träffar er hushållsbudget direkt. Två av de tre nytillkomna ligger i "
    "mitten (Hantverkargatan 81, klass D, 104 kWh) respektive nedre halvan (Torstenssonsgatan 8, "
    "klass E, 117 kWh primärenergital); Pipers väg 165 har klass E och tvåglasfönster i ett hus från "
    "1940, vilket är den enda av de tre som pekar mot ett framtida fönsterprojekt. Disponentgatan 6 "
    "ligger mitt i fältet med klass D och 116 kWh på en deklaration från 2019 som löper till 2029, "
    "men den ska läsas mot deklarationens eget referensvärde för liknande byggnader, 168 kWh – "
    "huset presterar alltså klart bättre än jämförbart bestånd, undercentralen byttes i sin helhet "
    "2014, och energiexperten föreslår bara en enda åtgärd: perlatorer och snålspolande "
    "duschmunstycken. Varken fönsterbyte eller tilläggsisolering finns på hans lista. "
    + UTAN_PRIS_MENING))
A(Spacer(1, 3 * mm))

A(P("Utsikt, grönska och ljusinsläpp", "h3"))
_g = [["Objekt", "Vad man ser genom fönstren", "Grön/naturkänsla"]]
_gron = {
 "folkungagatan118": ("Takåsar och lummig grönska, trädkantad gata mot Vita bergen; bokningsbar takterrass",
                      "Mycket god"),
 "mjolnarvagen26": ("Fri utsikt över Saltsjön och Djurgården – vatten och skog i samma blickfång",
                    "Utmärkt"),
 "atlasgatan11": ("Söderbalkong mot grönskande innergård med nyplanterade träd; Vasaparken nära", "God"),
 "robertalmstromsgatan10": ("Panoramafönster mot takåsar och k-märkta fasader, insynsskyddat",
                            "Svag – takutsikt, ingen grönska"),
 "katarinabangata33": ("Södermalms takåsar och Katarina kyrka från takterrassen", "Svag till måttlig"),
 "johannesplan1": ("Söderbalkong över Stockholms tak; Johannes kyrka med kyrkogård och park intill",
                   "Måttlig – park, inte natur"),
 "bastugatan55": ("Riddarfjärden, takåsar och kyrktorn åt tre väderstreck; Skinnarviksberget utanför porten",
                  "Utmärkt"),
 "kvarngatan22": ("Södermalms takåsar och trädkronor från takterrass och två balkonger på Kvarnberget",
                  "Mycket god – grönskan når upp i terrasshöjd"),
 "frejgatan37": ("Döbelnsgatan och Vanadislundens trädkronor i balkonghöjd, med Stefanskyrkan",
                 "God – park i ögonhöjd, men bara åt ett håll"),
 "nybrogatan73a": ("Föreningens gård över gårdshusets låga plåttak; en stor blommande buske och "
                   "murgröna nedanför balkongen", "Måttlig – välskött stadsgård, inte natur"),
 "heleneborgsgatan38": ("Riddarfjärden, Norr Mälarstrand och Stadshuset åt ett håll; Långholmens "
                        "skogsklädda klippor, Pålsundet och trädkronor i balkonghöjd åt det andra",
                        "Utmärkt – vatten och skog i samma blickfång"),
 "tulegatan25": ("Vasastans tak, kupor och skorstenar från terrassen i sydväst; grönskan finns på "
                 "föreningens ombyggda innergård men syns inte från våning 4",
                 "Svag – stadsvy, grönskan ligger på gården"),
 "bellmansgatan15": ("Två balkonger åt skilda håll: lummig grönska med Maria Magdalena kyrka som fond "
                     "från vardagsrummet, Van der Nootska palatset från 1600-talet och Södermalms "
                     "takåsar från sovrummet",
                     "Mycket god – trädkronor i räckeshöjd åt ett håll"),
 "hantverkargatan81": ("Grannfasaderna över Hantverkargatan åt ett håll; en sluten, hårdgjord "
                       "innergård med putsade fasader och plåttak åt det andra. Kronobergsparken "
                       "ligger nära, men syns inte",
                       "Svag – ingen grönska syns från bostaden"),
 "torstenssonsgatan8": ("Torstenssonsgatan genom ett stort rundbågat fönster; från matsal och kök "
                        "en kullerstensgård med gräsytor och ett stort träd rakt utanför, dit "
                        "bygglovet för uteplats går",
                        "God – trädet står i ögonhöjd, men det är gård och inte natur"),
 "pipersvag165": ("Föreningens egen trädgård med fruktträd, pergola och gräsytor rakt under "
                  "balkongen; Brunnsviken, Bergianska trädgården, Hagaparken och "
                  "Nationalstadsparken runt knuten",
                  "Utmärkt – park och natur, inte gata och gård"),
 "disponentgatan6": ("Mälarens glittrande vatten, trädkronor och färgglada takåsar från balkongen "
                     "och från fönster i två väderstreck; strandpromenad, badbryggor och "
                     "Essingeparken hundra meter från porten",
                     "Mycket god – vatten och grönska i samma blickfång"),
}
for o in OBJ_AKTIV:
    a, b_ = _gron[o["slug"]]
    _g.append([o["namn"], a, b_])
A(tabell(_g, [W * 0.20, W * 0.58, W * 0.22]))
A(Spacer(1, 3 * mm))
A(P("Ert kriterium om en grön eller naturlig känsla genom fönstren skiljer objekten tydligt åt. "
    "Pipers väg 165 är det enda objektet där utblicken är park och natur snarare än stad: balkongen "
    "vetter rakt ut i föreningens egen trädgård med fruktträd, och Brunnsviken, Bergianska "
    "trädgården och Nationalstadsparken ligger runt knuten. Det är också det enda objekt som ligger "
    "utanför Stockholms kommun, vilket är hela förklaringen till att det är möjligt. "
    "Bland innerstadsobjekten är "
    "fyra i särklass och ser alla vatten och grönska i samma blickfång: Heleneborgsgatan 38, "
    "Mjölnarvägen 26, Bastugatan 55 och Disponentgatan 6. Disponentgatan 6 är den nya i det "
    "sällskapet, och den skiljer sig från de tre andra på en punkt: här är vattnet inte bara en vy "
    "utan en närmiljö. Lilla Essingen är en ö på tolv hektar, strandpromenaden går runt hela ön, "
    "badbryggorna och Essingeparken ligger hundra meter från porten, och byråns egna bilder visar "
    "pilträd som hänger ut över vattnet vid bryggan nedanför huset. Från balkongen ser ni "
    "Mälaren, trädkronor och takåsar i samma blickfång. Heleneborgsgatan 38 är den av de fyra där naturen ligger "
    "närmast – Långholmens skogsklädda klippor börjar på andra sidan Pålsundet, trädkronorna nedanför "
    "huset når nästan upp i balkonghöjd, och naturreservatet är fem minuters promenad bort. "
    "Folkungagatan 118 är det objekt där grönskan är själva närmiljön i gatuplan: trädkronorna längs "
    "gatan står i höjd med fönstren. Robert Almströmsgatan 10 har den svagaste utblicken i detta avseende "
    "trots att den är vacker – det är tak, inte natur. Nybrogatan 73A är ett gränsfall: grönskan finns "
    "verkligen och ligger nära, men det är en planterad innergård på Östermalm, inte en naturkänsla. "
    "Bellmansgatan 15 är det enda objektet i urvalet som löser frågan genom att ha två uteplatser åt "
    "skilda håll: vardagsrummets balkong vetter mot lummig grönska med Maria Magdalena kyrka som fond, "
    "med trädkronorna i räckeshöjd, medan sovrummets balkong ger Van der Nootska palatset och takåsarna. "
    "Ni behöver inte välja mellan grönska och stadsvy – ni får båda, från samma bostad. "
    "Tulegatan 25 är samma gränsfall en våning för högt upp: föreningens innergård byggdes om helt "
    "2019–2021 och är i dag genuint grön, med klätterväxter över pergola och planteringar runt "
    "sittgruppen – men från vindsvåningen på våning 4 ser ni bara Vasastans tak. Grönskan är något ni "
    "går ner till, inte något ni bor i. Av de tre nytillkomna är Hantverkargatan 81 den svagaste: "
    "byråns egna balkongbilder visar en sluten gård med putsade fasader och plåttak, trots att "
    "annonsen kallar den lummig – kontrollera det innan ni väger in gården i priset. "
    "Torstenssonsgatan 8 ligger däremot närmare grönskan än något annat innerstadsobjekt, av den "
    "paradoxala anledningen att bostaden ligger i gatuplan: matsalens två fönster vetter rakt mot "
    "ett stort träd på gården, och bygglovet gör att ni kan gå ut till det."))
A(Spacer(1, 3 * mm))

_lj = [["Objekt", "Våning", "Vad ljuset kommer ifrån", "Ljusinsläpp"]]
for o in OBJ_AKTIV:
    _lj.append([o["namn"], o["vaning"].split(" (")[0], o["ljus_kort"], o["ljus_betyg"]])
A(tabell(_lj, [W * 0.20, W * 0.10, W * 0.50, W * 0.20], align={1: "CENTER"}))
A(Spacer(1, 3 * mm))
A(P("Ert andra miljökriterium – mycket ljus, gärna via översta eller näst översta våningen eller en "
    "vindsvåning – rangordnar objekten nästan omvänt mot föreningsekonomin. <b>Nio av sjutton ligger "
    "högst upp i huset</b>: Folkungagatan 118 (5 av 5), Mjölnarvägen 26 (4 av 4), Robert Almströmsgatan 10 "
    "(6 av 6), Katarina Bangata 33 (5 av 5), Bastugatan 55 (5 av 5), Frejgatan 37 (6 av 6), "
    "Tulegatan 25 (4 av 4), Disponentgatan 6 (6 av 6) och Pipers väg 165 (2 av 2, med snedtak och "
    "takfönster på övre planet), och "
    "ytterligare tre ligger näst överst: Kvarngatan 22 (3 av 4), Heleneborgsgatan 38 (4 av 5) och "
    "Bellmansgatan 15 (5 av 6). "
    "<b>Åtta av dem har dessutom "
    "fönster åt flera väderstreck</b>, vilket är det som verkligen avgör hur länge dagsljuset räcker "
    "över dagen: Bastugatan 55 har uttalat fönster i tre väderstreck, Robert Almströmsgatan 10 har "
    "panoramafönster plus takkupor åt flera håll och en sydvästterrass, Folkungagatan 118 ligger i "
    "hörnläge med stora spröjsade fönsterpartier, Tulegatan 25 har fönster åt två väderstreck, "
    "takfönster och terrassdörr i sydväst, Heleneborgsgatan 38 ligger i hörnläge med "
    "fönster i norr och öster över öppet vatten – där är dock reservationen att huvudutblicken är "
    "nordlig, vilket ger mycket dagsljus men lite direkt sol – och Bellmansgatan 15 har två balkonger "
    "åt skilda håll, vilket i sig bevisar att fönstren sitter i mer än en fasad, Pipers "
    "väg 165 har fönster i fil på entréplanet med 2,90 m takhöjd plus takfönster i snedtaket en "
    "trappa upp, och Disponentgatan 6 har uttalat fönsterpartier i två väderstreck, djupa "
    "fönsternischer, balkongdörr mot vattnet och dagsljus även i badrummet genom ett takfönster – "
    "i praktiken ljus i varje rum utom hallen. "
    "<b>I andra änden ligger Torstenssonsgatan 8, Nybrogatan 73A och "
    "Atlasgatan 11</b>. Torstenssonsgatan 8 är urvalets enda bostad i gatuplan – varken annonsen "
    "eller Booli anger något våningsplan alls, men beskrivningen av den forna mjölkbutiken med en "
    "igensatt dörr rakt ut mot gatan lämnar ingen tvekan. Motvikten är ovanligt stark: 1800-talets "
    "takhöjd, storslagna fönster i djupa nischer och överljus över dörrarna. Men bilderna är tagna "
    "en sommardag; gå på visning i november. Nybrogatan 73A är urvalets svagaste ljusposition på pappret: våning 1, och "
    "planritningen visar att samtliga fönster sitter i en och samma fasad mot gården. Att bilderna "
    "ändå visar direkt sol på balkong och i kök beror på att gårdshuset framför är lågt – men det är "
    "precis en sådan sak som måste verifieras på plats, inte i en annonsbild. Atlasgatan 11 ligger "
    "våning 2 av 5 mot en sluten gård omgiven av fyra- till femvåningshus; mäklarens 'ljusflöde mellan "
    "rummen' handlar om sikt genom en genomgående planlösning, inte om solinstrålning. Katarina "
    "Bangata 33 för sin del räknar in ett rum helt utan fönster i boytan. Ljuset är också det enda "
    "av era kriterier som inte går att renovera fram: rum går att bygga om, våningsplan och "
    "väderstreck gör det inte. Notera slutligen baksidan av mycket ljus – sex av objekten är "
    "vindsvåningar eller toppvåningar med stora glasytor, där sommarvärme och solavskärmning är en "
    "verklig fråga att ställa vid visning. Tulegatan 25 är det tydligaste fallet: snedtak, takfönster "
    "och terrassdörr mot sydväst ger ett lysande ljus i mars och en varm sovrumsvind i juli. "
    "Pipers väg 165 har samma konstruktion på sitt övre plan, med den skillnaden att huset står "
    "under stora lövträd – vilket dämpar sommarvärmen men också innebär att ni ska se bostaden "
    "både i juli och i november innan ni bedömer ljuset."))

A(PageBreak())

# ---- 5. Jämförelse: föreningarna
A(bandrubrik("Jämförelse: föreningarnas ekonomi", "5"))
A(Spacer(1, 5 * mm))
A(P("Detta är rapportens viktigaste tabell. Köpeskillingen betalar ni en gång; föreningens ekonomi "
    "betalar ni varje månad så länge ni bor kvar – och den avgör hur stor risken är att avgiften "
    "fördubblas den dag stammarna eller fasaden ska bytas.", "lead"))
A(Spacer(1, 2 * mm))
_f = [["Förening / objekt", "År", "Skuld per kvm", "Soliditet", "Sparande /kvm", "Ränte-\nkänslighet",
       "Årsavgift /kvm", "Snitt-\nränta", "Lån totalt", "Mark"]]
_frad = {
 "folkungagatan118": ("2025", "1 294 kr", "79 %", "-252 kr", "2,95 %", "439 kr", "3,13 %", "3,8 Mkr"),
 "mjolnarvagen26": ("2024", "ca 7 860 kr*", "89 %", "n/a", "ca 11 %*", "ca 710 kr*", "ca 4,9 %*", "5,24 Mkr"),
 "atlasgatan11": ("2025", "1 601 kr", "62 %", "92 kr", "2,48 %", "647 kr", "2,92 %", "1,68 Mkr"),
 "robertalmstromsgatan10": ("2025", "ej publik", "ej publik", "n/a", "n/a", "n/a", "n/a", "ca 4,7 Mkr netto*"),
 "katarinabangata33": ("2026", "0 kr", "n/a", "n/a", "0 %", "ca 449 kr*", "–", "0 kr"),
 "johannesplan1": ("2025", "5 421 kr", "89 %†", "382 kr", "7,72 %", "703 kr", "2,52 %", "14,41 Mkr"),
 "bastugatan55": ("2025", "4 279 kr", "0 %", "163 kr", "5,80 %", "725 kr", "4,15 %", "12,48 Mkr"),
 "kvarngatan22": ("2024", "1 775 kr", "55,7 %", "162 kr", "3,10 %", "573 kr", "2,75 %", "0,78 Mkr"),
 "frejgatan37": ("2025*", "0 kr", "ej publik", "n/a", "0 %", "623 kr", "–", "0 kr"),
 "nybrogatan73a": ("2025", "0 kr", "97,3 %‡", "26 kr", "0,0 %", "262 kr", "–", "0 kr"),
 "heleneborgsgatan38": ("2025", "0 kr", "97 %", "101 kr", "0,0 %", "481 kr", "–", "0 kr"),
 "tulegatan25": ("2025", "8 421 kr", "33,1 %§", "214 kr", "8,5 %", "995 kr", "2,64 %", "15,93 Mkr"),
 "bellmansgatan15": ("2025", "1 560 kr¶", "38 %", "57 kr", "2,59 %", "601 kr", "3,47 %", "6,61 Mkr"),
 "hantverkargatan81": ("2025", "1 356 kr", "71 %", "201 kr", "4,0 %", "375 kr", "2,43 %", "7,28 Mkr"),
 "torstenssonsgatan8": ("2025", "15 015 kr**", "83,4 %", "-291 kr", "16,2 %", "928 kr", "2,87 %",
                        "26,37 Mkr"),
 "pipersvag165": ("–", "ca 7 640 kr††", "ej publik", "ej publik", "ej publik", "ca 545 kr††",
                  "ej publik", "14,48 Mkr††"),
 "disponentgatan6": ("2025", "4 710 kr", "83,7 %", "626 kr", "6,1 %", "767 kr", "1,72 %‡‡",
                     "9,0 Mkr"),
}
for o in OBJ_AKTIV:
    r = _frad[o["slug"]]
    mark = "Äger" if o["mark_ok"] else "Tomträtt"
    _f.append([Paragraph("<b>%s</b><br/><font size=7 color='#5A6560'>%s</font>" %
                         (o["forening"], o["namn"]), S["cell"]),
               r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7],
               Paragraph(("<font color='#9B2C2C'><b>%s</b></font>" % mark) if not o["mark_ok"] else mark,
                         S["cell"])])
A(tabell(_f, [W * 0.165, W * 0.062, W * 0.104, W * 0.082, W * 0.088, W * 0.094, W * 0.090,
              W * 0.075, W * 0.094, W * 0.102],
         align={i: "RIGHT" for i in (2, 3, 4, 5, 6, 7, 8)}, fontsize=7.4))
A(Paragraph("* Beräknat av oss ur årsredovisningens balansräkning respektive ur indirekt nettoskuld och "
            "andelstal, eftersom nyckeltalen inte redovisas i samma form. † Soliditeten för Brf Johannes "
            "Plan 1-3 steg från 67 % till 89 % genom övergången från K2 till K3 och en uppskrivningsfond "
            "om 71,0 Mkr – det är en omvärdering av fastigheten, inte likvida medel. ‡ Samma sak gäller "
            "Bf Rådjuret u.p.a: av det egna kapitalet på 21,1 Mkr är 17,0 Mkr en uppskrivningsfond. "
            "Rensat för den ligger soliditeten kring 87 %, och den är uppbackad av noll kronor i lån "
            "och 1,55 Mkr i kassa. Brf Borren 350:s 97 % behöver ingen sådan justering: föreningen "
            "redovisar enligt K2 utan uppskrivning, och byggnaden står bokförd till 12,8 Mkr mot ett "
            "taxeringsvärde på 111,2 Mkr. Detsamma gäller Brf Montebello 1:s 83,7 %: K2 till "
            "anskaffningsvärde, ingen uppskrivning, 57,5 Mkr bokfört mot 95,4 Mkr taxerat. Det är "
            "urvalets två oreserverat starka balansräkningar. "
            "§ Brf Thuleborgs soliditet vilar i sin helhet på en uppskrivningsfond: marken skrevs upp "
            "från 7 till 17 Mkr under 2024, vilket ensamt lyfte soliditeten från -9,3 % till 32,4 %. "
            "Rensat för uppskrivningen är det egna kapitalet cirka -8,8 Mkr. Taxeringsvärdet på 96 Mkr "
            "mot 23,8 Mkr bokfört visar att övervärdet finns – men det är inte likviditet. "
            "¶ Brf Magdalena 4 redovisar skulden per kvadratmeter <i>upplåten</i> bostadsrätt, och i "
            "den ytan ingår föreningens fem bostadsrättslokaler. Räknat enbart på bostadsytan om "
            "2 917 kvm blir skulden 2 266 kr/kvm – fortfarande lågt, men inte lika lågt som "
            "årsredovisningens egen siffra antyder. "
            "** Brf Vinteraxets bruttoskuld är urvalets högsta, men den ska läsas mot 25,92 Mkr i "
            "kassa: nettoskulden är 0,45 Mkr, alltså 256 kr/kvm bostadsrättsyta. Kassan är dock "
            "öronmärkt för det stambyte och den hissupprustning som pågår, och när den är förbrukad "
            "står bruttoskulden kvar. Mäklaren anger 7 223 kr/kvm boarea, en siffra som inte går att "
            "härleda ur årsredovisningen. †† BRF Brunnsvikens Park publicerar ingen årsredovisning. "
            "Låneskulden kommer från Boolis föreningsuppgifter och är slagen ut på totalytan om "
            "1 896 kvm; årsavgiften är hämtad från Booli och är 6 721 kr/mån. "
            "Soliditet, sparande och räntekänslighet går inte att beräkna utan årsredovisningen och "
            "måste begäras in före bud. ‡‡ Brf Montebello 1:s snittränta på 1,72 % är urvalets "
            "lägsta, men den är en ögonblicksbild med kort hållbarhet: de två Swedbanklånen om "
            "5,0 Mkr till 1,130 % och 4,0 Mkr till 2,458 % var bundna till 2026-01-23 respektive "
            "2026-01-28, hela skulden redovisas därför som kortfristig, och januarilånet "
            "villkorsändras enligt förvaltningsberättelsen till tre månaders räntebindning. "
            "Räkna med att snitträntan har stigit väsentligt när ni budar – men också med att "
            "räntekänsligheten på 6,1 % och 2025 års överskott på 1,03 Mkr gör höjningen "
            "hanterbar utan avgiftshöjning. Nettoskulden är 3 794 kr/kvm bostadsrättsyta "
            "(9,0 Mkr i lån mot 1,75 Mkr i kassa), och soliditeten på 83,7 % är redovisad enligt "
            "K2 till anskaffningsvärde utan uppskrivningsfond, med ett taxeringsvärde på 95,4 Mkr "
            "mot 57,5 Mkr bokfört.",
            S["fot"]))
A(Spacer(1, 4 * mm))

A(P("Så ska nyckeltalen läsas", "h3"))
A(P("<b>Skuld per kvm bostadsrättsyta</b> är det mest använda måttet på hur belånad en förening är. Under "
    "ungefär 2 000 kr/kvm räknas som lågt, 2 000–5 000 kr/kvm som normalt och över 8 000–10 000 kr/kvm som "
    "högt. Åtta av föreningarna ligger i det lägsta skiktet: Rådjuret u.p.a, Borren 350, Geten 30 och "
    "Bondetorpet 33 är helt skuldfria, "
    "och Beckbrännaren Mindre 27 (1 294 kr), Magdalena 4 (1 560 kr), Tendern 8 (1 601 kr) och "
    "Nederland mindre 13 (1 775 kr) "
    "ligger klart under 2 000 kr/kvm. Magdalena 4 är den enda av dem där siffran behöver läsas med "
    "en reservation: föreningen räknar per upplåten bostadsrättsyta, och i den ytan ingår fem "
    "bostadsrättslokaler. Räknat enbart på bostadsytan blir skulden 2 266 kr/kvm – fortfarande "
    "i det normala skiktets nedre del, men inte lika lågt som årsredovisningens egen siffra antyder. "
    "HSB Brf Karlsvik 208 på Hantverkargatan 81 hör hemma i samma skikt med 1 356 kr/kvm. "
    "I andra änden ligger nu Brf Vinteraxet på Torstenssonsgatan 8 med 15 015 kr/kvm – nästan "
    "dubbelt så högt som något annat i urvalet – följd av Brf Thuleborg på Tulegatan 25 med "
    "8 421 kr/kvm, BRF Brunnsvikens Park på Pipers väg 165 med cirka 7 640 kr/kvm räknat på "
    "totalytan, och Saltsjöns Hamnkontor med cirka 7 860 kr/kvm räknat på lägenhetsytan. "
    "Brf Montebello 1 på Disponentgatan 6 ligger i det normala skiktets mitt med 4 710 kr/kvm "
    "brutto och 3 794 kr/kvm netto, men är urvalets tydligaste exempel på en skuld i snabb "
    "nedgång: 6 490, 5 949, 5 233 och nu 4 710 kr/kvm bostadsrättsyta för de fyra åren 2022–2025, "
    "driven av 1,0 Mkr i årlig amortering ur den löpande verksamheten. Den föreningen är också "
    "beviset på att en låg skuld och en låg avgift inte är samma sak: avgiften på 767 kr/kvm och "
    "år är urvalets fjärde högsta, och det är just den som betalar av skulden. "
    "Vinteraxet är det fall där bruttosiffran ensam är direkt missvisande: 25,92 Mkr av de "
    "26,37 Mkr som lånats ligger kvar i kassan, öronmärkta för det stambyte och den hissupprustning "
    "som pågår. Nettoskulden är därmed 0,45 Mkr, och bostadsrättens indirekta nettoskuld bara "
    "14 260 kr – lägst av samtliga belånade föreningar. Poängen är att pengarna är intecknade i ett "
    "arbete som ska utföras: när kassan är förbrukad står bruttoskulden kvar, och den ska då bäras "
    "av 25 bostadsrätter. "
    "Notera skillnaden mellan de fyra skuldfria: Geten 30 och Bondetorpet 33 innehar marken med "
    "tomträtt, och där betyder frånvaron av lån inte frånvaron av en framtida kostnad utan att kostnaden "
    "ligger i avgälden i stället för i räntan. Bf Rådjuret u.p.a och Brf Borren 350 är de enda "
    "föreningarna i urvalet som är "
    "både skuldfria och äger marken. Priset för den positionen är detsamma i båda fallen: sparandet är "
    "26 respektive 101 kr/kvm, och det stambyte som återstår – 1997 i Rådjuret, badrumsstammarna från "
    "1991 i Borren 350 – måste därför finansieras med nyupplåning eller avgiftshöjning när det blir "
    "aktuellt. Skuldfriheten är lånekapacitet, inte en fond. Skillnaden är att Borren 350 har byggt upp "
    "1,66 Mkr i kassa och 2,39 Mkr i yttre fond, och att dess soliditet på 97 % till skillnad från "
    "Rådjurets och Johannes Plans inte vilar på någon uppskrivningsfond: byggnaden är bokförd till "
    "12,8 Mkr mot ett taxeringsvärde på 111,2 Mkr."))
A(P("<b>Räntekänsligheten</b> anger hur många procent årsavgiften behöver höjas för att kassaflödet ska "
    "bibehållas om snitträntan stiger en procentenhet. Brf Vinteraxet ligger högst på 16,2 % – "
    "dubbelt så högt som näst högsta noteringen, och två av dess tre SEB-lån om sammanlagt 17,6 Mkr "
    "villkorsändras redan den 28 september 2026. Därefter kommer Brf Thuleborg på 8,5 %, "
    "Brf Johannes Plan 1-3 på 7,72 %, Brf Montebello 1 på 6,1 % och Brf "
    "Skinnarviksberget på 5,80 %; deras snitträntor på 2,64, 2,52 respektive 4,15 % ska ses mot att de "
    "flesta lån villkorsändras inom ett till fyra år. Thuleborg är ytterlighetsfallet: samtliga tre lån "
    "om sammanlagt 15,93 Mkr sätts om under 2026, varför hela skulden också redovisas som kortfristig. "
    "I motsatt ände ligger Brf Magdalena 4 på 2,59 % – lägst av samtliga belånade föreningar i urvalet. "
    "Också där sätts dock 2,5 Mkr av 6,61 Mkr om under 2026, och från en låg nivå: de två lånen låg på "
    "2,56 % mot resterande 4,11 Mkr på 3,80 %. Snitträntan på 3,47 % ska alltså väntas stiga, inte "
    "falla, om inte marknadsräntan går ned – men med den räntekänsligheten motsvarar en hel "
    "procentenhet bara 2,6 % på avgiften. HSB Brf Karlsvik 208 ligger nästan lika lågt på 4,0 % med "
    "urvalets näst lägsta snittränta, 2,43 % – men båda dess Nordealån hade konverteringsdatum "
    "2026-05-19, ett datum som redan passerat, så den räntan är inte längre aktuell och måste "
    "efterfrågas. <b>Urvalets lägsta snittränta är Brf Montebello 1:s 1,72 %</b>, och den är det "
    "renaste exemplet på att en snittränta ska läsas tillsammans med sitt villkorsändringsdatum: "
    "de 5,0 Mkr som löper till 1,130 % var bundna till 2026-01-23 och de 4,0 Mkr som löper till "
    "2,458 % till 2026-01-28, så hela skulden är redovisad som kortfristig och räntan är per "
    "definition historisk när ni läser detta. Skillnaden mot de andra föreningarna med nära "
    "förestående omsättning är att Montebello 1 har marginalen att bära den: en hel procentenhet "
    "kostar 90 tkr mot ett överskott på 1,03 Mkr."))
A(P("<b>Sparandet</b> visar hur många kronor per kvadratmeter föreningen får över till framtida underhåll. "
    "Brf Beckbrännaren Mindre 27:s negativa sparande 2025 (-252 kr/kvm) är en engångseffekt av att hela "
    "fönsterrenoveringen kostnadsfördes samma år; åren dessförinnan låg den på 92–180 kr/kvm. "
    "<b>Brf Montebello 1:s 626 kr/kvm är urvalets starkaste</b>, och den enda i urvalet som stigit "
    "fyra år i rad utan avbrott: 426, 496, 527 och 626 kr/kvm för 2022–2025. Den siffran är "
    "baksidan av den höga avgiften – kassaflödet från den löpande verksamheten var 1,11 Mkr på en "
    "omsättning om 2,77 Mkr, och 1,0 Mkr av det gick till amortering. Brf Johannes "
    "Plan 1-3:s 382 kr/kvm är näst starkast. Brf Thuleborgs 214 kr/kvm är den tydligaste "
    "förbättringen i urvalet: sparandet gick från -108 kr/kvm 2024 till +214 kr 2025 när räntorna föll "
    "och avgiften hade höjts. Brf Magdalena 4:s 57 kr/kvm är urvalets näst lägsta positiva sparande "
    "och den tydligaste svagheten i en i övrigt välskött förening: 243 tkr per år ska bära en "
    "fasadrenovering som ligger 2027. Det förklarar både avgiftshöjningen på 6 % från maj 2026 och "
    "det nya lånet om 500 tkr i mars samma år. Brf Vinteraxets -291 kr/kvm är urvalets lägsta, men "
    "det är en avsiktlig effekt: renoveringskostnader som inte kunnat aktiveras har belastat "
    "resultatet direkt med 2,25 Mkr, och styrelsen skriver själv att det fortsätter till hösten "
    "2026. HSB Brf Karlsvik 208:s +201 kr/kvm är stabilt och stigande – 133, 155, 187 och 201 kr "
    "de fyra senaste åren."))
A(P("<b>Soliditet på 0 %</b>, som i Brf Skinnarviksberget, betyder att det bokförda egna kapitalet är "
    "förbrukat – här -4,9 Mkr. I gamla föreningar som förvärvade fastigheten billigt och sedan lånat till "
    "underhåll är det delvis en bokföringseffekt och inte samma sak som att föreningen är på obestånd. Men "
    "det innebär att det inte finns någon bokförd buffert, och det försämrar villkoren vid nyupplåning – "
    "vilket är relevant just när ett stambyte närmar sig."))
A(P("<b>Uppskrivningsfonder</b> förekommer i tre av föreningarna och ska räknas bort innan soliditeten "
    "jämförs. Brf Johannes Plan 1-3 har skrivit upp 71,0 Mkr, Bf Rådjuret u.p.a 17,0 Mkr och Brf "
    "Thuleborg 17,0 Mkr. För Thuleborg är effekten störst i förhållande till storleken: utan "
    "uppskrivningen är det egna kapitalet cirka -8,8 Mkr i stället för +8,2 Mkr. En uppskrivning är "
    "inte fusk – marken är taxerad till 65 Mkr – men den ger föreningen varken likviditet eller "
    "pantutrymme, och det är de två sakerna som avgör om ett underhållsprojekt kan finansieras utan "
    "avgiftshöjning. Brf Montebello 1 är motexemplet som visar vad skillnaden är värd: soliditeten "
    "på 83,7 % är redovisad enligt K2 till anskaffningsvärde utan en krona i uppskrivning, "
    "byggnaden står bokförd till 57,5 Mkr mot ett taxeringsvärde på 95,4 Mkr, och av "
    "fastighetsinteckningarna om 21,75 Mkr är bara 9,0 Mkr utnyttjade – 12,75 Mkr i pantutrymme "
    "står alltså kvar, utöver 4,32 Mkr i yttre fond och 1,75 Mkr i kassa. Det är den kombination "
    "som gör att ett kommande stambyte kan lånefinansieras utan dramatik."))
A(Spacer(1, 3 * mm))

A(P("Intäktsstruktur – den underskattade risken", "h3"))
_i = [["Förening", "Årsavgifternas andel av rörelseintäkterna", "Innebörd"]]
_i += [
 ["Brf Thuleborg", "99,3 %", "Inga lokaler alls. Hela intäktsbasen kommer från de 27 lägenheterna. "
  "Ingen vakansrisk – men heller ingen hyresintäkt som kan bära räntan, vilket är en del av "
  "förklaringen till urvalets högsta avgift."],
 ["Brf Nederland mindre 13", "99,1 %", "Inga lokaler alls. Hela intäktsbasen kommer från de sju "
  "medlemmarna – renast struktur i urvalet, och ingen dold exponering."],
 ["Brf Magdalena 4", "97,3 %", "Hyresintäkterna är bara 34 tkr av 2,58 Mkr. Men 772 tkr av "
  "årsavgifterna – 31 % av intäkterna – betalas av fem bostadsrättslokaler, varav en innehas av "
  "Sverigefinska Riksförbundet. En lokalinnehavare betalar avgift oavsett vakans, vilket är klart "
  "tryggare än en hyresgäst; risken är obestånd, inte tomma lokaler."],
 ["Brf Tendern 8", "91,2 %", "Nästan ingen exponering mot lokalhyresmarknaden. Avgiften speglar de "
  "faktiska kostnaderna."],
 ["Brf Borren 350", "69,5 %", "Två lokaler (301 tkr) och åtta p-platser (150 tkr) står för 27 % av "
  "intäkterna. Måttlig och hanterbar exponering: även ett totalt hyresbortfall skulle motsvara en "
  "avgiftshöjning på cirka 40 %, inte en fördubbling."],
 ["Brf Skinnarviksberget", "58,8 %", "Fem lokaler och 28 garageplatser bär drygt 40 % av intäkterna."],
 ["Brf Beckbrännaren Mindre 27", "44,0 %", "Hyresintäkterna från lokalerna (961 tkr) överstiger samtliga "
  "årsavgifter (781 tkr). Det förklarar den mycket låga avgiften – och utgör den största enskilda risken."],
 ["Brf Vinteraxet", "77,6 %", "Tre hyresrätter (304 tkr) och en lokal (51 tkr) står för 22 % av "
  "intäkterna. Måttlig exponering – men hyresrätterna kan omvandlas till bostadsrätter, vilket "
  "snarare stärker föreningen."],
 ["Brf Johannes Plan 1-3", "40,7 %", "Fyra lokaler om 712 kvm står för merparten av intäkterna. "
  "Vakansrisken slår hårt."],
 ["Bf Rådjuret u.p.a", "40,7 %", "Sex lokaler (196 kvm) och en hyresrätt gav 733 tkr mot 574 tkr i "
  "årsavgifter. Fyra av sex lokalkontrakt löper ut 2026-09-30 och tre av dem hyrs av samma bolag. "
  "Det är förklaringen till avgiften på 1 449 kr – och den enskilt största risken i objektet."],
 ["Brf Geten 30", "ca 47 %*", "Tre lokaler (2,29 Mkr), garage (0,66 Mkr) och en hyresrätt (0,11 Mkr) "
  "bär drygt halva intäktsbasen. Andelen är beräknad av oss ur byråns uppgifter."],
 ["HSB Brf Karlsvik 208", "38,4 %", "Nio lokaler gav 2 524 tkr i hyra mot 2 023 tkr i samtliga "
  "årsavgifter – lokalerna drar alltså in mer än medlemmarna. Lägsta andelen i hela urvalet, och "
  "hela förklaringen till avgiften på 375 kr/kvm och år."],
 ["Brf Montebello 1", "52,9 %", "ICA-lokalen om 332 kvm drar in 887 598 kr – 32 % av intäkterna "
  "och 2 673 kr/kvm och år, alltså en marknadsmässig hyra och inte ett gammalt underprissatt "
  "kontrakt. Därtill en hyresrätt om 62 kvm (105 tkr) och p-platser (26 tkr). Rensat för en "
  "engångspost om 230 tkr i återbetald moms är årsavgifternas andel 57,7 %. Måttlig exponering: "
  "ett totalt hyresbortfall skulle motsvara cirka 60 % avgiftshöjning. Notera att avgiften ändå "
  "är urvalets fjärde högsta – här subventionerar lokalen inte medlemmarna utan finansierar "
  "1,0 Mkr i årlig amortering."],
]
A(tabell(_i, [W * 0.26, W * 0.20, W * 0.54]))
A(Spacer(1, 3 * mm))
A(P("En låg avgift som vilar på lokalhyror är inte gratis – den är en position i den kommersiella "
    "fastighetsmarknaden som ni tar utan att välja den. HSB Brf Karlsvik 208, Brf Beckbrännaren "
    "Mindre 27, Brf Johannes "
    "Plan 1-3 och Bf Rådjuret u.p.a har alla en intäktsbas där mindre än hälften kommer från "
    "medlemmarna, och Karlsvik 208 är ytterlighetsfallet med 38,4 %. Fördelen är verklig "
    "så länge lokalerna är uthyrda; nackdelen är att en period av vakanser tvingar fram avgiftshöjningar "
    "som saknar motsvarighet i föreningens egna kostnader. Kontrollera hyreskontraktens löptider och "
    "hyresgästernas verksamhet innan bud. För Bf Rådjuret u.p.a är det inte en teoretisk fråga: fyra av "
    "sex lokalkontrakt löper ut 2026-09-30, alltså innan ni hinner tillträda. Brf Montebello 1 på "
    "Disponentgatan 6 är det mest lärorika fallet i tabellen, eftersom det bryter mönstret: "
    "ICA-lokalen drar in 32 % av intäkterna, men avgiften är ändå urvalets fjärde högsta. "
    "Lokalhyran går alltså inte till att hålla avgiften nere utan till att amortera 1,0 Mkr per år "
    "och till urvalets högsta sparande. Det är ett medvetet val av styrelsen, och det gör "
    "vakansrisken lättare att bära än i de fyra föreningarna ovan – där ett hyresbortfall skulle "
    "träffa en avgift som redan är kalibrerad till lokalintäkten, träffar det här ett överskott. "
    "Det enda objektet där intäktsstrukturen inte går att bedöma alls är BRF Brunnsvikens Park på "
    "Pipers väg 165, som inte har några hyresrätter men heller ingen publicerad årsredovisning."))


# ---- 6..12  Objektsavsnitt
def objektsavsnitt(o, nr):
    out = []
    out.append(PageBreak())
    out.append(bandrubrik("%s — %s" % (o["namn"], o["omrade"].split(",")[0]), str(nr)))
    out.append(Spacer(1, 3.5 * mm))

    flagga = ""
    if not o["mark_ok"]:
        flagga = ("<font color='#9B2C2C'><b>Uppfyller inte kravet på att föreningen ska äga marken – "
                  "redovisas kortfattat.</b></font><br/>")
    out.append(Paragraph("%s<b>%s</b> &nbsp;·&nbsp; %s &nbsp;·&nbsp; Mäklare: %s" %
                         (flagga, o["rubrik"], o["forening"], o["maklare"]), S["pS"]))
    out.append(Spacer(1, 2.5 * mm))
    out.append(bildrad(o["slug"], BILDTEXT[o["slug"]]))
    out.append(Spacer(1, 3.5 * mm))

    # faktablock i två kolumner
    v = [["Utgångspris", kr(o["utgangspris"]) if o["utgangspris"] else "Ej angivet i annonsen"],
         ["Pris per kvm boarea", (num(o["kvm_pris"]) + " kr") if o["kvm_pris"] else "–"],
         ["Boarea / biarea", "%s kvm%s" % (num(o["boarea"]),
                                           (" + %s kvm" % num(o["biarea"])) if o["biarea"] else "")],
         ["Rum", o["rum"] + " rum och kök"],
         ["Månadsavgift", "%s (%s kr/kvm/år)%s" % (kr(o["avgift"]), num(o["avgift_kvm_ar"]),
                                                   o.get("avgift_anm", ""))],
         ["Driftkostnad", kr(o["drift"]) + ("/mån" if o["drift"] else " (ej redovisad)")],
         ["Våning", o["vaning"]],
         ["Hiss / uteplats", "%s / %s" % (o["hiss"], o["balkong"])],
         ["Ljusinsläpp", "%s – %s" % (o["ljus_betyg"], o["ljus_kort"])]]
    h = [["Byggår", o["byggar"]],
         ["Energiprestanda", o["energi"]],
         ["Förening", o["forening"]],
         ["Org.nr", o["orgnr"]],
         ["Markupplåtelse", o["mark"]],
         ["Föreningens storlek", o["storlek_forening"]],
         ["Annons (byrå)", o["maklare"]],
         ["Underlagets årtal", o["ar_ar"]],
         ["Grön utblick", _gronbetyg[o["slug"]]]]

    def minitab(rows, bredd):
        data = [[Paragraph("<b>%s</b>" % a, S["cell"]), Paragraph(b_, S["cell"])] for a, b_ in rows]
        t = Table(data, colWidths=[bredd * 0.42, bredd * 0.58])
        t.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 2.6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINJE),
            ("BOX", (0, 0), (-1, -1), 0.6, LINJE),
            ("BACKGROUND", (0, 0), (0, -1), LJUS2),
        ]))
        return t

    kolbredd = (W - 4 * mm) / 2
    wrap = Table([[minitab(v, kolbredd), minitab(h, kolbredd)]],
                 colWidths=[kolbredd, kolbredd])
    wrap.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("RIGHTPADDING", (0, 0), (0, 0), 4 * mm),
                              ("RIGHTPADDING", (1, 0), (1, 0), 0),
                              ("TOPPADDING", (0, 0), (-1, -1), 0),
                              ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    out.append(wrap)

    out.append(P("Bostaden", "h2"))
    out.append(P(o["skick"]))
    out.append(P("<b>Utsikt och närmiljö.</b> " + o["utsikt"]))
    out.append(P("<b>Ljusinsläpp (%s).</b> %s" % (o["ljus_betyg"], o["ljus"])))

    out.append(P("Föreningens ekonomi", "h2"))
    nk = o["nyckeltal"]
    half = (len(nk) + 1) // 2
    rows = []
    for i in range(half):
        a = nk[i]
        b_ = nk[i + half] if i + half < len(nk) else ("", "")
        rows.append([a[0], a[1], b_[0], b_[1]])
    out.append(tabell([["Nyckeltal", "Värde", "Nyckeltal", "Värde"]] + rows,
                      [W * 0.30, W * 0.20, W * 0.30, W * 0.20],
                      align={1: "RIGHT", 3: "RIGHT"}))
    out.append(Spacer(1, 2.5 * mm))
    out.append(P("<b>Utfört underhåll.</b> " + o["underhall_gjort"], "pS"))
    out.append(P("<b>Planerat underhåll.</b> " + o["underhall_plan"], "pS"))

    out.append(P("Styrkor", "h2"))
    for b_ in o["styrkor"]:
        out.append(Paragraph(b_, S["li"], bulletText="\u2713"))

    out.append(P("Risker och frågetecken", "h2"))
    for rubrik, niva, txt in o["risker"]:
        farg = RISKCOL[niva].hexval().replace("0x", "#")
        out.append(Paragraph(
            '<font color="%s"><b>%s</b></font>  <b>%s.</b> %s'
            % (farg, niva.upper(), fyll(rubrik, o), fyll(txt, o)), S["li"], bulletText="▸"))

    out.append(P("Prisbild och rimligt pris", "h2"))
    m = o["meta"]
    out.append(P("Jämförelseobjekten är hämtade ur %s, inom %s och ±%d %% av "
                 "bostadens boarea samt ±1 rum. %s Varje objekt är därefter räknat om "
                 "till den här bostadens egenskaper: boarea, byggnadsepok, hiss, balkong, "
                 "öppen spis, våningsplan och tid. Tabellen visar de tio närmaste; "
                 "percentilerna nedan räknas på alla %d."
                 % (VL.las_pool()[VL.OBJ[o["slug"]]["pool"]]["namn"],
                    ("de senaste %d månaderna" % m["fonster"]),
                    round(m["band"] * 100),
                    ("Fönstret är vidgat från sex månader eftersom underlaget annars "
                     "inte räcker, och det ska läsas som en osäkerhetsmarkering. "
                     if m["vidgat_tid"] else ""),
                    m["n"]), "pS"))
    _j = [["Jämförelseobjekt", "Yta", "Våning", "Byggår", "Slutpris", "kr/kvm", "Justerat", "Datum"]]
    for r in sorted(o["jmf"], key=lambda r: abs(r["boa"] - o["boarea"]))[:10]:
        _j.append([r["adress"], "%s kvm" % num(r["boa"]),
                   ("vån %s" % num(r["vaning"])) if r["vaning"] is not None else "–",
                   str(r["byggar"] or "–"), kr(r["pris"]), num(r["kvm"]),
                   kr(r["just"]), r["datum"]])
    out.append(tabell(_j, [W * 0.24, W * 0.09, W * 0.08, W * 0.08, W * 0.13, W * 0.11,
                           W * 0.14, W * 0.13],
                      align={1: "RIGHT", 4: "RIGHT", 5: "RIGHT", 6: "RIGHT", 7: "CENTER"},
                      fontsize=7.4))
    if m["hus_n"]:
        _h = sorted(m["hus"], key=lambda r: r["datum"], reverse=True)
        _txt = ", ".join("%s, %s kvm, %s" % (r["datum"], num(r["boa"]), kr(r["pris"]))
                         for r in _h[:4])
        if m["hus_viktat"]:
            out.append(faktaruta("Sålda i samma hus – väger tyngre än övriga", [
                "%s. Omräknade till den här bostadens storlek och skick motsvarar de "
                "<b>%s</b>, mot %s för jämförelseobjekten i stort."
                % (_txt, kr(m["hus_med"]), kr(o["pris_med"])),
                "En försäljning i samma trapphus har samma läge, hus, förening, epok och "
                "hiss som bostaden vi värderar – bara lägenheten skiljer. Med %d sålda i "
                "huset väger de därför fyra gånger så tungt som en rad ur poolen i övrigt, "
                "och prisbilden ovan är räknad med den vikten." % m["hus_n"]]))
        else:
            out.append(faktaruta("Såld i samma hus – redovisad vid sidan av", [
                "%s. Omräknad till den här bostadens storlek och skick motsvarar den "
                "<b>%s</b>, mot %s för jämförelseobjekten i stort – en skillnad på %+.0f %%."
                % (_txt, kr(m["hus_med"]), kr(o["pris_med"]),
                   100 * (m["hus_med"] / o["pris_med"] - 1)),
                "Det är den mest närliggande jämförelsen som finns, men det är en enda "
                "försäljning, och underlaget säger inte om den speglar en ovanligt fin "
                "bostad, en ovanligt ivrig köpare eller marknadsnivån. Den får därför inte "
                "styra prisbilden ovan – den redovisas så att avvikelsen syns."]))
        out.append(Spacer(1, 2.5 * mm))
    out.append(P(fyll(o["pris_motiv"], o) + " " + slutsats(o)))
    out.append(P("<b>Renoveringsbehov.</b> " + fyll(o["renovering"], o)))
    out.append(Spacer(1, 2 * mm))

    up = o["utgangspris"]
    if up:
        diff = o["mid"] - up
        tredje = ("<font size=8 color='#FFFFFF'>MOT UTGÅNGSPRIS</font><br/>"
                  "<font size=15 color='#FFFFFF'><b>%s Mkr %s</b></font>" %
                  (num(abs(diff) / 1e6, 2), "över" if diff > 0 else "under"))
    else:
        tredje = ("<font size=8 color='#FFFFFF'>MOT UTGÅNGSPRIS</font><br/>"
                  "<font size=11 color='#FFFFFF'><b>Inget utgångspris</b></font>")
    _intervall = "%s – %s" % (kr(o["pris_lag"]), kr(o["pris_hog"]))
    _st = 15 if len(_intervall) <= 24 else 13
    dom = Table([[
        Paragraph("<font size=8 color='#FFFFFF'>RIMLIGT SLUTPRIS</font><br/>"
                  "<font size=%d color='#FFFFFF'><b>%s</b></font>" % (_st, _intervall), S["cell"]),
        Paragraph("<font size=8 color='#FFFFFF'>VÅRT TAKBUD</font><br/>"
                  "<font size=15 color='#FFFFFF'><b>%s</b></font>" % kr(o["pris_tak"]), S["cell"]),
        Paragraph(tredje, S["cell"]),
    ]], colWidths=[W * 0.38, W * 0.28, W * 0.34], rowHeights=[15 * mm])
    dom.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), MORK),
        ("LINEAFTER", (0, 0), (-2, -1), 0.7, ACCENT),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
    ]))
    out.append(dom)
    out.append(Spacer(1, 2 * mm))
    out.append(Paragraph("Booli: %s &nbsp;|&nbsp; %s: %s" %
                         (o["url_booli"], o["maklare"], o["url_byra"]), S["fot"]))
    return out


for s_ in RANK:
    for fl in objektsavsnitt(BY_SLUG[s_], AVSNITTSNR[s_]):
        A(fl)

# ---- Sålda sedan underlaget samlades in
A(bandrubrik("Sålda sedan underlaget samlades in", str(NR_SALD)))
A(Spacer(1, 5 * mm))
A(P("%s av de %s bostäderna gick ur marknaden %s, alltså efter att underlaget till den "
    "förra versionen samlades in och innan den här kördes. De går inte längre att köpa och "
    "ligger därför inte kvar i rangordningen. Deras underlag är behållet, och det av två "
    "skäl: de är numera slutpriser i precis de kvarter vi jämför mot och ingår i "
    "jämförelseunderlaget för de bostäder som är kvar, och de är det enda facit vi har på "
    "hur väl bedömningarna faktiskt träffar."
    % (ORD(len(SALD)).capitalize(), ORD(len(OBJ)), SALD_PERIOD), "lead"))
_sa = [["Objekt", "Utgångspris", "Slutpris", "Mot utgång", "Modellens median", "Modellfel", "Såld"]]
for s_ in SALD:
    o = BY_SLUG[s_]
    f = VL.OBJ[s_]
    b = _B["per"][s_]
    _sa.append([o["namn"], kr(f["utgangspris"]), kr(f["slutpris"]),
                salda.fakta(s_)["diff"] or "–", kr(b["median"]),
                "%+.0f %%" % b["fel"], salda.fakta(s_)["borttagen"]])
A(tabell(_sa, [W * 0.21, W * 0.13, W * 0.13, W * 0.11, W * 0.15, W * 0.12, W * 0.12],
         align={1: "RIGHT", 2: "RIGHT", 3: "RIGHT", 4: "RIGHT", 5: "RIGHT", 6: "CENTER"}))
A(Spacer(1, 3 * mm))
A(P("Kolumnen längst till höger är rapportens eget prov, och medianen i kolumnen bredvid är "
    "räknad <i>utan</i> bostadens egen affär i poolen — annars hade modellen fått se facit "
    "innan den gissade, och provet vore inget prov. %s Det säger två saker. Att prisbilden i "
    "de här kvarteren går att räkna fram med rimlig träffsäkerhet, och att en enskild "
    "budgivning ändå kan sluta var som helst: %s. Ett intervall är en förväntan om ett "
    "normalutfall, inte ett tak för vad någon annan är beredd att betala."
    % (BACKTEST_MENING, YTTERFALL_MENING), "p"))
A(Spacer(1, 2 * mm))
A(P("%s Utgångspriserna i det här segmentet är satta för att dra folk till visning, inte för "
    "att beskriva vad bostaden kostar. Räkna med att betala över utgång, och läs modellens "
    "intervall och inte annonsen som utgångspunkt för vad som är rimligt."
    % OVER_UTGANG_MENING, "p"))
A(PageBreak())

A(PageBreak())

# ---- 13. Rekommendation och budstrategi
A(bandrubrik("Rekommendation och budstrategi", str(NR_REK)))
A(Spacer(1, 5 * mm))
A(P("Utgångsläget är ett annat än i förra versionen. %s av %s bostäder såldes %s, däribland "
    "Folkungagatan 118 som låg först i rangordningen. %s återstår, och av dem faller en bort "
    "på formell grund: Katarina Bangata 33 innehas med tomträtt, vilket bryter mot ert "
    "grundkrav."
    % (ORD(len(SALD)).capitalize(), ORD(len(OBJ)), SALD_PERIOD,
       ORD(len(RANK)).capitalize()), "lead"))
A(P("Prisbilderna nedan kommer ur modellen och inte ur en handbedömning. Den räknar om "
    "jämförbara slutpriser i bostadens eget kvarter till dess storlek, byggnadsepok, "
    "våningsplan och utrustning, och redovisar intervallet som 25:e till 75:e percentilen. "
    "Mot de %s sålda objekten träffar den i snitt inom %s %%, och varje siffra går att spåra "
    "tillbaka till namngivna försäljningar."
    % (ORD(_B["n"]), num(_B["medelfel"], 1))))
A(Spacer(1, 2 * mm))

A(P("Om ni bara ska lägga bud på ett objekt", "h2"))
A(P("<b>Disponentgatan 6.</b> Den är urvalets bäst underbyggda värdering och dess bästa "
    "affär, och de två hänger ihop. Sex lägenheter i samma hus har sålts sedan januari 2025, "
    "vilket gör prisbilden ovanligt säker: de pekar på %s, och modellen landar på %s. Det "
    "lämnar omkring 2 Mkr av er ram — mest i urvalet — för en bostad som inte kräver en enda "
    "renovering."
    % (kr(BY_SLUG["disponentgatan6"]["meta"]["hus_med"]),
       kr(BY_SLUG["disponentgatan6"]["pris_med"]))))
A(P("Bostaden uppfyller dessutom kravlistan rakare än någon annan: vindsvåning högst upp med "
    "hiss ända fram, fönster åt två väderstreck, balkong rakt ut mot Mälaren, tre riktiga rum "
    "med två stora sovrum. Brf Montebello 1 äger marken, har urvalets högsta sparande "
    "(626 kr/kvm), amorterar 1,0 Mkr om året av egen kraft, och stambytet är gjort — samtliga "
    "V/A-stammar och elledningar byttes vid ombyggnaden 1986."))
A(P("Två invändningar står kvar. Avgiften på 5 613 kr är urvalets fjärde högsta och går inte "
    "att förhandla bort — det är den som betalar amorteringen. Och hela lånestocken om 9,0 Mkr "
    "villkorsändrades i januari 2026 från 1,72 %, urvalets lägsta ränta, så den räntan är "
    "historisk när ni budar. Begär besked om vad den sattes om till innan ni lägger bud."))
A(Spacer(1, 2 * mm))

A(P("Om ni vill lägga bud på flera", "h2"))
A(P("<b>Bellmansgatan 15</b> är den intressantaste och den osäkraste. Modellen säger %s, men "
    "en lägenhet i samma hus — 69 kvm, ett plan ned — gick i juni för 12,6 Mkr, vilket omräknat "
    "motsvarar %s för den här bostaden. Det är 32 %% över modellens median, och underlaget "
    "säger inte om den affären speglar en ovanligt påkostad lägenhet, en ovanligt ivrig köpare "
    "eller helt enkelt husets rätta nivå. <b>Den frågan måste besvaras före bud</b>, och den "
    "besvaras enklast genom att be mäklaren förklara just den försäljningen. Faller svaret ut "
    "åt husets håll är bostaden värd betydligt mer än modellen säger; faller det åt köparens "
    "håll är modellen rätt."
    % (kr(BY_SLUG["bellmansgatan15"]["pris_med"]),
       kr(BY_SLUG["bellmansgatan15"]["meta"]["hus_med"]))))
A(P("Bortsett från den frågan är objektet starkt: två balkonger åt skilda håll ger både "
    "grönskan och takåsarna, våning 5 av 6 med hiss, föreningen äger marken och har urvalets "
    "lägsta räntekänslighet bland de belånade. Priset för den balansen är att bostaden i dag "
    "ger ett sovrum, och att stammarna aldrig bytts i ett hus från 1929."))
A(P("<b>Heleneborgsgatan 38</b> ger urvalets bästa utblick — Riddarfjärden och Stadshuset åt "
    "ett håll, Långholmens klippor åt det andra — i en helt skuldfri förening som äger marken. "
    "Problemet är priset. Modellen säger %s och budtaket %s, vilket ligger över er ram på "
    "12,0 Mkr. Det är alltså inte bostaden som är fel värderad utan pengarna som tar slut. "
    "Lägg därtill att de rum som bär utsikten vetter mot norr, och att årsredovisningen och "
    "mäklarens frågedokument ger olika besked om vad som är planerat de närmaste två åren."
    % (kr(BY_SLUG["heleneborgsgatan38"]["pris_med"]),
       kr(BY_SLUG["heleneborgsgatan38"]["pris_tak"]))))
A(P("<b>Pipers väg 165</b> är det enda objektet som uppfyller båda era miljökriterier utan "
    "kompromiss och ändå lämnar ett par miljoner av ramen: 112 + 12 kvm över två plan, 2,90 m "
    "takhöjd, snedtak med takfönster, balkong rakt ut i föreningens trädgård med fruktträd, i "
    "utkanten av Nationalstadsparken. Men underlaget är urvalets tunnaste. Bergshamra gav bara "
    "trettiofyra jämförbara försäljningar, och modellen har fått vidga tidsfönstret till arton "
    "månader för att över huvud taget få fem jämförelseobjekt — därav det breda intervallet "
    "%s–%s. Avgiften visade sig dessutom vara 6 721 kr och inte de 5 100 kr en tidigare version "
    "härledde, vilket flyttar objektet från urvalets billigare halva till dess dyrare. Objektet "
    "ligger som \u2019på förhand\u2019 och är inte till salu."
    % (kr(BY_SLUG["pipersvag165"]["pris_lag"]), kr(BY_SLUG["pipersvag165"]["pris_hog"]))))
A(Spacer(1, 2 * mm))

A(P("Gränsfall", "h2"))
A(P("<b>Kvarngatan 22</b> och <b>Tulegatan 25</b> hamnar båda strax över ramen: budtaken %s "
    "respektive %s mot 12,0 Mkr. Båda värderingarna vilar på tre försäljningar i respektive "
    "hus, vilket gör dem ovanligt väl underbyggda — och båda landar något lägre än vad poolen "
    "i övrigt skulle ha gett. Kvarngatan saknar hiss i ett hus från 1840 och värms med "
    "direktverkande el som ni betalar själva; Tulegatan har urvalets högsta föreningsskuld och "
    "högsta avgift, och hela lånestocken sätts om under 2026. Buda bara om ni får räntebesked "
    "först."
    % (kr(BY_SLUG["kvarngatan22"]["pris_tak"]), kr(BY_SLUG["tulegatan25"]["pris_tak"]))))
A(P("<b>Atlasgatan 11</b> är det motsatta fallet: utgångspriset på %s ligger tydligt under "
    "modellens %s, alltså ett lockpris som kommer att budas upp. Föreningens ekonomi är "
    "urvalets starkaste. Men bostaden är 2,5 rum på våning 2 av 5 mot en sluten gård, och "
    "ljuset är urvalets svagaste — det enda av era kriterier som inte går att renovera fram. "
    "Gå på visning både mitt på dagen och sent på eftermiddagen innan ni bestämmer er."
    % (kr(BY_SLUG["atlasgatan11"]["utgangspris"]), kr(BY_SLUG["atlasgatan11"]["pris_med"]))))
A(Spacer(1, 2 * mm))

A(P("Vad vi avråder från", "h2"))
A(P("<b>Bastugatan 55.</b> Bostaden i sig är urvalets mest attraktiva — översta våningen, "
    "utsikt åt tre väderstreck över Riddarfjärden, takterrass, öppen spis. Men priset har "
    "sprungit ifrån den. Modellen säger %s–%s, och en lägenhet i samma hus som såldes i april "
    "motsvarar %s omräknat. Budet står på 10,4 Mkr, alltså omkring 15 %% över vad husets egen "
    "försäljning pekar på. Lägg därtill negativt eget kapital på -4,9 Mkr, urvalets högsta "
    "avgift efter en höjning på 11,7 %%, och en stambytesförstudie som startar 2026 — vår "
    "uppskattning av andelen i ett kommande stambyte är 1,15–1,7 Mkr för den här lägenheten. "
    "Följ budgivningen, men gå inte in i den."
    % (kr(BY_SLUG["bastugatan55"]["pris_lag"]), kr(BY_SLUG["bastugatan55"]["pris_hog"]),
       kr(BY_SLUG["bastugatan55"]["meta"]["hus_med"]))))
A(P("<b>Mjölnarvägen 26</b> har den vackraste utsikten i hela urvalet och det sämsta priset. "
    "Utgångspriset på %s förutsätter att Kvarnholmen betalar omkring 125 000 kr/kvm; modellen "
    "landar på %s, alltså en tredjedel lägre. Därtill kommer att sju medlemmar delar på allt i "
    "ett hus från 1913 med 227 tkr i kassa. Lägg gärna ett bud i nivå med modellen och var "
    "beredd att gå därifrån."
    % (kr(BY_SLUG["mjolnarvagen26"]["utgangspris"]), kr(BY_SLUG["mjolnarvagen26"]["pris_med"]))))
A(P("<b>Katarina Bangata 33</b> utgår på formell grund: fastigheten innehas med tomträtt och "
    "avgäldsavtalet omförhandlas 2028. Se avsnitt %d. Utöver det ligger utgångspriset %s över "
    "modellens bedömning, ett rum saknar fönster men räknas in i boytan, och areauppgifterna "
    "spretar mellan 70, 80 och 90 kvm i olika handlingar."
    % (AVSNITTSNR["katarinabangata33"],
       kr(BY_SLUG["katarinabangata33"]["utgangspris"]
          - BY_SLUG["katarinabangata33"]["pris_med"]))))
A(Spacer(1, 3 * mm))

A(P("Budstrategi i praktiken", "h2"))
_bs = [["Objekt", "Startbud", "Riktbud", "Takbud", "Kommentar"]]
_kom = {
 "disponentgatan6": "Anmäl intresse omgående – ligger som 'snart till salu' utan pris och utan "
                    "visningstider. Begär privat visning, besked om vad de 9,0 Mkr sattes om "
                    "till i januari 2026, underhållsplanen i sin helhet och ICA-kontraktets "
                    "löptid.",
 "heleneborgsgatan38": "Budtaket ligger över er ram – det är budgeten som binder, inte "
                       "värderingen. Begär underhållsplanen 2022–2071 i original och "
                       "styrelsens besked om fasad, källarrör och värmesystem.",
 "bellmansgatan15": "Huvudvisning 27–28 september. Be mäklaren förklara försäljningen i huset "
                    "på 182 600 kr/kvm i juni 2026 – den frågan avgör om bostaden är värd "
                    "modellens nivå eller väsentligt mer. Begär också filmningsprotokollet från "
                    "stamspolningen och finansieringen av fasadrenoveringen 2027.",
 "kvarngatan22": "Inget utgångspris efter {dagar} dagar. Begär säljarens prisförväntan skriftligen, "
                 "elkostnaden för ett helt år, radonprotokoll efter saneringen 2022 och "
                 "styrelsens tidplan för relining.",
 "pipersvag165": "Inte till salu. Anmäl intresse och begär privat visning. Lägg inget bud innan "
                 "årsredovisning och energideklaration är inhämtade – underlaget är urvalets "
                 "tunnaste och hela bedömningen kan förskjutas av dem.",
 "atlasgatan11": "Lockpris som kommer att budas upp. Avgör ljusfrågan på plats innan ni "
                 "bestämmer budtak, och begär ritning på ombyggnaden till tre rum.",
 "tulegatan25": "Pris på begäran. Begär räntebesked för de tre lånen som sätts om under 2026 "
                "innan bud, samt vad vattenskadan i december 2025 kostade.",
 "mjolnarvagen26": "Bjud i nivå med modellen och var beredd att gå därifrån. Begär "
                   "energideklaration, som saknas helt i underlaget.",
 "bastugatan55": "Avråder. Följ budgivningen men buda inte – budet ligger redan över husets "
                 "egen prisbild.",
 "katarinabangata33": "Utgår: tomträtt.",
}
for s_ in RANK:
    o = BY_SLUG[s_]
    start = o["pris_lag"] - 400000
    if o["utgangspris"]:
        start = max(o["utgangspris"], start)
    _bs.append([o["namn"], kr(start), kr(int(o["pris_med"])), kr(o["pris_tak"]),
                fyll(_kom[s_], o)])
A(tabell(_bs, [W * 0.185, W * 0.115, W * 0.115, W * 0.115, W * 0.47],
         align={1: "RIGHT", 2: "RIGHT", 3: "RIGHT"}))
A(Paragraph("Startbud är det högre av utgångspriset och riktbudet minus 400 tkr; "
            + UTAN_PRIS_ANDEL + " objekt saknar utgångspris helt. "
            "Riktbudet är modellens median, alltså det "
            "förväntade normalutfallet. Takbudet är J_hög plus preferenspåslaget för högt läge "
            "– 4 % för översta våningen, 2 % för näst översta – och är en utsaga om vad ni är "
            "beredda att bjuda, inte om vad marknaden betalar. Marknaden i underlaget betalar "
            "nämligen inget alls för höjd: medianpriset per kvadratmeter är platt från plan två "
            "och uppåt, och det enda som syns är ett avdrag på cirka 6 % för gatuplan. Det är "
            "goda nyheter — ni konkurrerar inte med en budgivarskara som jagar samma egenskap, "
            "så påslaget är en beredskap ni sällan behöver använda. Alla belopp avser "
            "köpeskilling.", S["fot"]))

A(PageBreak())


A(bandrubrik("Att kontrollera före bud", str(NR_CHECK)))
A(Spacer(1, 5 * mm))
A(P("Gemensamt för alla objekt", "h2"))
for _b in [
 "Begär den senaste årsredovisningen och stadgarna om de inte redan är publicerade – det gäller "
 "särskilt Katarina Bangata 33 och Pipers väg 165, där ingen av dem finns öppet tillgänglig.",
 "Fråga styrelsen skriftligen om beslutade eller diskuterade avgiftshöjningar de kommande tre åren, och "
 "vilka projekt som ligger i underhållsplanen 2026-2031 med uppskattad kostnad.",
 "Begär hyreskontraktens löptid och hyresnivå för föreningens lokaler. Det är avgörande för HSB Brf "
 "Brf Tendern 8 och Brf Montebello 1, där "
 "lokalerna bär över halva "
 "intäktsbasen - och i Rådjurets fall löper fyra av sex kontrakt ut redan 2026-09-30.",
 "Fråga när föreningens lån villkorsändras och till vilken ränta de är bundna. En snittränta på 2,5 % som "
 "ska villkorsändras nästa år är en dold kostnadsökning.",
 "Kontrollera energideklarationens datum. Flera i urvalet närmar sig tioårsgränsen.",
 "Be om senaste OVK-protokoll och eventuella radonmätningar.",
 "Kontrollera lägenhetsförteckningen: andelstal, pantsättningar och att ytan stämmer med mätbeviset.",
 "Be om föreningens underhållsplan i sin helhet, inte bara sammanfattningen i årsredovisningen.",
 "Gå på visning vid två olika tider på dygnet och kontrollera ljuset på plats: vilka väderstreck "
 "fönstren vetter mot, hur högt grannhusen når, hur långt in i rummen solen kommer och om något rum "
 "saknar eget fönster. Ljus är det enda av era kriterier som inte går att renovera fram i efterhand.",
 "För vindsvåningar och stora glaspartier: fråga om solavskärmning, markiser, kylning och om "
 "takfönstren är av lågenergityp. Mycket ljus innebär också sommarvärme.",
]:
    A(Paragraph(_b, S["li"], bulletText="□"))

A(P("Objektsspecifikt", "h2"))
_c = [["Objekt", "Kontrollera särskilt"]]
_check = {
 "folkungagatan118": "Fasadrenoveringens tidplan och kostnad (underhållsplanen anger 2029, mäklaren 2026). "
                     "Lokalhyreskontraktens löptid. Takets och takterrassens skick. Bullernivå mot "
                     "Folkungagatan. Vad energiklass F innebär för föreningens värmekostnad framåt.",
 "atlasgatan11": "Ljuset – detta är objektets svaga punkt och måste provas på plats. Se bostaden både "
                 "mitt på dagen och sent på eftermiddagen, mät avståndet till grannfasaden över gården och "
                 "fråga hur högt de omgivande husen är. Insyn från gården vid samma tillfälle. Att "
                 "ombyggnad till tre rum är byggnadstekniskt möjlig och godkänns av styrelsen – begär "
                 "ritning, och kontrollera att inget rum blir utan eget fönster. Gasanläggningens status.",
 "robertalmstromsgatan10": "Slutbesiktningsprotokoll, entreprenadhandlingar och garantitidens utgång för "
                           "vindsinredningen. Fuktkontroll av tak och takfönster. Stegljud mot "
                           "underliggande lägenhet. Sommarvärme och solavskärmning. Fördelningen mellan "
                           "boarea och biarea i mätbeviset.",
 "johannesplan1": "Radonmätningsprotokoll för just denna lägenhet efter installationen av radonsug 2024. "
                  "Beslutsunderlag och kostnad för kungsbalkongerna 2026-2027. Om relining av stammar blir "
                  "av. Ljudnivå kvällstid från balkongen. Om något grannhus skuggar söderfönstren – "
                  "annonsen anger inte husets totala antal våningar.",
 "mjolnarvagen26": "Energideklaration (saknas i underlaget). Solavskärmning och sommarvärme under "
                   "vindstaket – tre fönster i fil mot söder ger mycket ljus men också mycket värme. "
                   "Terrassens tätskikt och takanslutningar. "
                   "Servitutsavtalet mot Silo III. Samfällighetens ekonomi och garagekostnaden. "
                   "Föreningens likviditetsplan - 227 tkr i kassa är mycket lite för sju medlemmar. "
                   "Skolplaceringar hos Nacka kommun.",
 "bastugatan55": "Förstudien för stambyte: tidplan, uppskattad kostnad och finansieringsform. "
                 "Sommarvärme och solavskärmning – fönster i tre väderstreck under ett vindstak. "
                 "Skadeanmälningar, besiktningsprotokoll och garantihandlingar för takterrassens "
                 "renovering 2025-2026. Föreningens plan för att återställa det egna kapitalet. "
                 "Lånens villkorsändringsdagar.",
 "kvarngatan22": "Säljarens prisförväntan – inget utgångspris är publicerat. Andelstalet och senaste "
                 "avgiftsavin: avgiften motsvarar 749 kr/kvm mot föreningens redovisade 573 kr/kvm, och "
                 "byrån anger andelen som 0,2363 % vilket rimligen ska vara 23,63 %. Vad som ligger "
                 "ovanför bostaden – annonsen anger våning 3 av fyra våningsplan. Faktisk elkostnad "
                 "för direktverkande el över ett helt år. Radonmätning efter saneringen 2022. "
                 "Underhållsplanen och styrelsens tidplan för relining eller stambyte.",
 "frejgatan37": "Tomträttsavtalet och stadens avgäldsberäkning inför omförhandlingen 2028. En egen "
                "kostnadsbedömning av renoveringen innan bud – det är den post som avgör om objektet "
                "ryms i ramen. Att väggen mellan kök och intilliggande rum går att återställa. "
                "Hyreskontraktens löptid för de tre lokalerna och garaget, som bär drygt halva "
                "intäktsbasen. Årsredovisning 2025 och underhållsplanen i original. Ljuset på "
                "förmiddagen – samtliga fönster vetter åt sydväst.",
 "nybrogatan73a": "Ljuset, före allt annat: se bostaden både förmiddag och sen eftermiddag, kontrollera "
                  "vilket väderstreck gårdsfasaden vetter mot, hur högt gårdshuset och grannfasaderna når "
                  "och hur långt in i rummen solen kommer. Bekräfta också vilket våningsplan bostaden "
                  "faktiskt ligger på – annonsen anger 1, medan bildernas utblick över gårdshusets tak "
                  "kan tolkas annorlunda. De fyra lokalkontrakt som löper ut 2026-09-30 (lokal 123, 124, "
                  "126 och 127, varav tre hyrs av Brandt Ramar AB): är de omförhandlade, och till vilken "
                  "hyra? Underhållsplanen från 2024 i sin helhet, med styrelsens tidplan och kostnad för "
                  "nästa stambyte – stammarna är från 1997. Stadgarna från 2020 i läsbart original, och "
                  "vad de säger om nyttjanderätt, överlåtelse och styrelsens godkännande, eftersom "
                  "bostadsrättslagen inte gäller. Er banks villkor för lån mot andel i bostadsförening. "
                  "Rumsantalet: annonsens 3 rum mot föreningsregistrets 2 rum och kök. Andelstalet: "
                  "2,75055 % av årsavgifterna motsvarar ca 1 315 kr/mån, men avin anger 1 449 kr – be om "
                  "förklaringen. Energideklarationens åtgärdsförslag och föreningens plan för "
                  "värmekostnaden, som stigit 53 % på fyra år.",
 "heleneborgsgatan38": "Väderstrecken, före allt annat: mäklaren anger norr och öster, och de rum som "
                       "har utsikten vetter mot norr. Se bostaden på förmiddagen och sent på "
                       "eftermiddagen och kontrollera hur långt in solen faktiskt kommer, samt när "
                       "balkongen får sol. Motstridiga uppgifter om underhållet: årsredovisningen "
                       "anger bara ventilation och fönstermålning 2026, mäklarens frågedokument anger "
                       "fasad, källarrör och värmesystem inom två år med reservation för "
                       "avgiftshöjning vid ny upplåning – begär underhållsplanen 2022–2071 i original "
                       "och styrelsens beslutsunderlag. Styrelsens tidplan och kostnadsbedömning för "
                       "badrumsstammarna från 1991. Avgiften: 3 893 kr stämmer inte med andelstalet "
                       "3,40819 % mot 2025 års årsavgifter (ca 3 230 kr) – be om förklaringen och om "
                       "beslut om avgiftshöjning för 2026. Mätbeviset: annonsen anger 85 kvm, "
                       "föreningens register 83 kvm. Vad som ligger ovanför lägenheten – "
                       "energideklarationen anger sex våningsplan ovan mark, annonsen våning 4 av 5. "
                       "OVK-protokollet: vid deklarationen 2018 var kontrollen bara delvis utförd. "
                       "Badrummets tätskikt och eventuella fuktspår, och om diskmaskin verkligen går "
                       "att installera i det smala köket.",
 "tulegatan25": "Fasadrenoveringen mot gatan: upphandlingsunderlag, kostnadsbedömning, tidplan och hur "
                "den ska finansieras – föreningen sparar 405 tkr per år, har 845 tkr i likvida medel "
                "och 115 tkr kvar i outnyttjat pantutrymme. Ränteomsättningen: vilka villkor de tre "
                "Nordealånen (0,74 Mkr i mars, 7,33 och 7,87 Mkr i december) sätts om till. "
                "Vattenskadan i december 2025 – var, vad kostar den, och har den något samband med "
                "terrassrenoveringen 2024 eller med taket? Terrassen: dess area, om den är upplåten "
                "med ensamrätt i upplåtelseavtalet, vem som ansvarar för tätskiktet och när det "
                "senast gjordes. Andelstalet, som varken byrån eller Booli anger – mäklarens "
                "indirekta skuldsättning om 549 941 kr motsvarar cirka 3,45 % medan avgiften "
                "motsvarar cirka 3,65 % av årsavgifterna; be om förklaringen. Vad som ligger ovanför "
                "bostaden: annonsen anger våning 4 av 4, energideklarationen fem våningsplan ovan "
                "mark och årsredovisningen nya ledstänger mellan våning 4 och 5 i gathuset. "
                "Sommarvärme och solavskärmning under snedtaket, samt de mekaniska fläktar i "
                "vindsvåningarna som besiktigades 2025. Underhållsplanen från 2022 i sin helhet, och "
                "styrelsens besked om avgiftshöjningar utöver de aviserade 2–3 % per år.",
 "bellmansgatan15": "Stammarna, före allt annat: begär filmningsprotokollet från stamspolningen 2025 "
                    "och styrelsens skriftliga bedömning av när stambyte eller relining behövs samt "
                    "vad det väntas kosta – huset är från 1929 och varken det utförda underhållet "
                    "eller underhållsplanens närmaste post nämner stammarna. Fasadrenoveringen 2027 "
                    "mot Bellmansgatan: kostnadsbedömning, tidplan och finansiering, mot ett sparande "
                    "på 243 tkr per år och 54 tkr i kassa. Avgiften: bekräfta att 3 658 kr redan "
                    "innehåller den 6 %-höjning som gäller från 2026-05-01, annars blir den cirka "
                    "3 880 kr. Villkoren på de 2,5 Mkr som sattes om 2026-03-28 och på det nya lånet "
                    "om 500 tkr. Ombyggnaden omkring 2013: styrelsens godkännande av den rivna väggen "
                    "mellan kök och sovrum, våtrumsintyg för badrummets utbyggnad, och att den "
                    "alternativa planlösningen till trea faktiskt godkänns – kontrollera att inget rum "
                    "blir utan eget fönster. Väderstrecken för de två balkongerna och hur långt in "
                    "solen når; se bostaden både förmiddag och sen eftermiddag. Vad som ligger ovanför "
                    "lägenheten – huset har sex våningsplan och bostaden ligger på det femte. "
                    "Lägenhetsförteckningen och säljarens förvärvsdatum, mot Boolis notering om en "
                    "2,5:a om 69 kvm i huset såld för 12,6 Mkr den 2026-06-03. De fem "
                    "bostadsrättslokalernas innehavare och att avgifterna betalas. Energideklarationens "
                    "åtgärdsförslag – deklarationen från 2018 löper ut 2028-03-21.",
 "hantverkargatan81": "Hissupphandlingen, före allt annat: årsredovisningen för 2025 säger att inget "
                       "större underhåll planeras de kommande fem åren, mäklaren att offert tagits in "
                       "för renovering av fyra hissar. Begär offerten, kostnadsbedömningen och "
                       "styrelsens finansieringsplan. Vad de två Nordealånen om 7,28 Mkr sattes om "
                       "till vid konverteringen 2026-05-19 – räntan på 2,43 % i årsredovisningen är "
                       "inte längre aktuell. Löptid, hyresnivå och verksamhet för de nio lokalerna, "
                       "som drar in mer än samtliga årsavgifter tillsammans. Husets totala antal "
                       "våningar och vad som ligger ovanför lägenheten – varken annonsen eller Booli "
                       "anger det, och underhållslistan nämner vindslägenheter. Väderstrecken: "
                       "balkongen anges ligga i söder mot gården, vilket innebär att burspråket och "
                       "sovrummen vetter mot norr – kontrollera på plats. Innergårdens faktiska "
                       "utseende, som inte stämmer med annonsens 'lummig'. OVK-protokollet från 2023 "
                       "och eventuella kvarstående åtgärdskrav på självdragsventilationen. "
                       "Andelstalet: 1,49382 % av årsavgifterna motsvarar cirka 2 518 kr/mån men "
                       "avin anger 2 637 kr. Kakelugnens senaste sotning och trycktest.",
 "torstenssonsgatan8": "Stammarna i just denna lägenhet, före allt annat: styrelsen anger att "
                       "stambytet sker 'i samband med renovering av lägenheterna' och att cirka två "
                       "tredjedelar är klart. Är denna lägenhet inte gjord kommer arbetet in i "
                       "bostaden och badrummet måste rivas – begär skriftligt besked. Våningsplanet: "
                       "varken annonsen eller Booli anger det; få det bekräftat i "
                       "lägenhetsförteckningen. Ljuset i november, inte i juli – se bostaden på "
                       "förmiddag och sen eftermiddag en mulen dag. Vindsvåningsprojektet: hur många "
                       "lägenheter tillkommer 2026, hur många är sålda, till vilket pris, och vad "
                       "händer med ombyggnadskalkylen om de inte säljs. Vad de två SEB-lånen om "
                       "17,6 Mkr sätts om till den 28 september 2026. Mäklarens uppgift om "
                       "7 223 kr/kvm boarea, som inte går att härleda ur årsredovisningen. "
                       "Bygglovet för uteplats: giltighetstid, villkor och om föreningen upplåtit "
                       "marken med ensamrätt. Kakelugnen, som inte är trycktestad. Tvisten med "
                       "Stockholm Vatten. Och en egen kostnadsbedömning av ombyggnaden innan bud – "
                       "det är den post som avgör om objektet ryms i ramen.",
 "pipersvag165": "Allt, i praktiken – detta är urvalets tunnaste underlag. Begär i tur och ordning: "
                 "föreningens senaste årsredovisning, den faktiska månadsavgiften för just denna "
                 "lägenhet med andelstal, energideklarationen från 2020-12-18 i sin helhet inklusive "
                 "åtgärdsförslag, samt underhållsplanen. Utan dem går varken soliditet, sparande "
                 "eller räntekänslighet att bedöma, och prisintervallet i denna rapport vilar på en "
                 "härledd avgift. Därutöver: slutbesiktnings- och garantibesiktningsprotokoll från "
                 "ombyggnaden 2016–2018, särskilt för tak, takfönster och de två våtrummen – "
                 "femårsgarantierna löpte ut 2022–2023. Styrelsens plan för tvåglasfönstren, som "
                 "ombyggnaden inte omfattade och som ingen underhållsplan nämner. Vad den extra "
                 "ytterdörren på övervåningen innebär formellt, och vad stadgarna säger om "
                 "uthyrning. Sommarvärmen under snedtaket och om takfönstren har solavskärmning. "
                 "Och säljarens prisförväntan skriftligen – objektet ligger inte ute till salu.",
 "disponentgatan6": "Ränteomsättningen, före allt annat: de två Swedbanklånen om 5,0 Mkr till "
                    "1,130 % och 4,0 Mkr till 2,458 % var bundna till 2026-01-23 och 2026-01-28 "
                    "och hela skulden redovisas som kortfristig – begär skriftligt besked om vad de "
                    "sattes om till och på vilken bindningstid. Underhållsplanen på 50 år som "
                    "upprättades 2025, i sin helhet: stammarna och elledningarna byttes 1986 och "
                    "är alltså 40 år gamla, så planen bör visa när nästa byte ligger och vad det "
                    "beräknas kosta. Radonmätning – energideklarationen anger uttryckligen att "
                    "föreningen inte har mätt. Avgiften: bekräfta att 5 613 kr är aktuell nivå "
                    "efter höjningen på 6 % 2024-04-01, och vad tilläggen för bredband (93 kr, "
                    "91 kr från 2026-10-01) och balkong (20 kr) landar på; kontrollera också att "
                    "uppsägningen av Tele2-avtalet från 2025-12-31 inte innebär en ny "
                    "kostnadspost. ICA-hyreskontraktets löptid, hyresnivå (887 598 kr, dvs. "
                    "2 673 kr/kvm) och indexklausul, samt var butikens kyl- och "
                    "ventilationsaggregat sitter. Väderstrecken: annonsen säger 'fönster i två "
                    "väderstreck' men inte vilka – kontrollera på plats, och se bostaden både "
                    "förmiddag och sen eftermiddag. Vad som ligger ovanför bostaden: annonsen "
                    "anger våning 6 av 6 medan energideklarationen anger sju våningsplan ovan "
                    "mark. Hur stor del av ytan som ligger under snedtak, samt sommarvärme och "
                    "solavskärmning i en vindsvåning med takfönster i badrummet. Interiörbilder "
                    "eller egen visning innan ni bedömer skicket – annonsen visar bara balkong, "
                    "fasad och område. Mätbeviset mot de 86 kvm som anges med 'föreningens "
                    "information' som källa. Och den nya ekonomiska förvaltaren från 2026-01-01 "
                    "samt övergången till K3: fråga om avskrivningsplanen ändras, eftersom det "
                    "påverkar det redovisade resultatet.",
 "katarinabangata33": "Tomträttsavtalet i sin helhet, nuvarande avgäld i kronor, markens taxeringsvärde "
                      "och stadens beräkningsunderlag inför omförhandlingen 2028. Mätbeviset - tre olika "
                      "areauppgifter förekommer i underlaget. Att det fönsterlösa rummet inte räknas som "
                      "sovrum – och hur stor del av övre planet som ligger under snedtak.",
}
for s_ in RANK:
    _c.append([BY_SLUG[s_]["namn"], _check[s_]])
A(tabell(_c, [W * 0.22, W * 0.78]))

A(PageBreak())

# ---- 15. Källor
A(bandrubrik("Källor", str(NR_KALLOR)))
A(Spacer(1, 5 * mm))
A(P("Annonser", "h3"))
_ka = [["Objekt", "Booli", "Byråns annonssida"]]
for o in OBJ:
    _ka.append([o["namn"], o["url_booli"], o["url_byra"]])
A(tabell(_ka, [W * 0.20, W * 0.24, W * 0.56], fontsize=7))

A(P("Föreningsdokument som lästs i original", "h3"))
_kd = [["Dokument", "Förening", "Källa"]]
_kd += [
 ["Årsredovisning 2025", "Brf Beckbrännaren Mindre 27 (716417-8886)", "Widerlöv & Co, dokumentlänk"],
 ["Energideklaration", "Brf Beckbrännaren Mindre 27", "Widerlöv & Co, dokumentlänk"],
 ["Årsredovisning 2024", "Brf Saltsjöns Hamnkontor (769623-7598)", "Nestor Fastighetsmäkleri, dokumentlänk"],
 ["Årsredovisning 2025", "Brf Tendern 8 (716408-9414)", "Fastighetsbyrån, dokumentlänk"],
 ["Energideklaration 2020", "Brf Tendern 8", "Fastighetsbyrån, dokumentlänk"],
 ["Årsredovisning 2025", "Brf Johannes Plan 1-3 (769603-4730)", "Behrer & Partners, dokumentlänk"],
 ["Energideklaration", "Brf Johannes Plan 1-3", "Behrer & Partners, dokumentlänk"],
 ["Årsredovisning 2025", "Brf Skinnarviksberget (716403-2232)", "Ett Mäkleri, dokumentlänk"],
 ["Årsredovisning 2024", "Brf Nederland mindre 13 (716416-3466)", "Alicia Edelman, dokumentlänk"],
 ["Stadgar", "Brf Nederland mindre 13", "Alicia Edelman, dokumentlänk"],
 ["Energideklaration 2020", "Brf Nederland mindre 13", "Alicia Edelman, dokumentlänk"],
 ["Energideklaration 2023", "Brf Skinnarviksberget", "Ett Mäkleri, dokumentlänk"],
 ["Årsredovisning 2025", "Bf Rådjuret u.p.a (702001-8466)", "Fastighetsbyrån, dokumentlänk"],
 ["Energideklaration 2018", "Bf Rådjuret u.p.a", "Fastighetsbyrån, dokumentlänk"],
 ["Stadgar 2020 (inskannade)", "Bf Rådjuret u.p.a", "Fastighetsbyrån, dokumentlänk"],
 ["Årsredovisning 2025", "Brf Borren 350 (716419-2382)", "Bjurfors, dokumentlänk"],
 ["Energideklaration 2018", "Brf Borren 350", "Bjurfors, dokumentlänk"],
 ["Underhållsplan 2022–2071 (inskannad)", "Brf Borren 350", "Bjurfors, dokumentlänk"],
 ["Stadgar (inskannade)", "Brf Borren 350", "Bjurfors, dokumentlänk"],
 ["Årsredovisning 2025", "Brf Thuleborg (702002-4035)", "Edward &amp; Partners, dokumentlänk"],
 ["Energideklaration 2020", "Brf Thuleborg", "Edward &amp; Partners, dokumentlänk"],
 ["Stadgar 2024 (inskannade)", "Brf Thuleborg", "Edward &amp; Partners, dokumentlänk"],
 ["Årsredovisning 2025", "Brf Magdalena 4 (716417-8803)", "Alicia Edelman, dokumentlänk"],
 ["Energideklaration 2018", "Brf Magdalena 4", "Alicia Edelman, dokumentlänk"],
 ["Mätbevis (inskannat)", "Brf Magdalena 4", "Alicia Edelman, dokumentlänk"],
 ["Stadgar (inskannade)", "Brf Magdalena 4", "Alicia Edelman, dokumentlänk"],
 ["Årsredovisning 2025", "HSB Brf Karlsvik 208 i Stockholm (716417-5460)",
  "Nestor Fastighetsmäkleri, dokumentlänk"],
 ["Energideklaration", "HSB Brf Karlsvik 208 i Stockholm", "Nestor Fastighetsmäkleri, dokumentlänk"],
 ["Stadgar", "HSB Brf Karlsvik 208 i Stockholm", "Nestor Fastighetsmäkleri, dokumentlänk"],
 ["Årsredovisning 2025", "Brf Vinteraxet (716418-7911)", "Historiska Hem, dokumentlänk"],
 ["Energideklaration", "Brf Vinteraxet", "Historiska Hem, dokumentlänk"],
 ["Stadgar (inskannade)", "Brf Vinteraxet", "Historiska Hem, dokumentlänk"],
 ["Årsredovisning 2025 (inskannad)", "Brf Montebello 1 (769606-4539)",
  "Tillförd underlaget 2026-09-08"],
 ["Energideklaration 2019 (dekl.id 1005236)", "Brf Montebello 1",
  "Tillförd underlaget 2026-09-08"],
]
A(tabell(_kd, [W * 0.24, W * 0.40, W * 0.36]))
A(Paragraph("Dokumenten finns sparade i mappen Resources/docs. De utdragna textversionerna ligger i "
            "Resources/text. För Brf Stengodset 20, Brf Bondetorpet 33 och Brf Geten 30 publicerar "
            "byråerna inte "
            "årsredovisningen öppet; deras uppgifter kommer från byråernas strukturerade objektsdata, "
            "inklusive styrelsens egna svar daterade 2026-08-31 respektive 2026-03-23. För BRF "
            "Brunnsvikens Park (Pipers väg 165) finns ingen publicerad årsredovisning alls: "
            "låneskuld, antal lägenheter, totalyta och markinnehav kommer från Boolis "
            "föreningsuppgifter och avgiftsnivån från allabrf.se. Föreningens egen webbplats kräver "
            "inloggning. För Brf Montebello 1 (Disponentgatan 6) var årsredovisningen först "
            "otillgänglig – den är registrerad i Erik Olssons objektsdata, men dokumentservern "
            "connect.maklare.vitec.net svarar 401 utan inloggning, och föreningens egen webbplats "
            "montebello1.se svarade inte. Årsredovisningen för 2025 och energideklarationen "
            "tillfördes underlaget den 8 september 2026 och har lästs i original. Andelstal, "
            "indirekt nettoskuld, avgiftstillägg och överlåtelseavgifter kommer alltjämt från "
            "byråns strukturerade objektsdata.", S["fot"]))

A(P("Pris- och marknadsstatistik", "h3"))
_kp = [["Källa", "Vad som hämtats"]]
_kp += [
 ["Svensk Mäklarstatistik (maklarstatistik.se)", "Kvadratmeterpris, snittpris, antal försäljningar och "
  "prisutveckling för Södermalm, Vasastan/Norrmalm, Östermalm, Kungsholmen, Nacka kommun och "
  "Solna kommun. Redovisningsdatum 2026-08-07, för Kungsholmen 2026-09-08."],
 ["Booli, öppna slutprislistor per område", "Enskilda slutpriser med adress, yta, rum, pris, kr/kvm, "
  "våning och försäljningsdatum för Södermalm, Högalid, Heleneborgsgatan, Mariatorget, Bellmansgatan, "
  "Sankt Paulsgatan, Torkel Knutssonsgatan, Vasastan, Birkastan, "
  "Norrmalm, Östermalm, Kungsholmen, Lilla Essingen, Bergshamra, Kvarnholmen, Tulegatan och "
  "Johannes plan."],
 ["Booli, föreningssida, och allabrf.se", "Låneskuld, antal lägenheter, totalyta, markinnehav och "
  "avgiftsnivå för BRF Brunnsvikens Park, som inte publicerar någon årsredovisning."],
 ["Stockholms stad samt HSB och Bostadsrätterna", "Underlag om tomträttsavgäld: beräkningsprincip "
  "3,25 % av 30 % av markens taxeringsvärde, infasning över fem år och dokumenterade höjningar upp till "
  "126 % från december 2025."],
 ["Nacka kommun, planprogram Kvarnholmen", "Utbyggnad av skola och förskola samt kommunikationer "
  "(Kvarnholmsförbindelsen och Sjövägen linje 80)."],
]
A(tabell(_kp, [W * 0.30, W * 0.70]))

A(Spacer(1, 5 * mm))
A(bandrubrik("Förbehåll", str(NR_KALLOR + 1)))
A(Spacer(1, 5 * mm))
A(P("Rapporten är en sammanställning och tolkning av offentligt tillgängligt material hämtat den "
    "1 september 2026, för Nybrogatan 73A och Heleneborgsgatan 38 den 2 september, för "
    "Tulegatan 25 och Bellmansgatan 15 den 3 september, för Hantverkargatan 81, "
    "Torstenssonsgatan 8 och Pipers väg 165 den 5 september och för Disponentgatan 6 den "
    "8 september 2026. Den är inte "
    "en värdering enligt god värderarsed, inte en besiktning och inte finansiell rådgivning."))
A(P("Prisintervallen är bedömningar grundade på jämförbara försäljningar och på föreningarnas redovisade "
    "ekonomi. Enskilda budgivningar avviker regelbundet både uppåt och nedåt från sådana intervall, "
    "särskilt för unika objekt som vindsvåningar och lägenheter med utsikt, där köparunderlaget är litet "
    "och betalningsviljan spretig."))
A(P("Där siffror är beräknade av oss - skuld per kvadratmeter för Brf Saltsjöns Hamnkontor och för "
    "Brf Magdalena 4 räknat på bostadsytan, föreningens "
    "nettoskuld för Brf Stengodset 20, kostnaden för ett framtida stambyte i Brf Skinnarviksberget "
    "och i Brf Magdalena 4, bostadsrättsytan och nettoskulden för Brf Vinteraxet, samt skuld per "
    "kvadratmeter och årsavgift för BRF Brunnsvikens Park, nettoskuld och snittränta för Brf "
    "Montebello 1, och "
    "effekten av en ny avgäldsperiod för Brf Bondetorpet 33 - är detta markerat i texten. Dessa tal är "
    "storleksordningar avsedda att stödja ett beslut om vad som ska kontrolleras, inte exakta belopp."),)
A(P("Två årsredovisningar har inte kunnat granskas i original eftersom byråerna publicerar dem bakom "
    "inloggning – Brf Stengodset 20 och Brf Geten 30 – och för BRF Brunnsvikens "
    "Park finns ingen publicerad årsredovisning alls. Begär dem "
    "innan bud. Årsredovisningarna för Brf Saltsjöns Hamnkontor och Brf Montebello 1 är inskannade "
    "och har lästs som bild; för Montebello 1 har samtliga citerade tal stämts av mot "
    "resultaträkningens och balansräkningens egna summeringar och mot noterna, och de "
    "överensstämmer med flerårsöversiktens nyckeltal på varje punkt. I "
    "årsredovisningarna för HSB Brf Karlsvik 208, Brf Vinteraxet, Brf Thuleborg och Brf Magdalena 4 "
    "ligger talkolumnerna förskjutna mot radrubrikerna i PDF-utdraget; siffrorna har radräknats om "
    "och stämts av mot noterna och balansräkningen innan de citerats."))
A(P("Uppgifterna om budnivåer, marknadstid och sidvisningar är ögonblicksbilder från hämtningsdagen "
    "och förändras dagligen. Bedömningen av Pipers väg 165 vilar dessutom på en härledd avgift och "
    "på föreningsuppgifter från tredje part; den ska läsas som en indikation på om objektet är värt "
    "att gå vidare med, inte som ett prisbesked. För Disponentgatan 6 är föreningsekonomin nu "
    "granskad i original, men annonsen innehåller ännu varken ett pris eller en enda interiörbild – "
    "beskrivningen av bostadens skick är mäklarens, inte vår observation, och den kan vi inte "
    "verifiera förrän bilder eller en visning finns. Föreningens snittränta på 1,72 % avser "
    "2025-12-31 och är per konstruktion inte längre aktuell: båda lånen villkorsändrades i "
    "januari 2026."))
A(Spacer(1, 4 * mm))
A(Paragraph("Analys framtagen av Claude (Opus 5) den %s." %
            datetime.date.today().strftime("%Y-%m-%d"), S["fot"]))


# ================================================================ BYGG
doc.build(story)
skriv_cache(NY_CACHE)
print("Skrev %s" % OUT)
for _s in [o["slug"] for o in OBJ]:
    print("  %-26s %s" % (_s, STATUS[_s]))
for _a in KALLAVVIK:
    print("  AVVIKELSE  %s" % _a)
