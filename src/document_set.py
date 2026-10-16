# -*- coding: utf-8 -*-
"""Which association documents are in docs/ per object, and what has arrived?

Annual accounts, energy certificates and articles of association rarely arrive
with the listing. They are put up afterwards, sometimes several days into the
bidding, and until then the assessment of the association rests on the broker's
summary. When the accounts finally arrive it is the single largest change that
can happen to the evidence for a flat -- in a flat you own the surfaces inwards,
so the roof, the risers, the facade and the debt all sit in the association, and
those are the figures the document carries. It is also the change neither
fingerprint in build_report.py could see:

    transcript  hashes our own transcription in facts.py, and a document nobody
                has read yet has left no trace there.
    source      hashes the Booli advert's own fields, and Booli does not report
                the broker's document vault.

So a set of accounts could be downloaded, dropped in docs/ and left lying there
while the report went on printing "Saknas - ingen arsredovisning publicerad"
about the same association, and the method box went on saying "oförändrad".
This module closes that case.

It asks only what is in docs/. The case "published at the broker but not
downloaded" sits one step closer to the source and is answered by
broker_documents.py, which re-fetches the broker pages and downloads what is
missing. The two belong together but must not be merged: this module is offline
and true of the directory, the other touches the network and is true of the
source only as far as a fetcher without a browser can see.

The "nya dokument" status stays run after run until the transcription changes. A
document that was read and turned out to warrant no change -- articles of
association that say what articles usually say -- is acknowledged by hand
instead. Without that way out the flag could stay on forever, and that is the
same mistake that once killed fp_metod: a flag that is always on says no more
than no flag at all.

Run directly:

    python document_set.py                            what each object has, and what is new
    python document_set.py --kvittera tulegatan25     read, warranted no change - stop flagging

A newly arrived document stops the build until one of those two has happened.
See prebuild_check.py for why a warning would not be enough.

The mechanism lives in common/documents.py and is shared with hus-2026. What
stays here is this repository's own: the three lookup tables, without_extract(),
and the Swedish sentence the report prints for a contradiction.
"""
import os, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import source_manifest
import fingerprints
from common import documents


def _typ_av(name):
    """source_manifest.type_of with the argument common/documents.py passes."""
    return source_manifest.type_of(name)

DOCS = os.path.join(HERE, "docs")
TEXT = os.path.join(HERE, "text")

# The document type's name in plain text. The keys are source_manifest.TYPES',
# which are written without diacritics so they can be matched against filenames
# and link text; these are the same thing spelled for a reader. A missing type
# falls back to the key as-is -- a new type in source_manifest.TYPES should give
# an awkward label, not a KeyError in the middle of a build.
#
# Swedish, because the report prints these.
TYPE_NAMES = {
    "arsredovisning":     "årsredovisning",
    "energideklaration":  "energideklaration",
    "stadgar":            "stadgar",
    "matbevis":           "mätbevis",
    "underhallsplan":     "underhållsplan",
    "objektsbeskrivning": "objektsbeskrivning",
    "fragelista":         "frågelista",
    "besiktning":         "besiktningsprotokoll",
    "ekonomiskplan":      "ekonomisk plan",
    "kostnadskalkyl":     "kostnadskalkyl",
}

# Kolumn i DOKUMENTLAGE per dokumenttyp, for motsagelser(). Bara de tva typer
# the table has its own column for appear here: newly arrived articles of
# association cannot contradict a table whose third column is a free sentence
# about association information in general.
COLUMN = {"arsredovisning": 0, "energideklaration": 1}

# What a denial looks like in that table. The comparison is normalised and made
# against the start of the string, so that "Saknas - ingen arsredovisning
# publicerad", "Ej
# publik (kraver inloggning)" och "Nej" raknas. Skiljetecken faller bort i _norm,
# which keeps only alphanumeric characters.
DENIALS = ("saknas", "nej", "ejpublik", "ejredovisad", "ingen", "inte", "okand")


