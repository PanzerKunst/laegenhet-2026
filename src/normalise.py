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
