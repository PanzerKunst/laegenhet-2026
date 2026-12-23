# -*- coding: utf-8 -*-
"""Where did each document in docs/ come from?

The report rests on annual accounts, energy certificates and articles of
association sitting as PDFs in docs/. Nowhere did it say where they had been
fetched from. That makes them impossible to fetch again and -- worse --
impossible to check: a set of accounts for the wrong year or the wrong
association looks exactly like a correct one in the filesystem.

The addresses can be partly reconstructed. The broker pages in raw/ carry their
own document links with link text ("Arsredovisning 2024", "Stadgar"), and the
link text says which kind of document the address leads to. This module reads
them out and pairs them with the files in docs/ by object and document type.

It does not get all the way. Only four of seventeen objects have a saved broker
page that contains document links at all; for the rest there is no address to
reconstruct, and url: null is written. That is meant to show. A gap that is
written out can be filled; a gap that is not reported looks like coverage.

The addresses are perishable besides: the brokers' document vaults
(ae.maklarobjekt.se and the like) sit behind opaque keys tied to a live
listing, and close when the sale completes. Seven of seventeen objects are
already sold. The manifest is therefore first of all a record of what we hold
and where it came from -- not a promise that it can be fetched again.

Handwritten addresses are never overwritten by a machine guess.

The PDFs are not in git but the manifest is, so on a fresh clone every document
is missing from docs/. Their entries are kept as they stand: until 2026-12-23 a
run there emptied the tracked manifest.

Run directly:

    python source_manifest.py                     rebuild the manifest, show coverage
    python source_manifest.py --gaps            list only what lacks an address
    python source_manifest.py --set <file> <url> write an address by hand

The harvesting, the manifest IO and the collision rule live in
common/sources.py and are shared with hus-2026. What stays here is this
repository's own: the type table, the filename parsing, the base-url rule, and
the test for what counts as handwritten.
"""
import os, sys, glob, io, json, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common.text import normalise, decode_html, document_type, canonical_url
from common import sources


def _handwritten(post):
    """Equality rather than prefix.

    The entries here only ever say "hand". hus-2026 tests a prefix, because its
    entries can carry where the hand got the address -- which is why the test is
    injected into common/sources.py rather than shared.
    """
    return post.get("kalla") == "hand"


# The sentence belongs here and not in common/: it reaches the reader.
COLLISION_SENTENCE = ("samma adress som %s — källan skiljer dem inte åt, välj för hand")


DOCS = os.path.join(HERE, "docs")
RAW = os.path.join(HERE, "raw")
MANIFEST = os.path.join(DOCS, "kallor.json")

# Regexen bor i common/sources.py; namnen star kvar eftersom
# broker_documents.py reaches them through this module.
_A = sources.LINK
_TAG = sources.TAG

# Document type <-> the words the source itself uses in its link text. The key
# is the word we put in the filename, so the same table reads both directions.
# The values are Swedish because they are matched against Swedish link text.
TYPES = {
    "arsredovisning":     ("arsredovisning", "arsredovisningen"),
    "energideklaration":  ("energideklaration", "energi", "energirapport"),
    "stadgar":            ("stadgar", "foreningensstadgar"),
    "matbevis":           ("matbevis",),
    "underhallsplan":     ("underhallsplan", "underhallsplanen"),
    "objektsbeskrivning": ("objektsbeskrivning", "objektbeskrivning"),
    "fragelista":         ("fragelista", "fragelistan"),
    "besiktning":         ("besiktning", "besiktningsprotokoll"),
    # Two of the associations are too young for a set of accounts and are reported
    # from their economic plan instead. Without this row they end up as "(unknown
    # type)" in the manifest and as an empty document name in the report's source
    # list.
    "ekonomiskplan":      ("ekonomiskplan", "ekonomiskaplan", "ekonomiskplanen"),
    # New production before its economic plan: the cost calculation is the
    # association's first document, and the only one with its figures.
    "kostnadskalkyl":     ("kostnadskalkyl", "kostnadskalkylen"),
}


# These moved to common/text.py, which both repositories mirror. The old names
# stay as aliases because dokument.py and handlingar.py reach them through this
# module, and the question they answer -- what does this label mean -- is still
# this module's.
_norm = normalise
decode = decode_html
canonical = canonical_url


def _read_page(path):
    return decode(io.open(path, "rb").read())


def type_of(text):
    """Which document type a link label or filename names. TYPER is ours."""
    return document_type(text, TYPES)


