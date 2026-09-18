# -*- coding: utf-8 -*-
"""Hamtar om maklarsidorna och laddar ned foreningsdokument som tillkommit.

dokument.py svarar pa vad som ligger i docs/. Den har modulen svarar pa det som
star ett steg narmare kallan: har maklaren lagt upp nagot vi inte har? De tva
fragorna sags lange vara samma fraga, darfor att bada besvarades av samma person
vid samma tillfalle - den som hamtade annonsen hamtade ocksa arsredovisningen. Sa
fort de tva stegen glider isar i tiden blir skillnaden hela saken, eftersom
arsredovisningar och energideklarationer laggs upp i efterhand och ibland flera
dagar in i budgivningen.

Booli-sidorna duger inte till det har. De ar det uppdatera.py hamtar, och de bar
skede, pris, areor, avgift och utrustning i ett och samma Next.js-blob oavsett
vilken byra som har uppdraget - det ar darfor de och inte maklarsidorna bar
fp_kalla. Men Booli redovisar inte maklarens dokumentvalv. Handlingarna finns bara
pa maklarsidan, och maklarsidan ser olika ut hos varje byra.

Tackningen ar darfor delvis, och det ar meningen att det ska synas. Av de sparade
maklarsidorna bar sjutton av trettiosju sina dokumentlankar i utlevererad HTML;
resten bygger listan med JavaScript eller lagger den bakom byrans egen
dokumentserver (Vitec, Fasad), och da finns ingenting att skorda for en hamtare som
inte kor en webblasare. De sidorna redovisas som *okontrollerbara* och aldrig som
"inga nya handlingar". En lucka som star utskriven gar att fylla - med
Claude-in-Chrome, for hand - medan en lucka som tiger ser ut som tackning. Samma
regel som kallor.py foljer for adresser.

Adressen tas i forsta hand ur data_objekt.url_byra. Den ar nedskriven for hand av
den som samlade underlaget, och kallor.py:s regel galler har ocksa: en handskriven
adress skrivs aldrig over av en maskinell gissning. Saknas den harleds adressen ur
sidans eget <link rel="canonical"> eller og:url - trettiosex av trettiosju sparade
sidor bar en - pa samma satt som Booli-adresserna harleds ur __NEXT_DATA__.

Kanonadressen ar dessutom kvittot. Svaret skriver over den sparade sidan forst nar
det bevisligen ar samma annons - samma kanonadress - av samma skal som uppdatera.py
kraver en tolkbar Booli-sida: ett felsvar eller en "objektet ar salt"-sida som
skriver over ett gott snapshot kostar oss bade svaret och formagan att se att nagot
andrats.

Ett objekt kan ha flera sparade maklarsidor, och de ar inte alltid samma annons
hamtad tva ganger: Pipers vag 165 lag hos tva byraer samtidigt, med var sitt valv.
Darfor gas samtliga sidor igenom per objekt och inte bara den senast andrade.

Kors direkt:

    python handlingar.py                    hamtar om samtliga maklarsidor
    python handlingar.py tulegatan25        bara detta objekt
    python handlingar.py --torrkor          visar vilka sidor som skulle hamtas
    python handlingar.py --bara-lista       hamtar, men laddar inte ned - visar vad som finns
"""
import os, sys, re, time, glob, datetime, subprocess
from urllib.parse import urljoin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli
import kallor
import dokument
from uppdatera import _hamta
from data_objekt import ALLA, OBJEKT

RAW = os.path.join(HERE, "raw")
DOCS = os.path.join(HERE, "docs")
TEXT = os.path.join(HERE, "text")

# Maklarsidor varierar fran nagra tiotal kB till nara en megabyte. Tio kB ar under
# alla sidor vi sett och over varje felsvar - se uppdatera._hamta:s minsta.
MINSTA = 10000

# Sidor i raw/ som inte ar maklarsidor. Booli-snapshotarna av objekten ligger i
# raw/obj/ och kommer darfor inte med i en flat glob, men ett par tidiga
# hamtningar ligger kvar i raw/ som <slug>_booli.html.
INTE_MAKLARSIDA = ("_booli.html",)

