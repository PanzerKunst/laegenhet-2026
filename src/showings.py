# -*- coding: utf-8 -*-
"""Which flat does the analysis cover, and when is it shown?

On this branch the analysis is of one flat, for a friend: the one whose
Booli address is passed to `python showings.py <url>` and stored in
objekt.json. Every script that asks which flats are in the run -- the listing
refresh, the sold-price pools, the document round, the guard, the build --
asks selection() or members(), so this file is where the run is narrowed to
that one flat. The couple's flats stay in facts.ALL: they drive the model and
the backtest, and are simply never selected.

The flat is matched on the number at the end of its Booli address and never
on the street: Booli mixes /bostad/ and /annons/ in front of the same number.

The viewings are read from the listing page itself (`showingsV2` in the Booli
blob, through booli.py), which refresh_listings.py has just fetched. A flat
that is not on Booli has no snapshot in raw/obj/; its listing page is then
the agency's, saved in raw/ like every broker page, and source_file() says
which file that is, so that the guard and the vault ledger can date it.

Run directly:

    python showings.py https://www.booli.se/bostad/632775   set the flat and show it
    python showings.py                                      show the stored flat
"""
import os
import sys
import json
import glob
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli
import sold
from common import viewing
from common.text import booli_id

PROPERTY_FILE = os.path.join(HERE, "objekt.json")
_OBJ_DIR = os.path.join(HERE, "raw", "obj")
_RAW = os.path.join(HERE, "raw")


def url():
    """The stored Booli address of the flat. Stops with instructions if unset."""
    try:
        with open(PROPERTY_FILE, encoding="utf-8") as f:
            return json.load(f)["url"]
    except (OSError, ValueError, KeyError):
        raise SystemExit("Ingen bostad vald. Kör: python showings.py <booli-url>")


def set_url(address):
    if booli_id(address) is None:
        raise SystemExit("Ingen Booli-adress: %s (väntade https://www.booli.se/bostad/<id>)" % address)
    with open(PROPERTY_FILE, "w", encoding="utf-8") as f:
        json.dump(dict(url=address), f, ensure_ascii=False, indent=2)
        f.write("\n")
    return address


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


def upcoming(slug):
    """The flat's viewings from today."""
    return viewing.from_start(viewings(slug), datetime.date.today())


def selection(objects):
    """The entries of `objects` that are the stored flat: one, or none when it is not analysed."""
    wanted = booli_id(url())
    return [o for o in objects if booli_id(o.get("url_booli")) == wanted]


# The run has one flat, whatever the caller asks for; the name stays for
# refresh_listings.py, which used it to tell the saved list from the run.
members = selection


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


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) > 1:
        raise SystemExit("usage: python showings.py [<booli-url>]")
    address = set_url(args[0]) if args else url()
    from facts import ALL
    found = selection(ALL)
    if not found:
        print("%s\n  EJ ANALYSERAD - lägg in posten i facts.ALL och analysera den hela vägen"
              % address)
        raise SystemExit(0)
    o = found[0]
    v = upcoming(o["slug"])
    print("%s\n  %-26s %s%s" % (address, o["slug"],
                                ", ".join(t.strftime("%a %d/%m %H:%M") for t in v)
                                or ("visning enligt överenskommelse" if by_appointment(o["slug"])
                                    else "ingen visning planerad"),
                                "   EJ AKTIV (active=False)" if not o.get("active", True) else ""))
