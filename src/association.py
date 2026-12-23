# -*- coding: utf-8 -*-
"""Foreningens ekonomi: skulden, det kommande underhallet och betyget.

I en bostadsratt sitter de tunga posterna i foreningen, och tva bostader med
samma yta, epok och avgift kan ha en skuldfri forening respektive en pa
16 946 kr/kvm. Modulen mater det och satter foreningens betyg, som vags i
rangordningen (rank_check.py).

**Inget av det drar i nagot pris** (uppdragsgivarens beslut 2026-12-23). Till
dess fanns har ocksa ett avdrag i kronor, forst i J och fran 2026-09-24 i ett
motiverat varde vid sidan av. Medelfelet mot de salda var detsamma med och utan
det: marknaden i materialet betalar inte synbart for foreningens skuld.

**Skulden raknas netto dar arsredovisningen anger den** och brutto i ovrigt
(`matt` i faktabasen). Torstenssonsgatan 8 visade varfor: 26,37 Mkr i lan men
25,92 Mkr i kassan, alltsa 0,45 Mkr i nettoskuld, och marknaden betalade som om
lanen inte fanns. Brutto overskattar i ovrigt skulden med foreningens kassa. For
de flesta ar det en brakdel av ett ars avgifter; det ar nar det inte ar det som
mattet spelar roll, och da star nettot i arsredovisningen.

**Bara lasta underlag raknas** -- arsredovisning, ekonomisk plan, kostnadskalkyl
eller styrelsens eget svar. En uppgift ur en saljtext ar inte ett last underlag
och far inte paverka medianen eller kvartilerna. Dess forening far betyget Okänd.

**Soliditeten ar medvetet ute.** Den ar for en brf i hog grad en bokforingsfraga
-- ett hus fran 1891 till anskaffningsvarde och ett uppskrivet 2023 ger tva
soliditeter som inte sager samma sak om styrkan. Den stannar i risktexten; se
betyget langst ned.

**Underhallet** ar vad foreningen annu inte betalat: ett stambyte som ligger
framfor foreningen ar inte samma sak som ett som ligger bakom den. Det raknas pa
fyra tunga poster -- stam, fasad, fonster, tak -- eftersom det ar de som star i
foreningarnas egna underhallshistoriker och de som kostar. Varje post har en
cykel, och det ar avstandet till nasta gang som vags: inom fem ar full vikt,
darefter avtagande till noll vid tjugo. Ar posten uttryckligen planerad ett visst
ar galler det aret framfor cykeln -- foreningens egen plan vet mer an en schablon.

Tva saker gor rakningen arlig i stallet for exakt. Kostnaden ar **en enda
schablon** for en hel underhallsrunda, fordelad pa de fyra posterna, och inte
fyra skattade prislappar: materialet innehaller nastan aldrig en kostnad per
projekt, och fyra pahittade tal ser mer vetenskapliga ut an ett. Och en post vars
ar vi inte kanner **utesluts**, varpa resten skalas upp till en hel runda -- ett
okant fonsterar far alltsa inte se ut som ett nyrenoverat fonster. Kanner vi for
lite ar underhallet okant, vilket star vid betyget i bostadens avsnitt.

Fran det bruttobeloppet dras vad foreningen hinner spara till dess. Det ar den
enda platsen dar foreningens styrka och inte bara dess alder rakas in, och det ar
avsiktligt: en forening som sparar 626 kr/kvm om aret moter sitt stambyte pa ett
annat satt an en som sparar noll.

Kor direkt:  python association.py
"""
import os
import sys
import re
import statistics

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from facts import ALL as ALL_OBJECTS, MAINTENANCE, ASSOCIATION_RISK
import method_figures

