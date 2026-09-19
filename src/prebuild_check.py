# -*- coding: utf-8 -*-
"""Pre-build evidence check for the flat report.

The severity logic lives in common/guard.py, mirrored with hus-2026. What
stays here is what is this report's own: the Swedish sentences that reach the
cover page, the two age limits, and the one rule the other repository does not
have.

The guard matters more here than in the house repository, because fetching
goes through booli.hamta(), which caches on disk with no expiry. A file once in
raw/ is never re-fetched however old it gets, so nothing in the code can notice
by itself that the evidence has stopped being current. Task.md:41 makes the
same observation about estimated constants -- a number transcribed once "ages
without anything breaking" -- and it is just as true of the evidence.

Sold properties are the local rule. Unlike live bidding in the house report,
this one is worth saying whatever the fetch age: a property that its own
listing page calls sold is not a thing anyone can bid on, and advice about it
is not cautious, it is false.
"""
from common import guard

# Listing-page age. The sold-price material has its own measurement in
# varde_lgh.DATA_ALDER_MAN and is not touched from here; this is about the
# listings, which are the pages that know whether a property can still be
# bought.
HAMTNING_VARNING_DAGAR = 2
HAMTNING_STOPP_DAGAR = 14

# Every sentence the guard can print. Swedish, because they reach the reader.
MEDDELANDEN = {
    'unknown_outcome':
        '%s har fallit ur listan och utfallet går inte att styrka: %s. Rapporten redovisar bostaden som utgången med okänt utfall och påstår ingen försäljning',
    'new_document':
        '%s: %s har tillkommit i docs/ men är ännu inte införd i faktabasen — läs handlingen och för in den, eller kvittera den med "python dokument.py --kvittera" om den inte föranleder någon ändring',
    'fetch_too_old':
        'annonssidorna hämtades för %d dagar sedan (%s); gränsen är %d',
    'fetch_aging':
        'äldsta hämtade annonssidan är %d dagar gammal (%s)',
    'sold':
        '%d av objekten är sålda enligt sina annonssidor: %s',
    'override_used':
        '         --forbiga-vakt angiven: bygget fortsätter, och rapporten skriver ut att det skedde trots vaktens invändning.',
    'build_aborted':
        '\nBygget avbryts: rapporten skulle påstå något som underlaget inte bär.\nÅtgärda ovanstående, eller kör med --forbiga-vakt om rapporten måste byggas ändå.',
}


def kontrollera(kallavvik, hamtdatum, byggdatum, salda=None, nydok=None,
                dokavvik=None, listavvik=None, listvarning=None, utfall_okant=None):
    """Returnerar (stopp, varningar) - tva listor med fardiga meningar."""
    stopp, varning, _ = guard.check(
        MEDDELANDEN, kallavvik, hamtdatum, byggdatum,
        new_documents=nydok, document_contradictions=dokavvik,
        list_stops=listavvik, list_warnings=listvarning,
        unknown_outcome=utfall_okant,
        warn_days=HAMTNING_VARNING_DAGAR, stop_days=HAMTNING_STOPP_DAGAR)

    # Said regardless of fetch age -- see the module docstring.
    if salda:
        varning.append(MEDDELANDEN["sold"] % (len(salda), ", ".join(sorted(salda))))
    return stopp, varning


def rapportera(stopp, varning, forbiga):
    """Skriver ut vaktens utfall. Returnerar True om bygget ska avbrytas."""
    return guard.report(stopp, varning, forbiga, MEDDELANDEN)
