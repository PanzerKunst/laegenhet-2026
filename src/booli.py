# -*- coding: utf-8 -*-
"""Fetching and parsing Booli pages, with an on-disk cache.

Booli builds its pages with Next.js, so everything we need sits in the
__NEXT_DATA__ JSON block rather than in the markup. Two things are pulled out:

  areas()   the area hierarchy for an object -- Booli mixes district, parish,
            informal neighbourhood names, street and postcode into one flat
            list, so the level has to be chosen deliberately and cannot read
            itself.
  props()   sold and listed objects in a search result. Final prices are
            recognised by primaryStatus == "Slutpris"; the rest of the hits
            are adverts.

Booli answers 403 if fetched too often. Everything is therefore cached on disk
and fetched once; PAUSE and the backoff below are set to be a polite guest.
"""
import os, re, json, time
from common.fetching import get

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")

PAUSE = 9.0            # sekunder mellan hamtningar
BACKOFF = (20, 45, 90)  # vantetid efter 403/fel, i tur och ordning

_NEXT = re.compile(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
_sist = [0.0]


def fetch(url, cachefil, minsta=15000):
    """Fetch url into RAW/cachefile unless it is already there. Returns the text."""
    p = os.path.join(RAW, cachefil)
    if os.path.exists(p) and os.path.getsize(p) >= minsta:
        return open(p, "rb").read().decode("utf-8", "replace")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for forsok, vanta in enumerate((0,) + BACKOFF):
        if vanta:
            time.sleep(vanta)
        dt = PAUSE - (time.time() - _sist[0])
        if dt > 0:
            time.sleep(dt)
        try:
            d, _ct, _fu = get(url)
            _sist[0] = time.time()
            open(p, "wb").write(d)
            return d.decode("utf-8", "replace")
        except Exception as e:
            _sist[0] = time.time()
            if forsok == len(BACKOFF):
                raise
            print("   retry (%s) %s" % (type(e).__name__, url))
    raise RuntimeError("oatkomlig: " + url)


def _next_data(html):
    m = _NEXT.search(html)
    if not m:
        raise ValueError("__NEXT_DATA__ saknas")
    return json.loads(m.group(1))


def _state(html):
    return _next_data(html)["props"]["pageProps"].get("__APOLLO_STATE__", {})


def areas(html):
    """[(name, id)] for the object's area hierarchy, as Booli reports it."""
    ut = []
    for v in _state(html).values():
        if isinstance(v, dict) and v.get("__typename") == "Area_V3" and v.get("name"):
            par = (v["name"], str(v.get("id") or v.get("booliId") or ""))
            if par not in ut:
                ut.append(par)
    return ut


def props(html, final_price_only=True):
    """Traffar i en soklista. dataPoints plattas ut till egna falt."""
    ut = []
    for v in _state(html).values():
        if not (isinstance(v, dict) and v.get("__typename") == "ListableProperty"):
            continue
        status = (v.get("primaryStatus") or {}).get("label")
        if final_price_only and status != "Slutpris":
            continue
        dp = {x["key"]: x["value"]["plainText"]
              for x in v.get("displayAttributes", {}).get("dataPoints", [])}
        ut.append(dict(titel=v.get("title"), undertitel=v.get("subtitle"),
                       datum=v.get("displayDate"), pris=v.get("displayPrice"),
                       status=status, url=v.get("url"), **dp))
    return ut
