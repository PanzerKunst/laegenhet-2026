# -*- coding: utf-8 -*-
"""Underlagskontroll fore bygget. Samma vakt som husanalysens vakt.py.

Vakten hor hemma har, och starkare an i husprojektet: hamtningen i det har
projektet gar genom booli.hamta(), som cachar utan utgangstid. En fil som en gang
ligger i raw/ hamtas aldrig om, oavsett hur gammal den blir, sa ingenting i koden
kan i dag marka att underlaget slutat vara aktuellt. Task.md:41 sager samtidigt
att ett tal som skattats en gang och sedan skrivits av "aldras utan att nagot gar
sonder" - det ar samma iakttagelse, och den galler underlaget lika val som
konstanterna.

Tva allvarsgrader:

    STOPP     bygget avbryts. Tackningstabellen sager att ett dokument saknas som
              ligger i docs/, ett foreningsdokument har tillkommit utan att annu
              vara inlast i faktabasen, eller rapportens objektsurval ar inte
              langre den sparade listans.
    VARNING   bygget fortsatter men rapporten skriver ut det. En annonssida i
              listan gick inte att lasa eller handlar om nagon annans bostad,
              sidorna ar hamtade for lange sedan, eller en bostad i listan ar sald
              enligt sin egen sida.

Att en olasbar annonssida varnar och inte stoppar ar ett medvetet val. Husprojektets
Task.md bar forut regeln uttryckligen - arbetet skulle avslutas om en lank inte gick
att lasa - och den regeln arvdes hit. Den ar borttagen nu, och det ar ratt: bygget
trycker anda "Avvikelser mot kallan" i klartext, sa lasaren far veta exakt vilken
bostad som star pa osakert underlag och kan vaga det sjalv. En enda trasig sida ska
inte lasa hela rapporten for de ovriga, och en bostad vars sida inte svarar bar
dessutom kvar allt annat underlag vi har om den.

Att en tillkommen handling stoppar ar daremot inte sjalvklart. Den ar ju goda
nyheter: underlaget har blivit battre. Men i en bostadsratt sitter de tunga posterna
i foreningen, och arsredovisningen ar den handling som bar dem - soliditet,
lanestock, ranteomsattning, underhallsplan. Ett last bokslut flyttar hela
foreningsbedomningen fran maklarens sammanfattning till granskade tal, och det at ett
bestamt hall: sammanfattningen ar skriven av den som ska salja. En rapport byggd
dagen efter att arsredovisningen kom ar darfor inte bara aldre an katalogen, den ar
sannolikt for optimistisk om just den forening dar den nyss slutade behova lita pa
andrahandsuppgifter - och den trycker ett budtak rakt fram som vi redan vet vilar pa
fel underlag.

Skillnaden mot "kallan andrad" ar att den senare ar en enskild uppgift som kan ha
rort sig at vilket hall som helst, ofta ett utgangspris eller en visningstid.
Handlingen ar ett helt underlag som byter karaktar.

Att objektsurvalet glidit ifran den sparade listan pa Booli (lista.py) stoppar av
ett narbeslaktat skal. Uppdraget ar definierat av listan, sa en bostad som star
dar utan att ha analyserats ar inte en lucka i underlaget utan en lucka i
uppdraget, och en bostad som analyserats efter att ni tagit bort den ar arbete ni
bett om att slippa. Skillnaden mot en trasig annonssida ar att inget
felmeddelande uppstar av sig sjalvt har: listan ligger utanfor repot och ror sig
utan att en enda fil andras.

Stoppet gar att lyfta pa tva satt, och de betyder olika saker. Att lasa dokumentet
och fora in det i data_objekt.py andrar avskriften och gor objektet "uppdaterad" -
det ar den avsedda vagen. `python dokument.py --kvittera <slug>` sager att
handlingen ar last men inte foranledde nagon andring, vilket ar ett vanligt och
riktigt utfall for stadgar som sager det stadgar brukar saga. Det som inte finns
ar ett satt att sla av regeln utan att ha oppnat filen.

Ett stopp gar att forbiga med --forbiga-vakt. Skalet star i husprojektets vakt.py:
en vakt som laser bygget helt tas bort i stallet for att atlydas, och ett
forbigaende som skrivs ut i rapporten ar ett medvetet beslut i stallet for ett
glomt.
"""
import datetime

# Annonssidornas alder. Slutprisunderlaget har sin egen matning i
# varde_lgh.DATA_ALDER_MAN och rors inte harifran; det har galler annonserna,
# som ar de sidor som vet om en bostad fortfarande gar att kopa.
HAMTNING_VARNING_DAGAR = 2
HAMTNING_STOPP_DAGAR = 14