def present(slugar):
    """{slug: sorted list of document types present in docs/}."""
    return documents.present_types(DOCS, slugar, source_manifest._object_of, _typ_av)


def without_extract(slugar):
    """{slug: [type, ...]} for PDFs in docs/ that have no extract in text/.

    A weaker signal than newly_added() and therefore only a remark in the
    output: many of the documents have been read in full without any extract
    being saved, and seven of the annual accounts are scanned images with no
    text layer, where an extract cannot be made mechanically. It is worth
    printing all the same, since a document with neither an extract nor a trace
    in the transcription is the likeliest place for an unread document to lie.
    """
    kanda = set(slugar)
    har = {}
    for p in glob.glob(os.path.join(TEXT, "*.txt")):
        fil = os.path.basename(p)
        s = source_manifest._object_of(fil, kanda)
        t = source_manifest.type_of(fil.split("_", 1)[1] if "_" in fil else fil)
        if s and t:
            har.setdefault(s, set()).add(t)
    ut = {}
    for s, typer in present(slugar).items():
        saknas = [t for t in typer if t not in har.get(s, ())]
        if saknas:
            ut[s] = saknas
    return ut


newly_added = documents.newly_added


def describe(typer):
    """['arsredovisning', 'stadgar'] -> 'årsredovisning och stadgar'."""
    return documents.describe(typer, TYPE_NAMES, " och ")


# The sentence belongs here and not in common/: it reaches the reader, and the
# two reports must be free to word the same fact differently without one
# silently changing the other.
CONTRADICTION_SENTENCE = "%s: %s finns i docs/ men täckningstabellen säger \"%s\""


def contradictions(dok, location, name):
    """Does the coverage table say a document is missing that is in docs/?"""
    return documents.contradictions(dok, location, TYPE_NAMES, COLUMN, DENIALS,
                                    source_manifest._norm, CONTRADICTION_SENTENCE, name)


def acknowledge(slugar):
    """Move the baseline forward without touching the transcription.

    Returns {slug: the types that were pending}.
    """
    c = fingerprints.read()
    ut = documents.acknowledge(c, present(list(c)), slugar)
    fingerprints.write(c)
    return ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    from facts import ACTIVE, DOCUMENT_COVERAGE
    if "--kvittera" in sys.argv:
        _s = [a for a in sys.argv[sys.argv.index("--kvittera") + 1:]
              if not a.startswith("--")]
        _ut = acknowledge(_s)
        for _o in _s:
            if _o not in _ut:
                print("  Unknown object (or not in the cache yet): %s" % _o)
            else:
                print("  %-26s acknowledged%s"
                      % (_o, " — " + describe(_ut[_o]) if _ut[_o] else ", nothing new to acknowledge"))
        sys.exit(0)
    # The flats with a viewing in the period only: a departed object's documents
    # are kept in docs/, but nobody is asked to read anything new into it, and
    # one without a viewing in the period is outside this analysis.
    import visning
    _slugar = [o["slug"] for o in visning.selection(ACTIVE)]
    dok = present(_slugar)
    gammal = fingerprints.read()
    for s in sorted(dok):
        fore = (gammal.get(s) or {}).get("dokument")
        ny = newly_added(fore, dok[s])
        print("  %-26s %-52s %s"
              % (s, describe(dok[s]) or "—", "NYTT: " + describe(ny) if ny else ""))
    _name = {o["slug"]: o["name"].split(",")[0] for o in ACTIVE}
    for f in contradictions(dok, DOCUMENT_COVERAGE, _name):
        print("\n  CONTRADICTION  %s" % f)
    _utan = without_extract(_slugar)
    if _utan:
        print("\n  %d objekt har dokument i docs/ utan utdrag i text/:" % len(_utan))
        for s in sorted(_utan):
            print("    %-26s %s" % (s, describe(_utan[s])))
