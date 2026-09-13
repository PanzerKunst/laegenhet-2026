# -*- coding: utf-8 -*-
"""Delmarknader i tva nivaer, med Boolis egna omrades-id.

Niva valjs medvetet och inte av Boolis lista, som blandar stadsdel, forsamling,
informella kvartersnamn, gata och postnummer om vartannat (se omraden.py).

  FIN    jamforelsepoolen per objekt. Har handlas bostaden faktiskt, och det ar
         har rapportens aterkommande iakttagelse hor hemma - att Heleneborgs-
         gatan gar 25-40 % over stadsdelssnittet, att Mariatorget ligger 15-20 %
         over, att Lilla Essingen ligger ~15 % under Kungsholmen.
  GROV   stadsdelen. Anvands for den poolade regressionen, dar lutningarna halls
         gemensamma och bara omradeskonstanten far variera - samma konstruktion
         som varde.POOL_EGNAHEM i husanalysen.

Bandet i SOK ar avsiktligt generost. Det snavar av det som uppenbart inte ar
jamforbart men lamnar urvalet till modellen, som filtrerar per objekt.
"""

# omrade -> (namn, booli-id)
GROV = {
 "sodermalm":   ("Södermalm", 115341),
 "vasastan":    ("Vasastan", 115349),
 "norrmalm":    ("Norrmalm", 115350),
 "ostermalm":   ("Östermalm", 115348),
 "kungsholmen": ("Kungsholmen", 115353),
 "essingeoarna": ("Essingeöarna", 115345),
 "sicklaon":    ("Sicklaön", 398313),
 "bergshamra":  ("Bergshamra", 874691),
}

FIN = {
 "katarina_sofia":   ("Katarina/Sofia", 115358),
 "tullgarden":       ("Tullgården", 874680),
 "mariatorget":      ("Mariatorget", 874678),
 "zinkensdamm":      ("Zinkensdamm/Rosenlund", 874684),
 "sabbatsberg":      ("Sabbatsberg/Atlas", 874663),
 "birkastan":        ("Birkastan", 874666),
 "sibirien":         ("Sibirien", 874687),
 "tule":             ("Tule", 874688),
 "city":             ("City", 874683),
 "ovre_ostermalm":   ("Övre Östermalm", 874674),
 "nedre_ostermalm":  ("Nedre Östermalm", 874673),
 "nedre_kungsholmen": ("Nedre Kungsholmen", 874672),
 "lilla_essingen":   ("Lilla Essingen", 115344),
 "kvarnholmen":      ("Kvarnholmen", 416621),
 "sodra_bergshamra": ("Södra Bergshamra", 74086),
}

# objekt -> (fin pool, grov pool)
OBJEKT_POOL = {
 "folkungagatan118":       ("katarina_sofia", "sodermalm"),
 "katarinabangata33":      ("tullgarden", "sodermalm"),
 "bastugatan55":           ("mariatorget", "sodermalm"),
 "kvarngatan22":           ("mariatorget", "sodermalm"),
 "bellmansgatan15":        ("mariatorget", "sodermalm"),
 "heleneborgsgatan38":     ("zinkensdamm", "sodermalm"),
 "atlasgatan11":           ("sabbatsberg", "vasastan"),
 "robertalmstromsgatan10": ("birkastan", "vasastan"),
 "frejgatan37":            ("sibirien", "vasastan"),
 "tulegatan25":            ("tule", "vasastan"),
 "johannesplan1":          ("city", "norrmalm"),
 "nybrogatan73a":          ("ovre_ostermalm", "ostermalm"),
 "torstenssonsgatan8":     ("nedre_ostermalm", "ostermalm"),
 "hantverkargatan81":      ("nedre_kungsholmen", "kungsholmen"),
 "disponentgatan6":        ("lilla_essingen", "essingeoarna"),
 "mjolnarvagen26":         ("kvarnholmen", "sicklaon"),
 "pipersvag165":           ("sodra_bergshamra", "bergshamra"),
}

# Generost sokband. Objekten ligger pa 54-112 m2 och 2-3 rok; bandet tacker alla
# med marginal sa att samma hamtning duger at alla objekt i poolen.
SOK = dict(minLivingArea=45, maxLivingArea=125, minRooms=1, maxRooms=5)

ALLA = dict(GROV, **FIN)


def url(omrade_id, sida=1):
    """Soktraff for en delmarknad. sida ar 1-baserad.

    Blad med `page`, inte med `offset`. Booli tar emot offset i query-strangen
    utan att klaga och utan att anvanda det: GraphQL-fragan bakom sidan star kvar
    pa offset 0 och samma trettiofem rader kommer tillbaka. Med `page` stegar den
    som den ska (page=2 ger offset 35).
    """
    q = ["areaIds=%d" % omrade_id, "objectType=L%C3%A4genhet"]
    q += ["%s=%s" % (k, v) for k, v in sorted(SOK.items())]
    if sida > 1:
        q.append("page=%d" % sida)
    return "https://www.booli.se/sok/slutpriser?" + "&".join(q)
