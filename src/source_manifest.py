# -*- coding: utf-8 -*-
"""Var kom varje dokument i docs/ ifran?

Rapporten vilar pa arsredovisningar, energideklarationer och stadgar som ligger
som PDF i docs/. Ingenstans stod det var de hamtats. Det gor dem omojliga att
hamta om, och - varre - omojliga att kontrollera: en arsredovisning for fel ar
eller fel forening ser likadan ut i filsystemet som en riktig.

Adresserna gar delvis att aterskapa. Maklarsidorna i raw/ bar sina egna
dokumentlankar med lanktext ("Arsredovisning 2024", "Stadgar"), och lanktexten
sager vilken sorts dokument adressen leder till. Den har modulen laser ut dem och
parar ihop dem med filerna i docs/ pa objekt och dokumenttyp.

Det racker inte hela vagen. Bara fyra av sjutton objekt har en sparad maklarsida
som over huvud taget innehaller dokumentlankar; for ovriga finns ingen adress att
aterskapa, och da skrivs url: null. Det ar meningen att det ska synas. En lucka
som star utskriven gar att fylla; en lucka som inte redovisas ser ut som
tackning.

Adresserna ar dessutom fardskrivna: maklarnas dokumentvalv (ae.maklarobjekt.se
och liknande) ligger bakom ogenomskinliga nycklar knutna till en aktiv annons,
och stangs nar affaren ar klar. Sju av sjutton objekt ar redan salda. Manifestet
ar darfor i forsta hand en bokforing over vad vi har och varifran - inte ett
loffe om att det gar att hamta igen.

Handskrivna adresser skrivs aldrig over av en maskinell gissning.

Kors direkt:

    python kallor.py                     bygger om manifestet och visar tackning
    python kallor.py --luckor            listar bara det som saknar adress
    python kallor.py --satt <fil> <url>  skriver in en adress for hand
"""
import os, re, sys, glob, io, json, datetime, unicodedata
from urllib.parse import urljoin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common.text import normalise, decode_html, document_type, canonical_url
from common import sources


def _handskriven(post):
    """Likhet och inte prefix: posterna har bar bara "hand". hus-2026 provar
    prefix - dess poster kan bara med sig varifran handen tog adressen - och
    det ar darfor testet skickas in i stallet for att delas."""
    return post.get("kalla") == "hand"


# Meningen bor har och inte i common/: den nar lasaren.
COLLISION_SENTENCE = ("samma adress som %s — källan skiljer dem inte åt, välj för hand")


DOCS = os.path.join(HERE, "docs")
RAW = os.path.join(HERE, "raw")
MANIFEST = os.path.join(DOCS, "kallor.json")

# Regexen bor i common/sources.py; namnen star kvar eftersom
# handlingar.py nar dem genom den har modulen.
_A = sources.LINK
_TAG = sources.TAG

# Dokumenttyp <-> de ord kallan sjalv anvander i sin lanktext. Nyckeln ar det ord
# vi sjalva satter i filnamnet, sa samma tabell tolkar bada hallen.
TYPES = {
    "arsredovisning":     ("arsredovisning", "arsredovisningen"),
    "energideklaration":  ("energideklaration", "energi", "energirapport"),
    "stadgar":            ("stadgar", "foreningensstadgar"),
    "matbevis":           ("matbevis",),
    "underhallsplan":     ("underhallsplan", "underhallsplanen"),
    "objektsbeskrivning": ("objektsbeskrivning", "objektbeskrivning"),
    "fragelista":         ("fragelista", "fragelistan"),
    "besiktning":         ("besiktning", "besiktningsprotokoll"),
    # Tva av foreningarna ar for unga for ett bokslut och redovisas ur sin
    # ekonomiska plan i stallet. Utan den har raden hamnar de som "(okand typ)"
    # i manifestet och som ett tomt dokumentnamn i rapportens kallforteckning.
    "ekonomiskplan":      ("ekonomiskplan", "ekonomiskaplan", "ekonomiskplanen"),
}


# These moved to common/text.py, which both repositories mirror. The old names
# stay as aliases because dokument.py and handlingar.py reach them through this
# module, and the question they answer -- what does this label mean -- is still
# this module's.
_norm = normalise
decode = decode_html
canonical = canonical_url


def _las(p):
    return decode(io.open(p, "rb").read())


def type_of(text):
    """Which document type a link label or filename names. TYPER is ours."""
    return document_type(text, TYPES)


def _slugar():
    from facts import ALL as OBJEKT
    return {o["slug"] for o in OBJEKT}


