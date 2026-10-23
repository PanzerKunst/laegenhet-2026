# -*- coding: utf-8 -*-
"""Re-fetches the objects' own listing pages and says what has moved.

This run is the only thing that makes the source fingerprint mean anything.
That sum compares our transcription in facts.py against a snapshot in
raw/obj/, and a snapshot that is never re-fetched can never move -- so the box
reports faithfully "oförändrad" about a property that sold three weeks ago.
That is exactly how seven of seventeen objects could appear with a final price
in one section and as unchanged in another.

Only the objects' own pages are fetched, not the comparable material in
raw/jmf/ and raw/slut/. A final price is final once it is set, so those pages
do not age; only our own seventeen listings can change stage, change price or
disappear. The difference is seventeen fetches against a little over three
hundred and fifty -- four minutes against nearly an hour at the pause booli.py
keeps.

The snapshot is overwritten only once the answer is a readable Booli page.
Booli answers 403 when fetched too often, and an error response that
overwrites a good snapshot would be worse than not fetching at all: we would
lose both the old answer and the ability to see that anything had changed.

Run directly:

    python refresh_listings.py                  re-fetch every object in the run's list
    python refresh_listings.py frejgatan37      only this one
    python refresh_listings.py --dry-run        show what would be fetched
    python refresh_listings.py --unsold         skip objects already sold
"""
import os, sys, time, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli, sold
from common.fetching import get
# The objects in the saved list only. One that has left the list is out of the
# analysis: its snapshot in raw/obj/ is its preserved evidence -- the final price
# the backtest reads -- and is never fetched again. The unanalysed ones are
# fetched too: their listing page is where showings.py reads whether they have
# been shown before the start, and so whether they must be analysed now.
# Without a slug only the run's list is fetched (booli_list.py): the other
# list's pages are fetched in the runs over it, and fetching both would double
# a run that already waits booli.PAUSE between pages.
from facts import ACTIVE, NOT_ANALYSED
OBJECTS = ACTIVE + NOT_ANALYSED

MIN_BYTES = 15000          # a shorter answer than this is an error page, not a listing

# The slug and the address are not compared: they are our own key and the
# source's name for the property, and if they change that is an identity error
# belonging in the guard, not
# en nyhet om objektet.
SKIP_FIELDS = {"slug", "adress"}

URL = {o["slug"]: o["url_booli"] for o in OBJECTS}


def _fetch(url, minsta=MIN_BYTES, ref=None):
    """The page's raw bytes, or None if the source gave nothing readable.

    Returns bytes rather than text because broker_documents.py fetches broker
    pages with the same politeness and the same backoff, and those are not
    always utf-8. Decoding therefore belongs with whoever knows what the page
    is -- see source_manifest.decode().

    min_bytes is lower for broker pages than for Booli: they range from a few
    tens of kB to nearly a megabyte, and a thin page from a small agency is not
    the same thing as an error response. ref is set when the source requires
    that a link was followed -- see broker_documents._save().
    """
    for forsok, vanta in enumerate((0,) + booli.BACKOFF):
        if vanta:
            time.sleep(vanta)
        try:
            d, _ct, _fu = get(url, ref, timeout=45)
        except Exception as e:
            if forsok == len(booli.BACKOFF):
                print("      uppgav efter %d forsok: %s" % (forsok + 1, type(e).__name__))
                return None
            print("      retry (%s)" % type(e).__name__)
            continue
        if len(d) < minsta:
            if forsok == len(booli.BACKOFF):
                print("      the answer is only %d bytes - not a listing page" % len(d))
                return None
            continue
        return d
    return None


def _diff(gammal, ny):
    """Faltvisa skillnader mellan tva tolkningar av samma annons."""
    if gammal is None:
        return [("(ingen tolkbar sida forut)", None, None)]
    ut = []
    for k in sorted(set(gammal) | set(ny)):
        if k in SKIP_FIELDS:
            continue
        a, b = gammal.get(k), ny.get(k)
        if isinstance(a, list) or isinstance(b, list):
            a, b = sorted(a or []), sorted(b or [])
        if a != b:
            ut.append((k, a, b))
    return ut


def refresh(slugar, dry_run=False):
    """Re-fetch the given objects. Returns {slug: list of differences}."""
    rorda = {}
    for i, s in enumerate(slugar):
        url = URL.get(s)
        if not url:
            # A flat on request known only from its agency. Its listing page
            # is the broker page, which broker_documents.py re-fetches -- and
            # watches for a sale, since no Booli page will report one.
            print("  %-24s inte på Booli - mäklarsidan hämtas av broker_documents.py" % s)
            continue
        if dry_run:
            print("  %-24s %s" % (s, url))
            continue
        if i:
            time.sleep(booli.PAUSE)
        fore = sold.facts_of(s)
        rb = _fetch(url)
        if rb is None:
            print("  %-24s FEL - snapshotet i raw/obj/ lamnas orort" % s)
            continue
        html = rb.decode("utf-8", "replace")
        try:
            efter = sold.from_html(html, s)
        except Exception as e:
            efter = None
            print("  %-24s could not be parsed (%s)" % (s, type(e).__name__))
        if efter is None:
            print("  %-24s FAILED - the answer could not be parsed, snapshot untouched" % s)
            continue
        # Only now, with the answer demonstrably a readable listing, is the old one
        # overwritten.
        p = os.path.join(booli.RAW, "obj", "%s.html" % s)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        skillnad = _diff(fore, efter)
        if skillnad:
            rorda[s] = skillnad
            print("  %-24s CHANGED" % s)
            for falt, a, b in skillnad:
                print("       %-14s %s  ->  %s" % (falt, a, b))
        else:
            print("  %-24s unchanged" % s)
    return rorda


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry_run = "--dry-run" in sys.argv
    import showings
    slugar = arg or [o["slug"] for o in showings.members(OBJECTS)]
    for s in [s for s in slugar if s not in URL]:
        print("Unknown object, or departed from the list: %s" % s)
    slugar = [s for s in slugar if s in URL]
    if "--unsold" in sys.argv:
        kvar = []
        for s in slugar:
            f = sold.facts_of(s)
            if f and f.get("sald"):
                print("  %-24s already sold - skipped" % s)
            else:
                kvar.append(s)
        slugar = kvar
    print("%s %d objekt (%s)\n"
          % ("Dry run over" if dry_run else "Re-fetching", len(slugar),
             datetime.date.today().isoformat()))
    rorda = refresh(slugar, dry_run)
    if dry_run:
        sys.exit(0)
    # Booli drops a viewing from the page once it has been held, so every
    # fetch is logged before the next one can lose it (common/viewing.py).
    nya = showings.record_all()
    print()
    if nya:
        print("%d nya visningar i visningsloggen" % sum(map(len, nya.values())))
    if rorda:
        print("%d objects have moved at the source and need re-reading:" % len(rorda))
        for s in sorted(rorda):
            print("  %s" % s)
        print("\nFör in ändringarna i data_objekt.py. Nästa körning av build_report.py")
        print("shows them as \"källan ändrad\" until the transcription has caught up.")
    else:
        print("Nothing has moved at the source.")
