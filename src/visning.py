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

Run directly:

    python visning.py 2026-10-13 2026-10-19    set the period and show the selection
    python visning.py                          show the selection for the stored period
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli
from common import viewing

PERIOD_FILE = os.path.join(HERE, "visningsperiod.json")
_OBJ_DIR = os.path.join(HERE, "raw", "obj")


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


def selection(objects, per=None):
    """`objects` in their own order, restricted to those with a viewing in the period."""
    per = per or period()
    return [o for o in objects if in_period(o["slug"], per)]


def unanalysed_in_period(per=None):
    """Listed flats with a viewing in the period that have no full analysis."""
    from facts import EJ_ANALYSERADE
    return selection(EJ_ANALYSERADE, per)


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
    print("Visningsperiod %s – %s\n" % per)
    for o in ACTIVE + EJ_ANALYSERADE:
        v = in_period(o["slug"], per)
        if not v:
            continue
        print("  %-26s %s%s" % (o["slug"], ", ".join(t.strftime("%a %d/%m %H:%M") for t in v),
                                "   EJ ANALYSERAD" if o in EJ_ANALYSERADE else ""))
    n = len(selection(ACTIVE, per))
    todo = unanalysed_in_period(per)
    print("\n  %d analyserade bostäder har visning i perioden" % n)
    if todo:
        print("  STOPP: %d har visning men ingen analys - flytta posten ur facts.EJ_ANALYSERADE "
              "till facts.ALL och analysera den hela vägen:" % len(todo))
        for o in todo:
            print("    %s" % o["slug"])
