# -*- coding: utf-8 -*-
"""The object list lives on Booli, not in the repository. Does it still agree?

The list of objects used to live in Task.md, written by hand. It now lives in
a shared list on Booli, which is better on the source side -- it changes where
the decisions are made, by both parties, without anyone editing a file -- but
it leaves a hole in the build: nothing in the repository knows what the list
contains any more. The fact base is kept in step with it by hand, and if that
is missed once the report carries on analysing stale objects and says nothing.

The list page cannot be fetched like the others. It needs a login and builds
its rows with JavaScript, so a fetcher without a browser gets a page with no
properties on it -- which is worse than an error, because it looks like an
empty list. What can be saved is therefore not the source's own bytes but what
a browser displayed. lista.json (in the flats, lista_<lista>.json: they have
two saved lists since 2026-10-23) is not fetched but **transcribed**: a dated
transcription of what the list showed when it was read in Claude-in-Chrome, on
the same side of the wall as the fact base.

A transcription nobody checks is no improvement on a list in Task.md, so the
transcription is checked as hard as the report is. This module holds the two
checks that are the same in both repositories:

    self-consistency  the list page prints "33 bostäder" in its heading, and
                      `antal` in the transcription is that number -- not the
                      length of the rows. The reading is done in batches, and
                      a batch that was cut short looks exactly like a finished
                      list. It is the only failure in the chain that would
                      otherwise be indistinguishable from a correct answer,
                      which is why it is asked before anything else: every
                      other answer is worthless if the rows ran out before the
                      list did.
    staleness         how long ago the transcription was read. A warning, not
                      a stop: not knowing whether the list has moved is a
                      different thing from knowing that it has.

What is NOT here is the comparison between the list and the fact base. Both
repositories do it, and they do it over genuinely different shapes -- one
resolves a row to a key through a separate URL table and keeps departures in
their own dict, the other reads an `aktiv` flag off the object itself. Sharing
that would mean six injected callbacks around twenty-five lines of logic, and
the result would be harder to follow than the two local versions. The severity
rule behind it is shared by being written down rather than by being executed:
an object in the list that is not analysed, or analysed after being removed,
is a **stop**, because the list defines the assignment and a gap there is a
gap in the assignment rather than in the evidence.

Rows are tied to objects by Booli id and never by street address -- see
common.text.booli_id for why.
"""
import re
import json
import datetime


def read(path):
    """The transcription as a dict. A missing file is an error worth seeing."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def read_date(transcript):
    """The day the list was read, as a date."""
    return datetime.date.fromisoformat(transcript["last"])


def self_check(transcript, sentence):
    """Does the transcription agree with itself? Returns a list of stops.

    `sentence` takes (stated count, transcribed rows).
    """
    stated = transcript.get("antal")
    rows = len(transcript["bostader"])
    if stated is not None and stated != rows:
        return [sentence % (stated, rows)]
    return []


def staleness(transcript, build_date, warn_days, sentence):
    """Has the transcription got old? Returns a list of warnings.

    `sentence` takes (age in days, the read date as written).
    """
    age = (build_date - read_date(transcript)).days
    if age >= warn_days:
        return [sentence % (age, transcript["last"])]
    return []


# The card's own count of how long the advert has been up: "4 dagar på Booli",
# "En månad på Booli", "2 månader på Booli, snart till salu". Since 2026-11-10
# the card drops "på Booli" and says "4 dagar", "En månad", "Igår"; both forms
# are read, since a transcript is copied as the card shows it. Months and years
# are counted at their shortest, so that "En månad" is 30 days -- and is in,
# since the card says "En månad" only once the days have run out.
_UNITS = {"dag": 1, "dagar": 1, "vecka": 7, "veckor": 7, "månad": 30, "månader": 30,
          "år": 365}
_WORDS = {"en": 1, "ett": 1}
_AGE = re.compile(r"^\s*(\d+|en|ett)\s+(dagar|dag|veckor|vecka|månader|månad|år)"
                  r"(\s+på booli|\s*,|\s*$)", re.I)


def days_on_booli(stage):
    """Days the advert has been on Booli by the card's stage, or None when it does not say.

    "Inkommet idag"/"Inkommet igår" (or bare "Idag"/"Igår") read as 0 and 1; a sold or withdrawn card
    ("Slutpris ...", "Borttagen") has no such count.
    """
    s = (stage or "").replace("\u00a0", " ").strip()
    low = s.lower()
    if low.startswith("inkommet idag") or low == "idag":
        return 0
    if low.startswith("inkommet igår") or low == "igår":
        return 1
    m = _AGE.match(s)
    if not m:
        return None
    n = m.group(1).lower()
    return int(_WORDS.get(n, n)) * _UNITS[m.group(2).lower()]


def long_on_booli(transcript, days=30):
    """The rows of the list that have been on Booli `days` or more, longest first.

    The viewing log cannot see a viewing held between two fetches, so a
    property that has been for sale a long time may have been shown already
    without the log knowing (uppdragsgivarens beslut 2026-10-16). The update
    ends by naming these, as candidates to remove from the saved list.
    """
    rows = [(days_on_booli(r.get("skede")), r) for r in transcript["bostader"]]
    rows = [(d, r) for d, r in rows if d is not None and d >= days]
    return [r for d, r in sorted(rows, key=lambda x: -x[0])]
