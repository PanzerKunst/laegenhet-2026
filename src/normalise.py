# -*- coding: utf-8 -*-
"""Turns Booli's display text into numbers.

Booli's dataPoints are formatted for the eye, not for arithmetic: "75 m²",
"2,5 rum", "vån 1,5", "8 525 000 kr", all with a non-breaking space as the
thousands separator and a decimal comma. Here they become float and int once,
so that no other module has to know the format.

The floor is the field that needs most care. Booli writes "vån 4", but also
"vån 1,5" (lower ground or half-landing) and "vån 4 av 5". The floor is parsed
as a number, and the total number of floors is kept where it exists -- that is
the difference between a fourth floor of five and a fourth floor of seven, and
that difference is what the brief asks about.
"""
import re
import json
import datetime

_NBSP = " "


def _number(s):
    if s is None:
        return None
    s = str(s).replace(_NBSP, " ").replace(" ", "").replace(",", ".")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    return float(m.group(0)) if m else None


def area(s):
    """'75 m²' -> 75.0.  '80 + 35 m²' -> (80.0, 35.0) summeras inte har."""
    if not s:
        return None, None
    t = str(s).replace(_NBSP, " ")
    delar = re.findall(r"\d+(?:[.,]\d+)?", t)
    if not delar:
        return None, None
    boa = _number(delar[0])
    bia = _number(delar[1]) if len(delar) > 1 and "+" in t else None
    return boa, bia


def rooms(s):
    """'2,5 rum' -> 2.5"""
    return _number(s)


def price(s):
    """'8 525 000 kr' -> 8525000. 'Pris ej angivet' -> None."""
    v = _number(s)
    return int(v) if v and v > 10000 else None


_STREET_LEVEL = re.compile(r"gatuplan|bottenv[åa]ning|entr[ée]plan|souterr[äa]ng", re.I)


def floor(s):
    """The floor and the building's total number of floors, as far as the text allows.

    Handles both Booli's 'vån 4' and the brokers' free text: '4 av 5', '5 tr',
    '4 tr (av minst 5 + vind)', '1 (av okänt antal)', 'Gatuplan'. That last is
    not a missing value but floor zero, and the two must be kept apart: a
    ground floor should take the deduction, not fall out of the adjustment
    entirely.
    """
    if not s:
        return None, None
    t = str(s).replace(_NBSP, " ")
    if _STREET_LEVEL.search(t):
        return 0.0, None
    # total number of floors: 'av 5', but not 'av okänt' or 'av minst 5'
    plan = None
    m_plan = re.search(r"\bav\s+(?:minst\s+)?(\d+)", t, re.I)
    if m_plan and not re.search(r"\bav\s+ok[äa]nt", t, re.I):
        plan = int(m_plan.group(1))
        if re.search(r"\bav\s+minst\b", t, re.I):
            plan = None          # 'minst 5' is a lower bound, not a count
    # the floor itself: the first number, possibly after 'vån'
    m = re.search(r"v[åa]n\s*(-?\d+(?:[.,]\d+)?)", t, re.I)         or re.search(r"^\s*(-?\d+(?:[.,]\d+)?)", t)
    if not m:
        return None, plan
    return _number(m.group(1)), plan


def date_of(s):
    """'2026-09-12' -> '2026-09-12'. Annat (t.ex. 'Inkommet idag') -> None."""
    if not s:
        return None
    m = re.match(r"\s*(\d{4})-(\d{2})-(\d{2})", str(s))
    return m.group(0).strip() if m else None


def row(r):
    """A Booli hit -> a normalised dict, or None if it lacks the essentials."""
    boa, bia = area(r.get("livingArea") or r.get("livingAndAdditionalArea"))
    van, plan = floor(r.get("floor"))
    d = date_of(r.get("datum"))
    p = price(r.get("pris"))
    if not (boa and p and d):
        return None
    return dict(adress=(r.get("titel") or "").strip(), datum=d, pris=p,
                boa=boa, bia=bia, rum=rooms(r.get("rooms")),
                vaning=van, plan=plan, url=r.get("url"),
                kvm=p / boa if boa else None)


