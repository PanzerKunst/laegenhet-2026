# -*- coding: utf-8 -*-
"""Which objects still lack documents, and when did anyone last go and look?

document_set.py answers what is in docs/. broker_documents.py answers what the
broker has, as far as a fetcher without a browser can see -- which for twenty
of thirty-seven saved pages is nothing at all, because the vault is built in
JavaScript or sits on the agency's own document server. This module answers the
question that falls between them and is the one that actually goes wrong:

    the coverage table says "Saknas", and nobody has been back to look.

Every part of the machinery can be correct while the report is wrong. The
annual accounts go up at the agency days into the bidding;
facts.DOCUMENT_COVERAGE goes on saying "Saknas - ingen arsredovisning
publicerad"; document_set.py agrees, truthfully, because the directory really
is empty; and fingerprints.py says "oforandrad", truthfully, because neither
sum can see a document that has never been downloaded. In a flat that gap is
expensive in a known direction: the assessment of the association then rests on
the broker's summary -- written by the party selling -- when there is an
audited set of accounts to read instead.

The fix is not another fetch. It is a ledger: when was this object's vault last
read, and how. A page whose links a fetcher can harvest stamps itself; a page
that needs a browser is stamped by hand once the round has been done. The stamp
then has to be at least as new as the advert, or the build stops. See
common/vault.py for why the trigger is the source moving rather than a number
of days, and common/guard.py for why it is a stop and not a warning.

Run directly:

    python document_watch.py                            what is missing, and which vaults are due
    python document_watch.py --chrome kungsgatan86      the vault was read in Claude-in-Chrome
    python document_watch.py --chrome kungsgatan86 --fynd arsredovisning

The --fynd list is what the vault turned out to hold and is recorded for the
reader, not for the machine: a stamp saying the broker has published nothing is
worth telling apart from one saying he has published two documents we have yet
to download, when the same object comes round again next week.

The mechanism lives in common/vault.py and is shared with hus-2026. What stays
here is this repository's own: which documents are worth going back for, where
the listing pages live, and the Swedish the guard prints.
"""
import os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import source_manifest
import document_set
from common import vault

LEDGER = os.path.join(HERE, "cache", "dokumentvalv.json")
OBJ = os.path.join(HERE, "raw", "obj")

# The documents worth going back to the broker for.
#
# Both are documents the agency holds and publishes, usually a few days after
# the advert goes up, and their absence today says nothing about next week.
# They are also the only two DOCUMENT_COVERAGE has a column of its own for --
# its third column is free prose about association information in general, and
# a denial cannot be read out of prose without inventing one. That is the same
# limit document_set.COLUMN draws for contradictions(), and for the same
# reason: the table's claim is what is being verified, so the rule may only
# rest on the parts of it that state something definite.
#
# Deliberately left out: matbevis and underhallsplan. A measurement certificate
# exists only where somebody has measured and a maintenance plan only where the
# board has drawn one up, so watching them would arm a check that can never
# clear -- the fp_metod failure with extra steps.
#
# This tuple is the tuning knob. Narrowing it makes the rounds cheaper and the
# coverage thinner; widening it does the reverse. Nothing else has to change.
WATCHED = ("arsredovisning", "energideklaration")

# Swedish, because these reach the report's cover through the guard.
NEVER = "ingen har kontrollerat mäklarens dokumentvalv"
LAST = "valvet kontrollerades senast %s (%s)"
BY = {vault.FETCHER: "hämtaren", vault.BROWSER: "Claude-in-Chrome"}


def read():
    return vault.read(LEDGER)


def write(ledger):
    vault.write(LEDGER, ledger)


def source_dates(slugar):
    """{slug: ISO date the Booli page was last fetched}.

    The Booli snapshot and not the broker page, although the vault sits on the
    broker page. refresh_listings.py is what "update the analysis" runs, it
    rewrites these files, and this rule is meant to fall due exactly when that
    happens. Timing it off the broker page would be circular besides:
    broker_documents.py rewrites that page itself, so the check would clear its
    own trigger and an uncheckable vault would go quiet the moment it was
    fetched without being read.
    """
    # A flat on request that is not on Booli has no snapshot, and is dated by
    # its broker page instead, which is its listing page (visning.source_file).
    # Undated it would be due for ever: vault.overdue() asks again about a
    # vault it cannot place after the last look. The circularity above does
    # not bite in this direction: the sweep re-dates the page without stamping
    # an uncheckable vault, so a fetch makes the vault due rather than quiet.
    import visning
    from facts import ALL
    by_slug = {o["slug"]: o for o in ALL}
    ut = {}
    for s in slugar:
        p = (visning.source_file(by_slug[s]) if s in by_slug
             else os.path.join(OBJ, "%s.html" % s))
        if p and os.path.exists(p):
            ut[s] = datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()
    return ut


