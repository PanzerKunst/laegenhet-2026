# -*- coding: utf-8 -*-
"""The start date: which properties in the saved list does a run cover?

From 2026-10-11 each run was given two dates and covered only the properties
whose agent had planned a viewing between them. Since 2026-10-16 it is given
one date, the start, and covers every property in the saved list that has not
already been shown before it -- with a viewing after the start, with none
planned yet, snart till salu or for sale alike (uppdragsgivarens beslut, the
same day in both analyses).

Since 2026-10-20 a property is in when any of its viewings falls on or after
the start, or when it has never had one; it is out only when every viewing it
has had lies before the start (uppdragsgivarens beslut, both analyses). Until
then the first viewing decided, so a property shown on the Sunday and again on
the Monday was out of a run starting on the Monday. A property whose viewings
all lie before the start has been seen, or could have been; one with a viewing
still to come from the start is a decision still to make.

**The start is today or later.** A start in the past would select by viewings
that are already over, which Booli no longer shows and only the log
remembers. The rule is checked where the start is given, in write_start(), and
not where it is read: a run that crosses midnight, or a report re-issued under
its own start with one property removed (uppdragsgivarens beslut 2026-10-20),
keeps the start it was given.

What is shared here is the part that does not care what kind of property it
is: where the start is kept, the log of viewings seen, how a viewing's time is
read, and which side of the start it falls on. What is not shared is where a
repository keeps its listing pages and how it parses them -- the flats read
their cached pages through booli.py, the houses through listing_pages.py -- so
each repository has its own showings.py that hands this module a property's
viewings and gets an answer back.

**The start lives in a file and not on the command line.** Several scripts
and the build have to agree on it: a start given to one of them and forgotten
on the next would be two analyses of two different sets that look like one.
The file is written once, by `python showings.py <från>`, and read by
everything after.

**Viewings are logged, because Booli forgets them.** The listing page carries
the agent's calendar as `showingsV2`, and a viewing drops off it once it has
been held: of 45 cached flat pages with viewings on 2026-10-16, not one still
showed a viewing that had passed when it was fetched. A property shown last
week with nothing planned since looks on a fresh page exactly like one never
shown, so every dated viewing a page has shown is kept in a log
(visningslogg.json) and never removed. The log also keeps a viewing on or
after the start once it has been held: the run that started on that day still
covers the property. The log has two blind spots, both accepted: a viewing
announced and held between two fetches is never seen, and a viewing cancelled
or moved after it was seen stays in the log as if it had been held -- though a
viewing moved past the start brings the property back in by its new date.

**A viewing counts only with a start time.** An entry "by appointment" with no
date carries no startTime. Such an entry is a promise of a viewing and not a
viewing, and counting it would let the selection depend on how an agent
phrased the advert. A viewing announced by date only -- "18 oktober, Kontakta
mäklaren för tid", as on Grycksbovagen 52 -- does carry one, at midnight
Stockholm time, and counts: the day is the agent's own.

**Times are compared in Stockholm time.** Booli gives them in UTC, and a
viewing at 00:30 on the start day would otherwise belong to the day before.
The conversion is done by the EU rule and not by zoneinfo: Windows ships no tz
database, and the Python here has no tzdata package to fall back on.
"""
import os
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


def by_appointment(showings):
    """True when the calendar has an entry but no dated one: "enligt överenskommelse"."""
    return bool(showings) and not times(showings)


def read_start(path):
    """The start date, or None when none is set."""
    try:
        with open(path, encoding="utf-8") as f:
            return datetime.date.fromisoformat(json.load(f)["fran"])
    except (OSError, ValueError, KeyError):
        return None


class PastStart(ValueError):
    """A start before today -- see the module docstring."""


def write_start(path, fran, today=None):
    """Store the start. Returns it as a date.

    Raises PastStart on a date before today, ValueError on a malformed one.
    """
    a = datetime.date.fromisoformat(fran)
    if a < (today or datetime.date.today()):
        raise PastStart(fran)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(fran=a.isoformat()), f, indent=1)
        f.write("\n")
    return a


def from_start(when, start):
    """The viewings in `when` on or after the start day."""
    return [t for t in when if t.date() >= start]


def before_start(when, start):
    """The viewings in `when` before the start day."""
    return [t for t in when if t.date() < start]


def only_before(when, start):
    """The viewings in `when`, if every one of them lies before the start day.

    Non-empty means the property is out of the run; empty means it is in, by a
    viewing on or after the start or by never having had one.
    """
    return [] if from_start(when, start) else before_start(when, start)


# ------------------------------------------------------------------ the log
# {key: ["2026-10-18T12:00", ...]} in Stockholm time, sorted, never pruned.

def read_log(path):
    """The log as {key: [datetime, ...]}. A missing file is an empty log."""
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
    except OSError:
        return {}
    return {k: [datetime.datetime.fromisoformat(t) for t in v] for k, v in raw.items()}


def record(path, seen):
    """Add `seen` ({key: [datetime, ...]}) to the log. Returns {key: [new datetimes]}."""
    log = read_log(path)
    new = {}
    for k, when in seen.items():
        have = set(log.get(k, []))
        add = sorted(t for t in set(when) if t not in have)
        if add:
            log[k] = sorted(have | set(add))
            new[k] = add
    if new or not os.path.exists(path):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump({k: [t.isoformat(timespec="minutes") for t in log[k]] for k in sorted(log)},
                      f, indent=1, ensure_ascii=False)
            f.write("\n")
    return new


def history(log, key, current=()):
    """Every viewing ever seen for `key`: the log and the page now, sorted."""
    return sorted(set(log.get(key, [])) | set(current))


def file_label(start):
    """'från 2026-10-17', for the report's file name.

    An ISO date and nothing a reader has to parse: the label names the file,
    the report's own pages spell the date out in words.
    """
    return "från %s" % start.isoformat()
