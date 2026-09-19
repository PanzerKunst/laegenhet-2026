# -*- coding: utf-8 -*-
"""Jamforelsevardering av bostadsratterna.

Samma tanke som husanalysens varde.py: varje jamforelseobjekt raknas om till den
bostad vi varderar, och percentilerna av de justerade beloppen ger intervallet.
Skillnaden ligger i urvalet. Husanalysens delmarknader rymmer 6-17 forsaljningar
och dar gar det an att ta med allt; har rymmer en pool 34-677, och da maste
urvalet begransas till bostader som faktiskt ar jamforbara - annars raknas en
etta pa 45 kvm om till en fyra pa 112 med ett linjart marginalvarde, vilket
sager mer om formeln an om marknaden.

Darav tva stegar enligt Task.md steg 3, och tid fore storlek: ett aldre slutpris
gar att rakna upp med tidsfaktorn och kostar bara precision, medan ett bredare
band tar in bostader som ar nagot annat an den vi varderar.

Kors direkt:  python varde_lgh.py [slug]
"""
import os, sys, json, re, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common.stats import percentiles
sys.stdout.reconfigure(encoding="utf-8")

import pools, sold, method_figures
import normalise as N
from facts import ALL as OBJEKT_ALLA

SOURCE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "slutpriser.json")


# ---------------------------------------------------------------- datahorisont
# Urvalsfonstret mats mot underlagets senaste slutpris och aldrig mot klockan.
#
# Skalet ar inte prydlighet utan ett fellage. Foljer ankaret klockan svalter
# fonstret nar hamtningen blir gammal: sex manader raknade fran ett framtida
# datum behaller bara den sista manadens rader, jamforelseurvalet blandas om
# till den skivan, och medianen av den blir ett annat tal. Provkort pa det har
# underlaget sex manader fram rorde sig Folkungagatan 118 -28 % - och tidsfaktorn
# kan bara trycka UPP (+3,7 % pa sex manader), sa hela rorelsen var
# urvalsomblandning. Sju objekt eskalerade samtidigt fran 6- till
# 12-manadersfonster, sa stegflaggan hade tants och pekat pa en tunn delmarknad
# nar orsaken i sjalva verket var en gammal hamtning. Inaktualitet forkladd till
# marknadsrorelse ar det varsta fellage som star till buds.
#
# Mot datahorisonten kan inaktualitet inte flytta J alls: samma dataset ger samma
# J oavsett nar rapporten byggs. Kvar blir ett dokumentationsproblem - alltsa den
# sort man kan se - och det hanteras av DATA_ALDER_MAN nedan.
#
# Global max och inte per pool: en pool vars hamtning misslyckats ska synas som
# tunn, inte tyst fa ett bredare effektivt fonster.
def data_horizon(pooldata=None):
    """Senaste slutprisdatum i underlaget."""
    if pooldata is None:
        with open(SOURCE_FILE, encoding="utf-8") as f:
            pooldata = json.load(f)
    date_of = max(r["datum"] for v in pooldata.values() for r in v["rader"])
    return datetime.date(*[int(x) for x in date_of.split("-")])


HORIZON = data_horizon()
VALUATION_DAY = datetime.date.today()
# Glappet mellan underlaget och byggdatumet. Under en manad ar det omojligt att
# skilja fran bruset (0,6 %/man); over den flaggas det, for da ar svaret att
# hamta om och inte att valja en battre formel.
DATA_AGE_MONTHS = ((VALUATION_DAY.year - HORIZON.year) * 12
                  + (VALUATION_DAY.month - HORIZON.month))
DATA_AGE_FLAG = 1

# Svensk Maklarstatistik, bostadsratter Stor-Stockholm: +8,6 % pa tolv manader
# for Sodermalm, +10,3 % Vasastan/Norrmalm. 0,6 %/man ar mitt i det spannet.
TREND = 0.006

# Stegarna. Tid fore storlek - se modulens inledning.
WINDOW_LADDER = (6, 12, 18)
BAND_LADDER = (0.15, 0.25, 0.35)
ROOM_SPREAD = 1.0
# Tak pa antalet jamforelseobjekt. En pool kan ge 250 traffar inom bandet, och
# de langst bort i storlek tillfor mer brus an upplysning - backtestet mot de
# salda objekten ar i praktiken oforandrat mellan tak 10 och inget tak alls.
# Taket gor ocksa berikningen genomforbar: utan det ska 806 annonssidor hamtas.
CAP = 15

TARGET_COMPARABLES = 5          # niva dar P25/P75 borjar betyda nagot
MIN_COMPARABLES = 3          # under denna overges percentilregeln helt
THIN_SPREAD = 0.05