def missing(slugar):
    """{slug: [type, ...]} -- watched documents this object is known to lack."""
    return vault.declared_missing(
        slugar, _coverage(), document_set.present(list(slugar)), WATCHED,
        document_set.COLUMN, document_set.DENIALS, source_manifest._norm)


def _coverage():
    import facts
    return facts.DOCUMENT_COVERAGE


def when(last):
    """The Swedish for how long ago the vault was read, or that it never was."""
    if last is None:
        return NEVER
    return LAST % (last.get("dag", "?"), BY.get(last.get("satt"), last.get("satt", "?")))


def overdue(slugar, names):
    """{object name: (documents, when)} -- the guard's vault_overdue argument.

    Keyed by the name the report prints and not by the slug, so the cover reads
    as a sentence about a flat rather than about a slug -- the same choice
    new_documents makes in build_report.py.
    """
    due = vault.overdue(missing(slugar), read(), source_dates(slugar))
    return {names.get(s, s): (document_set.describe(typer), when(last))
            for s, (typer, last) in due.items()}


def record(slug, how, found=None, day=None):
    """Stamp one vault as read. Returns the day written."""
    day = day or datetime.date.today().isoformat()
    ledger = read()
    vault.stamp(ledger, slug, day, how, found)
    write(ledger)
    return day


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from facts import ALL, ACTIVE
    import visning

    # The flats with a viewing in the period only, as in build_report.py. A
    # departed property's vault is shut and its evidence deliberately frozen;
    # one without a viewing in the period is outside this analysis altogether.
    slugar = [o["slug"] for o in visning.selection(ACTIVE)]
    if "--chrome" in sys.argv:
        _rest = sys.argv[sys.argv.index("--chrome") + 1:]
        onskade = []
        for a in _rest:
            if a.startswith("--"):
                break
            onskade.append(a)
        fynd = []
        if "--fynd" in sys.argv:
            fynd = [a for a in sys.argv[sys.argv.index("--fynd") + 1:]
                    if not a.startswith("--")]
        if not onskade:
            raise SystemExit("usage: python document_watch.py --chrome <slug> "
                             "[<slug> ...] [--fynd <type> ...]")
        kanda = set(slugar)
        for s in onskade:
            if s not in kanda:
                print("  %s: %s" % ("Departed from the list or no viewing in the period, not recorded"
                                    if s in {o["slug"] for o in ALL} else "Unknown object", s))
                continue
            dag = record(s, vault.BROWSER, fynd)
            print("  %-26s vault recorded as read in Claude-in-Chrome %s%s"
                  % (s, dag,
                     " — found " + document_set.describe(fynd) if fynd else
                     " — nothing published"))
        sys.exit(0)

    saknas = missing(slugar)
    datum = source_dates(slugar)
    ledger = read()
    due = vault.overdue(saknas, ledger, datum)
    for s in slugar:
        if s not in saknas:
            continue
        print("  %-26s %-37s %s%s"
              % (s, document_set.describe(saknas[s]), when(ledger.get(s)),
                 "   DUE (annonssidan hämtad %s)" % datum.get(s, "?")
                 if s in due else ""))
    if due:
        print("\n  To clear these, in order:")
        print("    1. python broker_documents.py %s" % " ".join(sorted(due)))
        print("       Pages that carry their document links in HTML are checked and")
        print("       stamped by that run alone.")
        print("    2. Whatever it reports as uncheckable builds its vault in")
        print("       JavaScript or keeps it on the agency's own document server. Open")
        print("       those broker pages in Claude-in-Chrome, look for the documents")
        print("       listed above, download what is there into docs/, then record it:")
        print("         python document_watch.py --chrome <slug> [--fynd <typ> ...]")
        print("    3. A document that actually arrived then stops the build again,")
        print("       this time as \"nya dokument\" — read it into facts.py.")
    if not saknas:
        print("  Every flat in the period holds every watched document.")
    else:
        print("\n  %d of %d flats lack a watched document; %d vaults are due a look."
              % (len(saknas), len(slugar), len(due)))
