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
COARSE = {
 "sodermalm":   ("Södermalm", 115341),
 "vasastan":    ("Vasastan", 115349),
 "norrmalm":    ("Norrmalm", 115350),
 "ostermalm":   ("Östermalm", 115348),
 "gardet":      ("Gärdet", 115347),
 "norra_djurgarden": ("Norra Djurgården", 115354),
 "kungsholmen": ("Kungsholmen", 115353),
 "essingeoarna": ("Essingeöarna", 115345),
 "sicklaon":    ("Sicklaön", 398313),
 "bergshamra":  ("Bergshamra", 874691),
 # Tillkommen 2026-09-19 med Nybodaringen 89. Forsta objektet i Soderort.
 "hagersten_liljeholmen": ("Hägersten-Liljeholmen", 115357),
}

FINE = {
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
 # Tillkomna med den nya annonslistan. Niva vald pa samma satt som ovan: den
 # mest granulara av de namn Booli sjalv hanger pa objektet, sa lange den ger
 # en pool som gar att hamta.
 "hornstull":        ("Hornstull", 845555),
 "katarina_mosebacke": ("Katarina/Mosebacke", 874675),
 "medborgarplatsen": ("Medborgarplatsen", 378792),
 "ovre_kungsholmen": ("Övre Kungsholmen", 880478),
 "larkstaden":       ("Lärkstaden", 874696),
 "karlaplan":        ("Karlaplan", 149545),
 "nedre_gardet":     ("Nedre Gärdet", 874679),
 "stora_essingen":   ("Stora Essingen", 115343),
 "ekhagen":          ("Ekhagen", 2983),
 # Tillkommen 2026-09-18 med Hornsbergs Strand 21. Booli har tva omraden med
 # samma namn: 411448 ar gatan (33 rader pa 525 dagar, alla Hornsbergs Strand)
 # och 232571 ar stadsdelen kring den (32 rader pa 68 dagar, Franzengatan,
 # Warfvinges vag, Kellgrensgatan, Nordenflychtsvagen). Stadsdelen ar vald:
 # FIN ligger pa kvartersniva i hela tabellen, aldrig pa gatuniva, och 411448
 # skulle dessutom vara tunn. Gatans egna affarer faller anda in - de ligger i
 # 232571 ocksa, och samma-hus-regeln plockar upp dem dar.
 "hornsberg":        ("Hornsbergs Strand", 232571),
 # Tillkomna 2026-09-19 med den omlasta listan. Niva vald pa samma satt som ovan -
 # och i tva av fallen var Boolis mest granulara namn fel niva:
 #
 # arstaberg (38) och inte Nybodahojden (4523) for Nybodaringen 89. Nybodahojden ar
 # en gatupool: samtliga 34 rader pa forsta sidan ar Nybodaringen, och de spanner
 # 1038 dagar. Arstaberg bar objektets egen gata jamte kvarteret omkring den
 # (Arstaskogs vag, Jarnlundsvagen, Hildebergsvagen, Arstavagen) pa 29 dagar. Samma
 # avvagning som for hornsberg ovan, med samma slutsats.
 "arstaberg":        ("Årstaberg", 38),
 # sofo (255555) och inte katarina_sofia for Skanegatan 95. Katarina/Sofia domineras
 # av Hammarby Sjostad (Sickla Kanalgata, Hammarby Alle, Lugnets Alle) - ett annat
 # bestand och en annan prisniva an kvarteren kring Skanegatan. SoFo bar Ringvagen,
 # Kocksgatan, Bondegatan och Sodermannagatan, alltsa bostadens egna kvarter.
 "sofo":             ("SoFo", 255555),
 # ostra_kungsholmen for Kungsgatan 86 och Amarantergrand 1. Booli hanger samma tre
 # namn pa bada (Framre, Ostra och Ovre Kungsholmen); Ostra ar det som bar deras
 # kvarter (Pipersgatan, Scheelegatan, Kungsholmsgatan, Kungsholms Kyrkoplan),
 # medan Framre ligger vasterut kring Fridhemsplan.
 "ostra_kungsholmen": ("Östra Kungsholmen", 874670),
}