# Vaningsfaktor, avlast ur poolernas egna medianer i stallet for antagen - och
# avlast vid korning i stallet for en gang: se metod_tal. Nivaerna sitter darfor
# inte har som tal, utan hamtas ur materialet varje gang modellen kors.
#
# Det materialet visar ar ett bottenvaningsavdrag, inte en premie for att komma
# hogre upp: over plan ett ar kurvan platt inom bruset. Det gar emot bade den
# forra modellens linjara steg och rapportens aterkommande resonemang om att
# oversta vaningen betalas extra - marknaden i det har materialet betalar for att
# slippa gatuplan, inte for att komma narmare taket.
#
# Hogt lage har alltsa ett varde for er utan att ha ett pris. Det hor da hemma i
# rangordningen och i OBJEKTSFAKTOR, inte i en term som latsas avlasa marknaden.
FLOOR_LEVELS = method_figures.floors()["niva"]   # relativt plan 2 och uppat


def floor_level(v):
    if v is None:
        return None
    return FLOOR_LEVELS.get(int(v), 0.0) if v >= 0 else FLOOR_LEVELS[0]


# Byggnadsepok, avlast ur poolernas medianer i stallet for en rat linje - och
# avlast vid korning, se metod_tal.epok(). Nivaerna ar medianerna normerade mot
# 1900-29.
#
# Fallet ar monotont men allt annat an jamnt. Mellan 1900 och 1960 ar kurvan
# nastan platt, och mellan 1930 och 1990 faller den brant. En rat linje - forsta
# forsoket gav -21 809 kr per ar - lagger darfor pa varde for varje ar bakat
# aven inom en epok dar marknaden inte gor nagon skillnad alls: ett hus fran
# 1840 fick over en miljon mer an ett fran 1889, fast bada handlas likadant.
ERAS = method_figures.eras()["tabell"]
ERA_CAP = 0.40          # tak pa sammanlagd epokjustering


def era_level(ar):
    if not ar:
        return None
    for grans, level in ERAS:
        if ar < grans:
            return level
    return ERAS[-1][1]


# Avgiftsfaktor: en lag avgift kapitaliseras in i priset, ca 200 kr i pris per
# krona manadsavgift. Siffran ar ANTAGEN och inte skattad, och den ska forbli
# det aven nar skattningen rakar peka at ratt hall.
#
# Skalet ar att regressionens avgiftskoefficient inte ar den effekt vi vill
# justera for. Den bar samvariationen - storre och battre lagenheter har hogre
# avgift - och inte avgiftens egen inverkan pa vad en kopare betalar. Hur
# opalitlig den ar syns pa att den byter tecken med underlaget: pa det forra
# materialet gav den +237 kr/kr, alltsa att hog avgift foljer med HOGT pris, och
# pa det nuvarande -238 kr/kr. Hade modellen foljt skattningen hade justeringen
# vant at fel hall i den forra korningen och at ratt hall i den har, av skal som
# inget har med avgifter att gora. Samma sorts carve-out som k_tomt i
# husanalysen: prova_termer.py redovisar skattningen, modellen anvander den inte.
FEE_CAPITALISATION = 200.0   # kr i pris per krona manadsavgift
FEE_CAP = 0.08

# Utrustning, skattad ur de berikade jamforelseobjekten vid korning - se
# metod_tal.utrustning() for specifikationen.
#
# Tecknen ar vad man vantar sig och beloppen rimliga mot en prisniva kring
# 9-10 Mkr, men de tre termerna ar inte lika val underbyggda. Hiss finns i nastan
# nio av tio berikade rader, sa den skattas ur ett fatal motexempel och ror sig
# darefter kraftigt mellan korningar. Det ska lasas ut i rapporten i stallet for
# att gommas.
#
# Tank pa att Booli listar vad som finns, inte vad som saknas: en tom lista
# betyder "vet ej" och inte "inget av det har". Justeringen gors darfor bara nar
# bada sidor har en lista att jamfora.
FITTINGS = method_figures.fittings()["koef"]


def _utrustning(o_am, r_am):
    """Kronjustering for skillnad i utrustning. None nar underlaget inte racker."""
    if not o_am or not r_am:
        return 0.0
    d = 0.0
    for key, value_of in FITTINGS.items():
        d += ((1 if key in o_am else 0) - (1 if key in r_am else 0)) * value_of
    return d


# ---------------------------------------------------------------- preferens
# Detta ar INTE en del av J och far aldrig raknas in i den.
#
# Marknaden betalar inte for hojd: poolernas medianer visar ett avdrag for
# gatuplan och darefter en platt kurva (se VANING_NIVA). Kopturen vill anda ha
# hogt lage och ar beredd att betala for det. Bada sakerna ar sanna samtidigt,
# och de ska sta var for sig - J sager vad marknaden betalar, paslaget nedan vad
# ni ar villiga att bjuda utover det for nagot ni varderar hogre an andra.
#
# Att marknaden inte prissatter hojden ar i sig en upplysning vard att ha: ni
# konkurrerar inte med en budgivarskara som jagar samma sak, sa paslaget ar en
# beredskap ni sallan behover anvanda - inte en kostnad ni raknar med att ta.
PREFERENCE = {"overst": 0.04, "nast": 0.02}


