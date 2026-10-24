# -*- coding: utf-8 -*-
"""Rangordningen ur sina kriterier.

Fram till 2026-09-24 var rangordningen handskriven, och den har modulen varnade
nar den handskrivna ordningen sade emot sina egna kriterier. Det rackte inte:
en handskriven ordning vager kriterierna mot varandra utan att saga hur, och
nar vagningen till slut skrevs ut visade den sig vara en regel ingen bestallt
-- "en forening tva steg svagare far halla tillbaka en bostad ett steg battre
pa naturen", tillampad pa ett enda par och dessutom fel raknad, tre steg och
inte tva. En vagning som bara finns i handen gar inte att granska. Nu raknas
ordningen fram, och vikterna star i AGENTS.md (*Rangordningen*).

Varje kriterium har en skala med jamnt fordelade steg, och vikten ar poangen
for hela skalan, samst till bast. Poang per steg ar vikten delad med antalet
steg, sa att en kort skala inte vager mindre bara for att den har farre steg:
eldstaden har tre grader och naturen fem, och vikten bestammer vad de ar
vard, inte langden. Vikterna valdes 2026-09-24 genom att provas mot hela
materialet, sa att ett steg ljus ar vart 1,5 och ett steg pa vart och ett av
de ovriga 1,0 -- utom eldstaden, 1,5 for hela skalan, eftersom en fungerande
eldstad mot ingen annars vagde mer an ett steg ljus och drog ned bostader med
ljuset Utmarkt enbart for att spisen saknades.

Lika poang skiljs at kriterium for kriterium i viktordning. Tva kriterier
med samma vikt tas i AGENTS.md:s ordning, natur fore forening. (Ramen var
sista utslagsgivande kriterium till 2026-10-23, da budgeten togs bort.)

Skalorna ar ordningstal och inte matningar, och att stegen raknas lika stora
ar ett antagande. Ar det fel for ett kriterium ska skalan goras om, inte
vikten -- det ar darfor Svag-mattlig slogs ihop med Svag och Liten togs bort
ur uterummet 2026-09-24: ett steg som nastan ingen bostad har gjorde hoppet
over det dubbelt sa stort.

Eldstaden ar det enda undantaget fran de jamna stegen, och det ar ett beslut
och inte ett forbiseende: uppdragsgivarna satte 2026-09-24 en mojlig eldstad
till 1,0 och en fungerande till 1,5, sa att det mesta av vardet ligger i att
det finns en eldstad alls och resten i att den gar att elda i. Skalan skrivs
darfor 0, 2, 3 och inte 0, 1, 2 -- ett hopp over steget 1 -- sa att
points_per_step() och utslagsregeln fungerar som for de ovriga. even_steps() sager vilka
skalor som har jamna steg, sa att rapporten inte beskriver eldstaden i steg.

Svansen -- de som inte uppfyller grundkravet att foreningen ager marken -- star
dar den star av en regel och inte av sina meriter. Ett ljus som inte gar att
bedoma (Ej bedömd) gor bostaden omojlig att rakna pa, eftersom ljuset ar det
framsta kriteriet; den hamnar sist bland markagarna. En natur som inte ar
bedomd raknas daremot som Svag, pa samma satt som en forening vars skuld inte
ar last far Okänd och vager som Svag: for valet av bostad ar ovisshet en
nackdel i sig.

Omradets framtid (omrade) kom till 2026-10-24 med vikten 2: under foreningen
och uterummet, over eldstaden. Betyget raknas i common/neighbourhood.py ur
tre signaler -- beslutad tunnelbana, befolkningens utveckling och planerat
byggande -- och det paverkar bara ordningen, aldrig priset: det marknaden
redan vet om omradet star i jamforelsepriserna. En signal som inte gar att
bedoma raknas som 0 och flaggas i bostadens avsnitt.
"""
from common import neighbourhood

