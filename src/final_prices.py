# -*- coding: utf-8 -*-
"""Reads the final prices of analysed flats that have left the saved lists.

The rules are in common/final_prices.py. This file says where a flat's page
lives and how it parses. A flat that is not on Booli has no page to read, and one
with `no_final_price` in facts.py has a page that will never show a sale
(uppdragsgivarens beslut 2026-11-25: Jakobsdalsvagen 18, whose agent left the
agency and whose advert stands as it was). Neither is read. The flat itself and
its evidence stay in the fact base.

    python final_prices.py                  read the pages that are due
    python final_prices.py --missing        list them without fetching anything
    python final_prices.py --import <dir>   read pages saved by hand
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli
import facts
import sold
from common import final_prices
from common.fetching import get
from common.text import booli_id

LOG_FILE = os.path.join(HERE, "slutpriskontroll.json")


def read(html):
    f = sold.from_html(html)
    if f is None:
        return None
    return dict(typ=f["typ"], price=f["slutpris"], date=f["borttagen"], adress=f["adress"])


def path_of(slug):
    return os.path.join(booli.RAW, "obj", "%s.html" % slug)


def entries():
    out = []
    for o in facts.ALL:
        if o.get("active", True) or not o.get("url_booli") or o.get("no_final_price"):
            continue
        page = sold.facts_of(o["slug"])
        if not page or page.get("sald"):
            continue
        out.append(dict(key=o["slug"], name=o["name"], url=o["url_booli"],
                        left_on=o["left_list_on"], published=page.get("publicerad")))
    return out


def known_sold():
    """Booli ids of the sales in the saved pools. No fetch: the file is on disk."""
    path = os.path.join(booli.RAW, "slutpriser.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {booli_id(r.get("url")) for pool in data.values() for r in pool["rader"] if r.get("url")}


def fetch(url):
    return get(url, timeout=45)[0]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(final_prices.main(sys.argv[1:], entries(), read, path_of, LOG_FILE,
                               known_sold(), fetch))