def _slugs():
    from facts import ALL as OBJECTS
    return {o["slug"] for o in OBJECTS}


def _object_of(filename, slugs):
    """The slug out of a filename -- the same prefix in docs/ as in raw/."""
    p = filename.split("_")[0].rsplit(".", 1)[0]
    return p if p in slugs else None

def _base_url(html, slug):
    """The address a page's relative links should resolve against.

    url_agency comes before the page's own canonical tag for the reason that
    holds throughout this module: it was written down by hand by whoever
    collected the evidence, and a handwritten address is never overwritten by a
    machine guess. To urljoin the difference rarely matters -- both carry the
    same host name -- but when they diverge it is the handwritten one that has
    been checked.
    """
    from facts import ALL as OBJECTS
    byra = {o["slug"]: o.get("url_agency") for o in OBJECTS}
    return byra.get(slug) or canonical(html)


def harvest(slugs):
    """{(slug, type): [url, ...]} out of the saved broker pages.

    The addresses are made absolute against the page's own -- see
    common/sources.py for why a relative address in the manifest is worse than
    none at all.
    """
    return sources.harvest(RAW, slugs, _object_of, type_of, _read_page, _base_url)


def read_manifest():
    return sources.read_manifest(MANIFEST)


def build():
    """Manifestet, med handskrivna adresser bevarade. Returnerar (manifest, luckor)."""
    slugs = _slugs()
    harvested = harvest(slugs)
    gammalt = read_manifest()
    ut, gaps = {}, []
    for p in sorted(glob.glob(os.path.join(DOCS, "*.pdf"))):
        fil = os.path.basename(p)
        objects = _object_of(fil, slugs)
        rest = fil.split("_", 1)[1] if "_" in fil else fil
        typ = type_of(rest)
        g = gammalt.get(fil, {})
        # Bara en handskriven adress bars over. Ovriga harleds ur en sparad
        # page and must be derived again every time, otherwise the manifest stands
        # there asserting an address the source has stopped giving.
        _hand = g.get("kalla") == "hand"
        post = {
            "objekt": objects,
            "typ": typ,
            "url": g.get("url") if _hand else None,
            "kalla": g.get("kalla") if _hand else None,
            "hamtad": g.get("hamtad") or datetime.date.fromtimestamp(
                os.path.getmtime(p)).isoformat(),
        }
        # En handskriven adress skrivs aldrig over av en maskinell gissning.
        if not post["url"] and objects and typ:
            row = harvested.get((objects, typ))
            if row and len(row["urler"]) == 1:
                post["url"] = row["urler"][0]
                post["kalla"] = "skördad ur %s" % row["sida"]
            elif row:
                # Several candidates and nothing in the evidence to tell them apart. Picking
                # one at random would assert something we do not know.
                post["kalla"] = "%d kandidater i %s — välj för hand" % (
                    len(row["urler"]), row["sida"])
        ut[fil] = post

    # Giving two different documents the same address would assert that they are
    # the same document, which we do not know -- see common/sources.py.
    sources.resolve_collisions(ut, _handwritten, COLLISION_SENTENCE)

    # Documents not on disk keep their entries. Added only now: a renamed file's
    # old entry carries the same address as the new one, and the collision rule
    # would strip both.
    ut = {**gammalt, **ut}

    gaps = [f for f in sorted(ut) if not ut[f]["url"]]
    return ut, gaps


def write(m):
    sources.write_manifest(MANIFEST, m)


def set_by_hand(fil, url):
    """Write an address by hand. False if the file is not in docs/."""
    return sources.set_by_hand(DOCS, MANIFEST, fil, url, lambda: build()[0])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 3 and sys.argv[1] == "--set":
        if set_by_hand(sys.argv[2], sys.argv[3]):
            print("Wrote an address for %s" % sys.argv[2])
        else:
            print("No such file in docs/: %s" % sys.argv[2])
        sys.exit(0)
    m, gaps = build()
    if "--gaps" in sys.argv:
        print("%d av %d dokument saknar nedtecknad adress:\n" % (len(gaps), len(m)))
        for f in gaps:
            print("  %-52s %s" % (f, m[f].get("kalla") or ""))
        sys.exit(0)
    write(m)
    har = len(m) - len(gaps)
    print("docs/kallor.json: %d dokument, %d med adress, %d utan\n" % (len(m), har, len(gaps)))
    for fil, p in sorted(m.items()):
        print("  %-52s %-18s %s" % (fil, p["typ"] or "(unknown type)",
                                    p["url"] or "— " + (p.get("kalla") or "no address")))
