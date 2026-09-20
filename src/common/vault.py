# -*- coding: utf-8 -*-
"""Has anyone looked at the broker's document vault since the listing moved?

documents.py asks what is in docs/. broker_documents.py asks what the broker
has, as far as a fetcher without a browser can see. Neither asks the question
that actually goes wrong:

    the coverage table says "Saknas", and nobody has been back to look.

That gap is the one the other checks cannot close, and it is closed by keeping
a ledger rather than by fetching anything. The reason is the shape of the
coverage table. It is handwritten, it is what the report prints, and its
claims are about the SOURCE and not about the directory -- "Saknas" asserts
that the broker has not published a survey, not merely that we have no file.
documents.contradictions() already checks that table against docs/, which is
the offline direction. This is the same claim checked in the other direction,
and it is the direction where being wrong is expensive: a report that prints
"Inget dokumentunderlag alls" about a property whose survey went up last week
is not stale, it is false, and it is false in a known direction -- the renovation
items on that property are still guessed from build year when there is a
measured answer sitting on the broker's page.

The reason it needs a ledger at all is that roughly three quarters of the
broker pages build their document list in JavaScript. For those, a fetch can
establish nothing: no links in delivered HTML is not evidence of no documents.
broker_documents.py has always been honest about this and prints them as
*uncheckable* -- but printing was all it did, and a line of terminal output
nobody is obliged to act on is how Victor Balcks vag 130 sat at "Saknas" for a
week after its survey was published. So the fact that a vault was looked at,
and how, becomes something written down and checked, rather than something
that happened in someone's terminal and left no trace.

WHEN A CHECK FALLS DUE

Not on a clock. A vault check that expires after N days fires because time
passed, which is a statement that we do not know rather than that something is
wrong -- and by the rule the guard is built on, not knowing is a warning. It
would also nag on builds where nothing moved, and a guard that nags is a guard
people switch off.

It falls due when the SOURCE has moved since the last look: the listing page
was re-fetched more recently than the vault was checked. That makes the stop a
demonstrable gap in the chain of checking and not a guess about the world --
the listing was re-read on the 20th, the vault last on the 17th, and the table
still denies three documents. It also gives the rule the cadence the work
actually has. Refreshing the listings is what "update the analysis" does, so
each update round puts every affected object's vault check in question exactly
once, and a plain rebuild that fetched nothing stays silent.

It re-arms on every refresh for a property the broker never documents, and
that is intended rather than tolerated. Checking is the whole job; an object
whose vault has been empty on six consecutive rounds is not thereby exempt
from a seventh look, because the seventh is the one where the survey appears.
That is what separates this from fp_metod, the fingerprint over the method
that was removed for flagging everything forever: this clears on every check
and re-arms only when the source itself moved.

A MISSING STAMP IS NOT A MISSING BASELINE

documents.newly_added() returns nothing when an object has no baseline, on the
principle that absence of information is not information. The opposite holds
here, and the difference is worth being explicit about because the two modules
sit next to each other. There, no baseline means we cannot tell whether a
document is new. Here, no stamp means precisely that nobody has ever looked --
which is not an absence of information, it is the finding. So the first run
after this module is introduced flags every object whose table denies a
watched document, and that burst is not a false alarm: those vaults really
have never been verified, and that is the complaint this exists to answer.

No reader-facing string lives here. Every Swedish sentence and every document
name is supplied by the calling repository, as in documents.py, because the
two reports are free to word the same fact differently and a shared string
would let one report's wording silently change the other's.
"""
import os
import json

# How a stamp was earned. The distinction is kept because the two are not
# equally strong and the ledger should not pretend otherwise: FETCHER means a
# fetch found this page's document links and compared them against docs/,
# BROWSER means a person or Claude-in-Chrome opened the vault and read it.
# Only a page that actually yielded links may be stamped FETCHER -- see
# broker_documents.py, where "no links in delivered HTML" is deliberately not
# a check.
FETCHER = "hamtare"
BROWSER = "chrome"


def read(path):
    """The ledger as a dict. A missing or corrupt file reads as empty.

    Corrupt reads as empty rather than raising for the same reason the
    fingerprint cache does: the outcome is that every vault counts as never
    checked, which is more work than necessary but never a false clearance.
    """
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (ValueError, OSError):
            return {}
    return {}


def write(path, ledger):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ledger, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def declared_missing(keys, coverage, present, watched, column, denials, normalise):
    """{key: [type, ...]} -- watched documents this object is known to lack.

    Three conditions, and each closes the others' failure mode:

        the type is WATCHED         the calling repository's list of documents
                                    a broker could actually publish. Without it
                                    the rule would chase radon measurements,
                                    which are absent because nobody has measured
                                    and not because the broker is withholding a
                                    file -- a check that can never succeed.
        the TABLE denies it         the coverage table is what the report
                                    prints, so its denial is the claim being
                                    verified. Reading the directory alone would
                                    over-flag: a table may legitimately state a
                                    radon figure or a build year that came out
                                    of the listing text with no file of its own,
                                    which documents.contradictions() notes is
                                    common and correct.
        docs/ does NOT hold it      the table is handwritten and its denial is
                                    matched by string prefix, so it can be
                                    stale or worded past the match. The
                                    directory cannot be.

    A watched type with no column in the table is skipped rather than assumed
    absent. The table says nothing about it, and inventing a denial it does not
    contain would put the rule on exactly the footing it exists to remove.
    """
    out = {}
    for key in keys:
        row = coverage.get(key)
        if not row:
            continue
        held = set(present.get(key) or ())
        absent = [t for t in watched
                  if column.get(t) is not None
                  and column[t] < len(row)
                  and normalise(row[column[t]]).startswith(denials)
                  and t not in held]
        if absent:
            out[key] = absent
    return out


def stamp(ledger, key, day, how, found=None):
    """Record that this object's vault was read. Mutates `ledger` in place.

    `found` is the document types the vault turned out to hold, and is stored
    for the reader rather than for the machine -- a stamp saying the broker
    published nothing at all is worth telling apart from one saying he
    published four documents we already had, when the same object comes round
    again next week.
    """
    ledger[key] = {"dag": day, "satt": how, "fynd": sorted(found or ())}


def overdue(missing, ledger, source_dates):
    """Which vaults need a fresh look. {key: (types, stamp or None)}.

    `source_dates` is {key: ISO date the listing page was last fetched}. An
    object whose date is unknown is treated as due: a listing we cannot date is
    one we cannot show was read before the last look, and the safe direction
    for an evidence check is to ask again.

    Dates are compared as ISO strings. They sort as dates, and keeping them as
    written means the sentence the guard prints quotes the ledger rather than a
    round-trip through a date object.
    """
    out = {}
    for key in sorted(missing):
        last = ledger.get(key)
        moved = source_dates.get(key)
        if last is None or moved is None or last.get("dag", "") < moved:
            out[key] = (missing[key], last)
    return out