# kanon() bor i kallor.py: skorda() dar behover den for att gora sidornas egna
# relativa dokumentlankar absoluta, och tva kopior av samma utlasning hade kunnat
# ge tva olika svar om var en sida hor hemma.
kanon = kallor.kanon


def _jamforbar(url):
    """Adress utan det som skiljer tva skrivningar av samma sida at.

    Byrorna ar inte konsekventa med avslutande snedstreck eller versaler i slugen,
    och url_byra ar skriven for hand och behover inte sta tecken for tecken som
    sidans egen kanontagg. Jamforelsen ska svara pa om det ar samma annons.
    """
    return (url or "").rstrip("/").lower()


def sidor(slugar=None):
    """{slug: [{"fil", "url", "kalla"}, ...]} ur de sparade maklarsidorna.

    kalla ar "url_byra" nar adressen ar handskriven i faktabasen och "kanon" nar
    den ar utlast ur sidan. Sidor som pekar pa samma annons slas ihop - den senast
    andrade filen vinner - medan tva olika annonser for samma bostad behalls bada.
    """
    kanda = kallor._slugar()
    byra = {o["slug"]: o.get("url_byra") for o in ALLA}
    ut = {}
    for p in sorted(glob.glob(os.path.join(RAW, "*.html")), key=os.path.getmtime):
        fil = os.path.basename(p)
        if fil.endswith(INTE_MAKLARSIDA):
            continue
        s = kallor._objekt_av(fil, kanda)
        if not s or (slugar is not None and s not in slugar):
            continue
        u, kalla = kanon(kallor._las(p)), "kanon"
        # Den handskrivna adressen vinner nar den pekar pa samma annons, och tar
        # over helt nar sidan inte bar nagon egen adress alls.
        b = byra.get(s)
        if b and (u is None or _jamforbar(b) == _jamforbar(u)):
            u, kalla = b, "url_byra"
        if not u:
            continue
        rader = ut.setdefault(s, [])
        for r in rader:
            if _jamforbar(r["url"]) == _jamforbar(u):
                r["fil"] = fil          # senare hamtning av samma annons
                break
        else:
            rader.append({"fil": fil, "url": u, "kalla": kalla})
    return ut


def lankar(html, bas=None):
    """{dokumenttyp: adress} ur en maklarsidas egna dokumentlankar.

    Forsta adressen per typ vinner. En sida som listar bade "Arsredovisning 2025"
    och "Arsredovisning 2024" ska ge en arsredovisning, inte tva filer som
    konkurrerar om samma namn i docs/. Den som vill ha bada aren far hamta det
    aldre for hand - och det ar ett medvetet val, eftersom det nyaste bokslutet ar
    det rapporten raknar pa.

    Adresserna gors absoluta mot bas. Halften av byraerna skriver dem relativt -
    Bjurfors lagger sina under /contentassets/<nyckel>/stadgar.pdf - och en relativ
    adress ar varken nedladdningsbar eller nagot att bokfora i kallor.json.
    """
    ut = {}
    for href, txt in kallor._A.findall(html):
        t = kallor.typ_av(" ".join(kallor._TAG.sub(" ", txt).split()))
        if t:
            ut.setdefault(t, urljoin(bas, href) if bas else href)
    return ut


def _ar_av(url, typ):
    """Arsredovisningens ar ur lanktexten eller adressen, som filnamnssuffix.

    docs/ skiljer arsredovisningar at pa ar - _arsredovisning2025.pdf - och det ar
    inte kosmetik: Lindvallsgatan 2 bar en for 2024 medan alla andra bar 2025, och
    skillnaden star utskriven i rapporten dar den har betydelse. Hittas inget ar
    skrivs filen utan, som redan sker for de dokument dar aret inte spelar roll.
    """
    if typ not in ("arsredovisning", "stadgar", "energideklaration"):
        return ""
    m = re.findall(r"(20[0-2]\d)", url or "")
    return m[-1] if m else ""


