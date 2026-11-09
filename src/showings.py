# -*- coding: utf-8 -*-
"""Which flats in the saved list does the analysis cover from the start date?

From 2026-10-11 the analysis covered the flats whose agent had planned a
viewing between two dates. Since 2026-10-16 it is given one date, the start,
and covers every flat in the saved list that has not been shown before it:
with a viewing on or after the start, with none planned yet, snart till salu
or for sale alike (uppdragsgivarens beslut). Since 2026-10-20 a flat is out
only when every viewing it has had lies before the start: one viewing on or
after it keeps the flat in, whatever came before. The start is given as today
or later. So the start is the first question every run asks,
and everything downstream -- the document round, the fact base, the guard,
the ranking -- is asked only of the flats it selects.

The rules that are the same in the house analysis live in common/viewing.py:
the start is stored in visningsstart.json and not passed to every script, a
viewing counts only with a start time, times are compared in Stockholm time,
and every viewing a listing page has shown is kept in visningslogg.json,
because Booli drops a viewing from the page once it has been held. What is
here is this repository's own: the viewings are read from the listing page
itself (`showingsV2` in the Booli blob, through booli.py), which
refresh_listings.py has just fetched, and the flats are this repository's
flats.

A flat in the saved list that has never been analysed is not in facts.ALL but
in facts.NOT_ANALYSED, with only what is needed to find its listing page.
When the start selects it the guard stops the build: a flat in the run is
analysed whole or the report is not built.

Since 2026-10-16 the list is not the only way in. A flat in facts.ON_REQUEST
is in every run until the request is withdrawn, shown or not, in the saved
list or not, on Booli or not (common/requested.py). One that is not on Booli
has no snapshot in raw/obj/; its listing page is then the agency's, saved in
raw/ like every broker page, and source_file() says which file that is, so
that the guard and the vault ledger can date it.

Since 2026-10-23 there are two saved lists (booli_list.py), and a run is
over one of them: the one `python booli_list.py <lista>` chose. Each list
keeps its own start, in visningsstart_<lista>.json, so that a run over one
does not move the set a later run over the other selects. selection() takes
only the flats in the run's list and the requests made with it; the viewing
log is shared, since a viewing is a fact about the flat and not the list.

Run directly:

    python showings.py 2026-10-17     set the run's list's start, log the viewings and show the selection
    python showings.py                show the selection for the list's stored start
    python showings.py --from-git     add the viewings in the git history of raw/obj/ to the log
"""
import os
import sys
import glob
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli
import booli_list
import sold
from common import viewing, requested, saved_list
from common.text import booli_id

LOG_FILE = os.path.join(HERE, "visningslogg.json")
_OBJ_DIR = os.path.join(HERE, "raw", "obj")
_RAW = os.path.join(HERE, "raw")


# The conversion lives in common/viewing.py; the name stays here for callers.
stockholm = viewing.stockholm


def start_file(name=None):
    """Where the start of the run's list (or `name`'s) is kept."""
    return os.path.join(HERE, "visningsstart_%s.json" % (name or booli_list.current()))


def start():
    """The start date of the run's list. Stops with instructions if unset."""
    s = viewing.read_start(start_file())
    if s is None:
        raise SystemExit("Inget startdatum satt för %s. Kör: python showings.py <från>"
                         % booli_list.title())
    return s


def set_start(fran):
    try:
        return viewing.write_start(start_file(), fran)
    except viewing.PastStart:
        raise SystemExit("Startdatumet %s har passerat - det ska vara i dag eller senare" % fran)
    except ValueError:
        raise SystemExit("Ogiltigt startdatum: %s (väntade YYYY-MM-DD)" % fran)


def _showings(html):
    """The raw `showingsV2` entries of a listing page's own property."""
    post = next((v for v in booli.poster(html)
                 if v.get("__typename") in ("SoldProperty", "Listing", "Property")
                 and v.get("streetAddress")), None)
    return (post or {}).get("showingsV2") or []


def _page(slug):
    path = os.path.join(_OBJ_DIR, "%s.html" % slug)
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def viewings(slug):
    """Every dated viewing on the flat's cached listing page, in Stockholm time."""
    return viewing.times(_showings(_page(slug)))


def by_appointment(slug):
    """True when the agent offers viewings, but none with a date."""
    return viewing.by_appointment(_showings(_page(slug)))


