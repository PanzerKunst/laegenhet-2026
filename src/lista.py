# -*- coding: utf-8 -*-
"""Vilka bostader star i den sparade listan pa Booli, och sager rapporten samma sak?

Objektslistan bodde forut i Task.md, dar den skrevs for hand. Den bor numera i en
delad lista pa Booli (`LISTA`), och det ar en forbattring pa kallsidan - listan
andras dar besluten fattas, av bada tva, utan att nagon behover redigera en fil -
men den lamnar ett hal i bygget: ingenting i repot vet langre vad listan
innehaller. `data_objekt.OBJEKT` avgor vad rapporten trycker och halls i takt med
listan for hand, genom `aktiv`, `tillkom` och `ur_listan`. Missas den
handpaforingen en enda gang bygger rapporten vidare pa gamla bostader och sager
ingenting - och just den handpaforingen ar det enda steget i hela kedjan som inte
har nagon kalla att glida ifran, eftersom kallan ligger utanfor repot.

Listsidan gar inte att hamta som annonssidorna. Den kraver inloggning och bygger
sin lista med JavaScript, sa en hamtare utan webblasare far en sida utan bostader,
vilket ar varre an ett fel: det ser ut som en tom lista. Det som gar att spara ar
alltsa inte kallans egna bytes utan vad en webblasare visade. Darfor ar
`lista.json` inte hamtad utan **avskriven**, pa samma sida om gransen som
data_objekt.py: en daterad avskrift av vad listan visade vid en lasning i
Claude-in-Chrome.

En avskrift som ingen kontrollerar ar ingen forbattring mot en lista i Task.md, sa
modulen kontrollerar sin egen avskrift lika hart som den kontrollerar rapporten:

    antalet     listsidans rubrik skriver ut "33 bostäder", och `antal` i
                avskriften ar det talet - inte langden pa `bostader`. Lasningen
                gors i omgangar, och en omgang som klipptes av ser ut som en
                fardig lista: det ar det enda felet i kedjan som annars skulle se
                precis ut som ett riktigt svar.
    Booli-id    varje rad knyts till ett objekt via `url_booli` och inte via
                adressen. Adressen ar skriven av en manniska tva ganger; id:t ar
                sidans eget. Listan blandar `/bostad/` och `/annons/`, sa det ar
                taljen och inte hela adressen som jamfors.

Severitetsvalet foljer dokument.py och vakt.py: ett stopp ar nar rapporten pastar
nagot som inte ar sant, en varning nar den bara riskerar att vara gammal.

Kors direkt:

    python lista.py     visar listan, rad for rad, och vad som skiljer
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# Adressen till den delade listan. Den ags av den har modulen darfor att den ar
# hamtningens adress och inte en uppgift om nagon bostad.
LISTA = "https://www.booli.se/sparade/bostader/836796"

FIL = os.path.join(HERE, "lista.json")

# Nar avskriften borjar bli gammal. Annonssidorna varnas vid tva dygn, men listan
# ror sig langsammare an de gor - en bostad laggs till eller tas bort med dagars
# mellanrum, inte timmars. Sju dygn ar dar en oomlast lista slutar vara ett rimligt
# antagande och borjar bli en gissning.
LAST_VARNING_DAGAR = 7


def las(fil=FIL):
    """Avskriften som dict. Saknas filen ar det ett fel vart att se, inte dolja."""
    with open(fil, encoding="utf-8") as f:
        return json.load(f)


def datum(lst):
    """Lasdagen som date."""
    import datetime
    return datetime.date.fromisoformat(lst["last"])


def booli_id(url):
    """Sista taljen i en Booli-adress. '.../annons/6259941' -> 6259941."""
    m = re.search(r"(\d+)\s*$", (url or "").rstrip("/"))
    return int(m.group(1)) if m else None


def per_id(objekt):
    """{Booli-id: objekt} ur faktabasens egna adresser."""
    return {booli_id(o.get("url_booli")): o for o in objekt if booli_id(o.get("url_booli"))}


def avvikelser(lst, alla, byggdatum):
    """Returnerar (stopp, varningar) - tva listor med fardiga meningar.

    alla ar data_objekt.ALLA, alltsa bade aktiva och utgangna: en bostad som
    kommit tillbaka in i listan ar nagot annat an en vi aldrig sett, och de tva
    kraver olika atgarder.

    Notera att fragan ar om objektet star som AKTIVT i faktabasen, inte om det
    trycks i rapporten. Sedan de utgangna bostaderna behoell sin plats i
    rangordningen ar de tva olika saker: en utgangen bostad trycks, men dess egen
    text sager att den fallit ur listan, sa att den saknas dar ar vad rapporten
    pastar och inte en motsagelse mot den.

    Lasdagen behover inte skickas in och kontrolleras: build_report laser den ur
    samma avskrift (LISTDATUM), sa den kan inte sta mot ett annat datum.
    """
    stopp, varning = [], []

    # Avskriften mot sig sjalv forst. Alla ovriga svar ar vardelosa om raderna tog
    # slut innan listan gjorde det.
    if lst.get("antal") is not None and lst["antal"] != len(lst["bostader"]):
        stopp.append("den sparade listan uppger %d bostäder men avskriften i "
                     "lista.json har %d rader — läs om listan, avskriften är "
                     "avbruten" % (lst["antal"], len(lst["bostader"])))

    objekt = per_id(alla)
    i_listan = set()
    for b in lst["bostader"]:
        o = objekt.get(b["id"])
        if o is None:
            stopp.append("%s står i den sparade listan men finns inte i "
                         "data_objekt.ALLA — booli.se%s är aldrig analyserad"
                         % (b["adress"], b.get("href") or "/bostad/%d" % b["id"]))
            continue
        i_listan.add(o["slug"])
        if not o.get("aktiv", True):
            stopp.append("%s står i den sparade listan men bär aktiv=False och "
                         "ur_listan=%s — listan och faktabasen säger emot varandra"
                         % (b["adress"], o.get("ur_listan") or "?"))

    for o in alla:
        if o.get("aktiv", True) and o["slug"] not in i_listan:
            stopp.append("%s ingår i rapporten som aktiv men står inte längre i den "
                         "sparade listan — sätt aktiv=False och ur_listan=<datum>. "
                         "Bostaden behåller sin plats i rangordningen och trycks "
                         "nedtonad; det som ändras är att den inte längre räknas som "
                         "något ni kan buda på" % o["namn"])

    alder = (byggdatum - datum(lst)).days
    if alder >= LAST_VARNING_DAGAR:
        varning.append("den sparade listan lästes för %d dagar sedan (%s); sedan "
                       "dess vet vi inte om den rört sig" % (alder, lst["last"]))
    return stopp, varning


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import datetime
    import data_objekt

    _l = las()
    print("  %s — %s" % (_l["namn"], _l["url"]))
    print("  läst %s, %d bostäder\n" % (_l["last"], _l["antal"]))

    _obj = per_id(data_objekt.ALLA)
    for _b in _l["bostader"]:
        _o = _obj.get(_b["id"])
        if _o is None:
            _var = "SAKNAS I FAKTABASEN"
        elif not _o.get("aktiv", True):
            _var = "UTGÅNGEN %s" % (_o.get("ur_listan") or "")
        else:
            _var = _o["slug"]
        print("  %-22s %-13s %-10s %-16s %s"
              % (_b["adress"], _b["pris"], _b["yta"], _b["skede"], _var))

    _stopp, _varning = avvikelser(_l, data_objekt.ALLA, datetime.date.today())
    for _v in _varning:
        print("\n  VARNING  %s" % _v)
    for _s in _stopp:
        print("\n  STOPP    %s" % _s)
    if not _stopp and not _varning:
        print("\n  Listan och rapportens objektsurval säger samma sak.")