# Kallor vi raknar som lasta. Styrelsens eget skriftliga svar ar en primarkalla
# -- svagare an ett reviderat bokslut, men det ar foreningen sjalv som svarar,
# och det ar nagot helt annat an en saljtext.
#
# Kostnadskalkylen ar nyproduktionens forsta handling (5 kap. 6 § BRL), upprattad
# fore forhandsavtalen och granskad av tva intygsgivare, och den bar allt betyget
# behover: belaningen, lanen per lagenhet, sparandet och rantekansligheten. Den
# ar en kalkyl och inget utfall -- lanen ar inte placerade, rantan ar antagen och
# anskaffningskostnaden kan annu rora sig -- och darfor en egen kalla och inte en
# ekonomisk plan: betyget marks som prognos (FORECAST nedan), och nar planen eller
# det forsta bokslutet kommer syns det som ett nytt dokument i document_set.py.
READ_SOURCES = ("arsredovisning", "ekonomisk_plan", "kostnadskalkyl", "styrelsesvar")

# Kallor som ar en prognos och inte ett utfall. Betyget raknas pa dem som pa
# ett bokslut, men rapporten sager vad det vilar pa.
FORECAST = ("ekonomisk_plan", "kostnadskalkyl")

# ------------------------------------------------------------- underhallet
# De fyra tunga posterna, deras andel av en hel underhallsrunda och hur ofta de
# aterkommer. Cyklerna ar branschens planeringstal och inte skattade ur vart
# material -- det innehaller inga underhallsplaner att skatta ur. Andelarna
# summerar till ett och fordelar EN kostnad; se modulens inledning for varfor
# det ar en schablon och inte fyra.
ITEMS = ("stam", "fasad", "fonster", "tak")
SHARE = {"stam": 0.45, "fasad": 0.20, "fonster": 0.20, "tak": 0.15}
CYCLE = {"stam": 50, "fasad": 35, "fonster": 40, "tak": 40}

# En hel runda, kr per kvm. Antagen och dokumenterad: ett stambyte med badrum
# ligger i Stockholm pa fem siffror per kvadratmeter och utgor knappt halften av
# rundan. Talet bestammer hur mycket sparandet vager mot behovet.
ROUND_PER_SQM = 12000

# Tidsvikten. Full vikt pa det som ligger inom NARA ar, linjart avtagande till
# noll vid MAINTENANCE_HORIZON. En taper och inte en diskonteringsranta: rantan hade kravt
# annu ett antaget tal utan att saga nagot mer an "langre bort vager mindre".
NEAR = 5
MAINTENANCE_HORIZON = 20

# Hur manga ars sparande som far raknas som finansiering. Langre fram an sa ar
# bade sparandet och projektet gissningar.
SAVING_YEARS = 15

# En planerad post ar ett bevis; en post som cykeln kallar forfallen utan att
# nagon plan namner den ar ett antagande, och de tva ska inte vaga lika.
#
# Skalet ar inte forsiktighet utan att cykeln bevisligen har fel i just de
# fallen: en forening som inte bytt stammar pa nittio ar har inte gjort det
# darfor att den inte behovt det i den takt schablonen forutsatter. De salda
# pekar at samma hall -- Bellmansgatan 15 har originalstammar i ett hus fran
# 1929, och marknaden betalade nastan 20 % mer an modellen sager, inte mindre.
OVERDUE_WITHOUT_PLAN = 0.5

# Hur stor del av rundan som maste vara kand for att underhallet ska raknas alls.
# Ett objekt dar bara en lattare post ar daterad ger annars ytterligheter at
# bada hallen: kanner vi bara att fasaden ar nyrenoverad ser hela foreningen
# nyrenoverad ut, och kanner vi bara att fonstren ar gamla ser den forfallen ut.
# Gransen ar satt sa att stammen ensam racker -- den ar posten som avgor -- eller
# tva av de tre ovriga.
MIN_KNOWN = 0.45

_cache = {}


def _effective_debt(o):
    """Foreningens skuld per kvm, sedd fran bostaden.

    Arsredovisningen anger ibland bostadens egen andel i kronor -- raknad pa
    andelstalet och inte pa ytan -- och da ar det den siffran som galler.
    Andelstalet ar det som faktiskt binder bostaden vid skulden; ytan ar en
    approximation av det. Ovriga fall far skulden per kvm rakt av.
    """
    f = o.get("forening") or {}
    boa = float(o["living_area"])
    if f.get("andel_skuld_kr") is not None:
        return f["andel_skuld_kr"] / boa
    if f.get("skuld_kvm") is not None:
        return float(f["skuld_kvm"])
    return None


