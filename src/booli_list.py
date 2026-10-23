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
browser displayed. lista_<lista>.json is not fetched but **transcribed**, on the same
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

**Two lists since 2026-10-23** (uppdragsgivarens beslut). The list that was
the only one became "killer" -- flats at the top of what the clients will pay,
for living in long-term -- and cheaper flats, likely a shorter-term purchase,
are saved in a second one, "billiga". Each run is a run over one of them, with
the same analysis rules; which one is written to korning.json by
`python booli_list.py <lista>` and read by every script after, for the reason
the start date lives in a file (common/viewing.py): scripts that disagree on
the list analyse two sets that look like one. Each list has its own
transcription, lista_<lista>.json, and its own start date (showings.py).

The fact base is shared, and so is what `active` means: a flat is active
while it stands in **either** list. A flat moved from one list to the other
is the same flat with the same evidence, and must not be retired by the run
over the list it left. So "active but out of the list" is asked against both
transcriptions, and the one not being run may be days old: the stop says
when each was read, and a flat is retired only once both have been read
without it.

Run directly:

    python booli_list.py killer    choose the run's list, then as below
    python booli_list.py           the run's list, row by row, and what differs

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
TRUNCATED_SENTENCE = ("den sparade listan uppger %d bostäder men avskriften av den "
            "har %d rader — läs om listan, avskriften är avbruten")
STALE_SENTENCE = ("den sparade listan lästes för %d dagar sedan (%s); sedan dess vet vi "
          "inte om den rört sig")


# The shared lists, by the name a run is given. Their addresses are owned by
# this module because they are the fetch's addresses and not facts about any
# property; the title is what the report's file name and text call the list.
LISTS = {
    "killer": dict(url="https://www.booli.se/sparade/bostader/836796",
                   title="Killer lägenheter"),
    "billiga": dict(url="https://www.booli.se/sparade/bostader/876024",
                    title="Billiga lägenheter"),
}

# Which list the run is over: {"lista": "killer"}.
RUN_FILE = os.path.join(HERE, "korning.json")


def file_of(name):
    """The list's transcription, lista_<name>.json."""
    return os.path.join(HERE, "lista_%s.json" % name)


def current():
    """The name of the run's list. Stops with instructions if none is chosen."""
    try:
        with open(RUN_FILE, encoding="utf-8") as f:
            name = json.load(f)["lista"]
    except (OSError, ValueError, KeyError):
        name = None
    if name not in LISTS:
        raise SystemExit("Ingen lista vald. Kör: python booli_list.py <%s>" % "|".join(LISTS))
    return name


def set_current(name):
    """Make `name` the run's list."""
    if name not in LISTS:
        raise SystemExit("Okänd lista: %s (väntade %s)" % (name, " eller ".join(LISTS)))
    with open(RUN_FILE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(lista=name), f, indent=1)
        f.write("\n")
    return name


def title(name=None):
    """'Killer lägenheter' -- the run's list unless another is named."""
    return LISTS[name or current()]["title"]

# When the transcription starts to get old. The listing pages warn at two days,
# but the list moves more slowly than they do -- a property is added or removed
# days apart, not hours. Seven days is where an un-re-read list stops being a
# reasonable
# antagande och borjar bli en gissning.
READ_WARNING_DAYS = 7


def read(name=None):
    """The transcription of the run's list (or `name`'s) as a dict.

    A missing file is worth seeing, not hiding: it is a list never read.
    """
    name = name or current()
    if not os.path.exists(file_of(name)):
        raise SystemExit("Listan %s är aldrig avskriven — läs %s i Claude-in-Chrome och "
                         "skriv av den till %s" % (title(name), LISTS[name]["url"],
                                                   os.path.basename(file_of(name))))
    return saved_list.read(file_of(name))


def read_all():
    """{name: transcription} for every list that has been transcribed."""
    return {n: saved_list.read(file_of(n)) for n in LISTS if os.path.exists(file_of(n))}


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


