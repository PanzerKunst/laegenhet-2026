# -*- coding: utf-8 -*-
"""Underlagskontroll fore bygget. Samma vakt som husanalysens vakt.py.

Husuppdragets Task.md bar regeln uttryckligen - *"Om du lyckas inte lasa datat
fran en eller mera lankar i listan, avsluta arbetet och meddela varfor"* - och
det har uppdragets Task.md gor det inte. Vakten hor anda hemma har, och starkare
an dar: hamtningen i det har projektet gar genom booli.hamta(), som cachar utan
utgangstid. En fil som en gang ligger i raw/ hamtas aldrig om, oavsett hur gammal
den blir, sa ingenting i koden kan i dag marka att underlaget slutat vara
aktuellt. Task.md:41 sager samtidigt att ett tal som skattats en gang och sedan
skrivits av "aldras utan att nagot gar sonder" - det ar samma iakttagelse, och
den galler underlaget lika val som konstanterna.

Tva allvarsgrader:

    STOPP     bygget avbryts. En annonssida i listan gick inte att lasa, eller sa
              handlar sidan om nagon annans bostad.
    VARNING   bygget fortsatter men rapporten skriver ut det.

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


def kontrollera(kallavvik, hamtdatum, byggdatum, salda=None):
    """Returnerar (stopp, varningar) - tva listor med fardiga meningar."""
    stopp, varning = [], []
    stopp.extend(kallavvik)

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
        print("\nBygget avbryts: underlaget går inte att lita på för samtliga objekt "
              "i listan.\nÅtgärda ovanstående, eller kör med --forbiga-vakt om "
              "rapporten måste byggas ändå.")
        return True
    return False