def _anchors():
    """Aret allt matas mot: underlagets datahorisont, aldrig klockan.

    Samma ankare som urvalsfonstret och tidsfaktorn anvander, av samma skal
    (valuation.datahorisont). Foljde det klockan skulle varje projekt krypa
    narmare for varje dag som gick utan att en enda uppgift andrats, och
    inaktualitet skulle se ut som ett underhallsbehov.
    """
    return method_figures.evidence()["horisont"].year


def _maintenance_need(o):
    """Ofinansierat underhallsbehov i kronor for ett objekt.

    None nar ingen enda post ar kand. Se modulens inledning for hur posterna
    vags och varfor okanda poster utesluts i stallet for att antas vara i nyskick.
    """
    u = MAINTENANCE.get(o["slug"]) or {}
    boa = float(o["living_area"])
    nu = _anchors()
    planerat = u.get("planerat") or {}
    vagt = 0.0
    kand = 0.0
    ar_kvar = []
    for typ in ITEMS:
        if typ in planerat:
            forfaller, bevisad = planerat[typ], True
        elif u.get(typ):
            forfaller, bevisad = u[typ] + CYCLE[typ], False
        else:
            continue
        kvar = forfaller - nu
        if kvar <= NEAR:
            vikt = 1.0
        elif kvar >= MAINTENANCE_HORIZON:
            vikt = 0.0
        else:
            vikt = (MAINTENANCE_HORIZON - kvar) / float(MAINTENANCE_HORIZON - NEAR)
        if not bevisad and kvar <= 0:
            vikt *= OVERDUE_WITHOUT_PLAN
        vagt += vikt * SHARE[typ]
        kand += SHARE[typ]
        if vikt > 0:
            ar_kvar.append(max(0, kvar))
    if kand < MIN_KNOWN - 1e-9:
        return None
    # Skalas upp till en hel runda over de poster vi kanner: annars vore ett
    # okant fonsterar samma sak som ett nyrenoverat fonster.
    andel_kvar = vagt / kand
    if u.get("fonderat"):
        return dict(kr=0.0, andel=andel_kvar, kand=kand, fonderat=True, anm=u.get("anm"))
    if u.get("kostnad_kr"):
        # En kand projektkostnad avser hela foreningen; var del ar var yta. Den
        # gar fore schablonen: foreningens egen offert vet vad arbetet kostar.
        brutto = u["kostnad_kr"] * boa / _association_area(o)
    else:
        brutto = andel_kvar * ROUND_PER_SQM * boa
    spar = (o.get("forening") or {}).get("sparande_kvm")
    hinner = 0.0
    if spar:
        ar = min(SAVING_YEARS, max(ar_kvar) if ar_kvar else 0)
        hinner = max(0.0, spar) * boa * ar
    return dict(kr=max(0.0, brutto - hinner), andel=andel_kvar, kand=kand,
                brutto=brutto, sparat=hinner, fonderat=False, anm=u.get("anm"))


def _association_area(o):
    """Foreningens upplatna yta, avlast ur association_size dar den star.

    Bara den kanda projektkostnaden behover den, och saknas den faller vi
    tillbaka pa bostadens andel av en forening i urvalets storlek.
    """
    import re
    m = re.search(r"(\d[\d  ]*)\s*kvm", str(o.get("association_size") or ""))
    if m:
        return float(m.group(1).replace(" ", "").replace(" ", ""))
    return 2000.0


