# -*- coding: utf-8 -*-
"""Which properties are in the saved list on Booli, and does the report agree?

The object list used to live in Task.md, where it was written by hand. It now
lives in a shared list on Booli (LIST_URL), which is an improvement on the
source side -- the list changes where the decisions are made, by both parties,
without anyone editing a file -- but it leaves a hole in the build: nothing in
the repository knows what the list contains any more. facts.ACTIVE decides what
the report prints and is kept in step with the list by hand, through `active`,
`added_on` and `left_list_on`. Miss that by hand step once and the report goes
on building on stale properties and says nothing -- and that by hand step is
the one link in the whole chain with no source to drift from, because the
source sits outside the repository.

The list page cannot be fetched like the listing pages. It requires a login and
builds its list with JavaScript, so a fetcher without a browser gets a page
with no properties on it, which is worse than an error: it looks like an empty
list. What can be saved is therefore not the source's own bytes but what a
browser displayed. lista.json is not fetched but **transcribed**, on the same
side of the wall as facts.py: a dated transcription of what the list showed
when it was read in Claude-in-Chrome.

A transcription nobody checks is no improvement on a list in Task.md, so this
module checks its own transcription as hard as it checks the report:

    the count   the list page's heading prints "33 bostäder", and `antal` in
                the transcription is that number -- not the length of
                `bostader`. The reading is done in batches, and a batch that
                was cut short looks like a finished list: it is the one failure
                in the chain that would otherwise look exactly like a correct
                answer.
    Booli id    each row is tied to an object through `url_booli` and never
                through the address. The address is transcribed by a human in
                two places; the id is the page's own. The list mixes /bostad/
                and /annons/, so it is the number and not the whole address
                that is compared.

The severity choice follows document_set.py and prebuild_check.py: a stop is
when the report would claim something untrue, a warning when it merely risks
being old.

**One list again since 2026-11-16** (uppdragsgivarens beslut). From
2026-10-23 the flats were saved in two lists, "Killer lägenheter" and "Billiga
lägenheter", each with its own run, transcription, start date and report, and
the run's list chosen by `python booli_list.py <lista>` in korning.json. They
are back to one list, with one transcription, lista.json, one start date and
one report. A flat is active while it stands in that list.

**The address is the user's own and not in git** (uppdragsgivarens beslut
2026-12-23). It stood here as a constant until then, so every clone pointed at
one user's list. It is now read from listadress.txt when this module is
imported: without an address every script that needs the list stops at once and
says what to ask for, before it asks for a start date.

Run directly:

    python booli_list.py           the list, row by row, and what differs

The two checks that are identical in both repositories -- transcription
against itself, and staleness -- live in common/saved_list.py. The comparison
against the fact base stays here, because the two repos do it over genuinely
different shapes.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common.text import booli_id
from common import saved_list

# The sentences belong here and not in common/: they reach the reader, printed
# on the cover when a stop is overridden with --override-guard.
TRUNCATED_SENTENCE = ("listan uppger %d bostäder men avskriften av den "
            "har %d rader — läs om listan, avskriften är avbruten")
STALE_SENTENCE = ("listan lästes för %d dagar sedan (%s); sedan dess vet vi "
          "inte om den rört sig")


LIST_URL_FILE = os.path.join(HERE, "listadress.txt")


def _list_url():
    """The address in listadress.txt. Stops and asks for it when none is set."""
    url = ""
    if os.path.exists(LIST_URL_FILE):
        with open(LIST_URL_FILE, encoding="utf-8") as f:
            url = f.read().strip()
    if not url:
        raise SystemExit("Ingen lista är satt. Fråga användaren efter listans adress på booli.se "
                         "och skriv den i src/%s" % os.path.basename(LIST_URL_FILE))
    return url


# The list: a saved list on Booli, or the page of a single flat. Its address is
# owned by this module because it is the reading's address and not a fact about
# any property; the title is what the report's file name and text call the list.
LIST_URL = _list_url()
LIST_TITLE = "lägenheter"
LIST_FILE = os.path.join(HERE, "lista.json")

# When the transcription starts to get old. The listing pages warn at two days,
# but the list moves more slowly than they do -- a property is added or removed
# days apart, not hours. Seven days is where an un-re-read list stops being a
# reasonable
# antagande och borjar bli en gissning.
READ_WARNING_DAYS = 7


def read():
    """The transcription of the saved list as a dict.

    A missing file is worth seeing, not hiding: it is a list never read.
    """
    if not os.path.exists(LIST_FILE):
        raise SystemExit("Listan är aldrig avskriven — läs %s i webbläsaren och "
                         "skriv av den till %s" % (LIST_URL, os.path.basename(LIST_FILE)))
    return saved_list.read(LIST_FILE)


read_date = saved_list.read_date


def by_id(objects):
    """{Booli-id: objekt} ur faktabasens egna adresser."""
    return {booli_id(o.get("url_booli")): o for o in objects if booli_id(o.get("url_booli"))}


# The stage the list page prints on a card whose advert has been taken down
# without a sale. The card stays in the list -- the property is still saved --
# but there is no advert left to bid through.
WITHDRAWN_STAGE = "Borttagen"


def withdrawn(lst, objects):
    """Slugs whose card in the list says the advert is withdrawn.

    The list is the only source that says so. When Booli takes an unsold
    advert down, the /bostad/ address falls back to the residence page, which
    carries the flat's previous sale (Upplandsgatan 62: 2019) and nothing about
    the advert that just vanished -- so the snapshot cannot be refreshed, and a
    snapshot that could would read as a sale at a years-old price.
    """
    ids = by_id(objects)
    return {ids[b["id"]]["slug"] for b in lst["bostader"]
            if b.get("skede") == WITHDRAWN_STAGE and b["id"] in ids}


def deviations(lst, alla, build_date, unanalysed=(), requested=()):
    """Returns (stops, warnings) -- two lists of finished Swedish sentences.

    `lst` is the transcription. `alla` is facts.ALL, that is both active and
    departed: a property that has come back into the list is a different thing
    from one we have never seen, and the two require different action.
    `unanalysed` is facts.NOT_ANALYSED: listed flats that no run has selected
    yet and that carry only a minimal entry (see showings.py). They count as
    present in the fact base -- the list check is about whether we know the
    flat, not whether we have analysed it. `requested` is facts.ON_REQUEST:
    active flats analysed on request, which need not stand in the list at all
    (common/requested.py). Every other active flat still must stand in it.

    Note that the question is whether the object stands as ACTIVE in the fact
    base, not whether it is printed in the report: the report prints only the
    head of the ranking, and the list check covers every property in it. A
    departed property is neither ranked nor printed, so its absence from the
    list is exactly what the fact base says.

    The read date does not need to be passed in and checked: build_report reads
    it from the same transcription (LIST_DATE), so it cannot stand against a
    different date.
    """
    stopp, varning = [], []

    # A transcription of another list -- one of the two used from 2026-10-23
    # to 2026-11-16 -- would analyse that list under this one's title, and
    # every check below would agree with it.
    if lst.get("url") != LIST_URL:
        stopp.append("%s bär adressen %s, men listan ligger på %s — avskriften hör till "
                     "fel lista" % (os.path.basename(LIST_FILE), lst.get("url"), LIST_URL))

    # The transcription against itself first. Every other answer is worthless if
    # the rows ran out before the list did -- see common/saved_list.py.
    stopp.extend(saved_list.self_check(lst, TRUNCATED_SENTENCE))

    objects = by_id(list(alla) + list(unanalysed))
    in_list = set()
    for b in lst["bostader"]:
        o = objects.get(b["id"])
        if o is None:
            stopp.append("%s står i listan men finns inte i faktabasen — "
                         "lägg in booli.se%s i facts.NOT_ANALYSED, eller i facts.ALL "
                         "om startdatumet väljer den"
                         % (b["adress"], b.get("href") or "/bostad/%d" % b["id"]))
            continue
        in_list.add(o["slug"])
        if not o.get("active", True):
            stopp.append("%s står i listan men bär active=False och "
                         "left_list_on=%s — listan och faktabasen säger emot varandra"
                         % (b["adress"], o.get("left_list_on") or "?"))

    for o in unanalysed:
        if o["slug"] not in in_list:
            stopp.append("%s står inte längre i listan — ta bort raden ur "
                         "facts.NOT_ANALYSED; den är aldrig analyserad och har inget "
                         "underlag att bevara" % o["name"])
    for o in alla:
        if o.get("active", True) and o["slug"] not in in_list and o["slug"] not in requested:
            stopp.append("%s ingår i faktabasen som aktiv men står inte i "
                         "listan (läst %s) — sätt active=False och left_list_on=%s. "
                         "Bostaden försvinner då ur rangordningen och rapporten och "
                         "analyseras inte om; underlaget behålls, och ett slutpris "
                         "räknas fortfarande i provet mot de sålda"
                         % (o["name"], lst["last"], lst["last"]))

    varning.extend(saved_list.staleness(lst, build_date, READ_WARNING_DAYS, STALE_SENTENCE))
    return stopp, varning


def listed(lst, objects):
    """The slugs among `objects` that stand in the saved list."""
    ids = by_id(objects)
    return {ids[b["id"]]["slug"] for b in lst["bostader"] if b["id"] in ids}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import datetime
    import facts

    if [a for a in sys.argv[1:] if not a.startswith("--")]:
        raise SystemExit("usage: python booli_list.py  (en enda lista sedan 2026-11-16)")
    _l = read()
    print("  %s — %s" % (_l["namn"], _l["url"]))
    print("  read %s, %d properties\n" % (_l["last"], _l["antal"]))

    _asked = set(facts.ON_REQUEST)
    _obj = by_id(facts.ALL + facts.NOT_ANALYSED)
    _minimal = {o["slug"] for o in facts.NOT_ANALYSED}
    for _b in _l["bostader"]:
        _o = _obj.get(_b["id"])
        if _o is None:
            _var = "SAKNAS I FAKTABASEN"
        elif not _o.get("active", True):
            _var = "UTGÅNGEN %s" % (_o.get("left_list_on") or "")
        else:
            _var = _o["slug"] + (" (ej analyserad)" if _o["slug"] in _minimal else
                                 " (på begäran)" if _o["slug"] in _asked else "")
        print("  %-22s %-13s %-10s %-16s %s"
              % (_b["adress"], _b["pris"], _b["yta"], _b["skede"], _var))

    _outside = [o for o in facts.ACTIVE if o["slug"] in _asked
                and o["slug"] not in listed(_l, facts.ACTIVE)]
    if _outside:
        print("\n  På begäran, utanför listan:")
        for _o in _outside:
            print("  %-22s %s" % (_o["name"], _o["slug"]
                                  + ("" if _o.get("url_booli") else " (inte på Booli)")))

    _stopp, _varning = deviations(_l, facts.ALL, datetime.date.today(),
                                  facts.NOT_ANALYSED, facts.ON_REQUEST)
    for _v in _varning:
        print("\n  VARNING  %s" % _v)
    for _s in _stopp:
        print("\n  STOPP    %s" % _s)
    if not _stopp and not _varning:
        print("\n  The list and the report's selection say the same thing.")