def location(o):
    """overst, nast, gatuplan eller mitt - relativt husets hojd dar den ar kand."""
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


# Bestaende egenskaper som modellen inte kan se, en procentsats och ett skal per
# objekt. Detta ar ingen allman skickjustering: modellen ser redan storlek, rum,
# gatuplan, epok, hiss, balkong, oppen spis, lage och tid, och det som ryms dar
# ska inte raknas en gang till har. Posten ar reserverad for namngivna,
# bestaende egenskaper - darfor star bara tre av sjutton objekt med.
#
# Tva saker star medvetet INTE har:
#
#   Nybrogatan 73A ar en bostadsforening och inte en bostadsratt, vilket
#   begransar belaningen och stalles utanfor bostadsrattslagen. Det ar en reell
#   invandning och redovisas som Kritisk risk - men bostaden gick for 12,0 Mkr,
#   9,1 % over utgangspriset, sa marknaden tog uppenbart inte betalt for den.
#   Att lagga ett avdrag hade varit att overpronsa det enda utfall vi har.
#
#   Torstenssonsgatan 8:s gatuplan ligger redan i vaningstermen och ska inte dras
#   en gang till. Avdragets storlek stod har som -6 % tills materialet sade 3,6 %:
#   ett tal avskrivet ur en korning aldras utan att nagot gar sonder. Det star
#   numera bara i metod_tal.vaning(), som raknar fram det ur poolernas medianer.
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
    """Poolerna, med avgift och byggar palagda dar berikningen racker till.

    Berikningen tacker de jamforelseobjekt modellen faktiskt anvander (se
    berika.py). Rader utanfor den far byggar=None och faller ur byggarstermen i
    stallet for att gissas till ett artal.
    """
    with open(SOURCE_FILE, encoding="utf-8") as f:
        pd = json.load(f)
    if not with_enrichment or not os.path.exists(ENRICHMENT_FILE):
        return pd
    with open(ENRICHMENT_FILE, encoding="utf-8") as f:
        ber = json.load(f)
    for v in pd.values():
        # Nycklarna har ar poolradernas och berikning.json:s, inte faktabasens.
        # Bada ar lagrade format med svensk stavning, och konsumenterna laser
        # r["avgift"] - se common/sources.py for samma regel om manifestet.
        v["rader"] = [dict(r, avgift=ber.get(r.get("url") or "", {}).get("avgift"),
                           byggar=ber.get(r.get("url") or "", {}).get("byggar"),
                           amenities=ber.get(r.get("url") or "", {}).get("amenities"))
                      for r in v["rader"]]
    return pd


def without_own(slug, final_price, pooldata):
    """Poolen med bostadens egen affar borttagen.

    En bostad som salts hamnar forr eller senare i slutprisunderlaget for sitt
    eget kvarter, och da varderar modellen den delvis mot sig sjalv. Det ar
    harmlost sa lange den inte trycks: prisbilden anvands da bara som
    jamforelsetal for de ovriga. Men i samma stund som den salda bostaden star
    kvar i rangordningen med en egen prisbedomning blir det ett cirkelresonemang -
    modellen far se facit innan den gissar - och det ar just den bedomningen
    lasaren anvander for att bedoma hur de kvarvarande star sig.

    Matchningen gar pa adressens forsta tolv tecken plus priset pa tusenlappen
    nar. Enbart adress hade tagit med grannens affar i samma hus, vilket ar en
    riktig jamforelse och ska vara kvar; enbart pris hade tagit bort en obeslaktad
    bostad som rakade ga for samma summa.

    Funktionen bodde forut i metod_tal.backtest(). Den flyttades hit nar rapporten
    borjade behova samma filtrering: tva kopior hade forr eller senare gett tva
    olika tal for samma bostad, och skillnaden hade varit osynlig.
    """
    stam = SUBJECTS[slug]["name"].split(",")[0].lower()[:12]
    return {k: dict(v, rader=[r for r in v["rader"]
                              if not (r["adress"].lower().startswith(stam)
                                      and abs(r["pris"] - final_price) < 1000)])
            for k, v in pooldata.items()}