def reference():
    """Skulden och underhallet over materialet, och vad de vilar pa."""
    def gor():
        rader = []
        utan = []
        for o in ALL_OBJECTS:
            f = o.get("forening") or {}
            v = _effective_debt(o)
            if f.get("kalla") in READ_SOURCES and v is not None:
                rader.append((o["slug"], v, f.get("kalla"), f.get("namnare")))
            else:
                utan.append((o["slug"], f.get("kalla") or "saknas"))
        varden = sorted(r[1] for r in rader)
        # Namnaren ar inte densamma overallt: tre foreningar redovisar skulden
        # per bostadsyta eller totalyta och inte per upplaten bostadsrattsyta.
        # Basen skiljer for att fastigheterna skiljer -- lokaler och hyresratter
        # bar bade yta och intakter -- och nagon omrakning mellan dem finns inte
        # att gora utan att hitta pa en. De raknas med, och vilka de ar star har.
        avvikande = [r[0] for r in rader if r[3] and r[3] != "bostadsrattsyta"]
        netto = [o["slug"] for o in ALL_OBJECTS
                 if (o.get("forening") or {}).get("matt") == "netto"]
        # Underhallet per kvm, over de objekt dar det gar att rakna.
        beh = {}
        for o in ALL_OBJECTS:
            b = _maintenance_need(o)
            if b is not None:
                beh[o["slug"]] = b["kr"] / float(o["living_area"])
        u_varden = sorted(beh.values())
        return dict(referens=statistics.median(varden), n=len(rader),
                    min=varden[0], max=varden[-1], rader=rader, utan=utan,
                    avvikande_namnare=avvikande, netto=netto,
                    skuldfria=sum(1 for v in varden if v == 0),
                    u_referens=statistics.median(u_varden), u_n=len(u_varden),
                    u_min=u_varden[0], u_max=u_varden[-1], u_per_kvm=beh,
                    u_utan=[o["slug"] for o in ALL_OBJECTS if o["slug"] not in beh])
    if "underlag" not in _cache:
        _cache["underlag"] = gor()
    return _cache["underlag"]


def _objects():
    if "byslug" not in _cache:
        _cache["byslug"] = {o["slug"]: o for o in ALL_OBJECTS}
    return _cache["byslug"]


def check():
    """Typade faltet mot nyckeltalstabellen i samma post.

    Skulden star nu pa tva stallen i faktabasen: i `forening` som modellen
    raknar med, och i `key_figures` som rapporten trycker. Det ar ett medvetet
    dubbelarbete -- tabellen ar prosa med enheter och forbehall, faltet ar ett
    tal -- men tva kopior av samma uppgift glider isar, och da sager rapportens
    tabell en sak och dess prisbild en annan utan att nagot gar sonder. Den har
    kontrollen ar det som gar sonder.

    Ett harlett tal (`harledd`) hoppas over: det star per definition inte i
    tabellen, och hur det raknats fram star i `anm`.
    """
    import re
    fel = []
    for o in ALL_OBJECTS:
        f = o.get("forening") or {}
        if f.get("harledd") or f.get("skuld_kvm") is None:
            continue
        tal = []
        for lab, val in (o.get("key_figures") or []):
            if not re.search(r"(skuld|lån|belåning)", lab, re.I) or "kvm" not in lab.lower():
                continue
            m = re.search(r"(\d[\d  ]*)", str(val))
            if m:
                tal.append(float(m.group(1).replace(" ", "").replace(" ", "")))
        if not tal:
            continue
        if not any(abs(t - f["skuld_kvm"]) <= max(1.0, 0.01 * max(t, 1)) for t in tal):
            fel.append("%s: association.skuld_kvm = %s, men nyckeltalen sager %s"
                       % (o["slug"], f["skuld_kvm"],
                          " / ".join("%.0f" % t for t in tal)))
    return fel


