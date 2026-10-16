# -*- coding: utf-8 -*-
"""Re-fetches the broker pages and downloads association documents that arrived.

document_set.py answers what is in docs/. This module answers the question one
step closer to the source: has the broker put up something we do not have? The
two were long treated as the same question, because both were answered by the
same person at the same moment -- whoever fetched the listing also fetched the
accounts. As soon as the two steps drift apart in time the difference becomes
the whole point, since annual accounts and energy certificates are put up
afterwards and sometimes several days into the bidding.

The Booli pages will not do for this. They are what refresh_listings.py
fetches, and they carry stage, price, areas, fee and fittings in one Next.js
blob whatever agency holds the instruction -- which is why they and not the
broker pages carry the source fingerprint. But Booli does not report the
broker's document vault. The documents exist only on the broker page, and the
broker page looks different at every agency.

Coverage is therefore partial, and that is meant to show. Of the saved broker
pages, seventeen of thirty-seven carry their document links in delivered HTML;
the rest build the list with JavaScript or put it behind the agency's own
document server (Vitec, Fasad), and then there is nothing for a fetcher without
a browser to harvest. Those pages are reported as *uncheckable* and never as
"no new documents". A gap that is written out can be filled -- with
Claude-in-Chrome, by hand -- while a gap that stays quiet looks like coverage.
The same rule source_manifest.py follows for addresses.

The address is taken first from facts.url_agency. It was written down by hand
by whoever collected the evidence, and source_manifest.py's rule holds here
too: a handwritten address is never overwritten by a machine guess. Where it is
missing, the address is derived from the page's own <link rel="canonical"> or
og:url -- thirty-six of thirty-seven saved pages carry one -- the same way the
Booli addresses are derived from __NEXT_DATA__.

The canonical address is the receipt besides. The answer overwrites the saved
page only once it is demonstrably the same listing -- the same canonical
address -- for the same reason refresh_listings.py requires a parseable Booli
page: an error response, or a "this object is sold" page, that overwrites a
good snapshot costs us both the answer and the ability to see that anything
changed.

An object can have several saved broker pages, and they are not always the same
listing fetched twice: Pipers vag 165 sat with two agencies at once, each with
its own vault. Every page is therefore gone through per object, and not only
the most recently modified.

Run directly:

    python broker_documents.py                  re-fetch every broker page
    python broker_documents.py tulegatan25      only this object
    python broker_documents.py --torrkor        show which pages would be fetched
    python broker_documents.py --bara-lista     fetch, but do not download - show what exists
"""
import os, sys, re, time, glob, datetime
from urllib.parse import urljoin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli
import source_manifest
import document_set
import document_watch
from refresh_listings import _fetch
from common import pdf as pdf_tools
from common import vault
from common import requested

# The sentences belong here and not in common/: they are read by whoever runs
# the fetch.
PDF_MESSAGES = {
    "not_a_pdf":     "       svaret ar inte en PDF (%s) - hoppas over",
    "no_text_layer": "       PDF:en ar inskannad utan textlager - inget utdrag skrivet",
    "unreadable":    "       kunde inte lasa ut text (%s)",
    "no_pdftotext":  "       OBS: pdftotext saknas, texten ar utlast med pypdf utan kolumner",
}

from facts import ALL, ACTIVE, PA_BEGARAN

# The flats on request that are not on Booli. Their broker page is the only
# listing they have, so it is the only source that can say they have sold --
# see common/requested.py, *sold*.
OFF_BOOLI = {o["slug"] for o in ALL if o["slug"] in PA_BEGARAN and not o.get("url_booli")}

RAW = os.path.join(HERE, "raw")
DOCS = os.path.join(HERE, "docs")
TEXT = os.path.join(HERE, "text")

# Broker pages range from a few tens of kB to nearly a megabyte. Ten kB is
# below every page we have seen and above every error response -- see the
# min_bytes argument of refresh_listings._fetch.
MIN_BYTES = 10000

