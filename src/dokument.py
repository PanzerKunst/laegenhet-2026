# -*- coding: utf-8 -*-
"""Vilka foreningsdokument ligger i docs/ per objekt, och vad har tillkommit?

Arsredovisningar, energideklarationer och stadgar kommer sallan samtidigt med
annonsen. De laggs upp i efterhand, ibland flera dagar in i budgivningen, och fram
till dess vilar foreningsbedomningen pa maklarens sammanfattning. Nar
arsredovisningen val kommer ar det den enskilt storsta forandring som kan ske i
underlaget for en bostadsratt - i en bostadsratt ager man ytskiktet och inat, sa
tak, stammar, fasad och lanestock sitter i foreningen, och det ar de talen
handlingen bar. Det ar ocksa den forandring som ingen av de tva fingerprintarna i
build_report.py kunde se:

    fp_underlag  hashar var egen avskrift i data_objekt.py, och ett dokument ingen
                 last an har inte satt nagot spar dar.
    fp_kalla     hashar Booli-annonsens egna falt, och Booli redovisar inte
                 maklarens dokumentvalv.

En arsredovisning kunde alltsa laddas ned, laggas i docs/ och bli liggande medan
rapporten fortsatte trycka "Saknas - ingen arsredovisning publicerad" om samma
forening, och metodrutan fortsatte saga "oforandrad". Modulen stanger det fallet.

Den fragar bara efter vad som ligger i docs/. Fallet "dokumentet ar publicerat hos
maklaren men inte nedladdat" ligger ett steg narmare kallan och besvaras av
handlingar.py, som hamtar om maklarsidorna och laddar ned det som saknas. De tva
hor ihop men ska inte slas samman: den har modulen ar offline och sann om
katalogen, den andra ror natet och ar sann om kallan bara sa langt en hamtare utan
webblasare ser.

Statusen "nya dokument" star kvar korning efter korning tills avskriften andras.
Ett dokument som lasts och visade sig inte foranleda nagon andring - stadgar som
sager det stadgar brukar saga - kvitteras i stallet for hand. Utan den utvagen
hade flaggan kunnat sta pa for alltid, och det ar samma felslut som en gang tog
livet av fp_metod: en flagga som star pa jamt sager inte mer an ingen flagga alls.

Kors direkt:

    python dokument.py                            visar vad varje objekt har, och vad som ar nytt
    python dokument.py --kvittera tulegatan25     last, foranledde ingen andring - sluta flagga

En tillkommen handling stoppar bygget tills en av de tva har skett. Se vakt.py for
varfor den inte racker som varning.
"""
import os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kallor
import cachefil

DOCS = os.path.join(HERE, "docs")
TEXT = os.path.join(HERE, "text")

# Dokumenttypens namn i klartext. Nycklarna ar kallor.TYPER:s, som ar skrivna utan
# diakriter for att kunna matchas mot filnamn och lanktexter; det har ar samma sak
# stavad for en lasare. Saknas en typ anvands nyckeln som den ar - en ny typ i
# kallor.TYPER ska ge en obekvam etikett, inte ett KeyError mitt i ett bygge.
NAMN = {
    "arsredovisning":     "årsredovisning",
    "energideklaration":  "energideklaration",
    "stadgar":            "stadgar",
    "matbevis":           "mätbevis",
    "underhallsplan":     "underhållsplan",
    "objektsbeskrivning": "objektsbeskrivning",
    "fragelista":         "frågelista",
    "besiktning":         "besiktningsprotokoll",
    "ekonomiskplan":      "ekonomisk plan",
}

# Kolumn i DOKUMENTLAGE per dokumenttyp, for motsagelser(). Bara de tva typer
# tabellen har en egen kolumn for star har: tillkomna stadgar kan inte motsaga en
# tabell vars tredje kolumn ar en fri mening om foreningsuppgifter i stort.
KOLUMN = {"arsredovisning": 0, "energideklaration": 1}

# Hur ett nekande ser ut i den tabellen. Jamforelsen gors normaliserat och mot
# strangens borjan, sa att bade "Saknas - ingen arsredovisning publicerad", "Ej
# publik (kraver inloggning)" och "Nej" raknas. Skiljetecken faller bort i _norm,
# som bara behaller alfanumeriska tecken.
NEKANDE = ("saknas", "nej", "ejpublik", "ejredovisad", "ingen", "inte", "okand")


def per_objekt(slugar):
    """{slug: sorterad lista av dokumenttyper som ligger i docs/}.

    Filnamnstolkningen lanas av kallor.py i stallet for att skrivas en gang till.

    Flera filer av samma typ raknas som en. docs/ bar bade
    disponentgatan6_arsredovisning.pdf, _arsredovisning2024.pdf och
    _arsredovisning2024org.pdf, och fragan modulen ska svara pa ar om det finns en
    arsredovisning - inte i hur manga filer den ligger.
    """
    kanda = set(slugar)
    ut = {s: set() for s in slugar}
    for p in sorted(glob.glob(os.path.join(DOCS, "*.pdf"))):
        fil = os.path.basename(p)
        s = kallor._objekt_av(fil, kanda)
        t = kallor.typ_av(fil.split("_", 1)[1] if "_" in fil else fil)
        if s in ut and t:
            ut[s].add(t)
    return {s: sorted(v) for s, v in ut.items()}