# ------------------------------------------------------------------ betyget
# Foreningen i rangordningen, och det enda stalle dar foreningens ekonomi vags:
# den drar inte i nagot pris. Betyget mater risken ni bar -- skulden, underhallet
# och det som kan hoja avgiften.
#
# Fyra matt, alla lasta ur underlaget:
#
#   skuld       skulden per kvm (_effective_debt).
#   underhall   det ofinansierade underhallsbehovet per kvm (_maintenance_need).
#   rantechock  rantekansligheten ganger andelen av lanen som far ny ranta
#               inom ett ar: den avgiftshojning en procentenhet hogre ranta
#               kraver redan nasta ar. Ger bara svagheter -- att vara skuldfri
#               raknas redan under skulden. Lan som annu inte ar placerade
#               (lan_ej_placerade i ASSOCIATION_RISK, och alltid for en
#               kostnadskalkyl) far ny ranta i sin helhet, och andelen ar da ett.
#               Fram till 2026-10-16 raknades de som okanda, och da avgjorde
#               lasbarheten betyget: alla fjorton foreningar fran 2012 och senare
#               har hog skuld och underhallet langt fram, och de vars lanevillkor
#               var lasta blev Mycket svag medan de utan blev Medel --
#               Tegelviksgatan 14 pa 15 841 kr/kvm tre steg over Siloplatsen 2
#               pa 13 969. En kalkyl vars avgift vilar pa en antagen ranta har
#               ingen ranta last an, och det ar hela skulden som far sin forsta.
#   hojning     en aviserad hojning som inte ligger i annonsens avgift.
#
# Soliditeten ar inte med. Den provades och gav Mjolnarvagen 26 -- sju
# medlemmar, 227 tkr i kassan, urvalets hogsta skuld bland markagarna --
# betyget Stark, pa 89 % som bara sager att foreningen bildades 2012 med
# marknadsmassiga insatser. Soliditeten mater nar foreningen kopte huset.
#
# Tre av dem jamfors mot materialets egna kvartiler och inte mot tal skrivna i
# koden: den fjardedel som ar starkast pa ett matt far en styrka, den som ar
# svagast en svaghet. Tal som "under 2 000 kr/kvm ar lagt" ar branschens
# tumregler och sager ingenting om det har urvalet. Hojningens grans och
# betygets trosklar ar daremot regler och inte skattningar, pa samma satt som
# urvalsstegarna i valuation.
#
# Betyget har fem steg. De forsta versionen hade tre -- Stark, Medel, Svag -- och
# da hamnade alla femton redovisade i Medel: en forening med en svaghet och
# ingen styrka betygsattes likadant som en med det omvanda, och skillnaderna
# mellan de ledande bostaderna fanns i underlaget men inte i betyget. Stegen
# ar nu:
#
#   Mycket stark / Mycket svag   minst THRESHOLD matt pa samma sida, och fler an
#                                pa den andra
#   Stark / Svag                 fler pa den ena sidan an pa den andra
#   Medel                        lika manga, ofta inga alls
#
# En forening vars skuld inte ar last far betyget Okänd och inget annat:
# i en rangordning ar ovisshet en nackdel i sig, och den ska synas som en.
FEE_RISE_LIMIT = 5.0
THRESHOLD = 2          # antal styrkor eller svagheter ett "Mycket"-betyg kraver
GRADES = ("Mycket stark", "Stark", "Medel", "Svag", "Okänd", "Mycket svag")


def _grade_measures(o):
    """De fem matten for ett objekt; None dar underlaget inte bar ett."""
    f = o.get("forening") or {}
    r = ASSOCIATION_RISK.get(o["slug"]) or {}
    v = _effective_debt(o)
    skuld = v if (f.get("kalla") in READ_SOURCES and v is not None) else None
    rk = r.get("rk")
    ej_placerade = _loans_unplaced(o)
    andel = 1.0 if ej_placerade else r.get("andel_12m")
    if rk == 0:
        chock = 0.0
    elif rk is not None and andel is not None:
        chock = rk * andel * r.get("netto_kvot", 1.0)
    else:
        chock = None
    return dict(skuld=skuld, underhall=reference()["u_per_kvm"].get(o["slug"]),
                rantechock=chock, hojning=r.get("hojning"), ej_placerade=ej_placerade)


def _loans_unplaced(o):
    """Ar foreningens lan annu inte placerade? Se rantechock ovan.

    En kostnadskalkyl upprattas fore byggstarten, och lanen placeras forst nar
    huset star fardigt -- for den ar svaret alltid ja. En ekonomisk plan kan
    ligga pa bada sidor om placeringen, och dar maste ASSOCIATION_RISK saga det.
    """
    f = o.get("forening") or {}
    r = ASSOCIATION_RISK.get(o["slug"]) or {}
    return bool(r.get("lan_ej_placerade", f.get("kalla") == "kostnadskalkyl"))


def _newly_built(o):
    """Byggaret, om husets tunga poster ar de ursprungliga och huset yngre an MAINTENANCE_HORIZON ar.

    Da ligger underhallet framfor foreningen och inte bakom den, och styrkan ska
    saga det. Mattet ar detsamma -- ingenting faller inom MAINTENANCE_HORIZON -- men
    "underhallet bakom sig" ar fel om ett hus som annu inte ar byggt.
    """
    u = MAINTENANCE.get(o["slug"]) or {}
    ar = [u[t] for t in ITEMS if u.get(t)]
    m = re.search(r"(1[6-9]\d\d|20\d\d)", str(o.get("build_year") or ""))
    if not ar or not m:
        return None
    byggar = int(m.group(1))
    return byggar if all(a == byggar for a in ar) and _anchors() - byggar < MAINTENANCE_HORIZON else None


