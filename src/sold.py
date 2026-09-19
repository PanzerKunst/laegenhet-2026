# -*- coding: utf-8 -*-
"""Reads the objects' own Booli pages: is the property still for sale?

Booli keeps the advert after a completed sale but changes its type from
Listing to SoldProperty and fills in the final price, the date and the
difference against the asking price. It is the only source in the evidence
that knows whether an object can still be bought.

The pages are fetched by areas.py and live in raw/obj/. No network traffic here.

The dict this returns keeps Swedish key names: it is the parsed-source format,
and its spelling is what build_report.source_fingerprint hashes.

Run directly:  python sold.py
"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import booli

_NEXT = re.compile(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


def _raw(v):
    """FormattedValue -> tal. Booli lagger alltid undan ett obehandlat varde."""
    if isinstance(v, dict):
        r = v.get("raw")
        if isinstance(r, (int, float)):
            return r
        s = v.get("value")
        if isinstance(s, str):
            s = s.replace(" ", "").replace(" ", "").replace(",", ".")
            try:
                return float(s)
            except ValueError:
                return None
    return None


def _fmt(v):
    return v.get("formatted") if isinstance(v, dict) else None


def from_html(html, slug=None):
    """Everything readable from a listing page, sold or unsold.

    The listing page carries what the search listing does not: the fee, the
    running cost, the build year and the asking price. A search hit gives only
    living area, rooms, floor and final price.
    """
    m = _NEXT.search(html)
    if not m:
        return None
    st = json.loads(m.group(1))["props"]["pageProps"].get("__APOLLO_STATE__", {})
    post = next((v for v in st.values()
                 if isinstance(v, dict)
                 and v.get("__typename") in ("SoldProperty", "Listing", "Property")
                 and v.get("streetAddress")), None)
    if not post:
        return None
    amen = []
    for a in post.get("amenities") or []:
        ref = a.get("__ref", "") if isinstance(a, dict) else ""
        t = re.search(r'"key":"([^"]+)"', ref)
        if t:
            amen.append(t.group(1))
    final_price = _raw(post.get("soldPrice"))
    return dict(
        slug=slug,
        adress=post.get("streetAddress"),
        typ=post.get("__typename"),
        sald=bool(final_price),
        slutpris=int(final_price) if final_price else None,
        utgangspris=int(_raw(post.get("listPrice")) or 0) or None,
        diff=_fmt(post.get("soldPricePercentageDiff")),
        borttagen=(post.get("removed") or "")[:10] or None,
        avgift=_raw(post.get("rent")),
        drift=_raw(post.get("operatingCost")),
        byggar=post.get("constructionYear"),
        boarea=_raw(post.get("livingArea")),
        biarea=_raw(post.get("additionalArea")),
        rum=_raw(post.get("rooms")),
        vaning=_raw(post.get("floor")),
        vaningar=post.get("buildingFloors"),
        # Publication date. It is the only source for how long an advert has been
        # up, and "75 days on the market" is a claim that ages one day at a time --
        # it should be computed and not written down.
        publicerad=(post.get("published") or "")[:10] or None,
        amenities=amen,
    )


def facts_of(slug):
    """The object's own page from raw/obj/. None if it has not been fetched."""
    p = os.path.join(booli.RAW, "obj", "%s.html" % slug)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8", errors="replace") as f:
        return from_html(f.read(), slug)


def all_of(slugs):
    ut = {}
    for s in slugs:
        f = facts_of(s)
        if f:
            ut[s] = f
    return ut


if __name__ == "__main__":
    from facts import ACTIVE
    d = all_of([o["slug"] for o in ACTIVE])
    sold = [f for f in d.values() if f["sald"]]
    kvar = [f for f in d.values() if not f["sald"]]
    print("SÅLDA (%d):" % len(sold))
    for f in sorted(sold, key=lambda f: f["borttagen"] or ""):
        print("  %-24s %-10s utgång %10s  slutpris %10s  %-7s  byggår %s  avgift %s"
              % (f["adress"], f["borttagen"], f["utgangspris"], f["slutpris"],
                 f["diff"], f["byggar"], f["avgift"]))
    print("\nKVAR TILL SALU (%d):" % len(kvar))
    for f in kvar:
        print("  %-24s utgång %10s  byggår %s  avgift %s  drift %s  %s"
              % (f["adress"], f["utgangspris"], f["byggar"], f["avgift"],
                 f["drift"], ",".join(f["amenities"][:4])))
