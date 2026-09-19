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

import source_manifest
import fingerprints
from common import documents


def _typ_av(namn):
    """kallor.typ_av med det argument common/documents.py skickar."""
    return source_manifest.typ_av(namn)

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
    """{slug: sorterad lista av dokumenttyper som ligger i docs/}."""
    return documents.present_types(DOCS, slugar, source_manifest._objekt_av, _typ_av)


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
        s = source_manifest._objekt_av(fil, kanda)
        t = source_manifest.typ_av(fil.split("_", 1)[1] if "_" in fil else fil)
        if s and t:
            har.setdefault(s, set()).add(t)
    ut = {}
    for s, typer in per_objekt(slugar).items():
        saknas = [t for t in typer if t not in har.get(s, ())]
        if saknas:
            ut[s] = saknas
    return ut


tillkomna = documents.newly_added


def lista(typer):
    """['arsredovisning', 'stadgar'] -> 'årsredovisning och stadgar'."""
    return documents.describe(typer, NAMN, " och ")


# Meningen bor har och inte i common/: den nar lasaren, och de tva rapporterna
# ska kunna formulera samma sak olika utan att den ena tyst andrar den andra.
MOTSAGELSE = "%s: %s finns i docs/ men täckningstabellen säger \"%s\""


def motsagelser(dok, lage, namn):
    """Sager tackningstabellen att ett dokument saknas som faktiskt ligger i docs/?"""
    return documents.contradictions(dok, lage, NAMN, KOLUMN, NEKANDE,
                                    source_manifest._norm, MOTSAGELSE, namn)


def kvittera(slugar):
    """Flyttar fram baslinjen utan att rora avskriften. Returnerar {slug: lista}."""
    c = fingerprints.las()
    ut = documents.acknowledge(c, per_objekt(list(c)), slugar)
    fingerprints.skriv(c)
    return ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from facts import ALLA, OBJEKT, DOKUMENTLAGE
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
    gammal = fingerprints.las()
    _aktiva = {o["slug"] for o in OBJEKT}
    for s in sorted(dok):
        fore = (gammal.get(s) or {}).get("dokument")
        ny = tillkomna(fore, dok[s])
        print("  %-26s %s %-52s %s"
              % (s, " " if s in _aktiva else "*", lista(dok[s]) or "—",
                 "NYTT: " + lista(ny) if ny else ""))
    print("\n  * = utgånget ur listan; underlaget behålls men objektet bygger inte rapporten")
    _namn = {o["slug"]: o["name"].split(",")[0] for o in ALLA}
    for f in motsagelser(dok, DOKUMENTLAGE, _namn):
        print("\n  MOTSÄGELSE  %s" % f)
    _utan = utan_avskrift(_slugar)
    if _utan:
        print("\n  %d objekt har dokument i docs/ utan utdrag i text/:" % len(_utan))
        for s in sorted(_utan):
            print("    %-26s %s" % (s, lista(_utan[s])))
