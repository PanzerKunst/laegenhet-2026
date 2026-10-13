# -*- coding: utf-8 -*-
"""The viewing period: which properties in the saved list does a run cover?

Since 2026-10-11 neither analysis covers the whole saved list. Each run is
given two dates, both included, and covers only the properties whose agent has
planned a viewing between them (uppdragsgivarens beslut, first for the flats
and two days later for the houses). The list grew faster than anyone could go
and look at it, and a report about properties nobody will see that week is an
archive and not a decision.

What is shared here is the part that does not care what kind of property it
is: where the period is kept, how a viewing's time is read, and whether it
falls inside. What is not shared is where a repository keeps its listing pages
and how it parses them -- the flats read their cached pages through booli.py,
the houses through listing_pages.py -- so each repository has its own
visning.py that hands this module a property's viewings and gets an answer
back.

**The period lives in a file and not on the command line.** Several scripts
and the build have to agree on it: a period given to one of them and
forgotten on the next would be two analyses of two different sets that look
like one. The file is written once, by `python visning.py <från> <till>`, and
read by everything after.

**A viewing counts only with a start time.** Booli publishes the agent's
calendar as `showingsV2`, and an entry "by appointment" with no date carries no
startTime. Such an entry is a promise of a viewing and not a viewing, and
counting it would let the period depend on how an agent phrased the advert. A
viewing announced by date only -- "18 oktober, Kontakta mäklaren för tid", as
on Grycksbovagen 52 -- does carry one, at midnight Stockholm time, and counts:
the day is the agent's own. A viewing the agent adds after the pages were
fetched is not seen until they are fetched again; that is the listing pages'
age, which each repository's guard already measures.

**Times are compared in Stockholm time.** Booli gives them in UTC, and a
viewing at 00:30 on the first day of the period would otherwise belong to the
day before. The conversion is done by the EU rule and not by zoneinfo: Windows
ships no tz database, and the Python here has no tzdata package to fall back
on.
"""
import json
import datetime


def _last_sunday(year, month):
    d = datetime.date(year + (month == 12), month % 12 + 1, 1) - datetime.timedelta(days=1)
    return d - datetime.timedelta(days=(d.weekday() - 6) % 7)


def stockholm(utc_iso):
    """'2026-10-15T15:30:00.000Z' -> naive datetime in Stockholm time."""
    t = datetime.datetime.strptime(utc_iso[:19], "%Y-%m-%dT%H:%M:%S")
    start = datetime.datetime.combine(_last_sunday(t.year, 3), datetime.time(1))
    end = datetime.datetime.combine(_last_sunday(t.year, 10), datetime.time(1))
    return t + datetime.timedelta(hours=2 if start <= t < end else 1)


def times(showings):
    """The dated viewings among Booli's `showingsV2` entries, sorted, in Stockholm time.

    Entries without a startTime are dropped -- see the module docstring.
    """
    out = []
    for s in showings or []:
        if isinstance(s, dict) and s.get("startTime"):
            out.append(stockholm(s["startTime"]))
    return sorted(out)


def read_period(path):
    """(from, to) as dates, both included, or None when no period is set."""
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return (datetime.date.fromisoformat(d["fran"]), datetime.date.fromisoformat(d["till"]))
    except (OSError, ValueError, KeyError):
        return None


def write_period(path, fran, till):
    """Store the period. Returns it as dates; raises ValueError if it runs backwards."""
    a, b = datetime.date.fromisoformat(fran), datetime.date.fromisoformat(till)
    if b < a:
        raise ValueError("%s before %s" % (b, a))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(fran=a.isoformat(), till=b.isoformat()), f, indent=1)
        f.write("\n")
    return a, b


def inside(when, period):
    """The viewings in `when` that fall inside `period`, both days included."""
    a, b = period
    return [t for t in when if a <= t.date() <= b]


def file_label(period):
    """'2026-10-13 – 2026-10-19', for the report's file name.

    ISO dates and an en dash, and nothing a reader has to parse: the label
    names the file, the report's own pages spell the period out in words.
    """
    return "%s – %s" % (period[0].isoformat(), period[1].isoformat())
