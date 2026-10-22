# -*- coding: utf-8 -*-
"""Faktabasen for den enskilda bostaden, i samma form som en post i facts.ALLA.

Samma falt och samma regler som i huvudprojektet, sa att modellen kan rakna pa
den utan att veta att den kommer utifran: `forening` ar det typade faltet
modellen raknar med, `UNDERHALL` ar den handavlasta tabellen over foreningens
tunga poster, och `key_figures` ar vad rapporten trycker. Skulden star darfor
pa bada stallena med flit -- se association.check().

Kallor, lasta 2026-09-22:
  - Notars annonssida (bostadsfakta, foreningsflik, budhistorik)
  - Booli, annons 6257496 (raw/obj/sannadalsvagen12.html)
  - Arsredovisning 2025 for Brf Sannadalshojden (docs/, utdrag i text/)
  - Energideklaration 2019-12-13 och stadgar registrerade 2023-01-10
"""

SLUG = "sannadalsvagen12"
LAST = "2026-09-22"

# Fin pool pa kvartersniva, grov pa stadsdelsniva -- samma regel som pools.py.
# Booli hanger fyra namn pa adressen: gatan (109316), Groendal (874646),
# Hagersten-Liljeholmen (115357) och Soderort. Gatan ar en gatupool och
# utesluts av samma skal som Nybodahojden i pools.py; Groendal ar kvarteren runt
# objektet.
FIN = "grondal"
POOL = ("Gröndal", 874646)
GROV = "hagersten_liljeholmen"

OBJECTS = dict(
    slug=SLUG,
    name="Sannadalsvägen 12, Gröndal",
    url="https://www.notar.se/kopa-bostad/objekt/5HODAU0483HG98I8",
    url_booli="https://www.booli.se/annons/6257496",
    broker="Notar (Signe Caroline Sjövall)",
    living_area=97,
    rooms=4,
    fee=6905,
    floor="1 av 3",
    build_year="1938",
    asking_price=7495000,
    published="2026-09-11",
    association="Brf Sannadalshöjden (769614-8779)",
    association_size="5 197 kvm",
    owns_land=True,
    # Hogsta bud nar sidan lastes, med tid. Budgivningen pagar, sa talet aldras
    # samma kvall -- det ar darfor det star med klockslag.
    bud=dict(belopp=9180000, tid="2026-09-22 20:52", antal=60, budgivare=6,
             forsta=(8000000, "2026-09-21 14:54")),
    # Skulden ur arsredovisningens flerarsoversikt, brutto: arsredovisningen
    # anger ingen nettoskuld, och maklaren skriver uttryckligen att bostadens
    # indirekta nettoskuld inte kunnat beraknas. Sparandet ar 2025 ars, som
    # for ovriga poster i facts.py -- ett underhallstungt ar, 2024 var 2 596.
    forening=dict(skuld_kvm=2292, sparande_kvm=263, namnare="bostadsrattsyta",
                  kalla="arsredovisning"),
    key_figures=[
        ("Räntebärande skuld / kvm bostadsrättsyta", "2 292 kr"),
        ("Fastighetslån totalt", "10 839 010 kr (2024: 16 000 000 kr)"),
        ("Kassa och bank", "2 590 633 kr (2024: 8 154 955 kr)"),
        ("Soliditet", "91 %"),
        ("Sparande / kvm totalyta", "263 kr (2024: 2 596 kr, 2023: 974 kr)"),
        ("Årsavgift / kvm bostadsrättsyta", "1 029 kr"),
        ("Genomsnittlig skuldränta", "2,64 %"),
        ("Räntekänslighet", "2,23 %"),
        ("Årets resultat", "−789 270 kr (2024: +64 754 kr)"),
        ("Andelstal", "1,9151 %"),
    ],
)

# Handavlast, som facts.MAINTENANCE. Maklarens foreningsflik och arsredovisningen
# sager samma sak dar de overlappar. Stammen: stambyte 1991 och "stamrenoverat"
# 2009, spolning 2018 och 2026 -- spolning ar inte stambyte, och 2009 ar det
# senaste arbete som ar det. Fasaden: nya fasader 2009 (lagning av gavlar 2025
# ar lopande underhall och aterstaller ingen cykel). Taket: takrenovering med ny
# takpapp 2019. Fonstren ar inte daterade i nagon kalla och lamnas okanda.
UNDERHALL = dict(stam=2009, fasad=2009, tak=2019,
                 anm="stambyte 1991, stamrenovering 2009; nya fasader 2009; tak 2019. "
                     "Fonstren ar inte daterade. Ny underhallsplan tas fram 2026")
