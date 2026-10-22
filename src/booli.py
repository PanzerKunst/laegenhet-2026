# -*- coding: utf-8 -*-
"""Fetching and parsing Booli pages, with an on-disk cache.

Booli builds its pages with Next.js, so everything we need sits in a JSON
block rather than in the markup. Two things are pulled out:

  areas()   the area hierarchy for an object -- Booli mixes district, parish,
            informal neighbourhood names, street and postcode into one flat
            list, so the level has to be chosen deliberately and cannot read
            itself.
  props()   sold and listed objects in a search result. Final prices are
            recognised by primaryStatus == "Slutpris"; the rest of the hits
            are adverts.

**Booli carries that block in two shapes, and both have to be read.** Until
2026-09 the pages were Next.js Pages Router and put a normalised Apollo cache
in `<script id="__NEXT_DATA__">`; somewhere between 2026-09-20 and 2026-09-22
they became App Router, where the same objects arrive as an RSC payload split
across `self.__next_f.push([1,"..."])` calls -- JS string literals holding
numbered lines, whose bodies are plain JSON and no longer normalised. The
cache in raw/ has no expiry, so both shapes sit on disk side by side and will
keep doing so: a page fetched in August is still Pages Router and is never
re-fetched. Reading only the new shape would therefore be exactly as wrong as
reading only the old.

That is why nothing above `poster()` knows which shape it got. `poster()`
returns the same thing from both -- every dict on the page that carries a
`__typename` -- and areas(), props() and sold.from_html() filter that list on
the typename they want. The failure this prevents is not an exception: it is
`from_html()` returning None for every object at once, which refresh_listings
reports as "FEL" per object and which reads like Booli being down rather than
like a format change.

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
_PUSH = 'self.__next_f.push([1,'
_last = [0.0]


def fetch(url, cachefil, minsta=15000):
    """Fetch url into RAW/cachefile unless it is already there. Returns the text."""
    p = os.path.join(RAW, cachefil)
    if os.path.exists(p) and os.path.getsize(p) >= minsta:
        return open(p, "rb").read().decode("utf-8", "replace")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for forsok, vanta in enumerate((0,) + BACKOFF):
        if vanta:
            time.sleep(vanta)
        dt = PAUSE - (time.time() - _last[0])
        if dt > 0:
            time.sleep(dt)
        try:
            d, _ct, _fu = get(url)
            _last[0] = time.time()
            open(p, "wb").write(d)
            return d.decode("utf-8", "replace")
        except Exception as e:
            _last[0] = time.time()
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


def _js_string(text, i):
    """Laser JS-stranglitteralen som borjar pa text[i]. Returnerar (litteral, slut).

    Skrivs for hand och inte som reguljart uttryck darfor att nyttolasten ar
    tiotusentals tecken lang och full av bade escapade citattecken och
    escapade bakstreck -- ett uttryck som tar fel pa dem klipper strangen mitt
    i och ger halva sidan utan att saga ifran.
    """
    j = i + 1
    while j < len(text):
        c = text[j]
        if c == "\\":
            j += 2
            continue
        if c == '"':
            return text[i:j + 1], j + 1
        j += 1
    raise ValueError("oavslutad stranglitteral i RSC-nyttolasten")


def _flight(html):
    """RSC-nyttolasten, hopfogad ur alla self.__next_f.push([1,"...")-anrop.

    Nyttolasten ar styckad efter hur servern skickade den och inte efter var
    objekten slutar, sa ett varde kan ligga over tva push-anrop. Den maste
    darfor fogas ihop fore tolkning.
    """
    ut = []
    k = 0
    while True:
        k = html.find(_PUSH, k)
        if k < 0:
            break
        q = html.find('"', k + len(_PUSH))
        if q < 0:
            break
        try:
            lit, k = _js_string(html, q)
            ut.append(json.loads(lit))
        except ValueError:
            break
    return "".join(ut)


def _flight_values(html):
    """De JSON-varden RSC-nyttolastens numrerade rader bar.

    Varje rad ar "<id>:<json>". Raderna som inte ar JSON ar React-element och
    inbakade skript -- de hoppas over tysta, for de bar inga data vi vill at.
    """
    ut = []
    for rad in _flight(html).split("\n"):
        huvud, _, kropp = rad.partition(":")
        if not kropp or huvud.strip() == "":
            continue
        try:
            ut.append(json.loads(kropp))
        except ValueError:
            continue
    return ut


def _flatten(v, ut):
    """Samlar varje dict med __typename ur ett godtyckligt djupt varde."""
    if isinstance(v, dict):
        if v.get("__typename"):
            ut.append(v)
        for x in v.values():
            _flatten(x, ut)
    elif isinstance(v, list):
        for x in v:
            _flatten(x, ut)


def poster(html):
    """Alla typade poster pa sidan, oavsett vilken Next.js-skepnad den har.

    Pages Router gav en normaliserad Apollo-karta -- varje post for sig, med
    __ref-lankar emellan. App Router ger hela trad, sa samma post kan ligga
    inbaddad i en annan. Bada plattas darfor ut till en lista: den som soker
    en typ soker igenom listan, och ingen behover veta vilken sida hen fick.
    """
    if _NEXT.search(html):
        return [v for v in _state(html).values() if isinstance(v, dict) and v.get("__typename")]
    ut = []
    for v in _flight_values(html):
        _flatten(v, ut)
    return ut


def areas(html):
    """[(name, id)] for the object's area hierarchy, as Booli reports it."""
    ut = []
    for v in poster(html):
        if v.get("__typename") != "Area_V3" or not v.get("name"):
            continue
        ident = str(v.get("id") or v.get("booliId") or "")
        # App Router upprepar omradet som ren etikett under primaryArea, utan
        # id. Ett omrade utan id gar inte att valja pool pa, och namnet finns
        # anda i listan med sitt id.
        if not ident:
            continue
        par = (v["name"], ident)
        if par not in ut:
            ut.append(par)
    return ut


def props(html, final_price_only=True):
    """Traffar i en soklista. dataPoints plattas ut till egna falt."""
    ut = []
    for v in poster(html):
        if v.get("__typename") != "ListableProperty":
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