def utan_avskrift(slugar):
    """{slug: [typ, ...]} for PDF:er i docs/ som saknar utdrag i text/.

    En svagare signal an tillkomna() och darfor bara en anmarkning i utskriften:
    manga av dokumenten har lasts i sin helhet utan att nagot utdrag sparades, och
    sju av arsredovisningarna ar inskannade bilder utan textlager dar ett utdrag
    inte gar att gora maskinellt. Den ar anda vard att skriva ut, eftersom ett
    dokument som varken har utdrag eller spar i avskriften ar det troligaste
    stallet for ett olast dokument att ligga.
    """
    kanda = set(slugar)
    har = {}
    for p in glob.glob(os.path.join(TEXT, "*.txt")):
        fil = os.path.basename(p)
        s = kallor._objekt_av(fil, kanda)
        t = kallor.typ_av(fil.split("_", 1)[1] if "_" in fil else fil)
        if s and t:
            har.setdefault(s, set()).add(t)
    ut = {}
    for s, typer in per_objekt(slugar).items():
        saknas = [t for t in typer if t not in har.get(s, ())]
        if saknas:
            ut[s] = saknas
    return ut


def tillkomna(fore, efter):
    """Vilka dokumenttyper som ar nya sedan forra korningen.

    fore ar None nar objektet saknar baslinje - forsta korningen efter att den har
    modulen infordes, eller ett objekt som aldrig setts forut. Da returneras inget.
    Skalet star i build_report.py: fp_metod togs bort darfor att den flaggade
    samtliga objekt fran den dag den infordes, och en flagga som star pa jamt sager
    inte mer an ingen flagga alls. En baslinje som saknas ar inte samma sak som en
    tom.

    Bara tillkomna typer raknas, aldrig borttagna. En fil som rakar flyttas eller
    raderas ar ett handhavandefel och ska inte se ut som en handelse i underlaget.
    """
    if fore is None:
        return []
    return [t for t in efter if t not in fore]


def lista(typer):
    """['arsredovisning', 'stadgar'] -> 'årsredovisning och stadgar'."""
    n = [NAMN.get(t, t) for t in typer]
    if len(n) < 2:
        return "".join(n)
    return "%s och %s" % (", ".join(n[:-1]), n[-1])


def motsagelser(dok, lage, namn):
    """Sager tackningstabellen att ett dokument saknas som faktiskt ligger i docs/?

    DOKUMENTLAGE ar handskriven, och den ar det rapporten trycker under "Metod,
    kallor och forutsattningar". Gar den isar med katalogen sager rapporten
    "Saknas - ingen arsredovisning publicerad" om en handling vi har - ett
    pastaende som ar tyst falskt, och som dessutom lutar at fel hall: det ar den
    harledda bedomningen ur maklarens sammanfattning som blir kvar nar det finns en
    reviderad arsredovisning att lasa i stallet. Tva av objekten bar i dag ett helt
    riskavsnitt som vilar pa att arsredovisningen inte gar att na.

    Kontrollen gar bara at det ena hallet. Att tabellen namner en energideklaration
    som inte ligger i docs/ ar vanligt och riktigt - klassen kan sta i annonsen
    eller i Boolis objektsdata utan att deklarationen finns som egen fil.
    """
    ut = []
    for s in sorted(dok):
        rad = lage.get(s)
        if not rad:
            continue
        for t in dok[s]:
            i = KOLUMN.get(t)
            if i is None:
                continue
            if kallor._norm(rad[i]).startswith(NEKANDE):
                ut.append("%s: %s finns i docs/ men täckningstabellen säger \"%s\""
                          % (namn.get(s, s), NAMN.get(t, t), rad[i]))
    return ut


def kvittera(slugar):
    """Flyttar fram baslinjen utan att rora avskriften. Returnerar {slug: lista}.

    analyserad-datumet star kvar med flit. Att en handling ar last andrar inte nar
    objektets analys skrevs - hade den gjort det vore kvitteringen ett satt att se
    farskare ut an man ar.
    """
    c = cachefil.las()
    dok = per_objekt(list(c))
    ut = {}
    for s in slugar:
        if s not in c:
            continue
        ut[s] = tillkomna(c[s].get("dokument"), dok[s])
        c[s]["dokument"] = dok[s]
    cachefil.skriv(c)
    return ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from data_objekt import ALLA, OBJEKT, DOKUMENTLAGE
    if "--kvittera" in sys.argv:
        _s = [a for a in sys.argv[sys.argv.index("--kvittera") + 1:]
              if not a.startswith("--")]
        _ut = kvittera(_s)
        for _o in _s:
            if _o not in _ut:
                print("  Okänt objekt (eller inte i cachen ännu): %s" % _o)
            else:
                print("  %-26s kvitterad%s"
                      % (_o, " — " + lista(_ut[_o]) if _ut[_o] else ", inget nytt att kvittera"))
        sys.exit(0)
    _slugar = [o["slug"] for o in ALLA]
    dok = per_objekt(_slugar)
    gammal = cachefil.las()
    _aktiva = {o["slug"] for o in OBJEKT}
    for s in sorted(dok):
        fore = (gammal.get(s) or {}).get("dokument")
        ny = tillkomna(fore, dok[s])
        print("  %-26s %s %-52s %s"
              % (s, " " if s in _aktiva else "*", lista(dok[s]) or "—",
                 "NYTT: " + lista(ny) if ny else ""))
    print("\n  * = utgånget ur listan; underlaget behålls men objektet bygger inte rapporten")
    _namn = {o["slug"]: o["namn"].split(",")[0] for o in ALLA}
    for f in motsagelser(dok, DOKUMENTLAGE, _namn):
        print("\n  MOTSÄGELSE  %s" % f)
    _utan = utan_avskrift(_slugar)
    if _utan:
        print("\n  %d objekt har dokument i docs/ utan utdrag i text/:" % len(_utan))
        for s in sorted(_utan):
            print("    %-26s %s" % (s, lista(_utan[s])))