def grade_basis():
    """Kvartilerna for varje matt, raknade over hela materialet vid korning."""
    if "betyg" not in _cache:
        matt = {o["slug"]: _grade_measures(o) for o in ALL_OBJECTS}
        kv = {}
        for namn in ("skuld", "underhall", "rantechock"):
            varden = sorted(m[namn] for m in matt.values() if m[namn] is not None)
            q = statistics.quantiles(varden, n=4, method="inclusive")
            kv[namn] = dict(q1=q[0], q3=q[2], n=len(varden))
        _cache["betyg"] = dict(matt=matt, kvartil=kv)
    return _cache["betyg"]


def grade(slug):
    """Foreningens betyg i rangordningen, med de styrkor och svagheter det vilar pa
    och poangen inom betyget."""
    return dict(_grade(slug), poang=score(slug), sammanvagt=combined(slug))


def _grade(slug):
    u = grade_basis()
    m, kv = u["matt"][slug], u["kvartil"]
    styrkor, svagheter = [], []

    def kr(x):
        return "{:,}".format(int(round(x))).replace(",", " ")

    if m["skuld"] is not None:
        if m["skuld"] <= kv["skuld"]["q1"]:
            styrkor.append("låg skuld (%s kr/kvm)" % kr(m["skuld"]) if m["skuld"] else "skuldfri")
        elif m["skuld"] >= kv["skuld"]["q3"]:
            svagheter.append("hög skuld (%s kr/kvm)" % kr(m["skuld"]))
    if m["underhall"] is not None:
        if m["underhall"] <= kv["underhall"]["q1"]:
            ny = _newly_built(_objects()[slug])
            styrkor.append("hus från %d – inget tungt underhåll inom %d år" % (ny, MAINTENANCE_HORIZON)
                           if ny else "det tunga underhållet bakom sig")
        elif m["underhall"] >= kv["underhall"]["q3"]:
            svagheter.append("tungt underhåll framför sig som sparandet inte täcker")
    if m["rantechock"] is not None and m["rantechock"] > 0 \
            and m["rantechock"] >= kv["rantechock"]["q3"]:
        svagheter.append("räntechock: en procentenhet kräver %s %% högre avgift %s"
                         % (("%.1f" % m["rantechock"]).replace(".", ","),
                            "när lånen placeras" if m["ej_placerade"] else "inom ett år"))
    if m["hojning"] is not None and m["hojning"] >= FEE_RISE_LIMIT:
        svagheter.append("aviserad avgiftshöjning om %s %% som inte syns i annonsen"
                         % ("%g" % m["hojning"]).replace(".", ","))

    # Ytterstegen kraver minst THRESHOLD pa den vinnande sidan. En ren nettoregel
    # (styrkor minus svagheter) provades forst och gav Sandhamnsgatan 75C --
    # urvalets hogsta skuld och storsta rantechock -- samma betyg som en
    # forening med en enda svaghet, eftersom ett nybyggt hus har underhallet
    # langt framfor sig: en styrka som inte har med skulden att gora tog ut en
    # av tva svagheter som har det. Tva svagheter ar Mycket svag oavsett.
    st, sv = len(styrkor), len(svagheter)
    if m["skuld"] is None:
        b = "Okänd"
    elif st >= THRESHOLD and st > sv:
        b = "Mycket stark"
    elif sv >= THRESHOLD and sv > st:
        b = "Mycket svag"
    elif st > sv:
        b = "Stark"
    elif sv > st:
        b = "Svag"
    else:
        b = "Medel"
    kalla = (_objects()[slug].get("forening") or {}).get("kalla")
    return dict(betyg=b, styrkor=styrkor, svagheter=svagheter, matt=m,
                prognos=kalla in FORECAST and m["skuld"] is not None, kalla=kalla)