def sale_key(r):
    """One sale, however Booli spelled its address the day the page was read.

    Booli writes the same street differently from one fetch to the next
    ("Arstaskogs vag 14" / "Arstaskogs Vag 14": same flat, same day, same
    price). Keyed on the address as written, a pool refresh took the second
    spelling for a new sale and kept both: on 2026-12-17 the pools held 27 such
    pairs, and each counted twice among the comparables -- twice in the
    quartiles, and one place fewer under the cap. Case and runs of spaces are
    ignored; date and price keep a resale of the flat a sale of its own.

    Not the Booli url: the same flat can turn up under /bostad/ one day and
    /annons/ another, and a url key would make the duplicates it was meant to
    stop.
    """
    return " ".join(r["adress"].split()).casefold(), r["datum"], r["pris"]


# Two listings of one flat at one price, this many days apart at the most, are one
# sale under two of Booli's pages. Further apart they are kept as two.
SAME_SALE_DAYS = 20


def _residence(r):
    """Booli's id for the flat itself, or None when the row is only an /annons/ page."""
    u = r.get("url") or ""
    return u if u.startswith("/bostad/") else None


def same_sale(a, b):
    """Are two rows one sale that Booli has dated, priced or listed differently?

    sale_key() settles the spelling. What is left is the sale whose date moved
    between two fetches (Malmgardsvagen 10: 30 October read on 2026-11-08, 29
    October on 2026-12-12, same page and price), so that a refresh took it for a
    new one. On 2026-12-18 the pools held 20 such rows. They matter most in an
    association, where two sales weigh four times and one weighs twice: one
    sale read twice would pass for two.

    Same address, and either
    - the same page with the same price or the same day (a date or a price
      corrected; a resale has a new price and a new day), or
    - two pages with the same price, area and known floor within SAME_SALE_DAYS,
      unless both are residence pages, which are then two different flats.
    """
    ka, kb = sale_key(a), sale_key(b)
    if ka[0] != kb[0]:
        return False
    if ka == kb and a["boa"] == b["boa"] and a.get("vaning") == b.get("vaning"):
        return True
    if a.get("url") and a.get("url") == b.get("url"):
        return a["pris"] == b["pris"] or a["datum"] == b["datum"]
    if _residence(a) and _residence(b):
        return False
    days = abs((datetime.date.fromisoformat(a["datum"])
                - datetime.date.fromisoformat(b["datum"])).days)
    return (a["pris"] == b["pris"] and a["boa"] == b["boa"]
            and a.get("vaning") is not None and a.get("vaning") == b.get("vaning")
            and days <= SAME_SALE_DAYS)


def unique(rows):
    """The rows with each sale once, in the order given.

    The earliest date is kept, as the house analysis does; of two rows with the
    same date the last, which is the latest fetch's (fetch_sold_prices._merge).
    """
    by_address = {}
    for i, r in enumerate(rows):
        groups = by_address.setdefault(sale_key(r)[0], [])
        hit = next((g for g in groups if any(same_sale(rows[j], r) for j in g)), None)
        if hit is None:
            groups.append([i])
        else:
            hit.append(i)
    keep = {min(g, key=lambda i: (rows[i]["datum"], -i))
            for groups in by_address.values() for g in groups}
    return [r for i, r in enumerate(rows) if i in keep]


def read_pools(path):
    """raw/slutpriser.json with each sale once in each pool. Every price reads it here."""
    with open(path, encoding="utf-8") as f:
        pd = json.load(f)
    return {k: dict(v, rader=unique(v["rader"])) for k, v in pd.items()}


def each_sale_once(pooldata, keys=None):
    """{pool: rows} with each sale in one pool only, the smallest of those it is in.

    Booli's areas overlap on purpose: SoFo and Tullgarden lie inside
    Katarina/Sofia, and a flat must find its neighbours in its own pool whichever
    it is. But what is measured over several pools together -- the price index,
    k_boa and the pooled overbids -- counted about 1 500 sales two or three times
    (found 2026-12-18; uppdragsgivarens beslut the same day: once). The smallest
    pool keeps the sale because it describes the place best. keys limits it to
    the pools the figure reads, so that no sale is lost to a pool outside them.
    """
    keys = list(pooldata if keys is None else keys)
    out, seen = {}, {}
    for k in sorted(keys, key=lambda k: (len(pooldata[k]["rader"]), k)):
        kept = []
        for r in pooldata[k]["rader"]:
            others = seen.setdefault(sale_key(r)[0], [])
            if not any(pool != k and same_sale(o, r) for pool, o in others):
                kept.append(r)
            others.append((k, r))
        out[k] = kept
    return {k: out[k] for k in keys}