def _txt(pdf):
    """Skriver utdrag till text/. Returnerar True om det gick.

    Utdragen ligger i text/ och inte bredvid PDF:en - det ar den uppdelning repot
    redan har, och kallor.py raknar tackning over docs/ och ska inte borja hitta
    .txt dar.

    pdftotext -layout ar det som gjort de befintliga avskrifterna, och layouten ar
    inte kosmetik: en arsredovisning satter resultat, balans och noter i kolumner,
    och en extraktion som slar ihop dem till en radstrang gor talen olasbara. pypdf
    ar reservlaget for den som inte har poppler installerat - det ger lasbar text
    men inte kolumnerna, och skillnaden syns direkt i filen. Inskannade dokument
    utan textlager ger en tom fil, och da lamnas ingen alls: en tom .txt ser ut som
    ett gjort utdrag.
    """
    os.makedirs(TEXT, exist_ok=True)
    ut = os.path.join(TEXT, os.path.basename(pdf)[:-4] + ".txt")
    try:
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", pdf, ut],
                       check=True, capture_output=True)
        if os.path.getsize(ut) > 200:
            return True
        os.remove(ut)
        print("       PDF:en ar inskannad utan textlager - inget utdrag skrivet")
        return False
    except (OSError, subprocess.CalledProcessError):
        pass
    try:
        from pypdf import PdfReader
        sidtext = [(s.extract_text() or "") for s in PdfReader(pdf).pages]
    except Exception as e:
        print("       kunde inte lasa ut text (%s)" % type(e).__name__)
        return False
    text = "\n\n".join(sidtext)
    if len(text.strip()) < 200:
        print("       PDF:en ar inskannad utan textlager - inget utdrag skrivet")
        return False
    with open(ut, "w", encoding="utf-8") as f:
        f.write(text)
    print("       OBS: pdftotext saknas, texten ar utlast med pypdf utan kolumner")
    return True


def _spara(url, mal, ref):
    """Laddar ned en handling. Returnerar True om filen kom pa plats.

    ref ar annonssidans adress. Flera av valven - Vitecs dokumentserver,
    media.fastighetsbyran, crm.fasad - lamnar ut filen bara till den som ser ut att
    ha foljt en lank dit, och en nedladdning utan referer far da samma HTML-svar
    som en utgangen lank.
    """
    rb = _hamta(url, minsta=1000, ref=ref)
    if rb is None:
        return False
    # En maklarlank som gatt ut svarar med en HTML-sida och status 200, inte med
    # 404. Utan det har provet hade docs/ fyllts med inloggningssidor som heter
    # .pdf, och dokument.py hade raknat dem som handlingar.
    if not rb.startswith(b"%PDF"):
        print("       svaret ar inte en PDF (%s) - hoppas over" % rb[:16])
        return False
    with open(mal, "wb") as f:
        f.write(rb)
    return True


