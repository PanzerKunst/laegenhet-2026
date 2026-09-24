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

The vault sentence names both commands on purpose. Every other stop here can
be cleared by editing a file, and this one cannot: it is cleared by going and
looking, in a browser for twenty pages of thirty-seven, and a stop whose
remedy is an errand has to say which errand. See document_watch.py.
"""
from common import guard

import forening

# Listing-page age. The sold-price material has its own measurement in
# varde_lgh.DATA_ALDER_MAN and is not touched from here; this is about the
# listings, which are the pages that know whether a property can still be
# bought.
FETCH_WARN_DAYS = 2
FETCH_STOP_DAYS = 14

# Every sentence the guard can print. Swedish, because they reach the reader.
MESSAGES = {
    'unknown_outcome':
        '%s har fallit ur listan och utfallet går inte att styrka: %s. Rapporten redovisar bostaden som utgången med okänt utfall och påstår ingen försäljning',
    'new_document':
        '%s: %s har tillkommit i docs/ men är ännu inte införd i faktabasen — läs handlingen och för in den, eller kvittera den med "python document_set.py --kvittera" om den inte föranleder någon ändring',
    'vault_unchecked':
        '%s: rapporten säger att %s saknas, men %s sedan annonssidan hämtades om — kontrollera mäklarens valv ("python document_watch.py" visar vilka och hur)',
    'fetch_too_old':
        'annonssidorna hämtades för %d dagar sedan (%s); gränsen är %d',
    'fetch_aging':
        'äldsta hämtade annonssidan är %d dagar gammal (%s)',
    'sold':
        '%d av objekten är sålda enligt sina annonssidor: %s',
    'forening_drift':
        'föreningsskulden säger olika saker i faktabasen: %s',
    'renovering_drift':
        'renoveringsbeloppen säger olika saker i faktabasen: %s',
    'fittings_contradiction':
        '%s: faktabasen säger %s "%s", men Booli säger motsatsen — kontrollera annonsen och skriv in skälet i facts.%s om avvikelsen är riktig',
    'override_used':
        '         --forbiga-vakt angiven: bygget fortsätter, och rapporten skriver ut att det skedde trots vaktens invändning.',
    'build_aborted':
        '\nBygget avbryts: rapporten skulle påstå något som underlaget inte bär.\nÅtgärda ovanstående, eller kör med --forbiga-vakt om rapporten måste byggas ändå.',
}


def check(source_deviations, fetch_date, build_date, sold_slugs=None, new_documents=None,
                document_contradictions=None, list_stops=None, list_warnings=None, unknown_outcome=None,
                vault_overdue=None):
    """Returnerar (stopp, varningar) - tva listor med fardiga meningar."""
    stopp, varning, _ = guard.check(
        MESSAGES, source_deviations, fetch_date, build_date,
        new_documents=new_documents, document_contradictions=document_contradictions,
        list_stops=list_stops, list_warnings=list_warnings,
        unknown_outcome=unknown_outcome, vault_overdue=vault_overdue,
        warn_days=FETCH_WARN_DAYS, stop_days=FETCH_STOP_DAYS)

    # Said regardless of fetch age -- see the module docstring.
    if sold_slugs:
        varning.append(MESSAGES["sold"] % (len(sold_slugs), ", ".join(sorted(sold_slugs))))

    # Foreningsskulden star pa tva stallen i faktabasen: i det typade faltet
    # modellen raknar med och i nyckeltalstabellen rapporten trycker. Glider de
    # isar sager rapportens tabell en sak och dess prisbild en annan, och ingen
    # av dem ser fel ut for sig. En varning och inte ett stopp: det ar en
    # motsagelse i var egen avskrift och inte ett pastaende underlaget saknar
    # tackning for, och den ska synas pa omslaget utan att las bygget.
    for rad in forening.kontroll():
        varning.append(MESSAGES["forening_drift"] % rad)

    # Samma sak for bostadens egen renovering, som sedan 2026-09-24 ar en term i
    # motiverat varde. Importen ligger har och inte overst: valuation skattar
    # sina konstanter vid import, och modulen anropas bara fran bygget, dar den
    # redan ar laddad.
    import valuation
    for rad in valuation.renovering_kontroll():
        varning.append(MESSAGES["renovering_drift"] % rad)
    return stopp, varning


def report(stopp, varning, override):
    """Print the guard's verdict. Returns True when the build must stop."""
    return guard.report(stopp, varning, override, MESSAGES)
