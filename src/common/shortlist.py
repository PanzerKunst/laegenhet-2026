# -*- coding: utf-8 -*-
"""How much of the ranking does the report actually present?

Both repositories rank every property they have evidence for, and both have
outgrown the report. The ranking is the cheap part -- an object costs a row in
a table and a line in a fact base -- but a section costs three pictures, a
price model, a document review and two pages the reader has to walk past to
reach the next one. Past a certain length the report stops being a decision
document and becomes an archive of everything that was looked at, and the
first fifteen are where the decision is.

So the ranking and the report are separated. RANK_ALL keeps naming every
object in the saved list in order, every fact, fingerprint, comparable and
downloaded document stays exactly where it was, and the guard goes on checking
all of them against the saved list -- nothing here removes data. What is capped
is the presenting: the first LIMIT keys are featured, and the rest are not
printed at all.

Two properties of the rule are worth stating, because both were decided and
neither is obvious:

    the cut is by rank alone   among the objects still in the saved list. One
                               that has fallen out of the list is not in the
                               ranking at all, so it never takes a place from
                               one that can still be bought. Its data is kept
                               -- a sale it closed still counts in the test
                               against final prices -- but it is no longer
                               ranked, reported or re-analysed. Until
                               2026-10-01 the departed kept their places and
                               counted against the limit; with most of them
                               sold, the fifteen places filled up with
                               properties nobody could bid on.
    nothing replaces the tail  the dropped objects get no summary row and no
                               list of names. They are analysed, their data is
                               kept, and the report says so once in the method
                               section rather than carrying a table of things
                               it has decided not to discuss.

Only the split lives here. The report's own sentences do not: they are printed
in Swedish and differ between a house and a flat, so they stay in each repo
next to everything else it prints -- the same division guard.py makes between
which conditions stop a build and what the cover says about them.
"""

# The number of properties the report presents, counted from the top of the
# ranking. Shared and not per-repo: the two reports are read side by side by
# the same people, and "the first fifteen" should mean one thing.
LIMIT = 15


def split(ranking, limit=LIMIT):
    """(featured, dropped) -- the ranking cut in two at `limit`.

    Takes the ranking as a plain list of keys, and not the fact base, because
    the two repositories keep it in different modules (facts.py in the house
    report, build_report.py in the flat one). A shorter ranking than the limit
    is the normal state and not an error: it simply features everything, and
    `dropped` is empty.
    """
    if limit < 1:
        raise ValueError("the report must feature at least one object: %r" % (limit,))
    keys = list(ranking)
    return keys[:limit], keys[limit:]


def within(keys, featured):
    """`keys` in their own order, restricted to the featured ones.

    For the subsets the report already derives from the ranking -- what can
    still be bought, what has a coverage row -- so that the cut is applied in
    one place and each of them does not repeat the slicing.
    """
    present = set(featured)
    return [k for k in keys if k in present]
