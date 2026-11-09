# -*- coding: utf-8 -*-
"""How old a saved sold-price list may be before a report is built on it.

Both analyses price their properties from lists of final prices fetched from
Booli's search pages, and in both the lists were fetched once and then left
to age. The flat analysis fetched each pool when the pool was created and
never again: on 2026-11-08 the pools the Killer report rested on ended in mid
September, while the cover said the evidence was a month old -- it measured
the newest sale in the whole material, which sat in a suburban pool fetched
weeks later. The house analysis re-fetches its lists every run, but a run
that Booli blocks leaves the old ones in place with nothing but a FAILED line
to say so.

A price assessment is extrapolated from the newest sale forward at the trend
rate, so an old list does not make a number wrong in itself; it makes a
growing share of it a projection across months nobody has observed. The
clients' decision (uppdragsgivarens beslut 2026-11-08):

    a list older than STALE_DAYS is refreshed when the analysis is updated,
    and the build STOPS when a list behind a printed price could not be.

The stop can always be cleared without --override-guard: the pages are saved
by hand (Ctrl+S, "Webpage, HTML only") and read in, which is why this module
also reads a saved page's own address. A saved page carries no file name
anyone chose and no record of how it was reached; its canonical link is the
one thing on it that says which list, and which page of it, it is.

Age is measured from when the list was fetched, never from its newest sale.
A thin market can go a month without a sale; measured on the sale date its
list would read as stale on every run however often it was fetched.
"""
import re
import html as _html
import datetime
from urllib.parse import urlsplit, parse_qs

STALE_DAYS = 30

_CANONICAL = re.compile(r'<link[^>]*rel="canonical"[^>]*href="([^"]+)"'
                        r'|<link[^>]*href="([^"]+)"[^>]*rel="canonical"')


def age_days(fetched, today):
    """Whole days from `fetched` (a date, or an ISO string) to `today`; None if unknown."""
    if not fetched:
        return None
    if isinstance(fetched, str):
        fetched = datetime.date(*[int(x) for x in fetched[:10].split("-")])
    return (today - fetched).days


def stale(fetched_by_name, today, limit=STALE_DAYS):
    """[(name, fetched, age)] for the lists older than `limit` days, oldest first.

    A list with no known fetch date counts as stale: a list nobody can date is
    not a list anyone can say is current.
    """
    out = []
    for name, fetched in fetched_by_name.items():
        age = age_days(fetched, today)
        if age is None or age > limit:
            out.append((name, fetched, age))
    return sorted(out, key=lambda t: (t[2] is not None, -(t[2] or 0), t[0]))


def canonical_url(html):
    """The page's own canonical address, unescaped, or None."""
    m = _CANONICAL.search(html)
    if not m:
        return None
    return _html.unescape(m.group(1) or m.group(2))


def query_of(url):
    """{parameter: value} of an address, the last value winning; {} for None."""
    if not url:
        return {}
    return {k: v[-1] for k, v in parse_qs(urlsplit(url).query).items()}