# Pages in raw/ that are not broker pages. The Booli snapshots of the objects
# live in raw/obj/ and so do not appear in a flat glob, but a couple of early
# fetches remain in raw/ as <slug>_booli.html.
NOT_A_BROKER_PAGE = ("_booli.html",)

# canonical() lives in source_manifest.py: harvest() there needs it to make the
# pages' own relative document links absolute, and two copies of the same
# extraction could sooner or later give two different answers about where a
# page belongs.
canonical = source_manifest.canonical


def _comparable(url):
    """An address without what distinguishes two spellings of the same page.

    The agencies are not consistent about trailing slashes or capitals in the
    slug, and url_agency is written by hand and need not match the page's own
    canonical tag character for character. The comparison should answer whether
    this is the same listing.
    """
    return (url or "").rstrip("/").lower()


def pages(slugs=None):
    """{slug: [{"fil", "url", "kalla"}, ...]} from the saved broker pages.

    "kalla" is "url_byra" when the address is handwritten in the fact base and
    "kanon" when it was read out of the page. Pages pointing at the same listing
    are merged -- the most recently modified file wins -- while two different
    listings for the same property are both kept.
    """
    kanda = source_manifest._slugs()
    byra = {o["slug"]: o.get("url_agency") for o in ALL}
    ut = {}
    for p in sorted(glob.glob(os.path.join(RAW, "*.html")), key=os.path.getmtime):
        fil = os.path.basename(p)
        if fil.endswith(NOT_A_BROKER_PAGE):
            continue
        s = source_manifest._object_of(fil, kanda)
        if not s or (slugs is not None and s not in slugs):
            continue
        u, source = canonical(source_manifest._read_page(p)), "kanon"
        # The handwritten address wins when it points at the same listing, and takes
        # over entirely when the page carries no address of its own.
        b = byra.get(s)
        if b and (u is None or _comparable(b) == _comparable(u)):
            u, source = b, "url_byra"
        if not u:
            continue
        rows = ut.setdefault(s, [])
        for r in rows:
            if _comparable(r["url"]) == _comparable(u):
                r["fil"] = fil          # a later fetch of the same listing
                break
        else:
            rows.append({"fil": fil, "url": u, "kalla": source})
    return ut


def links(html, base=None):
    """{document type: address} from a broker page's own document links.

    The first address per type wins. A page listing both "Arsredovisning 2025"
    and "Arsredovisning 2024" should yield one set of accounts, not two files
    competing for the same name in docs/. Anyone wanting both years fetches the
    older by hand -- and that is a deliberate choice, since it is the most
    recent accounts the report computes on.

    The addresses are made absolute against `base`. Half the agencies write
    them relative -- Bjurfors puts theirs under
    /contentassets/<key>/stadgar.pdf -- and a relative address is neither
    downloadable nor anything to record in kallor.json.
    """
    ut = {}
    for href, txt in source_manifest._A.findall(html):
        t = source_manifest.type_of(" ".join(source_manifest._TAG.sub(" ", txt).split()))
        if t:
            ut.setdefault(t, urljoin(base, href) if base else href)
    return ut


def _ar_av(url, typ):
    """The accounts' year, from the link text or the address, as a filename suffix.

    docs/ distinguishes annual accounts by year -- _arsredovisning2025.pdf --
    and that is not cosmetic: Lindvallsgatan 2 carries one for 2024 while all
    the others carry 2025, and the difference is written out in the report where
    it matters. If no year is found the file is written without one, as already
    happens for the documents where the year is irrelevant.
    """
    if typ not in ("arsredovisning", "stadgar", "energideklaration"):
        return ""
    m = re.findall(r"(20[0-2]\d)", url or "")
    return m[-1] if m else ""


def _txt(pdf):
    """Write the extract into text/. True if it worked."""
    ut = os.path.join(TEXT, os.path.basename(pdf)[:-4] + ".txt")
    return pdf_tools.extract_text(pdf, ut, PDF_MESSAGES)


def _spara(url, mal, ref):
    """Laddar ned en handling. Returnerar True om filen kom pa plats."""
    return pdf_tools.save(_fetch, url, mal, ref, PDF_MESSAGES)


