# -*- coding: utf-8 -*-
"""Gor om Boolis visningstext till tal.

Boolis dataPoints ar formaterade for ogat, inte for rakning: "75 m²",
"2,5 rum", "vån 1,5", "8 525 000 kr", allt med hardt mellanslag som
tusenavskiljare och decimalkomma. Har blir de float och int en gang, sa att
ingen annan modul behover kanna till formatet.

Vaningsplan ar det falt som kraver mest forsiktighet. Booli skriver "vån 4",
men ocksa "vån 1,5" (souterrang eller halvplan) och "vån 4 av 5". Vaningen
tolkas som tal, och totalantalet plan tas till vara nar det finns - det ar
skillnaden mellan en fjarde vaning av fem och en fjarde vaning av sju, och just
den skillnaden ar vad kravlistan efterfragar.
"""
import re

_NBSP = " "


def _tal(s):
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
    boa = _tal(delar[0])
    bia = _tal(delar[1]) if len(delar) > 1 and "+" in t else None
    return boa, bia


def rum(s):
    """'2,5 rum' -> 2.5"""
    return _tal(s)


def price(s):
    """'8 525 000 kr' -> 8525000. 'Pris ej angivet' -> None."""
    v = _tal(s)
    return int(v) if v and v > 10000 else None


_GATUPLAN = re.compile(r"gatuplan|bottenv[åa]ning|entr[ée]plan|souterr[äa]ng", re.I)


def floor(s):
    """Vaningsplan och husets totala antal plan, sa langt texten racker till.

    Klarar bade Boolis 'vån 4' och maklarnas fritext: '4 av 5', '5 tr',
    '4 tr (av minst 5 + vind)', '1 (av okänt antal)', 'Gatuplan'. Det sista ar
    inte en saknad uppgift utan planet noll, och det ar viktigt att halla isar:
    en bottenvaning ska fa avdraget, inte falla ur justeringen helt.
    """
    if not s:
        return None, None
    t = str(s).replace(_NBSP, " ")
    if _GATUPLAN.search(t):
        return 0.0, None
    # totalt antal plan: 'av 5', men inte 'av okänt' eller 'av minst 5'
    plan = None
    m_plan = re.search(r"\bav\s+(?:minst\s+)?(\d+)", t, re.I)
    if m_plan and not re.search(r"\bav\s+ok[äa]nt", t, re.I):
        plan = int(m_plan.group(1))
        if re.search(r"\bav\s+minst\b", t, re.I):
            plan = None          # 'minst 5' ar en undre grans, inte ett antal
    # sjalva vaningen: forsta talet, eventuellt efter 'vån'
    m = re.search(r"v[åa]n\s*(-?\d+(?:[.,]\d+)?)", t, re.I)         or re.search(r"^\s*(-?\d+(?:[.,]\d+)?)", t)
    if not m:
        return None, plan
    return _tal(m.group(1)), plan


def date_of(s):
    """'2026-09-12' -> '2026-09-12'. Annat (t.ex. 'Inkommet idag') -> None."""
    if not s:
        return None
    m = re.match(r"\s*(\d{4})-(\d{2})-(\d{2})", str(s))
    return m.group(0).strip() if m else None


def row(r):
    """En Booli-traff -> normaliserad dict, eller None om den saknar det vasentliga."""
    boa, bia = area(r.get("livingArea") or r.get("livingAndAdditionalArea"))
    van, plan = floor(r.get("floor"))
    d = date_of(r.get("datum"))
    p = price(r.get("pris"))
    if not (boa and p and d):
        return None
    return dict(adress=(r.get("titel") or "").strip(), datum=d, pris=p,
                boa=boa, bia=bia, rum=rum(r.get("rooms")),
                vaning=van, plan=plan, url=r.get("url"),
                kvm=p / boa if boa else None)
