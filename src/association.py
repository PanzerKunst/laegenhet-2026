# -*- coding: utf-8 -*-
"""Foreningens ekonomi som en term i det motiverade vardet.

**Sedan 2026-09-24 dras termen i motiverat varde och inte i J** (se
valuation.justified_value). Den lag fram till dess pa varje jamforelserad, och
provningen nedan gjordes medan den lag dar. Den flyttades darfor att provet inte
markte den: medelfelet mot de salda var detsamma med och utan termen.
Marknaden i materialet betalar alltsa inte synbart for foreningens skuld, och
en term som inte forutsager slutpriset hor inte hemma i ett tal som kallas
bedomt slutpris. Vad skulden ar vard for den som tar over den ar daremot
precis vad motiverat varde ar till for. method_figures.backtest() raknar felet
bade med och utan termen, sa att det syns om det andras.

I en bostadsratt sitter de tunga posterna i foreningen, och fram till nu bars
den insikten bara av prosan: modellen sag avgiften men inte skulden bakom den.
Tva bostader med samma yta, samma epok och samma avgift kunde darmed fa samma
prisbild fast den ena foreningen var skuldfri och den andra lag pa 16 946
kr/kvm. Den har modulen ar den termen.

Tre saker skiljer den fran modellens ovriga termer, och alla tre ar
begransningar som ska sta utskrivna och inte gommas.

**Den ar ensidig.** Ovriga termer ar tvasidiga -- de jamfor bostaden med det
enskilda jamforelseobjektet. Det gar inte har: Boolis slutprissidor bar en lank
till foreningen men inga siffror om den (fliken "Foreningen" byggs med
JavaScript), sa vi vet ingenting om jamforelseobjektens foreningar. Justeringen
gar darfor fran *typisk forening i kvarteret* till *den har foreningen*, och
"typisk" ar dartill ett antagande: vi laser var egen medians forening, inte
poolens.

**Referensen ar materialets egen median** och inget avskrivet tal. Samma skal
som i method_figures: ett tal som skattas en gang och sedan skrivs av aldras
utan att nagot gar sonder. Medianen raknas over de foreningar vars underlag
faktiskt ar last -- arsredovisning, ekonomisk plan, kostnadskalkyl eller
styrelsens eget svar.
En uppgift ur en saljtext ar inte ett last underlag och far varken paverka
medianen eller sin egen bostad; den bostaden far noll och en flagga, alltsa
behandlas som typisk, vilket ar det enda arliga svaret nar vi inte vet.

**Kapitaliseringsgraden ar antagen, inte skattad.** Marknaden betalar inte
krona for krona for foreningens skuld, och hur mycket den betalar gar inte att
skatta ur det har materialet -- det skulle krava foreningsdata pa
jamforelseobjekten, vilket ar precis det vi inte har. Graden ar darfor satt och
provad mot backtestet i method_figures, som har vetoratt men inte bevisborda --
vad det stoppar och inte stoppar star langst ned i den har inledningen. Samma
slag av medvetet antagande som FEE_CAPITALISATION i
valuation, och den ska fortsatta vara markt som ett antagande aven nar den rakar
peka at ratt hall.

Provningen visade ocksa vad den var till for. Termen raknade forst pa
bruttoskuld, och medelfelet mot de tio salda steg fran 8,47 till 9,01 %. Hela
forsamringen lag hos Torstenssonsgatan 8: 26,37 Mkr i lan men 25,92 Mkr i
kassan, alltsa 0,45 Mkr i nettoskuld, och marknaden betalade som om lanen inte
fanns. Skulden raknas darfor **netto dar arsredovisningen anger den** och brutto
i ovrigt (`matt` i faktabasen), vilket ocksa ar det matt som redan gallde for de
foreningar som redovisar bostadens indirekta nettoskuld. Med det mattet ligger
medelfelet pa 8,45 % mot 8,47 % utan termen alls.

Det ar ingen bekraftelse. Tio salda objekt, de flesta nara medianen, gor testet
namnast okansligt for graden -- 8,44 till 8,46 % mellan 0,3 och 0,8 -- och det
kan alltsa varken bekrafta eller motbevisa den. Vad det kunde, och gjorde, var
att stoppa ett matt som var fel. Att termen inte forbattrar traffen ar inget
argument mot den: den ratta jamforelsen finns inte i materialet, eftersom
jamforelseobjektens foreningar ar okanda och skillnaden mellan dem darfor ligger
kvar som brus i varje rad vi jamfor mot.

Brutto overskattar i ovrigt skulden med foreningens kassa. For de flesta ar det
en brakdel av ett ars avgifter; det ar nar det inte ar det som mattet spelar
roll, och da star nettot i arsredovisningen.

Tva saker ligger medvetet **inte** har:

Soliditeten. Den ar for en brf i hog grad en bokforingsfraga -- ett hus fran
1891 till anskaffningsvarde och ett uppskrivet 2023 ger tva soliditeter som inte
sager samma sak om styrkan, och fem foreningar i urvalet bar en soliditet som
helt eller delvis vilar pa en uppskrivningsfond. Den stannar i risktexten, och
den ar inte heller med i betyget langst ned -- se dar varfor.

Rantekansligheten. Den ar i huvudsak skulden uttryckt mot avgiftsintakterna, och
att prissatta bada vore att rakna samma sak tva ganger. I priset stannar den som
nyckeltal; i rangordningen ar den en del av betyget langst ned i modulen.

Termen har tva halvor. **Skuldsidan** ar vad foreningen redan lanat. **Underhallssidan**
ar vad den annu inte betalat: ett stambyte som ligger framfor foreningen ar inte
samma sak for priset som ett som ligger bakom den, och skillnaden hor hemma i
formeln och inte bara i prosan. Bada mats mot materialets egen median och laggs
ihop till ett belopp.

Underhallssidan rakar pa fyra tunga poster -- stam, fasad, fonster, tak --
eftersom det ar de som star i foreningarnas egna underhallshistoriker och de som
kostar. Varje post har en cykel, och det ar avstandet till nasta gang som vags:
inom fem ar full vikt, darefter avtagande till noll vid tjugo. Ar posten
uttryckligen planerad ett visst ar galler det aret framfor cykeln -- foreningens
egen plan vet mer an en schablon.

Tva saker gor rakningen arlig i stallet for exakt. Kostnaden ar **en enda
schablon** for en hel underhallsrunda, fordelad pa de fyra posterna, och inte
fyra skattade prislappar: materialet innehaller nastan aldrig en kostnad per
projekt, och fyra pahittade tal ser mer vetenskapliga ut an ett. Och en post vars
ar vi inte kanner **utesluts**, varpa resten skalas upp till en hel runda -- ett
okant fonsterar far alltsa inte se ut som ett nyrenoverat fonster. Kanner vi
ingen post alls far bostaden ingen underhallsjustering.

Fran det bruttobeloppet dras vad foreningen hinner spara till dess. Det ar den
enda platsen dar foreningens styrka och inte bara dess alder rakas in, och det ar
avsiktligt: en forening som sparar 626 kr/kvm om aret moter sitt stambyte pa ett
annat satt an en som sparar noll.

**Vad backtestet sager om underhallssidan, och vad det inte sager.** Den
forsamrar traffen mot de tio salda fran 8,45 till 8,52 %, alltsa sju hundradelar
av en procentenhet. Forsamringen ar entydig i riktning -- varje hogre schablon
ger ett hogre fel -- och den ligger nastan helt pa tva objekt som modellen redan
underskattar grovt utan termen: Johannes Plan 1 med -27 % och Bellmansgatan 15
med -20 %. Bellmansgatan ar dessutom den mest talande: originalstammar i ett hus
fran 1929, och marknaden betalade tjugo procent over modellen. Det ar samma slags
besked som redan star i valuation.OBJECT_FACTOR om Nybrogatan 73A -- att lagga ett
avdrag dar den enda affar vi har pekar at andra hallet vore att overprova
utfallet -- och det ar skalet till OVERDUE_WITHOUT_PLAN ovan.

Termen star kvar anda, och gransen for vad vetot stoppar ar darmed vard att vara
tydlig med: **det stoppar en vasentlig forsamring med en pavisbar orsak i mattet**,
som bruttoskulden ovan (en halv procentenhet, hela felet hos en forening med lika
mycket i kassan som i lan). Sju hundradelar pa tio objekt ar inte det. Skulle
antalet salda objekt vaxa och forsamringen sta kvar, ar det underhallssidan som
ska omprovas forst.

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
# fore forhandsavtalen och granskad av tva intygsgivare, och den bar allt termen
# behover: belaningen, lanen per lagenhet, sparandet och rantekansligheten. Den
# ar en kalkyl och inget utfall -- lanen ar inte placerade, rantan ar antagen och
# anskaffningskostnaden kan annu rora sig -- och darfor en egen kalla och inte en
# ekonomisk plan: betyget marks som prognos (FORECAST nedan), och nar planen eller
# det forsta bokslutet kommer syns det som ett nytt dokument i document_set.py.
READ_SOURCES = ("arsredovisning", "ekonomisk_plan", "kostnadskalkyl", "styrelsesvar")

# Kallor som ar en prognos och inte ett utfall. Betyget raknas pa dem som pa
# ett bokslut, men rapporten sager vad det vilar pa.
FORECAST = ("ekonomisk_plan", "kostnadskalkyl")

# Hur stor del av skuldskillnaden som slar igenom i priset. Antagen, se
# modulens inledning, och provad mot backtestet. Under 1,0 for att marknaden
# bevisligen inte prissatter foreningsskuld fullt ut: gjorde den det skulle
# avgiften och skulden tillsammans forklara mer av spridningen an de gor.
CAPITALISATION = 0.6

# Tak pa termen, som andel av det belopp den dras ifran. Tillampas i
# valuation.justified_value() mot J_lag och J_hog var for sig (fram till
# 2026-09-24 mot varje jamforelserad i valuation.adjust()), och
# finns for att en ytterlighet som Norra Stationsgatan 62B (16 946 kr/kvm mot
# medianens dryga tretusen) annars ensam skulle bestamma bostadens prisbild.
CAP = 0.08

# ------------------------------------------------------------- underhallet
# De fyra tunga posterna, deras andel av en hel underhallsrunda och hur ofta de
# aterkommer. Cyklerna ar branschens planeringstal och inte skattade ur vart
# material -- det innehaller inga underhallsplaner att skatta ur. Andelarna
# summerar till ett och fordelar EN kostnad; se modulens inledning for varfor
# det ar en schablon och inte fyra.
ITEMS = ("stam", "fasad", "fonster", "tak")
SHARE = {"stam": 0.45, "fasad": 0.20, "fonster": 0.20, "tak": 0.15}
CYCLE = {"stam": 50, "fasad": 35, "fonster": 40, "tak": 40}

# En hel runda, kr per kvm. Antagen och dokumenterad, som kapitaliseringsgraden:
# ett stambyte med badrum ligger i Stockholm pa fem siffror per kvadratmeter och
# utgor knappt halften av rundan. Talet bestammer termens skala och provas mot
# backtestet.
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
# darfor att den inte behovt det i den takt schablonen forutsatter. Backtestet
# pekar at samma hall -- Bellmansgatan 15 har originalstammar i ett hus fran
# 1929, och marknaden betalade nastan 20 % mer an modellen sager, inte mindre.
OVERDUE_WITHOUT_PLAN = 0.5

# Hur stor del av rundan som maste vara kand for att termen ska raknas alls.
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
    """Referensnivan och vad den vilar pa."""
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
        # Underhallssidans referens raknas pa samma satt och over de objekt dar
        # den gar att rakna: medianens behov blir noll, och avvikelsen at bada
        # hallen blir avdrag respektive papslag.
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


def deduction(slug):
    """Foreningsavdraget i kronor for ett objekt: skuld plus kommande underhall.

    Positivt tal = avdrag, negativt = papslag. De tva halvorna raknas var for
    sig mot sin egen median och redovisas var for sig, sa att en bostad som far
    ett avdrag for skulden och ett papslag for ett nyss gjort stambyte inte
    visar upp mellanskillnaden som om ingenting hant.

    Halvorna kan saknas var for sig. En forening utan last bokslut far ingen
    skuldjustering, en utan kand underhallshistorik ingen underhallsjustering,
    och bada behandlas da som typiska -- det enda arliga svaret nar vi inte vet.
    """
    o = _objects()[slug]
    f = o.get("forening") or {}
    boa = float(o["living_area"])
    u = reference()

    v = _effective_debt(o)
    skuld_last = f.get("kalla") in READ_SOURCES and v is not None
    d_skuld = (v - u["referens"]) * boa * CAPITALISATION if skuld_last else 0.0

    b = _maintenance_need(o)
    d_underhall = (b["kr"] - u["u_referens"] * boa) * CAPITALISATION if b else 0.0

    return dict(kr=d_skuld + d_underhall,
                d_skuld=d_skuld, d_underhall=d_underhall,
                skuld_kvm=v, referens=u["referens"],
                u_kr=(b["kr"] if b else None), u_referens=u["u_referens"],
                u_andel=(b["andel"] if b else None),
                u_fonderat=bool(b and b.get("fonderat")),
                u_last=bool(b), u_anm=(b["anm"] if b else (MAINTENANCE.get(slug) or {}).get("anm")),
                flagga=None if skuld_last else (f.get("kalla") or "saknas"),
                last=skuld_last, anm=f.get("anm"),
                namnare=f.get("namnare"), kalla=f.get("kalla"))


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


def sentence(slug):
    """En rad till rapporten om vad termen gor med bostaden."""
    a = deduction(slug)
    if not a["last"]:
        return ("Foreningens skuld ar inte last ur ett bokslut, sa bostaden racknas som "
                "genomsnittlig i sin pool och far ingen foreningsjustering.")
    riktning = "under" if a["skuld_kvm"] < a["referens"] else "over"
    return ("%s kr/kvm i foreningsskuld, %s materialets median %s kr/kvm."
            % (round(a["skuld_kvm"]), riktning, round(a["referens"])))


# ------------------------------------------------------------------ betyget
# Foreningen i rangordningen. Avdraget ovan ar ett vantevarde i kronor, och det
# ligger redan i priset: till sitt rimliga pris ar en bostad i en lanetyngd
# forening ingen samre affar i genomsnitt. Att straffa samma kronor en gang
# till i rangordningen vore att rakna skulden tva ganger. Det rangordningen
# ska vaga ar det priset inte kan bara -- spridningen runt vantevardet, som ni
# bar och inte marknaden -- och det ar vad betyget mater.
#
# Fyra matt, alla lasta ur underlaget och inga av dem i kronor:
#
#   skuld       skulden per kvm, samma effektiva matt som avdraget. Har for
#               att en hog skuld ar en exponering aven nar den ar prissatt.
#   underhall   det ofinansierade underhallsbehovet per kvm, samma som
#               avdragets andra halva.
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
# marknadsmassiga insatser. Soliditeten mater nar foreningen kopte huset, och
# det ar samma skal som hallit den utanfor avdraget.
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
# En forening vars skuld inte ar last far betyget Okänd och inget annat.
# Avdraget ger den noll och behandlar den som typisk, vilket ar det enda
# arliga svaret i ett pris; i en rangordning ar ovisshet daremot en nackdel
# i sig, och den ska synas som en.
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
    print("           kapitalisering %.2f, tak %.0f %%" % (CAPITALISATION, 100 * CAP))
    if u["avvikande_namnare"]:
        print("           annan namnare an bostadsrattsyta: %s"
              % ", ".join(u["avvikande_namnare"]))
    if u["netto"]:
        print("           raknad netto (arsredovisningen anger den): %s"
              % ", ".join(u["netto"]))
    if u["utan"]:
        print("           utan last underlag (far noll): %s"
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
        print("           utan kand underhallshistorik (far noll): %s"
              % ", ".join(u["u_utan"]))

    def kr(x):
        return "{:,}".format(int(round(x))).replace(",", " ")

    print()
    print("  %-24s %9s %10s %10s %10s"
          % ("objekt", "skuld/kvm", "skuld", "underhall", "summa"))
    rader = sorted(((deduction(o["slug"]), o) for o in ALL_OBJECTS),
                   key=lambda t: -(t[0]["kr"]))
    for a, o in rader:
        print("  %-24s %9s %10s %10s %10s  %s"
              % (o["slug"],
                 ("%.0f" % a["skuld_kvm"]) if a["skuld_kvm"] is not None else "-",
                 kr(a["d_skuld"]) if a["last"] else "-",
                 kr(a["d_underhall"]) if a["u_last"] else "-",
                 kr(a["kr"]),
                 " ".join(x for x in (a["flagga"], "" if a["u_last"] else "underhall okant",
                                      "fonderat" if a["u_fonderat"] else "") if x)))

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