# ------------------------------------------------------------------ poangen
#
# Med fem steg hamnade 19 av 51 foreningar i Medel, och pa tva satt som inte
# har med varandra att gora: nio dar inget matt sticker ut alls, tio dar en
# styrka och en svaghet tar ut varandra. Kvartilgransen kastar dessutom bort
# hur langt forbi den ett matt ligger -- 7 300 kr/kvm i skuld raknas som 26 000.
# Poangen ar betyget med de decimalerna tillbaka.
#
# Den ar ingen ny vagning utan betygets egna regler i finare upplosning. Varje
# matt bidrar med sin avvikelse fran materialets mitt, 0,5 minus percentilen,
# och bidragen *summeras*: tva svagheter vager tyngre an en styrka, precis som
# i betyget. Ett forsta utkast tog medelvardet och gav Birkagatan 28A -- Mycket
# svag, med urvalets tyngsta ofinansierade underhall och en aviserad hojning --
# 4,4 av 10, over flera Svag: medelvardet lat den laga skulden spada ut
# underhallet. Rantechocken kan bara dra ned, som i betyget, eftersom en lag
# chock mest ar lag skuld en gang till; och en aviserad hojning over
# FEE_RISE_LIMIT drar lika mycket som det svagaste tankbara mattet, eftersom den
# i betyget ar en hel svaghet. Ett matt som inte ar last bidrar med noll.
#
# Sammanvagningen bestammer bara ordningen *inom* betyget. Poangen ligger i
# betygets eget band -- Mycket svag 0-2, Svag 2-4, Medel 4-6, Stark 6-8, Mycket
# stark 8-10 -- och placeras dar efter sin rang bland foreningarna med samma
# betyg, sa att poang och betyg aldrig kan saga emot varandra: en forening med
# hogre betyg har alltid hogre poang. Rang och inte avstand, for att underlaget
# ar handavlast och underhallet en schablon; tva tiondelar i sammanvagningen ar
# ingen skillnad man ska lasa nagot i. KANT haller poangen borta fran bandets
# granser, sa att 6,0 aldrig behover betyda bade Medel och Stark. Okänd far
# ingen poang.
#
# Dar sammanvagningen och betyget anda gar isar ska det synas och inte jamnas
# ut i tysthet. score_contradictions() later sammanvagningen dela ut betygen i
# samma antal som betyget gor och listar de foreningar som da hamnar minst
# DISTANCE steg fran sitt betyg. Det ar ingen felsignal i koden utan en fraga om
# betygets regel -- en aviserad hojning om 28 % vager i betyget som en om 5 %.
BAND = {"Mycket svag": 0.0, "Svag": 2.0, "Medel": 4.0, "Stark": 6.0, "Mycket stark": 8.0}
WIDTH = 2.0
EDGE = 0.2
DISTANCE = 2


def _percentile(namn, x):
    """Andelen av materialet under x, lika varden till halften (mittrang)."""
    varden = [m[namn] for m in grade_basis()["matt"].values() if m[namn] is not None]
    under = sum(1 for v in varden if v < x)
    lika = sum(1 for v in varden if v == x)
    return (under + 0.5 * lika) / len(varden)


def combined(slug):
    """Betygets matt sammanvagda till ett tal; over noll ar starkare an materialets mitt."""
    m = grade_basis()["matt"][slug]
    if m["skuld"] is None:
        return None
    s = 0.5 - _percentile("skuld", m["skuld"])
    if m["underhall"] is not None:
        s += 0.5 - _percentile("underhall", m["underhall"])
    if m["rantechock"] is not None:
        s += min(0.0, 0.5 - _percentile("rantechock", m["rantechock"]))
    if m["hojning"] is not None and m["hojning"] >= FEE_RISE_LIMIT:
        s -= 0.5
    return s


