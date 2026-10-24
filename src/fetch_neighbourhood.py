# -*- coding: utf-8 -*-
"""Fetches what the grade Omradets framtid needs into raw/omradesdata.json.

The coordinates come from the cached listing pages and nothing is fetched
from Booli: a flat does not move, and refresh_listings.py owns those pages.
For each point SCB says which RegSO it lies in; then SCB's statistics for every
RegSO in the county and OpenStreetMap's metro stations are fetched in full.
The grade itself is computed at build time (common/neighbourhood.py), which
never touches the network.

A flat on request known only from its agency has no Booli page and so no
point: it gets the flag rather than a guess.

Run directly:  python fetch_neighbourhood.py
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli
from common import neighbourhood
from facts import ACTIVE as OBJECTS     # a departed flat is never fetched again

OUT_FILE = os.path.join(booli.RAW, "omradesdata.json")


def point(o):
    """(lat, lon) of the flat from its cached listing page, or None.

    The page carries other flats too (similar listings), so the post is the
    one whose id is the one in our url -- Booli's /annons/ id or, for a
    /bostad/ url, the residence id.
    """
    path = os.path.join(booli.RAW, "obj", "%s.html" % o["slug"])
    if not o.get("url_booli") or not os.path.exists(path):
        return None
    own = re.search(r"/(\d+)/?$", o["url_booli"]).group(1)
    html = open(path, "rb").read().decode("utf-8", "replace")
    for v in booli.poster(html):
        ids = {str(v.get(k)) for k in ("booliId", "id", "residenceId") if v.get(k) is not None}
        if v.get("latitude") is not None and own in ids:
            return (v["latitude"], v["longitude"])
    return None


def main():
    old = json.load(open(OUT_FILE, encoding="utf-8")) if os.path.exists(OUT_FILE) else {}
    points = {o["slug"]: point(o) for o in OBJECTS}
    for s, p in sorted(points.items()):
        if p is None:
            print("  %-24s ingen punkt - ingen annonssida att läsa läget ur" % s)
    data = neighbourhood.fetch(OUT_FILE, points, old)
    print("\n%d objekt, %d RegSO i länet, %d tunnelbanepunkter -> %s"
          % (len(data["objekt"]), len(data.get("regso") or {}),
             len(data.get("tunnelbana") or []), OUT_FILE))


if __name__ == "__main__":
    main()