# objekt -> (fin pool, grov pool)
#
# Utgangna objekt star kvar. Faller en bostad ur annonslistan behalls dess
# underlag (Task.md), och da maste den fortfarande kunna slas upp har - den
# ingar i backtestet och i kallforteckningen aven nar den inte langre ingar i
# rangordningen.
OBJECT_POOL = {
 # -- aktiva, ur den sparade listan pa Booli
 "nybodaringen89":         ("arstaberg", "hagersten_liljeholmen"),
 "kungsgatan86":           ("ostra_kungsholmen", "kungsholmen"),
 "bravallagatan9b":        ("birkastan", "vasastan"),
 "skanegatan95":           ("sofo", "sodermalm"),
 "amarantergrand1":        ("ostra_kungsholmen", "kungsholmen"),
 "sanktpaulsgatan18":      ("mariatorget", "sodermalm"),
 "kvarnholmsvagen126":     ("kvarnholmen", "sicklaon"),
 "hornsbergsstrand21":     ("hornsberg", "kungsholmen"),
 "sandelsgatan23a":        ("nedre_gardet", "gardet"),
 "ekhagsvagen12":          ("ekhagen", "norra_djurgarden"),
 "eknasvagen8b":           ("stora_essingen", "essingeoarna"),
 "lindvallsgatan2":        ("hornstull", "sodermalm"),
 "dobelnsgatan87":         ("sibirien", "vasastan"),
 "artillerigatan85":       ("nedre_gardet", "gardet"),
 "riddargatan54":          ("nedre_ostermalm", "ostermalm"),
 "ostgotagatan19":         ("katarina_mosebacke", "sodermalm"),
 "karlbergsvagen78":       ("birkastan", "vasastan"),
 "alstromergatan35":       ("ovre_kungsholmen", "kungsholmen"),
 "bellmansgatan19":        ("mariatorget", "sodermalm"),
 "fleminggatan70":         ("ovre_kungsholmen", "kungsholmen"),
 "danderydsgatan28b":      ("larkstaden", "ostermalm"),
 "disponentgatan6":        ("lilla_essingen", "essingeoarna"),
 "atlasgatan20":           ("sabbatsberg", "vasastan"),
 "pipersvag165":           ("sodra_bergshamra", "bergshamra"),
 "bellmansgatan15":        ("mariatorget", "sodermalm"),
 "gotgatan69":             ("medborgarplatsen", "sodermalm"),
 "tulegatan25":            ("tule", "vasastan"),
 "heleneborgsgatan38":     ("zinkensdamm", "sodermalm"),
 "teknologgatan7c":        ("tule", "vasastan"),
 "roslagsgatan37":         ("sibirien", "vasastan"),
 "kvarngatan22":           ("mariatorget", "sodermalm"),
 "valhallavagen172":       ("karlaplan", "ostermalm"),
 "mjolnarvagen26":         ("kvarnholmen", "sicklaon"),
 "katarinabangata33":      ("tullgarden", "sodermalm"),
 # -- utgangna ur listan, underlaget behallet
 "narkesgatan2":           ("tullgarden", "sodermalm"),
 "folkungagatan118":       ("katarina_sofia", "sodermalm"),
 "bastugatan55":           ("mariatorget", "sodermalm"),
 "atlasgatan11":           ("sabbatsberg", "vasastan"),
 "robertalmstromsgatan10": ("birkastan", "vasastan"),
 "frejgatan37":            ("sibirien", "vasastan"),
 "johannesplan1":          ("city", "norrmalm"),
 "nybrogatan73a":          ("ovre_ostermalm", "ostermalm"),
 "torstenssonsgatan8":     ("nedre_ostermalm", "ostermalm"),
 "hantverkargatan81":      ("nedre_kungsholmen", "kungsholmen"),
}

# Generost sokband. Objekten ligger pa 54-112 m2 och 2-3 rok; bandet tacker alla
# med marginal sa att samma hamtning duger at alla objekt i poolen.
SOK = dict(minLivingArea=45, maxLivingArea=125, minRooms=1, maxRooms=5)

ALLA = dict(COARSE, **FINE)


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