def upcoming(slug, s=None):
    """The flat's viewings on or after the start."""
    return viewing.from_start(viewings(slug), s or start())


def shown_only_before(slug, s=None, log=None):
    """The viewings the log or the page has seen, if all of them lie before the start.

    Non-empty puts the flat out of the run; one viewing on or after the start
    keeps it in, whatever came before.
    """
    log = viewing.read_log(LOG_FILE) if log is None else log
    return viewing.only_before(viewing.history(log, slug, viewings(slug)), s or start())


def on_request():
    """The slugs in facts.ON_REQUEST that were asked for with the run's list."""
    from facts import ON_REQUEST
    name = booli_list.current()
    return {k for k, r in ON_REQUEST.items() if r["lista"] == name}


def members(objects):
    """`objects` in their own order: in the run's list, or asked for with it.

    The run is over one list, but facts.ACTIVE holds the flats of both. A
    flat on request need not stand in the list (common/requested.py).
    """
    listed = booli_list.listed(booli_list.read(), objects)
    asked = on_request()
    return [o for o in objects if o["slug"] in listed or o["slug"] in asked]


def on_booli(o):
    """False for a flat with no Booli page at all -- one known only from its agency."""
    return bool(o.get("url_booli"))


def is_sold(o):
    """True when the flat's own Booli page says it has sold.

    `sold_as` names another entry whose page carries the sale: a withdrawn
    card that is the same flat as a sold card under a new advert id
    (Falugatan 5, 2026-11-08: the agency's "snart till salu" advert was taken
    down when the flat sold before its viewing, under a second id). The
    withdrawn advert's own page still shows the cancelled viewing and no sale.
    """
    f = sold.facts_of(o.get("sold_as") or o["slug"])
    return bool(f and f.get("sald"))


def _by_start(objects, s=None):
    """`objects` in the run's list that the start selects, or asked for with it -- sold or not."""
    s = s or start()
    log = viewing.read_log(LOG_FILE)
    listed = booli_list.listed(booli_list.read(), objects)
    return requested.selection(
        objects, lambda o: o["slug"] in listed and not shown_only_before(o["slug"], s, log),
        on_request(), key=lambda o: o["slug"])


def selection(objects, s=None):
    """`objects` in their own order: in the run's list and not shown before the
    start, or on request -- never sold.

    A sold flat is out of the run even while it stands in the saved list, and
    even on request (uppdragsgivarens beslut 2026-10-16): there is nothing left
    to decide about it. Its final price still counts where the model is tested
    against the sold, which reads facts.ALL and not the run.
    """
    return [o for o in _by_start(objects, s) if not is_sold(o)]


def sold_in_run(objects, s=None):
    """The flats selection() would hold but drops because they have sold.

    They get no analysis, but the report names them in its closing table with
    the final price (uppdragsgivarens beslut 2026-10-16): a flat on the viewing
    schedule that is simply absent reads as one nobody looked at.
    """
    return [o for o in _by_start(objects, s) if is_sold(o)]


def unanalysed_in_run(s=None):
    """Listed flats the start selects that have no full analysis.

    An entry with `outside` is one the client has decided to keep out of the
    analysis (Rimbertsvagen 14, 2026-11-08: a freehold terraced house, which
    the model for bostadsratter cannot value), so it is no task.
    """
    from facts import NOT_ANALYSED
    return [o for o in selection(NOT_ANALYSED, s) if not o.get("outside")]


def record_all():
    """Log every dated viewing on the cached pages of the flats in both lists.

    Called by refresh_listings.py after a fetch and by this script, so that a
    viewing is in the log before Booli drops it. Returns {slug: [new times]}.
    """
    from facts import ACTIVE, NOT_ANALYSED
    return viewing.record(LOG_FILE, {o["slug"]: viewings(o["slug"])
                                     for o in ACTIVE + NOT_ANALYSED})