def _objekt_av(filnamn, slugar):
    """Slug ur ett filnamn - samma prefix i docs/ som i raw/."""
    p = filnamn.split("_")[0].rsplit(".", 1)[0]
    return p if p in slugar else None

def _bas(html, slug):
    """Adressen en sidas relativa lankar ska tolkas mot.

    url_byra gar fore sidans egen kanontagg av samma skal som galler overallt i
    den har modulen: den ar nedskriven for hand av den som samlade underlaget, och
    en handskriven adress skrivs aldrig over av en maskinell gissning. Till
    urljoin spelar skillnaden sallan roll - bada bar samma varddatornamn - men nar
    de gar isar ar det den handskrivna som ar kontrollerad.
    """
    from facts import ALL as OBJEKT
    byra = {o["slug"]: o.get("url_agency") for o in OBJEKT}
    return byra.get(slug) or canonical(html)


def harvest(slugar):
    """{(slug, typ): [url, ...]} ur sparade maklarsidor.

    Adresserna gors absoluta mot sidans egen - se common/sources.py for varfor
    en relativ adress i manifestet ar samre an ingen alls.
    """
    return sources.harvest(RAW, slugar, _objekt_av, type_of, _las, _bas)


def read_manifest():
    return sources.read_manifest(MANIFEST)


def build():
    """Manifestet, med handskrivna adresser bevarade. Returnerar (manifest, luckor)."""
    slugar = _slugar()
    skord = harvest(slugar)
    gammalt = read_manifest()
    ut, luckor = {}, []
    for p in sorted(glob.glob(os.path.join(DOCS, "*.pdf"))):
        fil = os.path.basename(p)
        objekt = _objekt_av(fil, slugar)
        rest = fil.split("_", 1)[1] if "_" in fil else fil
        typ = type_of(rest)
        g = gammalt.get(fil, {})
        # Bara en handskriven adress bars over. Ovriga harleds ur en sparad
        # sida och maste harledas om varje gang, annars star manifestet
        # kvar och pastar en adress som kallan slutat ge.
        _hand = g.get("kalla") == "hand"
        post = {
            "objekt": objekt,
            "typ": typ,
            "url": g.get("url") if _hand else None,
            "kalla": g.get("kalla") if _hand else None,
            "hamtad": g.get("hamtad") or datetime.date.fromtimestamp(
                os.path.getmtime(p)).isoformat(),
        }
        # En handskriven adress skrivs aldrig over av en maskinell gissning.
        if not post["url"] and objekt and typ:
            rad = skord.get((objekt, typ))
            if rad and len(rad["urler"]) == 1:
                post["url"] = rad["urler"][0]
                post["kalla"] = "skördad ur %s" % rad["sida"]
            elif rad:
                # Flera kandidater och inget i underlaget som skiljer dem at.
                # Att valja en pa mafa vore att pasta nagot vi inte vet.
                post["kalla"] = "%d kandidater i %s — välj för hand" % (
                    len(rad["urler"]), rad["sida"])
        ut[fil] = post

    # Att ge tva olika dokument samma adress vore att pasta att de ar samma
    # dokument, vilket vi inte vet - se common/sources.py.
    sources.resolve_collisions(ut, _handskriven, COLLISION_SENTENCE)

    luckor = [f for f in sorted(ut) if not ut[f]["url"]]
    return ut, luckor


def write(m):
    sources.write_manifest(MANIFEST, m)


def set_by_hand(fil, url):
    """Skriver in en adress for hand. Returnerar False om filen inte finns."""
    return sources.set_by_hand(DOCS, MANIFEST, fil, url, lambda: build()[0])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 3 and sys.argv[1] == "--satt":
        if set_by_hand(sys.argv[2], sys.argv[3]):
            print("Skrev adress för %s" % sys.argv[2])
        else:
            print("Finns ingen sådan fil i docs/: %s" % sys.argv[2])
        sys.exit(0)
    m, luckor = build()
    write(m)
    if "--luckor" in sys.argv:
        print("%d av %d dokument saknar nedtecknad adress:\n" % (len(luckor), len(m)))
        for f in luckor:
            print("  %-52s %s" % (f, m[f].get("kalla") or ""))
        sys.exit(0)
    har = len(m) - len(luckor)
    print("docs/kallor.json: %d dokument, %d med adress, %d utan\n" % (len(m), har, len(luckor)))
    for fil, p in sorted(m.items()):
        print("  %-52s %-18s %s" % (fil, p["typ"] or "(okänd typ)",
                                    p["url"] or "— " + (p.get("kalla") or "ingen adress")))