def sweep(slugs, dry_run=False, list_only=False):
    """Re-fetch the broker pages and download what is missing.

    Returns (downloaded, uncheckable, failed, sold_signs):
    {slug: [type, ...]}, [(slug, url), ...], [(slug, reason), ...], [slug, ...].
    The last is the flats on request not on Booli whose broker page now says
    "såld" more often than the saved copy did.
    """
    kanda = pages(slugs)
    har = document_set.present(list(slugs))
    nedladdat, okontrollerbara, fel, salda = {}, [], [], []
    forst = True
    # {slug: types the vault turned out to hold}, accumulated rather than
    # stamped as we go. A property can have two saved vaults -- two agencies,
    # or one listing fetched twice -- and stamping inside the row loop would
    # let the second row's findings overwrite the first's rather than join
    # them.
    lasta_valv = {}

    for s in slugs:
        rows = kanda.get(s)
        if not rows:
            fel.append((s, "no saved broker page in raw/"))
            print("  %-26s no saved broker page in raw/ - skipped" % s)
            continue
        for row in rows:
            if dry_run:
                print("  %-26s %s  (%s, %s)" % (s, row["url"], row["fil"], row["kalla"]))
                continue
            if not forst:
                time.sleep(booli.PAUSE)
            forst = False
            rb = _fetch(row["url"], minsta=MIN_BYTES)
            if rb is None:
                fel.append((s, "the page could not be fetched (%s)" % row["url"]))
                print("  %-26s FAILED - the page in raw/ is left untouched" % s)
                continue
            html = source_manifest.decode(rb)
            u = canonical(html)
            if u and _comparable(u) != _comparable(row["url"]):
                # The listing has moved, been withdrawn, or replaced by an interstitial.
                # None of that can be interpreted automatically, and the saved page is the
                # only thing we have left of it -- so we leave it alone.
                fel.append((s, "the answer is a different page (%s)" % u))
                print("  %-26s FAILED - the answer is a different page (%s), raw/ untouched"
                      % (s, u))
                continue
            if s in OFF_BOOLI:
                with open(os.path.join(RAW, row["fil"]), "rb") as f:
                    if requested.sold_news(source_manifest.decode(f.read()), html):
                        salda.append(s)
                        print("  %-26s the page says 'såld' more often than before" % s)
            with open(os.path.join(RAW, row["fil"]), "wb") as f:
                f.write(rb)

            funna = links(html, row["url"])
            if not funna:
                # Deliberately NOT stamped in the vault ledger. No links in
                # delivered HTML is not evidence of no documents -- it is
                # evidence that this page keeps its vault somewhere a fetcher
                # cannot reach, and stamping it would turn "we could not look"
                # into "we looked and there was nothing". That is exactly the
                # silent gap document_watch.py exists to keep open until
                # someone closes it in a browser.
                okontrollerbara.append((s, row["url"]))
                print("  %-26s no document links in HTML - uncheckable without a browser" % s)
                continue

            # The vault was read. Recorded whatever comes of it, including when
            # every document found is one we already hold: the ledger records
            # that somebody looked on this date, which is a different question
            # from whether the look produced a file.
            lasta_valv.setdefault(s, set()).update(funna)

            saknade = [t for t in sorted(funna) if t not in har[s]]
            if not saknade:
                print("  %-26s %d documents, none new" % (s, len(funna)))
                continue
            if list_only:
                print("  %-26s NYTT: %s" % (s, document_set.describe(saknade)))
                for t in saknade:
                    print("       %-20s %s" % (t, funna[t]))
                nedladdat.setdefault(s, []).extend(saknade)
                continue

            klara = []
            for t in saknade:
                mal = os.path.join(DOCS, "%s_%s%s.pdf" % (s, t, _ar_av(funna[t], t)))
                if os.path.exists(mal):
                    # The type is missing from docs/ but the name is taken: the same type sits
                    # under a different filename than the one we would have chosen. Overwriting
                    # would throw away a document in order to guess a name.
                    print("       %s already exists as %s - skipped"
                          % (t, os.path.basename(mal)))
                    continue
                time.sleep(booli.PAUSE)
                if _spara(funna[t], mal, row["url"]):
                    _txt(mal)
                    klara.append(t)
                    har[s].append(t)   # two vaults for one property must not fetch twice
                    print("       fetched %s" % os.path.basename(mal))
            if klara:
                nedladdat.setdefault(s, []).extend(klara)

    for s, funna in lasta_valv.items():
        document_watch.record(s, vault.FETCHER, sorted(funna))
    return nedladdat, okontrollerbara, fel, salda


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    named = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry_run = "--torrkor" in sys.argv
    list_only = "--bara-lista" in sys.argv
    # Active objects only, also when named. An object that has fallen out of the
    # list keeps its evidence, but it is out of the analysis: its advert is usually
    # gone, the document vault closed once the sale completes, and nothing it could
    # still publish would reach the report.
    # And only those with a viewing in the period (visning.py): the document
    # round is part of the analysis, and the analysis covers that set.
    import visning
    known = [o["slug"] for o in visning.selection(ACTIVE)]
    slugs = named or known
    for s in slugs:
        if s not in known:
            print("%s: %s" % ("Departed from the list or no viewing in the period, not fetched"
                              if s in {o["slug"] for o in ALL} else "Unknown object", s))
    slugs = [s for s in slugs if s in known]
    print("%s %d broker pages (%s)\n"
          % ("Dry run over" if dry_run else "Re-fetching", len(slugs),
             datetime.date.today().isoformat()))
    _pages = pages(slugs)
    new_docs, uncheckable, failed, sold_signs = sweep(slugs, dry_run, list_only)
    if dry_run:
        sys.exit(0)
    print()
    if new_docs:
        print("%d objects have gained new documents:" % len(new_docs))
        for s in sorted(new_docs):
            print("  %-26s %s" % (s, document_set.describe(new_docs[s])))
        print("\nRead them and enter the conclusions in facts.py - risks,"
              " association prose and DOCUMENT_COVERAGE. build_report.py"
              " refuses to build until the transcription has caught up.")
    else:
        print("No new documents at the brokers.")
    if uncheckable:
        print('\n%d pages build their document list with JavaScript or put it'
              % len(uncheckable))
        print("the agency own document server, and cannot be checked from here. Open")
        print("them in Claude-in-Chrome to see whether anything has arrived:")
        # What to look FOR, and not only where to look. A bare list of
        # addresses leaves the reader to work out which documents are still
        # outstanding on each one, and that is precisely the step that gets
        # skipped when the round is done in a hurry.
        wanted = document_watch.missing(slugs)
        for s, u in sorted(uncheckable):
            print("  %-26s %s" % (s, u))
            if s in wanted:
                print("  %-26s   saknar: %s" % ("", document_set.describe(wanted[s])))
        print("\nWhen the round is done, record it so the guard can clear:")
        print("  python document_watch.py --chrome %s"
              % " ".join(sorted({s for s, _ in uncheckable})))
        print("  ... adding --fynd <typ> ... for whichever object turned out to have one.")
    if failed:
        print('\n%d pages could not be read:' % len(failed))
        for s, reason in failed:
            print("  %-26s %s" % (s, reason))
    # A flat on request known only from its agency leaves the run when it is
    # sold, and nothing else will say that it has been: Booli never had it.
    # Either sign is a question for the client, never a removal.
    _gone = sorted({s for s, _ in failed if s in OFF_BOOLI} | set(sold_signs))
    if _gone:
        print("\nSTOPP: %d flats on request are not on Booli, and their broker page could"
              " not be read or now says 'såld':" % len(_gone))
        for s in _gone:
            print("  %s" % s)
        print("Ask the client whether it is sold. If it is, or if the request is withdrawn,"
              " delete its row in facts.PA_BEGARAN and give it active=False and"
              " left_list_on=<today>.")