def _subjekt():
    """Bostadernas egna uppgifter, kompletterade med Boolis dar de finns.

    Over ALLA och inte bara de aktiva. Ett objekt som fallit ur annonslistan
    behaller sitt underlag (Task.md), och modellen maste kunna vardera det:
    backtestet i metod_tal provas mot de salda, och flertalet av dem ar numera
    utgangna ur listan. Byggdes OBJ bara over de aktiva skulle provet krympa
    varje gang listan andras, utan att nagot gick sonder.
    """
    facts_of = sold.all_of([o["slug"] for o in OBJEKT_ALLA])
    ut = {}
    for o in OBJEKT_ALLA:
        f = facts_of.get(o["slug"]) or {}
        # Samma tolkning som for jamforelseobjekten. Maklarnas fritext ar rorig
        # ("4 tr (av minst 5 + vind)", "Gatuplan", "1 (av okant antal)") och ska
        # inte tolkas pa ett satt har och ett annat i poolen.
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


def _traffar(comparable_rows, o, fonster, band):
    ut = []
    for r in comparable_rows:
        if months_since(r["datum"]) > fonster:
            continue
        if abs(r["boa"] - o["boa"]) > band * o["boa"]:
            continue
        if r["rum"] is not None and o["rooms"] is not None \
                and abs(r["rum"] - o["rooms"]) > ROOM_SPREAD:
            continue
        ut.append(r)
    return ut


def select(comparable_rows, o):
    """Tva stegar enligt Task.md. Tid vidgas fore storlek.

    Returnerar (fonster, band, urval). Racker inget steg till MAL_JMF tas det
    forsta som atminstone nar MIN_JMF; racker inte heller det returneras det
    vidaste steget och varde() faller tillbaka pa median +/- 5 %.
    """
    minsta_dugliga = None
    for band in BAND_LADDER:
        for fonster in WINDOW_LADDER:
            sub = _traffar(comparable_rows, o, fonster, band)
            if len(sub) >= TARGET_COMPARABLES:
                return fonster, band, sub
            if len(sub) >= MIN_COMPARABLES and minsta_dugliga is None:
                minsta_dugliga = (fonster, band, sub)
    if minsta_dugliga:
        return minsta_dugliga
    f, b = WINDOW_LADDER[-1], BAND_LADDER[-1]
    return f, b, _traffar(comparable_rows, o, f, b)


# ---------------------------------------------------------------- samma hus
# En forsaljning i samma trapphus ar ett battre facit an en i samma stadsdel:
# lage, hus, forening, epok, hiss och trapphus ar identiska, och bara bostaden
# skiljer. Modellen vagde tidigare en sadan rad precis som vilken annan som
# helst, sa att grannens affar forsvann i snittet av femton.
#
# Vikten anvands bara nar det finns minst tva salda i huset. Pa en enda rad blir
# det for skort: den kan lika garna spegla en ovanligt fin bostad eller en
# ovanligt ivrig kopare, och det gar inte att se vilket. Da redovisas den i
# stallet vid sidan av J, sa att avvikelsen syns utan att styra siffran.
SAME_BUILDING_WEIGHT = 4       # en rad i samma hus vager som fyra i poolen
SAME_BUILDING_MIN = 2        # minst sa manga innan vikten far anvandas
SAME_BUILDING_BAND = 0.50    # storre storleksskillnad an sa blir ren extrapolation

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
    """Ett jamforelseobjekt omraknat till bostadens egenskaper."""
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
    fonster, band, selection = select(comparable_rows, o)
    selection = cap_to(selection, o)
    rows = [adjust(r, o, k_boa) for r in selection]

    # Salda i samma hus, aven de som faller utanfor storleksbandet.
    same_building_hits = [adjust(r, o, k_boa) for r in same_building(o, comparable_rows)]
    same_building_median = percentiles([h["just"] for h in same_building_hits])[1] if same_building_hits else None

    # Vikta bara nar det finns tillrackligt manga - se SAMMA_HUS_MIN.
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
    meta = dict(fonster=fonster, band=band, n=len(rows), fallback=fallback,
                hus=same_building_hits, hus_n=len(same_building_hits), hus_med=same_building_median, hus_viktat=weighted,
                kapat=len(_traffar(comparable_rows, o, fonster, band)) > len(rows),
                n_inom=len(_traffar(comparable_rows, o, fonster, band)),
                vidgat_tid=fonster > WINDOW_LADDER[0],
                vidgat_band=band > BAND_LADDER[0],
                tunt=fallback or fonster > WINDOW_LADDER[0]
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
        flagg = []
        if meta["vidgat_tid"]:
            flagg.append("fönster %d mån" % meta["fonster"])
        if meta["vidgat_band"]:
            flagg.append("band ±%d %%" % round(meta["band"] * 100))
        if meta["fallback"]:
            flagg.append("median ±5 %")
        print("%-24s n=%-4d %s  P25 %s   median %s   P75 %s   %s"
              % (o["name"][:24], meta["n"],
                 "k=%s" % sek(meta["k_boa"]), sek(lo), sek(med), sek(hi),
                 ("← " + ", ".join(flagg)) if flagg else ""))
