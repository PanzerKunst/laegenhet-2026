# -*- coding: utf-8 -*-
"""Which flats in the saved list have a viewing in the period the analysis covers?

Since 2026-10-11 the analysis is not of the whole saved list but of the flats
whose agent has planned a viewing between two dates, both included
(uppdragsgivarens beslut). The list kept growing faster than anyone could go and
look at it, and a report about flats nobody will see that week is an archive and
not a decision. So the period is the first question every run asks, and
everything downstream -- the document round, the fact base, the guard, the
ranking -- is asked only of the flats it selects.

The period is stored in visningsperiod.json and not passed to every script,
because five scripts and the build have to agree on it: a period given on the
command line to one of them and forgotten on the next is two analyses of two
different sets that look like one.

The viewings are read from the listing page itself (`showingsV2` in the Booli
blob), which refresh_listings.py has just fetched. That is the agent's own
calendar as Booli publishes it. A viewing "by appointment" carries no date and
does not count; a viewing the agent adds after the pages were fetched is not
seen until they are fetched again. Times come in UTC and are compared in
Stockholm time, so that a viewing at 00:30 on the first day is not lost to the
day before.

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
import json
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli

PERIOD_FILE = os.path.join(HERE, "visningsperiod.json")
_OBJ_DIR = os.path.join(HERE, "raw", "obj")


def _last_sunday(year, month):
    d = datetime.date(year, month + 1, 1) - datetime.timedelta(days=1)
    return d - datetime.timedelta(days=(d.weekday() - 6) % 7)


def stockholm(utc_iso):
    """'2026-10-15T15:30:00.000Z' -> naive datetime in Stockholm time.

    By the EU rule and not by zoneinfo: Windows ships no tz database, and
    Python 3.14 here has no tzdata package to fall back on.
    """
    t = datetime.datetime.strptime(utc_iso[:19], "%Y-%m-%dT%H:%M:%S")
    start = datetime.datetime.combine(_last_sunday(t.year, 3), datetime.time(1))
    end = datetime.datetime.combine(_last_sunday(t.year, 10), datetime.time(1))
    return t + datetime.timedelta(hours=2 if start <= t < end else 1)


def period():
    """(from, to) as dates, both included. Stops with instructions if unset."""
    try:
        with open(PERIOD_FILE, encoding="utf-8") as f:
            d = json.load(f)
        return (datetime.date.fromisoformat(d["fran"]), datetime.date.fromisoformat(d["till"]))
    except (OSError, ValueError, KeyError):
        raise SystemExit("Ingen visningsperiod satt. Kör: python visning.py <från> <till>")


def set_period(fran, till):
    a, b = datetime.date.fromisoformat(fran), datetime.date.fromisoformat(till)
    if b < a:
        raise SystemExit("Periodens slut %s ligger före dess början %s" % (b, a))
    with open(PERIOD_FILE, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(fran=a.isoformat(), till=b.isoformat()), f, indent=1)
        f.write("\n")
    return a, b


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
    out = []
    for s in (post or {}).get("showingsV2") or []:
        if isinstance(s, dict) and s.get("startTime"):
            out.append(stockholm(s["startTime"]))
    return sorted(out)


def in_period(slug, per=None):
    """The flat's viewings that fall inside the period."""
    a, b = per or period()
    return [t for t in viewings(slug) if a <= t.date() <= b]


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
    a, b = per or period()
    return "%s – %s" % (a.isoformat(), b.isoformat())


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