LIGHT ={"Utmärkt": 4, "Mycket god": 3, "God": 2, "Måttlig": 1, "Mindre god": 0}
NATURE = {"Utmärkt": 4, "Mycket god": 3, "God": 2, "Måttlig": 1, "Svag": 0, "Ej bedömd": 0}
ASSOCIATION = {"Mycket stark": 4, "Stark": 3, "Medel": 2, "Svag": 1, "Okänd": 1, "Mycket svag": 0}
OUTDOOR_SPACE = {"Stor terrass": 3, "Stor balkong": 2, "Balkong": 1, "Ingen": 0}
FIREPLACE = {"Fungerande": 3, "Möjlig": 2, "Ingen": 0}  # ojamn med flit, se ovan
NEIGHBOURHOOD = neighbourhood.SCALE
SCALE = dict(ljus=LIGHT, natur=NATURE, forening=ASSOCIATION, uterum=OUTDOOR_SPACE,
             omrade=NEIGHBOURHOOD, eldstad=FIREPLACE)

# Poang for hela skalan, samst till bast. Ordningen ar viktordningen, och det
# ar ocksa den ordning lika poang skiljs at i.
WEIGHT = {"ljus": 6, "natur": 4, "forening": 4, "uterum": 3, "omrade": 2, "eldstad": 1.5}
CRITERIA = tuple(WEIGHT)


def points_per_step(k):
    """Poang for ett steg pa kriteriet k."""
    return WEIGHT[k] / max(SCALE[k].values())


def even_steps(k):
    """Har kriteriet k jamna steg, alltsa varje steg fran 0 till det basta?"""
    return set(SCALE[k].values()) == set(range(max(SCALE[k].values()) + 1))


def grade_points(k, grad):
    """Poang for graden `grad` pa kriteriet k."""
    return points_per_step(k) * SCALE[k][grad]


def points(grader):
    """Summan for en bostad; `grader` mappar kriterium -> grad i klartext."""
    return sum(points_per_step(k) * SCALE[k][grader[k]] for k in CRITERIA)


def rank(grader, finare=None):
    """Slugs i rangordning: poang, sedan kriterierna i viktordning.

    `grader` mappar slug -> {kriterium: grad}. Sluggen sist gor ordningen
    bestamd aven for tva bostader som ar lika i allt.

    `finare` mappar slug -> {kriterium: tal} for de kriterier som har ett
    finare matt an sin grad -- foreningens poang, association.score(). Det skiljer
    bara bostader at som star lika pa graden; summan raknas pa graden ensam,
    sa att poangen inte blir en sjatte vikt. Saknas talet (Okänd) star
    bostaden efter dem som har ett: Okänd vager som Svag men ar osakrare.
    """
    finare = finare or {}

    def steg(s, k):
        f = finare.get(s, {})
        return (-SCALE[k][grader[s][k]],
                -(f[k] if f.get(k) is not None else float("-inf")) if k in f else 0)

    return sorted(grader, key=lambda s: (-round(points(grader[s]), 9),
                                         *(steg(s, k) for k in CRITERIA),
                                         s))


def amenity_contradictions(uterum, eldstad, amenities):
    """(slug, vad, handens grad) dar handavlasningen gar emot Booli utan skal.

    Boolis utrustningslista ar inte kallan till facts.OUTDOOR_SPACE och facts.FIREPLACE
    -- den sager `balcony` om en fransk balkong -- men den ar det enda andra
    stallet dar samma sak ar sagd, och ett tyst avsteg fran den ar oftare ett
    forbiseende an ett beslut. Ett avsteg ar tillatet nar posten sager varfor.

    Motsagelse ar Booli med och handen Ingen, eller Booli utan och handen
    Fungerande. Mojlig sager emot ingenting: en kakelugn som inte ar i bruk ar
    bade Boolis `fireplace` och ingen eldstad, och bada har ratt. Objekt vars
    annonssida inte redovisar nagon utrustning alls hoppas over; en tom lista
    ar *vet ej* (AGENTS.md steg 4).
    """
    ut = []
    for s, am in amenities.items():
        if not am:
            continue
        grad, _kvm, _anm, skal = uterum[s]
        booli = bool({"balcony", "patio"} & set(am))
        if not skal and booli != (grad != "Ingen"):
            ut.append((s, "uterum", grad))
        grad, _anm, skal = eldstad[s]
        booli = "fireplace" in am
        if not skal and ((booli and grad == "Ingen") or (not booli and grad == "Fungerande")):
            ut.append((s, "eldstad", grad))
    return ut