def _all_scores():
    if "poang" not in _cache:
        grupper = {}
        for o in ALL_OBJECTS:
            b = _grade(o["slug"])["betyg"]
            if b in BAND:
                grupper.setdefault(b, []).append((combined(o["slug"]), o["slug"]))
        ut = {}
        for b, rader in grupper.items():
            n = len(rader)
            for s, slug in rader:
                if n == 1:
                    plats = 0.5
                else:
                    under = sum(1 for t, _ in rader if t < s)
                    lika = sum(1 for t, _ in rader if t == s) - 1
                    plats = (under + 0.5 * lika) / (n - 1)
                ut[slug] = round(BAND[b] + EDGE + (WIDTH - 2 * EDGE) * plats, 1)
        _cache["poang"] = ut
    return _cache["poang"]


def score(slug):
    """Poangen 0-10 inom betygets band, None for Okänd."""
    return _all_scores().get(slug)


def score_contradictions():
    """(slug, betyg, betyget sammanvagningen ger) dar de skiljer DISTANCE steg eller mer."""
    steg = ("Mycket svag", "Svag", "Medel", "Stark", "Mycket stark")
    satta = [(_grade(o["slug"])["betyg"], o["slug"]) for o in ALL_OBJECTS]
    satta = [(b, s) for b, s in satta if b in BAND]
    antal = [sum(1 for b, _ in satta if b == g) for g in steg]
    ordning = sorted((s for _, s in satta), key=combined)
    tilldelat, i = {}, 0
    for g, n in zip(steg, antal):
        for s in ordning[i:i + n]:
            tilldelat[s] = g
        i += n
    return [(s, b, tilldelat[s]) for b, s in satta
            if abs(steg.index(b) - steg.index(tilldelat[s])) >= DISTANCE]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    u = reference()
    print("REFERENS   %.0f kr/kvm  (median over %d lasta foreningar, %.0f - %.0f, "
          "%d skuldfria)" % (u["referens"], u["n"], u["min"], u["max"], u["skuldfria"]))
    if u["avvikande_namnare"]:
        print("           annan namnare an bostadsrattsyta: %s"
              % ", ".join(u["avvikande_namnare"]))
    if u["netto"]:
        print("           raknad netto (arsredovisningen anger den): %s"
              % ", ".join(u["netto"]))
    if u["utan"]:
        print("           utan last underlag (Okänd): %s"
              % ", ".join("%s (%s)" % t for t in u["utan"]))
    fel = check()
    if fel:
        print("\nMOTSAGELSER mot nyckeltalstabellen:")
        for f in fel:
            print("  %s" % f)
    print()
    print("UNDERHALL  referens %.0f kr/kvm ofinansierat behov (median over %d objekt, "
          "%.0f - %.0f)" % (u["u_referens"], u["u_n"], u["u_min"], u["u_max"]))
    print("           runda %s kr/kvm, full vikt inom %d ar, noll vid %d"
          % ("{:,}".format(ROUND_PER_SQM).replace(",", " "), NEAR, MAINTENANCE_HORIZON))
    if u["u_utan"]:
        print("           utan kand underhallshistorik: %s"
              % ", ".join(u["u_utan"]))

    kv = grade_basis()["kvartil"]
    print()
    print("BETYG      skuld %.0f / %.0f kr/kvm, underhall %.0f / %.0f kr/kvm, rantechock "
          "svaghet fran %.1f %%, hojning fran %.0f %%, troskel %d"
          % (kv["skuld"]["q1"], kv["skuld"]["q3"], kv["underhall"]["q1"],
             kv["underhall"]["q3"], kv["rantechock"]["q3"], FEE_RISE_LIMIT, THRESHOLD))
    for o in sorted(ALL_OBJECTS, key=lambda o: (GRADES.index(grade(o["slug"])["betyg"]),
                                                -(grade(o["slug"])["poang"] or 0))):
        b = grade(o["slug"])
        print("  %-24s %-12s %4s  %s" % (o["slug"], b["betyg"],
                                         "%.1f" % b["poang"] if b["poang"] is not None else "-",
                                         " | ".join(["+ " + s for s in b["styrkor"]]
                                                    + ["- " + s for s in b["svagheter"]])))
    mots = score_contradictions()
    print()
    print("BETYG MOT SAMMANVAGNING  minst %d steg isar: %s"
          % (DISTANCE, "%d (en fraga om betygets regel)" % len(mots) if mots else "inga"))
    for s, b, g in mots:
        print("  %-24s betyg %-12s sammanvagningen %s" % (s, b, g))
