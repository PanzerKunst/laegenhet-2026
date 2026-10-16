# -*- coding: utf-8 -*-
"""Properties analysed on request: in the run whether or not they have a viewing.

Since 2026-10-16 a run covers two kinds of property (uppdragsgivarens beslut,
the same day in both analyses): those in the saved list that the start date
selects (viewing.py), and those the client has asked for by name. The second
kind exists for two cases the start rule cannot see:

    shown         a property in the saved list whose first viewing lies before
                  the start, which the client wants written up all the same.
                  Hammerstavagen 138 in the house analysis was asked for when
                  the runs still covered a period, and got a Markdown file of
                  its own outside the report.
    not on Booli  a property the client has found before Booli has -- an
                  agency page and nothing else. There is no card to save in
                  the list and no Booli page to read a viewing off. A house at
                  Fastighetsbyran was analysed that way on 2026-10-15, by hand
                  and leaving no trace in the code.

The rules that are the same in both analyses are set down here:

    kept        A request stands until the client withdraws it or the
                property is sold. It is a register in facts.py and not an
                argument to the run: the start changes every week, and a
                request that had to be repeated every week would be lost the
                second week.
    selection   A requested property is in the run whatever the start says,
                and the start is still what selects everything else.
    the list    A requested property need not stand in the saved list. Every
                other analysed property still must, and the list check still
                stops on it.
    filters     The repository's own selection rules stay its own. The flats
                skip the association-grade filter for a requested flat -- the
                point of asking is to see it, and an association nobody has
                read yet is the usual state of a property Booli has not
                listed -- while the houses keep the leasehold rule, which is
                the brief's own requirement and not a filter on interest.
    marked      The report says that a property is there on request, and that
                it is not on Booli when it is not. It does not say since when:
                the report has no history.
    sold        A property not on Booli has no Booli page to say it has sold.
                Its agency page is the only source, and agency pages look
                different at every agency -- so there is no parser here, only
                a sign that something moved. See sold_news().

The registers themselves, and what a repository needs to fetch, read and
print a property that is not on Booli, are each repository's own.
"""
import re


def selection(items, selected, requested, key=lambda item: item):
    """`items` in their own order, restricted to those in this run.

    `selected(item)` is the repository's own answer to whether the start
    selects the item; `requested` is its register, and `key` what an item is
    looked up in it by -- the houses pass keys, the flats their dicts. A
    requested item is in the run without being asked about the start.
    """
    return [i for i in items if key(i) in requested or selected(i)]


# Swedish for "sold", as an agency page puts it on a listing that has closed:
# "Såld", "SÅLD", "Bostaden är såld", "Objektet är sålt". Whole words only, so
# that "Sålda bostäder" in a site's menu does not count.
_SOLD = re.compile(r"\b(?:såld|sålt)\b", re.I)
_TAG = re.compile(r"<[^>]+>")


def sold_marks(html):
    """How many times the page says "såld" or "sålt" as a word of its own.

    Counted over the page's text and the data in its scripts alike: many
    agency pages build the listing with JavaScript, and their status then
    exists only in the data. That also counts the site's boilerplate ("vi har
    sålt 300 bostäder"), which is why the count is only ever compared with
    the same page's earlier count and never read on its own.
    """
    return len(_SOLD.findall(_TAG.sub(" ", html or "")))


def sold_news(before_html, after_html):
    """True when the fresh agency page says "sold" more often than the saved one.

    A sign and not a finding: an agency that adds a sold-properties banner
    looks the same. What follows is a question to the client and not an
    action -- a property on request leaves the run when the client says so
    or when it is sold, and only the client can tell the two apart from a
    banner.
    """
    return sold_marks(after_html) > sold_marks(before_html)
