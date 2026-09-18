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

ROT = os.path.dirname(HERE)
TASK = os.path.join(ROT, "Task.md")
DOCS = os.path.join(HERE, "docs")
RAW = os.path.join(HERE, "raw")
MANIFEST = os.path.join(DOCS, "kallor.json")

_A = re.compile(r'<a\b[^>]*href="([^"]+?\.pdf[^"]*)"[^>]*>(.*?)</a>', re.I | re.S)
_TAG = re.compile(r'<[^>]+>')

_CANON = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.I)
_OGURL = re.compile(r'<meta[^>]+property=["\']og:url["\'][^>]*>', re.I)
_ADRESS = re.compile(r'(?:href|content)=["\']([^"\']+)["\']', re.I)

# Dokumenttyp <-> de ord kallan sjalv anvander i sin lanktext. Nyckeln ar det ord
# vi sjalva satter i filnamnet, sa samma tabell tolkar bada hallen.
TYPER = {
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


def _norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return "".join(c for c in s if c.isalnum())


def avkoda(b):
    """Maklarsidor ar inte alltid utf-8. Prova i tur och ordning.

    Gallde forst bara sidor lasta fran disk, men handlingar.py hamtar samma sidor
    over natet och maste avkoda dem likadant - en lanktext som blir "FrÃ¥gelista"
    for att svaret lastes som utf-8 nar det var cp1252 ar en lanktext typ_av()
    inte langre kanner igen.
    """
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("utf-8", "replace")


def _las(p):
    return avkoda(io.open(p, "rb").read())


def typ_av(text):
    """Vilken dokumenttyp en lanktext eller ett filnamn talar om."""
    n = _norm(text)
    traff = [(len(o), t) for t, ord_ in TYPER.items() for o in ord_ if o in n]
    return max(traff)[1] if traff else None


# Uppgiftens egen annonslista ar den bast underbyggda kallan vi har: adresserna
# dar ar nedskrivna for hand av den som samlade underlaget, inte utlasta ur en
# sparad sida. Darfor lases den forst, och bara det den inte tacker skordas ur
# maklarsidorna i raw/.
#
# Det har uppdragets Task.md bar annu inga dokumentrader - bara annonslankarna -
# sa funktionen hittar ingenting i dag. Husanalysens Task.md skriver dem som
# "- Energideklaration: https://..." under varje adress, och skrivs de sa aven
# har borjar de tas upp utan vidare andring.
_RUBRIK = re.compile(r"^##\s+(.+?)\s*$", re.M)
_DOKRAD = re.compile(r"^-\s*([^:\r\n]+?)\s*:\s*(https?://\S+)\s*$", re.M)


def task_dokument(nyckel_av_rubrik):
    """{(slug, typ): url} ur Task.mds annonslista."""
    if not os.path.exists(TASK):
        return {}
    text = io.open(TASK, encoding="utf-8").read()
    i = text.find("# Annonser")
    if i < 0:
        return {}
    ut = {}
    delar = _RUBRIK.split(text[i:])
    # split ger [fore, rubrik1, kropp1, rubrik2, kropp2, ...]
    for rubrik, kropp in zip(delar[1::2], delar[2::2]):
        slug = nyckel_av_rubrik(rubrik)
        if not slug:
            continue
        for etikett, url in _DOKRAD.findall(kropp):
            t = typ_av(etikett)
            if t:
                ut.setdefault((slug, t), url)
    return ut


def _slugar():
    from data_objekt import ALLA as OBJEKT
    return {o["slug"] for o in OBJEKT}


def _objekt_av(filnamn, slugar):
    """Slug ur ett filnamn - samma prefix i docs/ som i raw/."""
    p = filnamn.split("_")[0].rsplit(".", 1)[0]
    return p if p in slugar else None


def kanon(html):
    """Sidans egen adress, eller None.

    Kanonadressen provas fore og:url darfor att den ar sidans utsaga om var den hor
    hemma, medan og:url ar till for delning och nagon gang pekar pa en oversikt i
    stallet for pa objektet. Trettiosex av trettiosju sparade maklarsidor bar
    minst en av dem.

    Bor har och inte i handlingar.py darfor att skorda() behover den: en sida som
    inte vet var den sjalv ligger kan inte gora sina egna relativa lankar
    absoluta.
    """
    for rx in (_CANON, _OGURL):
        m = rx.search(html)
        if m:
            a = _ADRESS.search(m.group(0))
            if a:
                return a.group(1).strip()
    return None


def _bas(html, slug):
    """Adressen en sidas relativa lankar ska tolkas mot.

    url_byra gar fore sidans egen kanontagg av samma skal som galler overallt i
    den har modulen: den ar nedskriven for hand av den som samlade underlaget, och
    en handskriven adress skrivs aldrig over av en maskinell gissning. Till
    urljoin spelar skillnaden sallan roll - bada bar samma varddatornamn - men nar
    de gar isar ar det den handskrivna som ar kontrollerad.
    """
    from data_objekt import ALLA as OBJEKT
    byra = {o["slug"]: o.get("url_byra") for o in OBJEKT}
    return byra.get(slug) or kanon(html)


def skorda(slugar):
    """{(slug, typ): [url, ...]} ur sparade maklarsidor.

    Adresserna gors absoluta mot sidans egen. Halften av byraerna skriver sina
    dokumentlankar relativt - Bjurfors lagger dem under
    /contentassets/<nyckel>/stadgar.pdf - och en relativ adress i manifestet ar
    samre an ingen alls: den ser ut som tackning men gar varken att folja eller att
    kontrollera, och manifestet finns till just for att en arsredovisning for fel
    ar eller fel forening ser likadan ut i filsystemet som en riktig. Saknar sidan
    bade url_byra och kanontagg lamnas de relativa lankarna darfor darhan, och
    dokumentet redovisas som en lucka.
    """
    ut = {}
    for p in sorted(glob.glob(os.path.join(RAW, "*.html"))):
        obj = _objekt_av(os.path.basename(p), slugar)
        if not obj:
            continue
        html = _las(p)
        bas = _bas(html, obj)
        for href, txt in _A.findall(html):
            t = typ_av(" ".join(_TAG.sub(" ", txt).split()))
            if not t:
                continue
            if not href.lower().startswith(("http://", "https://")):
                if not bas:
                    continue
                href = urljoin(bas, href)
            rad = ut.setdefault((obj, t), {"urler": [], "sida": os.path.basename(p)})
            if href not in rad["urler"]:
                rad["urler"].append(href)
    return ut


def las_manifest():
    if os.path.exists(MANIFEST):
        try:
            with open(MANIFEST, encoding="utf-8") as f:
                return json.load(f)
        except (ValueError, OSError):
            return {}
    return {}


def bygg():
    """Manifestet, med handskrivna adresser bevarade. Returnerar (manifest, luckor)."""
    from data_objekt import ALLA as OBJEKT
    slugar = _slugar()
    # Task.mds rubrik bar stadsdelen ("Folkungagatan 118, Sodermalm") men namnet i
    # data_objekt.py gor det inte, sa jamforelsen gors pa ledet fore kommatecknet.
    _namn = {_norm(o["namn"].split(",")[0]): o["slug"] for o in OBJEKT}
    ur_task = task_dokument(lambda r: _namn.get(_norm(r.split(",")[0])))
    skord = skorda(slugar)
    gammalt = las_manifest()
    ut, luckor = {}, []
    for p in sorted(glob.glob(os.path.join(DOCS, "*.pdf"))):
        fil = os.path.basename(p)
        objekt = _objekt_av(fil, slugar)
        rest = fil.split("_", 1)[1] if "_" in fil else fil
        typ = typ_av(rest)
        g = gammalt.get(fil, {})
        # Bara en handskriven adress bars over. Ovriga harleds ur Task.md eller ur
        # en sparad sida och maste harledas om varje gang, annars star manifestet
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
        # En handskriven adress skrivs aldrig over av en maskinell gissning, och
        # Task.mds egen lista gar fore det som skordats ur en sparad sida.
        if not post["url"] and objekt and typ and (objekt, typ) in ur_task:
            post["url"] = ur_task[(objekt, typ)]
            post["kalla"] = "Task.md"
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

    # En adress far inte goras anspark pa av tva filer. Att ge tva olika
    # dokument samma adress vore att pasta att de ar samma dokument, vilket vi
    # inte vet. Da lyfts adressen bort fran bada och luckan far synas.
    krock = {}
    for fil, post in ut.items():
        if post["url"] and post.get("kalla") != "hand":
            krock.setdefault(post["url"], []).append(fil)
    for url, filer in krock.items():
        if len(filer) > 1:
            for fil in filer:
                ut[fil]["url"] = None
                ut[fil]["kalla"] = ("samma adress som %s — källan skiljer dem inte åt, "
                                    "välj för hand"
                                    % ", ".join(f for f in filer if f != fil))

    luckor = [f for f in sorted(ut) if not ut[f]["url"]]
    return ut, luckor


def skriv(m):
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1, sort_keys=True)


def satt(fil, url):
    """Skriver in en adress for hand. Returnerar False om filen inte finns."""
    if not os.path.exists(os.path.join(DOCS, fil)):
        return False
    m = las_manifest() or bygg()[0]
    post = m.get(fil, {})
    post["url"] = url
    post["kalla"] = "hand"
    m[fil] = post
    skriv(m)
    return True


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 3 and sys.argv[1] == "--satt":
        if satt(sys.argv[2], sys.argv[3]):
            print("Skrev adress för %s" % sys.argv[2])
        else:
            print("Finns ingen sådan fil i docs/: %s" % sys.argv[2])
        sys.exit(0)
    m, luckor = bygg()
    skriv(m)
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