def record_from_git():
    """Log the viewings on every version of raw/obj/ that git holds.

    The log was started on 2026-10-16, and Booli had by then dropped every
    viewing already held. The pages are committed, so the earlier versions
    still carry them. Returns {slug: [new times]}.
    """
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE,
                          capture_output=True, text=True, check=True).stdout.strip()
    rel = os.path.relpath(_OBJ_DIR, root).replace(os.sep, "/")
    out = subprocess.run(["git", "log", "--format=@%H", "--name-only", "--", rel], cwd=root,
                         capture_output=True, text=True, check=True, encoding="utf-8").stdout
    seen, commit = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            commit = line[1:]
        elif line.endswith(".html") and commit:
            blob = subprocess.run(["git", "show", "%s:%s" % (commit, line)], cwd=root,
                                  capture_output=True)
            if blob.returncode:
                continue
            slug = os.path.basename(line)[:-5]
            seen.setdefault(slug, set()).update(
                viewing.times(_showings(blob.stdout.decode("utf-8", "replace"))))
    return viewing.record(LOG_FILE, {k: sorted(v) for k, v in seen.items()})


def broker_pages(slug):
    """The flat's saved broker pages in raw/, newest last."""
    files = [p for p in glob.glob(os.path.join(_RAW, "%s_*.html" % slug))
             if not p.endswith("_booli.html")]
    return sorted(files, key=os.path.getmtime)


def source_file(o):
    """The file whose age is the age of the flat's listing page, or None.

    The Booli snapshot in raw/obj/ for a flat on Booli. For one that is not,
    the newest saved broker page: that is its listing page, and
    broker_documents.py is what re-fetches it.
    """
    if on_booli(o):
        p = os.path.join(_OBJ_DIR, "%s.html" % o["slug"])
        return p if os.path.exists(p) else None
    pages = broker_pages(o["slug"])
    return pages[-1] if pages else None


def file_label(s=None):
    """'från 2026-10-17', for the report's file name and metadata."""
    return viewing.file_label(s or start())


def long_on_booli(days=30):
    """The rows of the run's list that have been on Booli `days` or more."""
    return saved_list.long_on_booli(booli_list.read(), days)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--from-git" in sys.argv:
        new = record_from_git()
        print("%d nya visningar i loggen ur git, för %d bostäder"
              % (sum(map(len, new.values())), len(new)))
        raise SystemExit(0)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) == 1:
        s = set_start(args[0])
    elif not args:
        s = start()
    else:
        raise SystemExit("usage: python showings.py [<från>]")
    new = record_all()
    if new:
        print("%d nya visningar i loggen" % sum(map(len, new.values())))
    from facts import ACTIVE, NOT_ANALYSED
    asked = on_request()
    log = viewing.read_log(LOG_FILE)
    print("%s, från %s\n" % (booli_list.title(), s))
    out = []
    for o in members(ACTIVE + NOT_ANALYSED):
        if is_sold(o):
            print("  %-26s såld - utanför" % o["slug"])
            continue
        before = shown_only_before(o["slug"], s, log)
        if before and o["slug"] not in asked:
            out.append((o, before))
            continue
        v = upcoming(o["slug"], s)
        print("  %-26s %s%s%s" % (o["slug"],
                                  ", ".join(t.strftime("%a %d/%m %H:%M") for t in v)
                                  or ("visning enligt överenskommelse" if by_appointment(o["slug"])
                                      else "ingen visning planerad"),
                                  "   PÅ BEGÄRAN" if o["slug"] in asked else "",
                                  ("   UTANFÖR: %s" % o["outside"]) if o.get("outside")
                                  else "   EJ ANALYSERAD" if o in NOT_ANALYSED else ""))
    todo = unanalysed_in_run(s)
    print("\n  %d analyserade bostäder ingår" % len(selection(ACTIVE, s)))
    if asked:
        print("  varav %d på begäran, som ingår oavsett visning" % len(asked))
    if out:
        print("  %d utanför, visade bara före %s: %s"
              % (len(out), s, ", ".join("%s (%s)" % (o["slug"], b[-1].strftime("%d/%m"))
                                        for o, b in out)))
    if todo:
        print("  STOPP: %d ingår men saknar analys - flytta posten ur facts.NOT_ANALYSED "
              "till facts.ALL och analysera den hela vägen:" % len(todo))
        for o in todo:
            print("    %s" % o["slug"])
    old = long_on_booli()
    if old:
        shown = {booli_id(o["url_booli"]): b for o, b in out if o.get("url_booli")}
        print("\n  30 dagar eller mer på Booli - föreslå uppdragsgivaren att ta bort dem ur listan:")
        for r in old:
            print("    %-28s %s%s" % (r["adress"], r["skede"],
                                     "   (utanför, visad %s)" % shown[r["id"]][-1].strftime("%d/%m")
                                     if r["id"] in shown else ""))