def kontrollera(kallavvik, hamtdatum, byggdatum, salda=None, nydok=None,
                dokavvik=None, listavvik=None, listvarning=None, utfall_okant=None):
    """Returnerar (stopp, varningar) - tva listor med fardiga meningar.

    nydok ar {bostadens namn: "årsredovisning och stadgar"} for det som tillkommit
    i docs/ sedan forra korningen, dokavvik fardiga meningar fran
    dokument.motsagelser(), listavvik och listvarning de tva listorna fran
    lista.avvikelser(), utfall_okant {namn: skal} for de utgangna vars annonssida
    inte gar att knyta till adressen.
    """
    stopp, varning = [], []

    # Har src/common drivit isar mellan de tva repona? Fragan stalls har och inte
    # i bygget darfor att den ar av samma slag som den om den sparade listan:
    # bada kallorna ligger utanfor det den har korningen kan se, och bada ror sig
    # utan att en enda fil i det har repot andras. Ett stopp och inte en varning,
    # eftersom delad kod som skiljer sig betyder att en av de tva rapporterna ar
    # byggd pa nagot ingen granskat pa den sidan.
    from common import mirror
    stopp.extend(mirror.check())

    # En olasbar eller felpekande annonssida varnar, den stoppar inte - se
    # modulens inledning. Raderna gar anda vidare till rapporten, som trycker
    # dem under "Avvikelser mot kallan".
    varning.extend(kallavvik)
    stopp.extend(dokavvik or [])
    stopp.extend(listavvik or [])
    varning.extend(listvarning or [])

    # En utgangen bostad vars sida pekar nagon annanstans varnar liksom en bostad
    # i listan, men raden formuleras annorlunda, och skillnaden foljer av vad
    # rapporten pastar om vad slags bostad.
    #
    # For en bostad i listan ar sidan den levande kallan till skede och pris, sa en
    # sida om nagon annans bostad betyder att objektets siffror star pa osakert
    # underlag - och det ar vad "Avvikelser mot kallan" sager om dem.
    #
    # En utgangen bostad trycks pa sitt bevarade underlag och behover sidan bara
    # for att svara pa vad som hande sedan. Dar ar det inte siffrorna som ar
    # osakra utan utfallet, och ett obesvarat "vad hande sedan" ar en uppgift
    # rapporten kan redovisa rakt ut i stallet for att gissa.
    for namn in sorted(utfall_okant or {}):
        varning.append("%s har fallit ur listan och utfallet går inte att styrka: "
                       "%s. Rapporten redovisar bostaden som utgången med okänt "
                       "utfall och påstår ingen försäljning"
                       % (namn, utfall_okant[namn]))

    for namn in sorted(nydok or {}):
        stopp.append("%s: %s har tillkommit i docs/ men är ännu inte införd i "
                     "faktabasen — läs handlingen och för in den, eller kvittera "
                     "den med \"python dokument.py --kvittera\" om den inte "
                     "föranleder någon ändring" % (namn, nydok[namn]))

    alder = (byggdatum - hamtdatum).days
    if alder >= HAMTNING_STOPP_DAGAR:
        stopp.append("annonssidorna hämtades för %d dagar sedan (%s); gränsen är %d"
                     % (alder, hamtdatum.isoformat(), HAMTNING_STOPP_DAGAR))
    elif alder >= HAMTNING_VARNING_DAGAR:
        varning.append("äldsta hämtade annonssidan är %d dagar gammal (%s)"
                       % (alder, hamtdatum.isoformat()))
    if salda:
        varning.append("%d av objekten är sålda enligt sina annonssidor: %s"
                       % (len(salda), ", ".join(sorted(salda))))
    return stopp, varning


def rapportera(stopp, varning, forbiga):
    """Skriver ut vaktens utfall. Returnerar True om bygget ska avbrytas."""
    for v in varning:
        print("VARNING  %s" % v)
    for s in stopp:
        print("STOPP    %s" % s)
    if stopp and forbiga:
        print("         --forbiga-vakt angiven: bygget fortsätter, och rapporten "
              "skriver ut att det skedde trots vaktens invändning.")
        return False
    if stopp:
        print("\nBygget avbryts: rapporten skulle påstå något som underlaget "
              "inte bär.\nÅtgärda ovanstående, eller kör med --forbiga-vakt om "
              "rapporten måste byggas ändå.")
        return True
    return False
