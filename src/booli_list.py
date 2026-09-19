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
from common.text import booli_id
from common import saved_list

# Meningarna bor har och inte i common/: de nar lasaren.
TRUNCATED_SENTENCE = ("den sparade listan uppger %d bostäder men avskriften i lista.json "
            "har %d rader — läs om listan, avskriften är avbruten")
STALE_SENTENCE = ("den sparade listan lästes för %d dagar sedan (%s); sedan dess vet vi "
          "inte om den rört sig")


# Adressen till den delade listan. Den ags av den har modulen darfor att den ar
# hamtningens adress och inte en uppgift om nagon bostad.
LIST_URL = "https://www.booli.se/sparade/bostader/836796"

FIL = os.path.join(HERE, "lista.json")

# Nar avskriften borjar bli gammal. Annonssidorna varnas vid tva dygn, men listan
# ror sig langsammare an de gor - en bostad laggs till eller tas bort med dagars
# mellanrum, inte timmars. Sju dygn ar dar en oomlast lista slutar vara ett rimligt
# antagande och borjar bli en gissning.
READ_WARNING_DAYS = 7


def read(fil=FIL):
    """Avskriften som dict. Saknas filen ar det ett fel vart att se, inte dolja."""
    return saved_list.read(fil)


read_date = saved_list.read_date


def by_id(objects):
    """{Booli-id: objekt} ur faktabasens egna adresser."""
    return {booli_id(o.get("url_booli")): o for o in objects if booli_id(o.get("url_booli"))}


def deviations(lst, alla, build_date):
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
    # slut innan listan gjorde det - se common/saved_list.py.
    stopp.extend(saved_list.self_check(lst, TRUNCATED_SENTENCE))

    objects = by_id(alla)
    in_list = set()
    for b in lst["bostader"]:
        o = objects.get(b["id"])
        if o is None:
            stopp.append("%s står i den sparade listan men finns inte i "
                         "data_objekt.ALLA — booli.se%s är aldrig analyserad"
                         % (b["adress"], b.get("href") or "/bostad/%d" % b["id"]))
            continue
        in_list.add(o["slug"])
        if not o.get("active", True):
            stopp.append("%s står i den sparade listan men bär aktiv=False och "
                         "ur_listan=%s — listan och faktabasen säger emot varandra"
                         % (b["adress"], o.get("left_list_on") or "?"))

    for o in alla:
        if o.get("active", True) and o["slug"] not in in_list:
            stopp.append("%s ingår i rapporten som aktiv men står inte längre i den "
                         "sparade listan — sätt aktiv=False och ur_listan=<datum>. "
                         "Bostaden behåller sin plats i rangordningen och trycks "
                         "nedtonad; det som ändras är att den inte längre räknas som "
                         "något ni kan buda på" % o["name"])

    varning.extend(saved_list.staleness(lst, build_date, READ_WARNING_DAYS, STALE_SENTENCE))
    return stopp, varning


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import datetime
    import facts

    _l = read()
    print("  %s — %s" % (_l["namn"], _l["url"]))
    print("  läst %s, %d bostäder\n" % (_l["last"], _l["antal"]))

    _obj = by_id(facts.ALL)
    for _b in _l["bostader"]:
        _o = _obj.get(_b["id"])
        if _o is None:
            _var = "SAKNAS I FAKTABASEN"
        elif not _o.get("active", True):
            _var = "UTGÅNGEN %s" % (_o.get("left_list_on") or "")
        else:
            _var = _o["slug"]
        print("  %-22s %-13s %-10s %-16s %s"
              % (_b["adress"], _b["pris"], _b["yta"], _b["skede"], _var))

    _stopp, _varning = deviations(_l, facts.ALL, datetime.date.today())
    for _v in _varning:
        print("\n  VARNING  %s" % _v)
    for _s in _stopp:
        print("\n  STOPP    %s" % _s)
    if not _stopp and not _varning:
        print("\n  Listan och rapportens objektsurval säger samma sak.")
