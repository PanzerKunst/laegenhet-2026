# -*- coding: utf-8 -*-
"""Pre-build evidence check for the flat report.

The severity logic lives in common/guard.py, mirrored with hus-2026. What
stays here is what is this report's own: the Swedish sentences that reach the
cover page, the two age limits, and the one rule the other repository does not
have.

The guard matters more here than in the house repository, because fetching
goes through booli.hamta(), which caches on disk with no expiry. A file once in
raw/ is never re-fetched however old it gets, so nothing in the code can notice
by itself that the evidence has stopped being current. AGENTS.md (*Varderingsmodellen*) makes the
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

import association

# Listing-page age: the pages that know whether a property can still be
# bought. The sold-price pools have their own limit, common/sold_lists.STALE_DAYS,
# measured per pool by fetch_sold_prices.stale_run_pools().
FETCH_WARN_DAYS = 2
FETCH_STOP_DAYS = 14

# Every sentence the guard can print. Swedish, because they reach the reader.
MESSAGES = {
    'new_document':
        '%s: %s har tillkommit i docs/ men är ännu inte införd i faktabasen — läs handlingen och för in den, eller kvittera den med "python document_set.py --acknowledge" om den inte föranleder någon ändring',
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
    'pool_stale':
        'slutprispoolen %s hämtades %s, för %s dagar sedan, och bär priset för %s; gränsen är %d dagar — kör "python fetch_sold_prices.py", eller spara sidorna den skriver ut och läs in dem med "python fetch_sold_prices.py --import <katalog>"',
    'unenriched':
        '%d jämförelseobjekt saknar sin annonssida och justeras inte för avgift, byggår eller utrustning: %s — kör "python enrich.py", eller spara sidorna som "python enrich.py --missing" skriver ut',
    'override_used':
        '         --override-guard angiven: bygget fortsätter, och rapporten skriver ut att det skedde trots vaktens invändning.',
    'build_aborted':
        '\nBygget avbryts: rapporten skulle påstå något som underlaget inte bär.\nÅtgärda ovanstående, eller kör med --override-guard om rapporten måste byggas ändå.',
}


def check(source_deviations, fetch_date, build_date, sold_slugs=None, new_documents=None,
                document_contradictions=None, list_stops=None, list_warnings=None,
                vault_overdue=None, stale_pools=None, unenriched=None):
    """Returnerar (stopp, varningar) - tva listor med fardiga meningar.

    `stale_pools` is [(pool, fetched, age, [slug, ...])] from
    fetch_sold_prices.stale_run_pools(); `unenriched` is {name: count}.
    """
    stopp, varning, _ = guard.check(
        MESSAGES, source_deviations, fetch_date, build_date,
        new_documents=new_documents, document_contradictions=document_contradictions,
        list_stops=list_stops, list_warnings=list_warnings,
        vault_overdue=vault_overdue,
        warn_days=FETCH_WARN_DAYS, stop_days=FETCH_STOP_DAYS)

    # A pool behind a printed price older than the limit stops the build
    # (uppdragsgivarens beslut 2026-11-08). A stop and not a warning, because it
    # can always be cleared without --override-guard: the pages are saved by
    # hand and read with --import, the same errand as for the listing pages.
    from common import sold_lists
    for pool, fetched, age, slugs in stale_pools or []:
        stopp.append(MESSAGES["pool_stale"] % (pool, fetched or "aldrig",
                                               "okänt antal" if age is None else age,
                                               ", ".join(sorted(slugs)), sold_lists.STALE_DAYS))
    # The enrichment of a refreshed pool's new sales is a warning only: a sale
    # without its listing page still counts as a comparable, unadjusted for
    # fittings and era, and every block in the middle of a run would otherwise
    # become a stop over an error of that size (same decision).
    if unenriched:
        varning.append(MESSAGES["unenriched"] % (
            sum(unenriched.values()),
            ", ".join("%s %d" % (n, c) for n, c in sorted(unenriched.items()))))

    # Said regardless of fetch age -- see the module docstring.
    if sold_slugs:
        varning.append(MESSAGES["sold"] % (len(sold_slugs), ", ".join(sorted(sold_slugs))))

    # Foreningsskulden star pa tva stallen i faktabasen: i det typade faltet
    # modellen raknar med och i nyckeltalstabellen rapporten trycker. Glider de
    # isar sager rapportens tabell en sak och dess prisbild en annan, och ingen
    # av dem ser fel ut for sig. En varning och inte ett stopp: det ar en
    # motsagelse i var egen avskrift och inte ett pastaende underlaget saknar
    # tackning for, och den ska synas pa omslaget utan att las bygget.
    for rad in association.check():
        varning.append(MESSAGES["forening_drift"] % rad)

    # Samma sak for bostadens egen renovering, som sedan 2026-09-24 ar en term i
    # motiverat varde. Importen ligger har och inte overst: valuation skattar
    # sina konstanter vid import, och modulen anropas bara fran bygget, dar den
    # redan ar laddad.
    import valuation
    for rad in valuation.renovation_check():
        varning.append(MESSAGES["renovering_drift"] % rad)
    return stopp, varning


def report(stopp, varning, override):
    """Print the guard's verdict. Returns True when the build must stop."""
    return guard.report(stopp, varning, override, MESSAGES)
