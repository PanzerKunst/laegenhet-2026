# -*- coding: utf-8 -*-
"""Which flats in the saved list have a viewing in the period the analysis covers?

Since 2026-10-11 the analysis is not of the whole saved list but of the flats
whose agent has planned a viewing between two dates, both included
(uppdragsgivarens beslut). The list kept growing faster than anyone could go and
look at it, and a report about flats nobody will see that week is an archive and
not a decision. So the period is the first question every run asks, and
everything downstream -- the document round, the fact base, the guard, the
ranking -- is asked only of the flats it selects.

The rules that are the same in the house analysis, which took the period on
2026-10-13, live in common/viewing.py: the period is stored in
visningsperiod.json and not passed to every script, a viewing counts only with
a start time, and times are compared in Stockholm time. What is here is this
repository's own: the viewings are read from the listing page itself
(`showingsV2` in the Booli blob, through booli.py), which refresh_listings.py
has just fetched, and the flats are this repository's flats.

A flat in the saved list that has never been analysed is not in facts.ALL but in
facts.EJ_ANALYSERADE, with only what is needed to find its listing page. It
gets the full analysis the first time it has a viewing inside a chosen period,
and until then the guard stops the build: a flat in the period is analysed
whole or the report is not built.

Since 2026-10-16 the period is not the only way in. A flat in
facts.PA_BEGARAN is in every run until the request is withdrawn, viewing or
not, in the saved list or not, on Booli or not (common/requested.py). One that
is not on Booli has no snapshot in raw/obj/; its listing page is then the
agency's, saved in raw/ like every broker page, and source_file() says which
file that is, so that the guard and the vault ledger can date it.

Run directly:

    python visning.py 2026-10-13 2026-10-19    set the period and show the selection
    python visning.py                          show the selection for the stored period
"""
import os
import sys
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli
from common import viewing, requested

PERIOD_FILE = os.path.join(HERE, "visningsperiod.json")
_OBJ_DIR = os.path.join(HERE, "raw", "obj")
_RAW = os.path.join(HERE, "raw")


# The conversion lives in common/viewing.py; the name stays here for callers.
stockholm = viewing.stockholm


def period():
    """(from, to) as dates, both included. Stops with instructions if unset."""
    p = viewing.read_period(PERIOD_FILE)
    if p is None:
        raise SystemExit("Ingen visningsperiod satt. Kör: python visning.py <från> <till>")
    return p


def set_period(fran, till):
    try:
        return viewing.write_period(PERIOD_FILE, fran, till)
    except ValueError:
        raise SystemExit("Periodens slut %s ligger före dess början %s" % (till, fran))


def viewings(slug):
    """Every dated viewing on the flat's cached listing page, in Stockholm time."""
    path = os.path.join(_OBJ_DIR, "%s.html" % slug)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as f:
        html = f.read()
    post = next((v for v in booli.poster(html)
                 if v.get("__typename") in ("SoldProperty", "Listing", "Property")
                 and v.get("streetAddress")), None)
    return viewing.times((post or {}).get("showingsV2"))


def in_period(slug, per=None):
    """The flat's viewings that fall inside the period."""
    return viewing.inside(viewings(slug), per or period())


def on_request():
    """The slugs in facts.PA_BEGARAN."""
    from facts import PA_BEGARAN
    return set(PA_BEGARAN)


def on_booli(o):
    """False for a flat with no Booli page at all -- one known only from its agency."""
    return bool(o.get("url_booli"))


def selection(objects, per=None):
    """`objects` in their own order: a viewing in the period, or on request."""
    per = per or period()
    return requested.selection(objects, lambda o: in_period(o["slug"], per), on_request(),
                               key=lambda o: o["slug"])


def unanalysed_in_period(per=None):
    """Listed flats with a viewing in the period that have no full analysis."""
    from facts import EJ_ANALYSERADE
    return selection(EJ_ANALYSERADE, per)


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


def file_label(per=None):
    """'2026-10-13 – 2026-10-19', for the report's file name and cover."""
    return viewing.file_label(per or period())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) == 2:
        per = set_period(*args)
    elif not args:
        per = period()
    else:
        raise SystemExit("usage: python visning.py [<från> <till>]")
    from facts import ACTIVE, EJ_ANALYSERADE
    asked = on_request()
    print("Visningsperiod %s – %s\n" % per)
    for o in ACTIVE + EJ_ANALYSERADE:
        v = in_period(o["slug"], per)
        if not v and o["slug"] not in asked:
            continue
        print("  %-26s %s%s%s" % (o["slug"],
                                  ", ".join(t.strftime("%a %d/%m %H:%M") for t in v)
                                  or "ingen visning i perioden",
                                  "   PÅ BEGÄRAN" if o["slug"] in asked else "",
                                  "   EJ ANALYSERAD" if o in EJ_ANALYSERADE else ""))
    n = len([o for o in ACTIVE if in_period(o["slug"], per)])
    todo = unanalysed_in_period(per)
    print("\n  %d analyserade bostäder har visning i perioden" % n)
    if asked:
        print("  %d på begäran ingår oavsett visning" % len(asked))
    if todo:
        print("  STOPP: %d har visning men ingen analys - flytta posten ur facts.EJ_ANALYSERADE "
              "till facts.ALL och analysera den hela vägen:" % len(todo))
        for o in todo:
            print("    %s" % o["slug"])