def genomgang(slugar, torrkor=False, bara_lista=False):
    """Hamtar om maklarsidorna och laddar ned det som saknas.

    Returnerar (nedladdade, okontrollerbara, misslyckade):
    {slug: [typ, ...]}, [(slug, url), ...], [(slug, skal), ...].
    """
    kanda = sidor(slugar)
    har = dokument.per_objekt(list(slugar))
    nedladdat, okontrollerbara, fel = {}, [], []
    forst = True

    for s in slugar:
        rader = kanda.get(s)
        if not rader:
            fel.append((s, "ingen sparad mäklarsida i raw/"))
            print("  %-26s ingen sparad mäklarsida i raw/ — hoppas över" % s)
            continue
        for rad in rader:
            if torrkor:
                print("  %-26s %s  (%s, %s)" % (s, rad["url"], rad["fil"], rad["kalla"]))
                continue
            if not forst:
                time.sleep(booli.PAUS)
            forst = False
            rb = _hamta(rad["url"], minsta=MINSTA)
            if rb is None:
                fel.append((s, "sidan gick inte att hämta (%s)" % rad["url"]))
                print("  %-26s FEL — sidan i raw/ lämnas orörd" % s)
                continue
            html = kallor.avkoda(rb)
            u = kanon(html)
            if u and _jamforbar(u) != _jamforbar(rad["url"]):
                # Annonsen har flyttat, tagits bort eller ersatts av en mellansida.
                # Det ar inget vi kan tolka automatiskt, och den sparade sidan ar
                # det enda vi har kvar av den - sa den ror vi inte.
                fel.append((s, "svaret är en annan sida (%s)" % u))
                print("  %-26s FEL — svaret är en annan sida (%s), raw/ lämnas orörd"
                      % (s, u))
                continue
            with open(os.path.join(RAW, rad["fil"]), "wb") as f:
                f.write(rb)

            funna = lankar(html, rad["url"])
            if not funna:
                okontrollerbara.append((s, rad["url"]))
                print("  %-26s inga dokumentlänkar i HTML — okontrollerbar utan webbläsare" % s)
                continue
            saknade = [t for t in sorted(funna) if t not in har[s]]
            if not saknade:
                print("  %-26s %d handlingar, inga nya" % (s, len(funna)))
                continue
            if bara_lista:
                print("  %-26s NYTT: %s" % (s, dokument.lista(saknade)))
                for t in saknade:
                    print("       %-20s %s" % (t, funna[t]))
                nedladdat.setdefault(s, []).extend(saknade)
                continue

            klara = []
            for t in saknade:
                mal = os.path.join(DOCS, "%s_%s%s.pdf" % (s, t, _ar_av(funna[t], t)))
                if os.path.exists(mal):
                    # Typen saknas i docs/ men namnet ar upptaget: samma typ ligger
                    # under ett annat filnamn an det vi skulle valt. Att skriva over
                    # vore att kasta bort en handling for att gissa ett namn.
                    print("       %s finns redan som %s — hoppas över"
                          % (t, os.path.basename(mal)))
                    continue
                time.sleep(booli.PAUS)
                if _spara(funna[t], mal, rad["url"]):
                    _txt(mal)
                    klara.append(t)
                    har[s].append(t)   # tva valv for samma bostad ska inte hamta tva ganger
                    print("       hämtade %s" % os.path.basename(mal))
            if klara:
                nedladdat.setdefault(s, []).extend(klara)
    return nedladdat, okontrollerbara, fel


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    torrkor = "--torrkor" in sys.argv
    bara_lista = "--bara-lista" in sys.argv
    # Bara aktiva objekt som forval. Ett objekt som fallit ur listan behaller sitt
    # underlag, men dess annons ar oftast borta och dokumentvalvet stangt nar
    # affaren ar klar - att hamta dem varje gang ar ett dussin sakra felsvar.
    alla = [o["slug"] for o in OBJEKT]
    slugar = arg or alla
    for s in slugar:
        if s not in {o["slug"] for o in ALLA}:
            print("Okänt objekt: %s" % s)
    slugar = [s for s in slugar if s in {o["slug"] for o in ALLA}]
    print("%s %d objekt (%s)\n"
          % ("Torrkör" if torrkor else "Hämtar om", len(slugar),
             datetime.date.today().isoformat()))
    _sidor = sidor(slugar)
    nytt, okontrollerbara, fel = genomgang(slugar, torrkor, bara_lista)
    if torrkor:
        sys.exit(0)
    print()
    if nytt:
        print("%d objekt har fått nya handlingar:" % len(nytt))
        for s in sorted(nytt):
            print("  %-26s %s" % (s, dokument.lista(nytt[s])))
        print("\nLäs dem och för in slutsatserna i data_objekt.py — risker, föreningsprosa")
        print("och DOKUMENTLAGE. build_report.py vägrar bygga tills avskriften hunnit ikapp.")
    else:
        print("Inga nya handlingar hos mäklarna.")
    if okontrollerbara:
        print("\n%d sidor bygger dokumentlistan med JavaScript eller lägger den bakom"
              % len(okontrollerbara))
        print("byråns egen dokumentserver, och kan inte kontrolleras härifrån. Öppna dem")
        print("i Claude-in-Chrome för att se om något tillkommit:")
        for s, u in sorted(okontrollerbara):
            print("  %-26s %s" % (s, u))
    if fel:
        print("\n%d sidor gick inte att läsa:" % len(fel))
        for s, skal in fel:
            print("  %-26s %s" % (s, skal))