def deviations(name, lists, alla, build_date, unanalysed=(), requested=()):
    """Returns (stops, warnings) -- two lists of finished Swedish sentences.

    `name` is the run's list and `lists` every transcription there is,
    {name: transcription} as read_all() gives it. `alla` is facts.ALL, that
    is both active and departed: a property that has come back into a list is
    a different thing from one we have never seen, and the two require
    different action. `unanalysed` is facts.NOT_ANALYSED: listed flats that no
    run has selected yet and that carry only a minimal entry (see
    showings.py). They count as present in the fact base -- the list check is
    about whether we know the flat, not whether we have analysed it.
    `requested` is facts.ON_REQUEST: active flats analysed on request, which
    need not stand in a list at all (common/requested.py). Every other active
    flat still must stand in one of them.

    The run's list is checked whole: against itself, and every row of it
    against the fact base. The other list is asked only what decides whether
    a flat has left both -- a new row in it is the task of the run over it.

    Note that the question is whether the object stands as ACTIVE in the fact
    base, not whether it is printed in the report: the report prints only the
    head of the ranking, and the list check covers every property in it. A
    departed property is neither ranked nor printed, so its absence from the
    lists is exactly what the fact base says.

    The read date does not need to be passed in and checked: build_report reads
    it from the same transcription (LIST_DATE), so it cannot stand against a
    different date.
    """
    stopp, varning = [], []
    lst = lists[name]

    # A transcription saved under the other list's name would analyse one list
    # under the other's title, and every check below would agree with it.
    for n, t in lists.items():
        if t.get("url") != LISTS[n]["url"]:
            stopp.append("%s bär adressen %s, men listan %s ligger på %s — avskriften "
                         "hör till fel lista" % (os.path.basename(file_of(n)), t.get("url"),
                                                 title(n), LISTS[n]["url"]))

    # The transcription against itself first. Every other answer is worthless if
    # the rows ran
    # slut innan listan gjorde det - se common/saved_list.py.
    stopp.extend(saved_list.self_check(lst, TRUNCATED_SENTENCE))

    objects = by_id(list(alla) + list(unanalysed))
    for b in lst["bostader"]:
        if b["id"] not in objects:
            stopp.append("%s står i den sparade listan men finns inte i faktabasen — "
                         "lägg in booli.se%s i facts.NOT_ANALYSED, eller i facts.ALL "
                         "om startdatumet väljer den"
                         % (b["adress"], b.get("href") or "/bostad/%d" % b["id"]))
    in_any = set()
    for n, t in lists.items():
        for b in t["bostader"]:
            o = objects.get(b["id"])
            if o is None:
                continue
            in_any.add(o["slug"])
            if not o.get("active", True):
                stopp.append("%s står i listan %s men bär active=False och "
                             "left_list_on=%s — listan och faktabasen säger emot varandra"
                             % (b["adress"], title(n), o.get("left_list_on") or "?"))

    # Out of both lists. The other transcription may be days old, and a flat
    # moved to it since would read as one that left: the sentence says when
    # each was read, and the fix is to read the old one before retiring.
    read_on = ", ".join(("%s läst %s" % (title(n), lists[n]["last"])) if n in lists
                        else "%s aldrig läst" % title(n) for n in LISTS)
    for o in unanalysed:
        if o["slug"] not in in_any:
            stopp.append("%s står inte i någon av de sparade listorna (%s) — läs om den "
                         "som inte är läst i dag; står den inte där heller, ta bort raden ur "
                         "facts.NOT_ANALYSED; den är aldrig analyserad och har inget "
                         "underlag att bevara" % (o["name"], read_on))
    for o in alla:
        if o.get("active", True) and o["slug"] not in in_any and o["slug"] not in requested:
            stopp.append("%s ingår i faktabasen som aktiv men står inte i någon av de "
                         "sparade listorna (%s) — läs om den som inte är läst i dag; står "
                         "den inte där heller, sätt active=False och left_list_on=<datum>. "
                         "Bostaden försvinner då ur rangordningen och rapporten och "
                         "analyseras inte om; underlaget behålls, och ett slutpris "
                         "räknas fortfarande i provet mot de sålda" % (o["name"], read_on))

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

    _args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(_args) > 1:
        raise SystemExit("usage: python booli_list.py [%s]" % "|".join(LISTS))
    _name = set_current(_args[0]) if _args else current()
    _l = read(_name)
    print("  %s (%s): %s — %s" % (title(_name), _name, _l["namn"], _l["url"]))
    print("  read %s, %d properties\n" % (_l["last"], _l["antal"]))

    _asked = {k for k, r in facts.ON_REQUEST.items() if r["lista"] == _name}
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

    _stopp, _varning = deviations(_name, read_all(), facts.ALL, datetime.date.today(),
                                  facts.NOT_ANALYSED, facts.ON_REQUEST)
    for _v in _varning:
        print("\n  VARNING  %s" % _v)
    for _s in _stopp:
        print("\n  STOPP    %s" % _s)
    if not _stopp and not _varning:
        print("\n  The list and the report's selection say the same thing.")
