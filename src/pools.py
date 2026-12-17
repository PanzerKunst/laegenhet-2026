# -*- coding: utf-8 -*-
"""Submarkets at two levels, using Booli's own area ids.

The level is chosen deliberately and not by Booli's list, which mixes
district, parish, informal neighbourhood names, street and postcode together
(see areas.py).

  FINE     the comparable pool per object. This is where the property actually
           trades, and where the report's recurring observation belongs -- that
           Heleneborgsgatan runs 25-40 % above the district average, that
           Mariatorget sits 15-20 % above, that Lilla Essingen sits ~15 % below
           Kungsholmen.
  COARSE   the district. Used for the pooled regression, where the slopes are
           held common and only the area constant is allowed to vary -- the
           same construction as valuation.POOLED_AREAS in the house analysis.

The band in SOK is deliberately generous. It trims what is obviously not
comparable but leaves the selection to the model, which filters per object.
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
 # Tillkommen 2026-10-01 med Rorgangargatan 11, och med samma id som den fina poolen:
 # Hammarby Sjostad ar Boolis stadsdel och samtidigt det finaste namn Booli hanger pa
 # adressen. En egen grov pool och inte sicklaon, som Booli ocksa anger: k_for_group
 # lanar lutningen fran forsta fina poolen under den grova, och under sicklaon ar det
 # kvarnholmen.
 "hammarby_sjostad": ("Hammarby Sjöstad", 2476),
 # Tillkommen 2026-10-08 med Gronviksvagen 191, urvalets forsta bostad i Bromma.
 "bromma":      ("Bromma", 115355),
 # Tillkomna 2026-10-21 med Asvagen 2, Vasavagen 26 och Tottvagen 12, urvalets forsta
 # bostader i Solna, och med Stockholmsvagen 22, den forsta i Enskede. Bada ar Boolis
 # kommun- respektive stadsdelsomrade pa adresserna.
 "solna":       ("Solna", 35),
 "enskede_arsta_vantor": ("Enskede-Årsta-Vantör", 931059),
 # Tillkommen 2026-10-24 med Skanorvagen 3 och 7 och Pelargatan 11, urvalets forsta
 # bostader i Skarpnacks stadsdelsomrade -- Boolis stadsdelsomrade pa adresserna, av samma
 # skal som enskede_arsta_vantor.
 "skarpnack":   ("Skarpnäck", 931058),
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
 # Added with the new listing list. The level is chosen the same way as above:
 # the most granular of the names Booli itself hangs on the object, as long as
 # it yields a pool that can actually be fetched.
 "hornstull":        ("Hornstull", 845555),
 "katarina_mosebacke": ("Katarina/Mosebacke", 874675),
 "medborgarplatsen": ("Medborgarplatsen", 378792),
 "ovre_kungsholmen": ("Övre Kungsholmen", 880478),
 "larkstaden":       ("Lärkstaden", 874696),
 "karlaplan":        ("Karlaplan", 149545),
 "nedre_gardet":     ("Nedre Gärdet", 874679),
 "stora_essingen":   ("Stora Essingen", 115343),
 "ekhagen":          ("Ekhagen", 2983),
 # Added 2026-09-18 with Hornsbergs Strand 21. Booli has two areas with the
 # same name: 411448 is the street (33 rows over 525 days, all Hornsbergs
 # Strand) and 232571 is the district around it (32 rows over 68 days,
 # Franzengatan,
 # Warfvinges vag, Kellgrensgatan, Nordenflychtsvagen). Stadsdelen ar vald:
 # FIN ligger pa kvartersniva i hela tabellen, aldrig pa gatuniva, och 411448
 # skulle dessutom vara tunn. Gatans egna affarer faller anda in - de ligger i
 # 232571 as well, and the same-building rule picks them up there.
 "hornsberg":        ("Hornsbergs Strand", 232571),
 # Added 2026-09-19 with the re-read list. The level is chosen the same way as
 # above -- and in two of the cases Booli's most granular name was the wrong
 # level:
 #
 # arstaberg (38) and not Nybodahojden (4523) for Nybodaringen 89. Nybodahojden
 # is a street pool: all 34 rows on the first page are Nybodaringen, and they
 # span
 # 1038 dagar. Arstaberg bar objektets egen gata jamte kvarteret omkring den
 # (Arstaskogs vag, Jarnlundsvagen, Hildebergsvagen, Arstavagen) pa 29 dagar. Samma
 # trade-off as for hornsberg above, with the same conclusion.
 "arstaberg":        ("Årstaberg", 38),
 # sofo (255555) and not katarina_sofia for Skanegatan 95. Katarina/Sofia is
 # dominated by Hammarby Sjostad (Sickla Kanalgata, Hammarby Alle, Lugnets
 # Alle) -- a different
 # bestand och en annan prisniva an kvarteren kring Skanegatan. SoFo bar Ringvagen,
 # Kocksgatan, Bondegatan och Sodermannagatan, alltsa bostadens egna kvarter.
 "sofo":             ("SoFo", 255555),
 # ostra_kungsholmen for Kungsgatan 86 och Amarantergrand 1. Booli hanger samma tre
 # name on both (Framre, Ostra and Ovre Kungsholmen); Ostra is the one carrying
 # their
 # kvarter (Pipersgatan, Scheelegatan, Kungsholmsgatan, Kungsholms Kyrkoplan),
 # medan Framre ligger vasterut kring Fridhemsplan.
 "ostra_kungsholmen": ("Östra Kungsholmen", 874670),
 # Added 2026-09-20 with the re-read list. Both are chosen the same way as
 # above: the most granular of Booli's own names that still yields a pool
 # worth fetching.
 #
 # hagastaden (96512) for Norra Stationsgatan 62B. The alternative was the
 # street itself (Norra Stationsgatan, 125438). Hagastaden bar 34 affarer pa
 # 77 dagar och bestar av kvarteren runt objektet -- Torsplan, Sonja
 # Kovalevskys gata, Gavlegatan, Hagaesplanaden, Norra Stationsgatan -- alltsa
 # samma nyproduktion fran samma ar. Det ar ovanligt for en fin pool att vara
 # sa homogen, och har ar det en fordel: bostaden ar sjalv nyproduktion, och
 # Vasastans sekelskifte ar en samre jamforelse an grannkvarteret.
 "hagastaden":       ("Hagastaden", 96512),
 # hagamalm (874686) for Hagagatan 14. Boolis mest granulara namn pa objektet
 # utover gatan sjalv, och poolen ar tat: 35 affarer pa 18 dagar, med
 # Upplandsgatan, Hagagatan, Tre Liljor, Frejgatan, Vastmannagatan och
 # Surbrunnsgatan -- kvarteren kring Odenplan norrut. Sibirien ligger oster om
 # dem och tule soder om; hagamalm ar objektets egna kvarter.
 "hagamalm":         ("Hagamalm", 874686),
 # Tillkommen 2026-09-22 med Sandhamnsgatan 75C. Ovre Gardet ar Boolis mest
 # granulara namn pa adressen utover gatan, och poolen ar bade tat och
 # narbelagen: 35 affarer pa 75 dagar, med Sandhamnsgatan, Rindogatan,
 # Furusundsgatan, Kampementsgatan och Osthammarsgatan -- alltsa kvarteren
 # runt objektet. nedre_gardet, som artillerigatan85 och sandelsgatan23a
 # delar, ligger soder om Tessinparken och bar ett annat bestand.
 "ovre_gardet":      ("Övre Gärdet", 874685),
 # Tillkommen 2026-09-23 med Formansvagen 21. Liljeholmskajen och inte
 # Sjovikshojden (392840), som Booli ocksa hanger pa adressen: Sjovikshojden
 # spiller over pa Arstaskogs vag, Hildebergsvagen och Nybodaringen, alltsa
 # arstaberg-poolens kvarter och ett annat bestand. Liljeholmskajen bar 35
 # affarer pa 70 dagar och bara kajens nyproduktion -- Oskarslundsbacken,
 # Marieviksgatan, Vingardsgatan, Ekfatsgatan och Blekegatan, som ar foreningens
 # egen adress.
 "liljeholmskajen":  ("Liljeholmskajen", 828558),
 # Tillkomna 2026-09-24. Stadshagen for Ekedalsgatan 10 ar det senare av de tva
 # id Booli hanger pa adressen under det namnet. 880476 ar en bred lokalitet som
 # soker over hela vastra Kungsholmen -- Fridhemsgatan, Fleminggatan, Sankt
 # Goransgatan -- och bar 33 affarer pa 19 dagar; 977444 bar Kristinebergsvagen,
 # Kellgrensgatan och Warfvinges vag, alltsa kvarteren kring objektet, och 32
 # affarer pa 55 dagar. Lindhagen (880477) ar samma breda lokalitet under ett
 # annat namn.
 "stadshagen":       ("Stadshagen", 977444),
 # Nacka Strand och inte Sicklaon, som ar hela Nackas vastra halva. Poolen bar
 # 34 affarer pa 72 dagar, varav tio pa objektets egen gata, och i ovrigt
 # Fyrspannsvagen, Augustendalsvagen och Landavagen -- Nacka Strands kvarter.
 "nacka_strand":     ("Nacka Strand", 930508),
 # Tillkomna 2026-09-25. Fredhall for Lilla Vasterbron 10 ar Boolis mest
 # granulara namn pa adressen utover gatan; Framre Kungsholmen (826197), som
 # Booli ocksa hanger dit, ar den breda lokaliteten over hela vastra halvan av
 # on och delas redan av ostra_kungsholmen-objekten under ett annat namn.
 "fredhall":         ("Fredhäll", 874667),
 # Sodra Station for Skoldgatan 5 -- det enda namn Booli hanger pa adressen
 # mellan gatan och Sodermalm. Zinkensdamm/Rosenlund (874684), som
 # heleneborgsgatan38 har, ligger vaster om Ringvagens kurva och ar inte ett
 # av objektets egna namn.
 "sodra_station":    ("Södra Station", 905784),
 # Tillkommen 2026-09-28 med Sjobjornsvagen 12. Grondal ar Boolis mest
 # granulara namn pa adressen utover gatan och den enda av dem som ar ett
 # kvarter och inte hela stadsdelen Hagersten-Liljeholmen.
 "grondal":          ("Gröndal", 874646),
 # Tillkommen 2026-10-01 med Rorgangargatan 11. Booli hanger bara gatan, Hammarby
 # Sjostad och den breda Katarina/Sofia pa adressen; katarina_sofia blandar
 # Sjostadens nyproduktion med SoFo:s sekelskifte, och en fjardedel av bostadens
 # jamforelseobjekt kom darifran.
 "hammarby_sjostad": ("Hammarby Sjöstad", 2476),
 # Tillkommen 2026-10-08 med Gronviksvagen 191. Nockeby ar Boolis mest granulara
 # kvartersnamn pa adressen; Sodra Bromma (982091) ar hela stadsdelsomradet och
 # Vasterled (9033) ett forsamlingsnamn som spanner fran Alvik till Nockeby.
 "nockeby":          ("Nockeby", 874657),
 # Tillkommen 2026-10-12 med Havsfruvagen 4. Smedslatten ar Boolis mest granulara
 # kvartersnamn pa adressen; Sodra Bromma (982091) ar hela stadsdelsomradet och
 # Vasterled (9033) samma forsamlingsnamn som for Nockeby.
 "smedslatten":      ("Smedslätten", 71747),
 # Tillkommen 2026-10-16 med Tjurbergsgatan 34. Helgalunden ar det enda namn Booli
 # hanger pa adressen mellan gatan och Sodermalm, och bestandet ar kvarterets egna
 # 1920- och 30-talshus. Poolen ar tunn -- 35 affarer pa 502 dagar -- och det ar
 # tidsfonstret och inte bandet som far ge efter; tullgarden ligger tvars over
 # Ringvagen och ar inte ett av objektets egna namn.
 "helgalunden":      ("Helgalunden", 351791),
 # Tillkomna 2026-10-21 med listlasningen. Samma regel som ovan: Boolis mest granulara
 # kvartersnamn pa adressen utover gatan.
 #
 # rasunda for Asvagen 2, Vasavagen 26 och Tottvagen 12 -- alla tre bar Rasunda
 # (874689) som enda namn mellan gatan och kommunen; Gamla Rasunda och Solna-Rasunda
 # ar anvandardefinierade omraden.
 "rasunda":          ("Råsunda", 874689),
 # aspudden for Sigurd Rings gata 6 och midsommarkransen for Radiusbacken 23: de enda
 # kvartersnamnen Booli hanger pa adresserna mellan gatan och Hagersten-Liljeholmen.
 "aspudden":         ("Aspudden", 874661),
 "midsommarkransen": ("Midsommarkransen", 874697),
 # enskede for Stockholmsvagen 22. Gamla Enskede (1454) ar ett anvandardefinierat omrade;
 # Enskede ar Boolis lokalitet.
 "enskede":          ("Enskede", 874647),
 # kristineberg (977443) for Olof Dalins vag 16, av samma skal som stadshagen (977444):
 # det senare av de tva id Booli hanger pa adressen under namnet, som bar kvarteret
 # och inte hela vastra Kungsholmen.
 "kristineberg":     ("Kristineberg", 977443),
 # Tillkommen 2026-10-24 med Skanorvagen 3 och 7 (Bjorkhagen) och Pelargatan 11
 # (Skarmarbrink). Bada bar Hammarbyhojden (874652) som Boolis kvartersnamn mellan gatan
 # och stadsdelen; Bjorkhagen (1434) ar ett anvandardefinierat omrade och Skarmarbrink
 # (74979) och Johanneshov (874645) bar bara den ena av adresserna.
 "hammarbyhojden":   ("Hammarbyhöjden", 874652),
 "reimersholme":     ("Reimersholme", 115342),
 # Tillkommen 2026-10-27 med Riksdalervagen 16. Booli hanger inget kvartersnamn pa adressen
 # mellan gatan och Hagersten-Liljeholmen; Hagerstensasen (30) ar Boolis lokalitet, av samma
 # skal som enskede, och Telefonplan (1521) ar ett anvandardefinierat omrade.
 "hagerstensasen":   ("Hägerstensåsen", 30),
 # Tillkomna 2026-11-26 med listlasningen. Samma regel som ovan: Boolis lokalitet pa adressen
 # mellan gatan och stadsdelsomradet.
 #
 # vastertorp (1425) for Vasaloppsvagen 118 -- den enda lokaliteten Booli hanger pa adressen;
 # Hagerstensasen (30) ligger ostlig granne och ar inte ett av objektets namn.
 # arsta (874649) for Skontorpsvagen 9. Arstaberg (38), som Siljansvagen 73A har, ar ett
 # anvandardefinierat omrade kring pendeltagsstationen och hanger inte pa adressen.
 # hagersten (874658) for Klubbacken 45. Axelsberg (25050) och Malarhojden (318143) ar
 # anvandardefinierade; Hagersten ar Boolis lokalitet for Malarhojden och Axelsberg.
 "vastertorp":       ("Västertorp", 1425),
 "arsta":            ("Årsta", 874649),
 "hagersten":        ("Hägersten", 874658),
 # Tillkommen 2026-12-04 med Atlasvagen 31. Sickla (6558) ar Boolis kvartersnamn pa
 # adressen mellan gatan och Sicklaon; Tallbacken (386035) ar ett anvandardefinierat
 # omrade kring ett par gator, och Sicklaon ar hela Nackas vastra halva.
 "sickla":           ("Sickla", 6558),
 # Tillkommen 2026-12-12 med Sockerbruksgrand 10. Tantolunden (888627) ar Boolis mest
 # granulara namn pa adressen mellan gatan och Sodermalm; Hogalid (849853) ar hela
 # forsamlingen fran Hornstull till Zinkensdamm. Varken hornstull eller zinkensdamm
 # hanger pa adressen, och bestandet -- 1960-talets lamellhus vid Tantolunden -- ar
 # ett annat an sekelskifteskvarteren norr om Ringvagen.
 "tantolunden":      ("Tantolunden", 888627),
 # Tillkommen 2026-12-16 med Katrinebergsbacken 36. Liljeholmen (874654) ar Boolis enda
 # namn pa adressen mellan gatan (Katrinebergsbacken) och Hagersten-Liljeholmen; Soderort
 # ar anvandardefinierat och hela soder. Liljeholmskajen (828558) hanger inte pa adressen
 # och bar bara kajens nyproduktion, inte 1990-talets hus pa Liljeholmsberget.
 "liljeholmen":      ("Liljeholmen", 874654),
}

# objekt -> (fin pool, grov pool)
#
# Utgangna objekt star kvar. Faller en bostad ur annonslistan behalls dess
# evidence (AGENTS.md), and then it must still be lookupable here -- it is part
# of the backtest and of the source list even when it is no longer part of
# rangordningen.
OBJECT_POOL = {
 # -- tillkomna med lasningen av listan Lagenheter 4 december 2026, valda ur Boolis
 # omradeshierarki pa annonssidan. Tegelviksgatan 38 far Katarina/Sofia som grannen
 # Barnangsgrand 4 i samma forening; Atlasvagen 31 far den nya fina poolen Sickla.
 "vanskapsvagen36vaning3":  ("stora_essingen", "essingeoarna"),
 "grondalsvagen120":        ("grondal", "hagersten_liljeholmen"),
 "virkesvagen15":           ("hammarby_sjostad", "hammarby_sjostad"),
 "tegelviksgatan38":        ("katarina_sofia", "sodermalm"),
 "arbetargatan34":          ("ovre_kungsholmen", "kungsholmen"),
 "atlasvagen31":            ("sickla", "sicklaon"),
 # -- tillkomna med lasningen av listan Lagenheter 2 december 2026, valda ur Boolis
 # omradeshierarki pa annonssidan. Alla i befintliga fina pooler; inget nytt beslut i
 # pool_regression. Rosenlundsgatan 28A ligger i hornet mot Wollmar Yxkullsgatan och far
 # Mariatorget, som Booli anger, liksom grannen Wollmar Yxkullsgatan 10.
 "sandhamnsgatan42a":       ("ovre_gardet", "gardet"),
 "fridhemsgatan15":         ("nedre_kungsholmen", "kungsholmen"),
 "gjorwellsgatan17":        ("fredhall", "kungsholmen"),
 "kungsholmsstrand109":     ("ovre_kungsholmen", "kungsholmen"),
 "sigurdringsgata5":        ("aspudden", "hagersten_liljeholmen"),
 "wollmaryxkullsgatan10":   ("mariatorget", "sodermalm"),
 "rosenlundsgatan28a":      ("mariatorget", "sodermalm"),
 "upplandsgatan46":         ("tule", "vasastan"),
 # -- tillkomna med lasningen av listan Lagenheter 28 november 2026, valda ur Boolis
 # omradeshierarki pa annonssidan. Alla i befintliga fina pooler; inget nytt beslut i
 # pool_regression. Bohusgatan 37 ligger i bade Katarina/Sofia och Tullgarden; Tullgarden
 # ar den finare, som for Gotgatan 106 och 116.
 "hornsgatan153":           ("hornstull", "sodermalm"),
 "wennerbergsgatan6bvaning6": ("fredhall", "kungsholmen"),
 "wennerbergsgatan6bvaning5": ("fredhall", "kungsholmen"),
 "skedviksvagen1":          ("arsta", "enskede_arsta_vantor"),
 "grenljusbacken21":        ("grondal", "hagersten_liljeholmen"),
 "arstavagen29":            ("arsta", "enskede_arsta_vantor"),
 "karlbergsvagen67":        ("birkastan", "vasastan"),
 "bohusgatan37":            ("tullgarden", "sodermalm"),
 "sysslomansgatan22":       ("nedre_kungsholmen", "kungsholmen"),
 # Ada Nilssons gata 5 star i Fruangen (Muffen 3), men Boolis och maklarens kartpunkt och
 # Boolis omradeshierarki pa annonssidan pekar pa Mariaberget pa Sodermalm. Fruangen ar
 # ingen pool an; Vastertorp ar grannomradet och den narmaste befintliga poolen. Valt for
 # hand 2026-11-28, medan Booli blockerar skripten.
 "adanilssonsgata5":        ("vastertorp", "hagersten_liljeholmen"),
 # -- tillkomna med lasningen av listan Lagenheter 26 november 2026, valda ur Boolis
 # omradeshierarki pa annonssidan. Tre nya fina pooler (se FINE); ovriga i befintliga.
 "vasaloppsvagen118":       ("vastertorp", "hagersten_liljeholmen"),
 "skontorpsvagen9":         ("arsta", "enskede_arsta_vantor"),
 "klubbacken45":            ("hagersten", "hagersten_liljeholmen"),
 "vindragarvagen4":         ("reimersholme", "sodermalm"),
 "gotgatan106":             ("tullgarden", "sodermalm"),
 "midsommarvagen31":        ("midsommarkransen", "hagersten_liljeholmen"),
 "torstenalmsgata15":       ("aspudden", "hagersten_liljeholmen"),
 "hovdingagatan34":         ("aspudden", "hagersten_liljeholmen"),
 "paternostervagen24d":     ("hammarbyhojden", "skarpnack"),
 "lundagatan37":            ("zinkensdamm", "sodermalm"),
 # -- Tideliusgrand 5 pa begaran 25 november 2026. Booli hanger bara Sodermalm, gatan och
 # det anvandardefinierade Rosenlundsterrassen (76844) pa adressen, och gatan finns i ingen
 # hamtad pool. Huset ligger vid Rosenlundsparken intill Sodra station, sa sodra_station som
 # Assessorsgatan 14 -- Mariatorgets pool bar Rosenlundsgatan 12-24 men ar ett kvarter norrut
 # och en aldre bebyggelse.
 "tideliusgrand5":          ("sodra_station", "sodermalm"),
 # -- tillkomna med lasningen av listan Lagenheter 25 november 2026, pa Boolis mest granulara
 # kvartersnamn (areas): Birkastan och Midsommarkransen; Tullgarden som Gotgatan 130 i samma
 # forening. Kristinebergsvagen 12 ar borttagen och oavlast; stadshagen-poolen bar gatan.
 "tomtebogatan44":          ("birkastan", "vasastan"),
 "gotgatan116":             ("tullgarden", "sodermalm"),
 "telefonvagen21":          ("midsommarkransen", "hagersten_liljeholmen"),
 "kristinebergsvagen12":    ("stadshagen", "kungsholmen"),
 # -- tillkomna med lasningen av listan Lagenheter 22 november 2026, alla i befintliga fina
 # pooler och pa Boolis mest granulara kvartersnamn pa annonssidan (areas.interesting). Dar
 # bade Katarina/Sofia och Tullgarden star (Ringvagen 108, Malmgardsvagen 28, Tullgardsgatan
 # 14) ar det Tullgarden, som Ringvagen 123 och Tralgrand 1. Lindhagensgatan 55 bar samma
 # hierarki som Lindhagensgatan 59: Stadshagen.
 "gjutargatan4a":           ("ovre_kungsholmen", "kungsholmen"),
 "lindhagensterrassen9":    ("stadshagen", "kungsholmen"),
 "lindhagensgatan55":       ("stadshagen", "kungsholmen"),
 "ringvagen108":            ("tullgarden", "sodermalm"),
 "malmgardsvagen28":        ("tullgarden", "sodermalm"),
 "tullgardsgatan14":        ("tullgarden", "sodermalm"),
 "timmermansgatan44":       ("sodra_station", "sodermalm"),
 "swedenborgsgatan15avaning6": ("sodra_station", "sodermalm"),
 "johanneshovsvagen151":    ("enskede", "enskede_arsta_vantor"),
 "gotaforsvagen20":         ("enskede", "enskede_arsta_vantor"),
 "backaskiftsvagen33":      ("enskede", "enskede_arsta_vantor"),
 "olauspetrigatan4":        ("nedre_gardet", "gardet"),
 "smedsbacksgatan1":        ("ovre_gardet", "gardet"),
 "pilgrimsvagen70":         ("aspudden", "hagersten_liljeholmen"),
 "backvagen120":            ("hagerstensasen", "hagersten_liljeholmen"),
 "kamrerarvagen30":         ("hagerstensasen", "hagersten_liljeholmen"),
 "kyndelsmassogrand7":      ("midsommarkransen", "hagersten_liljeholmen"),
 "kyndelsmassogrand12":     ("midsommarkransen", "hagersten_liljeholmen"),
 "nyarsvagen10":            ("midsommarkransen", "hagersten_liljeholmen"),
 "grenljusbacken26vaning7": ("grondal", "hagersten_liljeholmen"),
 "marieviksgatan38":        ("liljeholmskajen", "hagersten_liljeholmen"),
 "tulegatan22":             ("sibirien", "vasastan"),
 "roslagsgatan54":          ("sibirien", "vasastan"),
 "torsgatan27":             ("sabbatsberg", "vasastan"),
 "dannemoragatan16a":       ("hagamalm", "vasastan"),
 # -- tillkomna med lasningen av listan Lagenheter 20 november 2026, alla i befintliga fina
 # pooler och pa Boolis mest granulara kvartersnamn pa annonssidan (areas.interesting):
 # Hagamalm, Aspudden, Tule, Mariatorget och Ovre Gardet -- samma som Hagagatan 14,
 # Hagerstensvagen 159A (vaning 3), Tulegatan 25, Mariatorget 8A och den forra
 # Kampementsgatan 14 i samma forening.
 "hagagatan15b":            ("hagamalm", "vasastan"),
 "hagerstensvagen159avaning1": ("aspudden", "hagersten_liljeholmen"),
 "dobelnsgatan47":          ("tule", "vasastan"),
 "mariaprastgardsgata14":   ("mariatorget", "sodermalm"),
 "kampementsgatan14vaning4": ("ovre_gardet", "gardet"),
 # Kocksgatan 30 (andra lasningen 20 november): SoFo, den befintliga fina poolen for
 # Skanegatan 95 och Renstiernas gata 28 -- poolen bar Kocksgatan sjalv.
 "kocksgatan30":            ("sofo", "sodermalm"),
 # -- tillkomna med lasningen av listan Lagenheter 17 november 2026, alla i befintliga fina
 # pooler, valda ur Boolis omradeshierarki pa annonssidan (areas.interesting). Enskedevagen 170
 # ligger i Svedmyra, som Booli lagger under Farsta stadsdelsomrade, men den fina poolen ar
 # Boolis Enskede, som Stockholmsvagen 19 och 22. Hornsgatan 156 bar bade Hornstull och
 # Zinkensdamm; Hornstull, som Hornsgatan 178 och Lignagatan 4.
 "runiusgatan3":            ("fredhall", "kungsholmen"),
 "lovealmqvistsvag10":      ("kristineberg", "kungsholmen"),
 "ehrensvardsgatan3":       ("nedre_kungsholmen", "kungsholmen"),
 "dalagatan30":             ("sabbatsberg", "vasastan"),
 "vulcanusgatan3":          ("sabbatsberg", "vasastan"),
 "ingemarsgatan12vaning2":  ("sibirien", "vasastan"),
 "ingemarsgatan12vaning3":  ("sibirien", "vasastan"),
 "ostermalmsgatan":         ("ovre_ostermalm", "ostermalm"),
 "rindogatan15":            ("ovre_gardet", "gardet"),
 "gotgatan130":             ("tullgarden", "sodermalm"),
 "swedenborgsgatan15a":     ("sodra_station", "sodermalm"),
 "lundagatan50":            ("zinkensdamm", "sodermalm"),
 "hornsgatan156":           ("hornstull", "sodermalm"),
 "pokalvagen3":             ("reimersholme", "sodermalm"),
 "vindragarvagen2":         ("reimersholme", "sodermalm"),
 "grenljusbacken26":        ("grondal", "hagersten_liljeholmen"),
 "instrumentvagen26":       ("aspudden", "hagersten_liljeholmen"),
 "ivarvidfamnesgata6":      ("aspudden", "hagersten_liljeholmen"),
 "sigurdringsgata6vaning2": ("aspudden", "hagersten_liljeholmen"),
 "blommensbergsvagen159":   ("aspudden", "hagersten_liljeholmen"),
 "hagerstensvagen130":      ("aspudden", "hagersten_liljeholmen"),
 "siljansvagen73a":         ("arstaberg", "enskede_arsta_vantor"),
 "handelsvagen16":          ("enskede", "enskede_arsta_vantor"),
 "enskedevagen170":         ("enskede", "enskede_arsta_vantor"),
 # -- tillkomna med lasningen av listan Killer lagenheter 12 november 2026, bada i
 # befintliga fina pooler. Birger Jarlsgatan 115A ligger i Boolis Sibirien, som
 # birgerjarlsgatan122 och roslagsgatan40a; Hagerstensvagen 126 i Aspudden.
 "birgerjarlsgatan115a":   ("sibirien", "vasastan"),
 "hagerstensvagen126":     ("aspudden", "hagersten_liljeholmen"),
 # -- tillkomna med lasningen av listan Billiga lagenheter 10 november 2026, alla i
 # befintliga fina pooler. Hollandargatan 9A ligger i Boolis City men pa
 # Vasastanssidan, som luntmakargatan54b. Smedsbacksgatan 32 vaning 3 ar samma hus
 # och forening som smedsbacksgatan32 (vaning 5, utgangen 2026-10-11).
 "hollandargatan9a":       ("city", "vasastan"),
 "vikingagatan24":         ("birkastan", "vasastan"),
 "sankteriksgatan66":      ("sabbatsberg", "vasastan"),
 "erikdahlbergsgatan29a":  ("nedre_gardet", "gardet"),
 "smedsbacksgatan3a":      ("ovre_gardet", "gardet"),
 "smedsbacksgatan32vaning3": ("ovre_gardet", "gardet"),
 "stockholmsvagen19":      ("enskede", "enskede_arsta_vantor"),
 "torstenalmsgata17":      ("aspudden", "hagersten_liljeholmen"),
 "hagerstensvagen159a":    ("aspudden", "hagersten_liljeholmen"),
 "tellusborgsvagen33":     ("midsommarkransen", "hagersten_liljeholmen"),
 # -- tillkomna med lasningen av listan Killer lagenheter 10 november 2026.
 # Volundsgatan 3 vaning 4 ar samma hus och forening som volundsgatan3 (vaning 2,
 # utgangen 2026-10-11) och far samma pool. Valhallavagen 146B ligger vid
 # Faltoversten pa Ostermalmssidan av Valhallavagen; Booli lagger den i Karlaplan,
 # som valhallavagen172 och karlavagen92a.
 "volundsgatan3vaning4":   ("sabbatsberg", "vasastan"),
 "furusundsgatan9":        ("ovre_gardet", "gardet"),
 "valhallavagen146b":      ("karlaplan", "ostermalm"),
 "lojtnantsgatan14":       ("nedre_gardet", "gardet"),
 # -- tillkomna med lasningen av listan Killer lagenheter 8 november 2026
 "mariatorget8a":          ("mariatorget", "sodermalm"),
 "brannkyrkagatan54a":     ("mariatorget", "sodermalm"),
 "mariaprastgardsgata22":  ("mariatorget", "sodermalm"),
 "hokensgata6":            ("katarina_mosebacke", "sodermalm"),
 "ringvagen123":           ("tullgarden", "sodermalm"),
 "katarinabangata33vaning3": ("tullgarden", "sodermalm"),
 "rorstrandsgatan58":      ("birkastan", "vasastan"),
 "karlbergsvagen54":       ("birkastan", "vasastan"),
 "sankteriksgatan65":      ("birkastan", "vasastan"),
 "roslagsgatan40a":        ("sibirien", "vasastan"),
 "vastmannagatan90":       ("hagamalm", "vasastan"),
 "vasterasgatan5":         ("hagamalm", "vasastan"),
 "alfhildtammsgata5":      ("hagastaden", "vasastan"),
 "drottningholmsvagen4":   ("ovre_kungsholmen", "kungsholmen"),
 "norraagnegatan32":       ("ovre_kungsholmen", "kungsholmen"),
 "sankteriksgatan5":       ("nedre_kungsholmen", "kungsholmen"),
 "drottningholmsvagen76":  ("stadshagen", "kungsholmen"),
 "sandhamnsgatan75f":      ("ovre_gardet", "gardet"),
 "valhallavagen141":       ("nedre_gardet", "gardet"),
 # tillkomna med lasningen av listan Billiga lagenheter 3 november 2026
 "grevgatan23b":           ("nedre_ostermalm", "ostermalm"),
 "forradsgatan14":         ("rasunda", "solna"),
 "idrottsgatan6":          ("rasunda", "solna"),
 "dannemoragatan8":        ("hagamalm", "vasastan"),
 "gjorwellsgatan15":       ("fredhall", "kungsholmen"),
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "nordenflychtsvagen62":   ("hornsberg", "kungsholmen"),
 "kvarnholmsvagen104a":    ("kvarnholmen", "sicklaon"),
 "tegelviksgatan14":       ("katarina_sofia", "sodermalm"),
 "sanktgoransgatan78":     ("ovre_kungsholmen", "kungsholmen"),
 "ninaeinhornsgata1":      ("hagastaden", "vasastan"),
 "fleminggatan45":         ("ovre_kungsholmen", "kungsholmen"),
 "folkskolegatan20":       ("hornstull", "sodermalm"),
 "ingemarsgatan5":         ("sibirien", "vasastan"),
 "tralgrand1":             ("tullgarden", "sodermalm"),
 "hornsgatan178":          ("hornstull", "sodermalm"),
 "ekhagsvagen12b":         ("ekhagen", "norra_djurgarden"),
 "karlbergsvagen33b":      ("sabbatsberg", "vasastan"),
 "torsgatan25":            ("sabbatsberg", "vasastan"),
 # -- aktiva, ur den sparade listan pa Booli
 "roslagsgatan32":         ("sibirien", "vasastan"),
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
 # -- tillkomna med listlasningen 20 september 2026
 "norrastationsgatan62b":  ("hagastaden", "vasastan"),
 "hagagatan14":            ("hagamalm", "vasastan"),
 # Vastmannagatan 22 far sabbatsberg och inte tegnerlunden (888829), som ar
 # Boolis mest granulara namn pa adressen: tegnerlunden bar 32 affarer men de
 # spanner over 584 dagar, medan sabbatsberg bar 35 pa 46. Samma avvagning som
 # for hornsberg och arstaberg, med samma slutsats -- och Vastmannagatan ligger
 # i sabbatsberg-poolen med egna affarer.
 "vastmannagatan22":       ("sabbatsberg", "vasastan"),
 # -- tillkomna med listlasningen 22 september 2026
 #
 # Fleminggatan 105 far ovre_kungsholmen och inte St Goran (874682), som ar
 # nagot mer granulart: Booli hanger exakt samma fem namn pa den som pa
 # fleminggatan70 och alstromergatan35, och bada dessa ligger i
 # ovre_kungsholmen. Poolen bar tolv affarer pa objektets egen gata. Att ge
 # tre grannar i samma kvarter tre olika pooler vore att lata jamforelsen
 # bero pa i vilken ordning de kom in i listan.
 "fleminggatan105":        ("ovre_kungsholmen", "kungsholmen"),
 # Valhallavagen 67 ar urvalets enda avsteg fran regeln att finpoolen ska
 # vara ett av Boolis egna namn pa objektet. Booli hanger bara Engelbrekt
 # (893879) pa adressen, men Engelbrekts trettiofem senaste affarer ligger
 # pa Stureplanssidan -- Grev Turegatan, Nybrogatan, Brahegatan,
 # Sibyllegatan -- en dyrare delmarknad en kilometer bort. Objektet ligger
 # 250 m fran Danderydsgatan 28B, som har larkstaden, och larkstadenpoolen
 # bar just kvarteren runt det: Danderydsgatan, Eriksbergsgatan,
 # Bragevagen, Runebergsgatan, Lill-Jans Plan. Grov pool blir ostermalm av
 # samma skal, och inte norra_djurgarden som Booli anger: den grova poolen
 # bar Ekhagen och Hjorthagen, alltsa ett helt annat bestand.
 "valhallavagen67":        ("larkstaden", "ostermalm"),
 "upplandsgatan62":        ("hagamalm", "vasastan"),
 "tulegatan32a":           ("sibirien", "vasastan"),
 "sandhamnsgatan75c":      ("ovre_gardet", "gardet"),
 # -- tillkommen med listlasningen 23 september 2026
 "formansvagen21":         ("liljeholmskajen", "hagersten_liljeholmen"),
 # Tillkommen senare samma dag. Booli hanger samma tre namn pa den som pa
 # Kungsgatan 86 och Amarantergrand 1, och Pipersgatan ar en av de gator
 # ostra_kungsholmen-kommentaren ovan redan namner. Befintlig pool, inget nytt
 # beslut i pool_regression.
 "pipersgatan16":          ("ostra_kungsholmen", "kungsholmen"),
 # -- tillkomna med listlasningen 24 september 2026
 "fabrikorvagen20":        ("nacka_strand", "sicklaon"),
 "ekedalsgatan10":         ("stadshagen", "kungsholmen"),
 # Senare samma dag. Liljeholmskajen (828558) star forst i Boolis brodsmulor for
 # adressen, och det ar samma pool som Formansvagen 21 -- befintlig pool, inget
 # nytt beslut i pool_regression.
 "argangsgatan1":          ("liljeholmskajen", "hagersten_liljeholmen"),
 # -- tillkomna med listlasningen 25 september 2026. Badstrandsvagen 26 far
 # stora_essingen, som eknasvagen8b redan har -- befintlig pool, inget nytt
 # beslut i pool_regression.
 "lillavasterbron10":      ("fredhall", "kungsholmen"),
 "skoldgatan5":            ("sodra_station", "sodermalm"),
 "badstrandsvagen26":      ("stora_essingen", "essingeoarna"),
 # -- tillkomna med listlasningen 28 september 2026. Alla utom en far en
 # befintlig pool, och i varje fall bar poolen redan affarer pa objektets egen
 # gata: Riddargatan (30) i nedre_ostermalm, Tomtebogatan (60) och
 # Rorstrandsgatan (42) i birkastan, Karlsviksgatan (21) i nedre_kungsholmen,
 # Tjarhovsgatan, Hokens gata och Folkungagatan i katarina_mosebacke,
 # Folkungagatan och Renstiernas gata i sofo, Hogbergsgatan (13) i
 # sodra_station och Angskarsgatan i nedre_gardet. Tjarhovsgatan 12 och
 # Hokens gata 8 bar ocksa Medborgarplatsen respektive Mosebacke, men
 # katarina_mosebacke ar poolen Ostgotagatan 19 -- 150 och 250 m bort -- redan
 # har; samma skal som for fleminggatan105.
 "riddargatan28b":         ("nedre_ostermalm", "ostermalm"),
 "tjarhovsgatan12":        ("katarina_mosebacke", "sodermalm"),
 "tomtebogatan46":         ("birkastan", "vasastan"),
 "folkungagatan81":        ("katarina_mosebacke", "sodermalm"),
 "renstiernasgata28":      ("sofo", "sodermalm"),
 "karlsviksgatan10":       ("nedre_kungsholmen", "kungsholmen"),
 "rorstrandsgatan22a":     ("birkastan", "vasastan"),
 # Surbrunnsgatan 4 och 16 ar tva avsteg av samma slag som valhallavagen67:
 # Booli hanger bara Ostermalm och Vasastan/Norrmalm pa adresserna, alltsa
 # ingen kvartersniva alls. Sibirien bar sexton affarer pa Surbrunnsgatan och
 # kvarteren runt den (Roslagsgatan, Tulegatan, Dobelnsgatan); larkstaden, som
 # ligger lika nara nummer 4, bar ingen. De tva husen ligger 130 m fran
 # varandra och far samma pool, och grov pool blir vasastan av samma skal.
 "surbrunnsgatan4":        ("sibirien", "vasastan"),
 "folkungagatan102":       ("sofo", "sodermalm"),
 "hokensgata8":            ("katarina_mosebacke", "sodermalm"),
 "surbrunnsgatan16":       ("sibirien", "vasastan"),
 "sjobjornsvagen12":       ("grondal", "hagersten_liljeholmen"),
 "hogbergsgatan67":        ("sodra_station", "sodermalm"),
 # Assessorsgatan 14 ar ett tredje avsteg: Booli hanger bara Sodermalm och
 # gatan pa adressen, och gatan finns inte i nagon hamtad pool. Huset ligger
 # i Maria forsamling ("Sodermalm Maria" pa listkortet), och sodra_station ar
 # Marias pool i materialet -- Ringvagen, Wollmar Yxkullsgatan,
 # Timmermansgatan, Maria Prastgardsgata -- dar ocksa Hogbergsgatan 67 och
 # Skoldgatan 5 ligger.
 "assessorsgatan14":       ("sodra_station", "sodermalm"),
 "angskarsgatan6":         ("nedre_gardet", "gardet"),
 # Tillkomna 2026-09-29. Hagaesplanaden 73 och Torsplan 8 ligger i Hagastadens egna
 # kvarter, Kampementsgatan 14 bar sin gata i ovre_gardet-poolen och Banergatan 55 har
 # Nedre Gardet som Boolis mest granulara namn utover gatan. Rorgangargatan 11 far
 # hammarby_sjostad; se FINE.
 "hagaesplanaden73":       ("hagastaden", "vasastan"),
 "torsplan8":              ("hagastaden", "vasastan"),
 "kampementsgatan14":      ("ovre_gardet", "gardet"),
 "banergatan55":           ("nedre_gardet", "gardet"),
 "rorgangargatan11":       ("hammarby_sjostad", "hammarby_sjostad"),
 # Tillkomna 2026-10-01. Torsgatan 63 har Birkastan som Boolis mest granulara namn
 # utover gatan; Mjolnarvagen 4B ligger pa Kvarnholmen, samma pool som Mjolnarvagen 26.
 "torsgatan63":            ("birkastan", "vasastan"),
 "mjolnarvagen4b":         ("kvarnholmen", "sicklaon"),
 # Tillkomna 2026-10-02. Storskarsgatan 6 har Nedre Gardet som Boolis mest granulara
 # kvartersnamn (Tessinparken ar parken och inte ett kvarter), samma pool som
 # Angskarsgatan 6 hundra meter bort. Sankt Eriksplan 15 har Sabbatsberg/Atlas och
 # Birkagatan 28A Birkastan. Valhallavagen 38 ar ett fjarde avsteg av samma slag som
 # Surbrunnsgatan 4: Booli hanger bara Ostermalm och Vasastan/Norrmalm pa adressen,
 # och huset ligger 80 m fran Surbrunnsgatan 4 -- sibirien, och grov pool vasastan.
 "storskarsgatan6":        ("nedre_gardet", "gardet"),
 "valhallavagen38":        ("sibirien", "vasastan"),
 "sankteriksplan15":       ("sabbatsberg", "vasastan"),
 "birkagatan28a":          ("birkastan", "vasastan"),
 # -- tillkomna med listlasningen 8 oktober 2026. Alla utom Gronviksvagen 191 far en
 # befintlig pool, och i varje fall ar poolen ett av Boolis egna namn pa adressen:
 # Sabbatsberg/Atlas for Sigtunagatan 5 och Volundsgatan 3, Mariatorget for
 # Ludvigsbergsgatan 33, Tullgarden for Katarina Bangata 37 (som Katarina Bangata 33),
 # Birkastan for Tomtebogatan 13B, Ostra Kungsholmen for Bergsgatan 26, Ovre Gardet for
 # Sandhamnsgatan 42B och Smedsbacksgatan 32, Kvarnholmen for Siloplatsen 2, Grondal for
 # Ormbergsvagen 20 och Nedre Kungsholmen for Pontonjargatan 33. Bjurholmsplan 17 bar
 # Katarina/Sofia, SoFo, Tullgarden och Skanstull; SoFo ar poolen som bar Ringvagen och
 # kvarteren soder om Nytorget, dar Bjurholmsplan ligger. Marviksvagen 5 bar bara Arsta
 # (874649), som ingen hamtad pool har; arstaberg ar Arstabergets egen pool, dar
 # foreningen ligger, och grov pool foljer den.
 "sigtunagatan5":          ("sabbatsberg", "vasastan"),
 "ludvigsbergsgatan33":    ("mariatorget", "sodermalm"),
 "katarinabangata37":      ("tullgarden", "sodermalm"),
 "tomtebogatan13b":        ("birkastan", "vasastan"),
 "bergsgatan26":           ("ostra_kungsholmen", "kungsholmen"),
 "sandhamnsgatan42b":      ("ovre_gardet", "gardet"),
 "bjurholmsplan17":        ("sofo", "sodermalm"),
 "volundsgatan3":          ("sabbatsberg", "vasastan"),
 "smedsbacksgatan32":      ("ovre_gardet", "gardet"),
 "siloplatsen2":           ("kvarnholmen", "sicklaon"),
 "ormbergsvagen20":        ("grondal", "hagersten_liljeholmen"),
 "pontonjargatan33":       ("nedre_kungsholmen", "kungsholmen"),
 "marviksvagen5":          ("arstaberg", "hagersten_liljeholmen"),
 "gronviksvagen191":       ("nockeby", "bromma"),
 "havsfruvagen4":          ("smedslatten", "bromma"),
 # Pa begaran 2026-10-16, inte pa Booli -- poolen ar vald for hand. Boolis
 # omrade for adressen ar Hagalund (753), vars bestand ar 1960-talets hoghus
 # till omkring en tredjedel av bostadens pris per kvm: en annan sorts bostad
 # och ingen jamforelse. Sodra Hagalund har inga affarer an; kvarteret byggs.
 # Hagastaden ar narmaste nyproduktion, en dryg kilometer soderut langs samma
 # gron linje, och innanfor tullarna -- det generosa valet, med flit: ligger
 # det fasta priset over ocksa den jamforelsen ar slutsatsen robust.
 "alkemisten1904":         ("hagastaden", "vasastan"),
 # -- tillkomna med listlasningen 16 oktober 2026, med visning fran 17 oktober
 "orvaroddsvag10":         ("fredhall", "kungsholmen"),
 "lignagatan4":            ("hornstull", "sodermalm"),
 "essingeringen22a":       ("stora_essingen", "essingeoarna"),
 # Booli hanger Skanstull, Tullgarden och SoFo pa bada Ostgotagatan-adresserna.
 # Tullgarden ar valt: det ar katarinabangata37:s pool, ett kvarter bort pa samma
 # korsning, och Skanstull vore en ny pool for samma bestand.
 "ostgotagatan75":         ("tullgarden", "sodermalm"),
 "ostgotagatan85":         ("tullgarden", "sodermalm"),
 "klevgrand1b":            ("katarina_mosebacke", "sodermalm"),
 "tjurbergsgatan34":       ("helgalunden", "sodermalm"),
 # -- tillkommen med listlasningen 17 oktober 2026, med visning 25-26 oktober.
 # Booli hanger Marieberg (8413) och Fredhall pa adressen. Fredhall ar valt: det
 # ar orvaroddsvag10:s och lillavasterbron10:s pool, den bar redan sjutton affarer
 # pa Wennerbergsgatan, en av dem i samma hus, och Marieberg vore en ny pool for
 # samma lamellhus. Befintlig pool, inget nytt beslut i pool_regression.
 "wennerbergsgatan2":      ("fredhall", "kungsholmen"),
 # -- tillkomna med listlasningen 18 oktober 2026, med visning 25-26 oktober. Booli
 # hanger Mariatorget (874678) pa bada adresserna; poolen bar redan nio affarer pa
 # Krukmakargatan. Befintlig pool, inget nytt beslut i pool_regression.
 "krukmakargatan5":        ("mariatorget", "sodermalm"),
 "bellmansgatan32":        ("mariatorget", "sodermalm"),
 # -- tillkommen med listlasningen 19 oktober 2026, med visning 22-25 oktober. Booli
 # hanger Tullgarden (874680) och SoFo pa adressen, som Ostgotagatan 75 och 85 ett
 # kvarter bort. Befintlig pool, inget nytt beslut i pool_regression.
 "sodermannagatan45":      ("tullgarden", "sodermalm"),
 # -- tillkommen med listlasningen 19 oktober 2026, snart till salu utan visning.
 # Huset star vid Tora Dahls park i Fredhall, samma pool som Orvar Odds vag 10 och
 # Wennerbergsgatan 2. Befintlig pool, inget nytt beslut i pool_regression.
 "fredhallsgatan3":        ("fredhall", "kungsholmen"),
 # -- tillkommen med listlasningen 19 oktober 2026, med visning 25 oktober. Ett
 # avsteg av samma slag som surbrunnsgatan4: Booli hanger bara Ostermalm och
 # Vasastan/Norrmalm pa adressen, ingen kvartersniva. Huset ar Brf Beckasinen 18
 # och star i samma kvarter som Ingemarsgatan 5, som har sibirien. Sibirien bar
 # trettiofyra affarer pa Birger Jarlsgatan, nastan alla pa nummer 99-131 runt
 # huset, och Ingemarsgatan; larkstaden bar bara gatans nummer 38-82, en
 # kilometer soderut. Grov pool blir vasastan av samma skal.
 "birgerjarlsgatan122":    ("sibirien", "vasastan"),
 # Tillkommen 2026-10-20. Booli hanger Hornstull, Hogalid och Zinkensdamm/Rosenlund
 # pa adressen; Hornstull ar den som Hornsgatan 178 och Folkskolegatan 20 redan
 # har, och huset star vid Palsundsbacken i samma kvarter.
 "heleneborgsgatan50":     ("hornstull", "sodermalm"),
 # -- tillkomna med listlasningen 21 oktober 2026
 "surbrunnsgatan9":        ("sibirien", "vasastan"),
 # -- tillkomna med listlasningen 21 oktober 2026
 "lumaparksvagen1":        ("hammarby_sjostad", "hammarby_sjostad"),
 "barnangsgrand4":         ("katarina_sofia", "sodermalm"),
 "bergsundsgatan4":        ("hornstull", "sodermalm"),
 "sankteriksgatan25a":     ("nedre_kungsholmen", "kungsholmen"),
 "disponentgatan6b":       ("lilla_essingen", "essingeoarna"),
 "hornsbruksgatan11":      ("hornstull", "sodermalm"),
 "tegelviksgatan81":       ("katarina_sofia", "sodermalm"),
 "lindhagensgatan106":     ("stadshagen", "kungsholmen"),
 "sigurdringsgata6":       ("aspudden", "hagersten_liljeholmen"),
 "asvagen2":               ("rasunda", "solna"),
 "vasavagen26":            ("rasunda", "solna"),
 "tottvagen12":            ("rasunda", "solna"),
 "lillavasterbron6":       ("fredhall", "kungsholmen"),
 "radiusbacken23":         ("midsommarkransen", "hagersten_liljeholmen"),
 "ninaeinhornsgata6":      ("hagastaden", "vasastan"),
 "ringvagen9f":            ("mariatorget", "sodermalm"),
 "lindhagensgatan59":      ("stadshagen", "kungsholmen"),
 "stockholmsvagen22":      ("enskede", "enskede_arsta_vantor"),
 "olofdalinsvag16":        ("kristineberg", "kungsholmen"),
 # -- tillkomna med listlasningen 22 oktober 2026. Alla i befintliga fina pooler, valda
 # efter Boolis mest granulara kvartersnamn pa adressen. Sankt Eriksgatan 58C bar bade
 # St Erik och Ovre Kungsholmen, som Fleminggatan 45, och far samma pool. Luntmakargatan
 # 54B ligger i City-lokaliteten men i stadsdelen Vasastan, som blir dess grova pool.
 "frejgatan36a":           ("hagamalm", "vasastan"),
 "dalagatan74a":           ("hagamalm", "vasastan"),
 "tomtebogatan15":         ("birkastan", "vasastan"),
 "rorstrandsgatan60":      ("birkastan", "vasastan"),
 "luntmakargatan54b":      ("city", "vasastan"),
 "hantverkargatan86":      ("nedre_kungsholmen", "kungsholmen"),
 "sankteriksgatan58c":     ("ovre_kungsholmen", "kungsholmen"),
 "lundagatan46":           ("zinkensdamm", "sodermalm"),
 "hogbergsgatan75a":       ("sodra_station", "sodermalm"),
 # -- tillkomna med lasningen av listan Billiga lagenheter 23 oktober 2026. Alla i
 # befintliga fina pooler, valda efter Boolis mest granulara kvartersnamn pa adressen
 # mellan gatan och stadsdelen: Rasunda (874689) for de tva i Vasalund, Aspudden
 # (874661) och Midsommarkransen (874697) for de sju i Soderort. Allan Edwalls gata 4
 # bar ocksa Hagersten (874658), men Aspudden ar Boolis eget omradesnamn pa annonsen.
 "ostervagen28b":          ("rasunda", "solna"),
 "sodralanggatan32":       ("rasunda", "solna"),
 "blommensbergsvagen188":  ("aspudden", "hagersten_liljeholmen"),
 "allanedwallsgata4":      ("aspudden", "hagersten_liljeholmen"),
 "husabyvagen17":          ("aspudden", "hagersten_liljeholmen"),
 "hovdingagatan28":        ("aspudden", "hagersten_liljeholmen"),
 # Pa begaran 2026-11-05, sedan 2026-11-10 i listan Billiga lagenheter: samma forening
 # som Hovdingagatan 28, samma pool.
 "hovdingagatan36":        ("aspudden", "hagersten_liljeholmen"),
 "radiusbacken23vaning1":  ("midsommarkransen", "hagersten_liljeholmen"),
 "johannesbergsgatan3":    ("midsommarkransen", "hagersten_liljeholmen"),
 "fastlagsvagen61":        ("midsommarkransen", "hagersten_liljeholmen"),
 # -- tillkomna med lasningen av listan Killer lagenheter 23 oktober 2026. Alla i
 # befintliga fina pooler, valda efter Boolis mest granulara kvartersnamn pa adressen.
 # Bergsgatan 26 vaning 4 ar samma hus som bergsgatan26 och far samma pool; den bar ocksa
 # Ovre Kungsholmen, som bergsgatan26. Karlavagen 92A bar bade Karlaplan och Ovre
 # Ostermalm; Karlaplan ar det finare. Tengdahlsgatan 49 bar Norra Hammarbyhamnen
 # (867283), som inte ar en pool, och far Katarina/Sofia som grannen Tegelviksgatan 81.
 "bergsgatan26v4":         ("ostra_kungsholmen", "kungsholmen"),
 "tengdahlsgatan49":       ("katarina_sofia", "sodermalm"),
 "karlsviksgatan19":       ("nedre_kungsholmen", "kungsholmen"),
 "karlbergsvagen73":       ("birkastan", "vasastan"),
 "karlavagen92a":          ("karlaplan", "ostermalm"),
 # -- tillkomna med lasningen av listan Billiga lagenheter 24 oktober 2026, valda efter
 # Boolis mest granulara kvartersnamn pa adressen. Vanskapsvagen 36 i Stora Essingen,
 # Nackrosvagen 33 i Rasunda, Sjobjornsvagen 15E i Grondal, Backvagen 50 i
 # Midsommarkransen och Ivar Vidfamnes gata 14 i Aspudden -- befintliga fina pooler.
 # Skanorvagen 3 och 7 och Pelargatan 11 i den nya hammarbyhojden.
 "skanorvagen3":           ("hammarbyhojden", "skarpnack"),
 "skanorvagen7":           ("hammarbyhojden", "skarpnack"),
 "vanskapsvagen36":        ("stora_essingen", "essingeoarna"),
 "nackrosvagen33":         ("rasunda", "solna"),
 "pelargatan11":           ("hammarbyhojden", "skarpnack"),
 "sjobjornsvagen15e":      ("grondal", "hagersten_liljeholmen"),
 "backvagen50":            ("midsommarkransen", "hagersten_liljeholmen"),
 "ivarvidfamnesgata14":    ("aspudden", "hagersten_liljeholmen"),
 # -- tillkomna med lasningen av listan Billiga lagenheter 25 oktober 2026.
 # Befintliga fina pooler utom Anders Reimers vag 15 i den nya reimersholme.
 # Siljansvagen 75 star hos Booli under Arstaberg, och Jakobsdalsvagen 18
 # (Hagerstenshamnen/Ornsberg) och Hagerstensvagen 157A och 165B under Aspudden,
 # som Ivar Vidfamnes gata 14.
 "ralambsvagen29":         ("fredhall", "kungsholmen"),
 "karlsviksgatan9":        ("nedre_kungsholmen", "kungsholmen"),
 "frejgatan18":            ("sibirien", "vasastan"),
 "hagerstensvagen97b":     ("aspudden", "hagersten_liljeholmen"),
 "ostgotagatan34":         ("sofo", "sodermalm"),
 "torkelknutssonsgatan29": ("mariatorget", "sodermalm"),
 "bohusgatan27a":          ("tullgarden", "sodermalm"),
 "siljansvagen75":         ("arstaberg", "enskede_arsta_vantor"),
 "andersreimersvag15":     ("reimersholme", "sodermalm"),
 "jakobsdalsvagen18":      ("aspudden", "hagersten_liljeholmen"),
 "hagerstensvagen157a":    ("aspudden", "hagersten_liljeholmen"),
 "hagerstensvagen165b":    ("aspudden", "hagersten_liljeholmen"),
 "styrbjornsvagen24":      ("aspudden", "hagersten_liljeholmen"),
 "mittfaltsgatan3":        ("rasunda", "solna"),
 "rastavagen8b":           ("rasunda", "solna"),
 # Tillkomna 2026-10-27. Svarvargatan 10 bar samma namn som Fleminggatan 105 (St Goran,
 # Stadshagen, Lindhagen, Ovre Kungsholmen) och far ovre_kungsholmen av samma skal;
 # Solnavagen 108 bar Rasunda (874689) som enda kvartersnamn, som grannarna i Solna.
 "svarvargatan10":         ("ovre_kungsholmen", "kungsholmen"),
 "solnavagen108":          ("rasunda", "solna"),
 # -- tillkomna med lasningen av listan Billiga lagenheter 1 november 2026, alla i
 # befintliga fina pooler: Boolis mest granulara kvartersnamn pa adresserna.
 "rasundavagen74":         ("rasunda", "solna"),
 "sverkersgatan2":         ("aspudden", "hagersten_liljeholmen"),
 "heleneborgsgatan14":     ("zinkensdamm", "sodermalm"),
 "norrtullsgatan63":       ("hagamalm", "vasastan"),
 "riksdalervagen16":       ("hagerstensasen", "hagersten_liljeholmen"),
 # Tillkomna 2026-10-30, alla i befintliga pooler. Rindogatan 7 bar Ovre Gardet som
 # Boolis mest granulara kvartersnamn, som sandhamnsgatan75c och smedsbacksgatan32;
 # Angskarsgatan 4 bar Nedre Gardet och Tessinparken, och Tessinparken ar parken och
 # inte ett kvarter (som for storskarsgatan6). Hornsgatan 75B bar Mariatorget och en
 # Zinkensdamm (300476) som inte ar zinkensdamm-poolens id; Mariatorget ar
 # torkelknutssonsgatan29:s pool i samma kvarter. Gotgatan 94 bar Tullgarden och
 # Skanstull, och Tullgarden ar valt av samma skal som for Ostgotagatan-adresserna.
 "rindogatan7":            ("ovre_gardet", "gardet"),
 "angskarsgatan4":         ("nedre_gardet", "gardet"),
 "hornsgatan75b":          ("mariatorget", "sodermalm"),
 "gotgatan94":             ("tullgarden", "sodermalm"),
 # -- tillkomna med listlasningen 12 december 2026. Alla utom Sockerbruksgrand 10 far en
 # befintlig pool, och poolen ar ett av Boolis egna namn pa adressen: birkastan for
 # Karlbergsvagen 70B (som Karlbergsvagen 67) och Tomtebogatan 49A; grondal for Fregattvagen 6
 # och Ekensbergsvagen 124 -- Ekensberg (825467) ar ett par gator vid vattnet och vore en
 # ny, tunn pool for samma 1940-talsbestand; aspudden for Vapengatan 15 -- Ornsberg (2697)
 # ar ett anvandardefinierat omrade; hornstull for Hornsgatan 152 (som Hornsgatan 153 och
 # 156); mariatorget for Ludvigsbergsgatan 35 (som Ludvigsbergsgatan 33); hammarbyhojden
 # for Olaus Magnus vag 57; arstaberg for Siljansvagen 78 (som Siljansvagen 73A);
 # hagerstensasen for Lotterivagen 2. Fargargardstorget 8 bar Katarina/Sofia och
 # Tullgarden, och Tullgarden ar valt av samma skal som for Ringvagen 108. Gotlandsgatan 64
 # och Asogatan 167A bar SoFo, som Bjurholmsplan 17 och Skanegatan 95.
 #
 # Odengatan 12A ar ett avsteg av samma slag som Valhallavagen 67: Booli hanger bara
 # Ostermalm pa adressen. Huset ligger i Larkstaden, mellan Odengatan och Engelbrektsgatan,
 # och larkstadenpoolen bar just de kvarteren.
 "sockerbruksgrand10":     ("tantolunden", "sodermalm"),
 "karlbergsvagen70b":      ("birkastan", "vasastan"),
 "vapengatan15":           ("aspudden", "hagersten_liljeholmen"),
 "fregattvagen6":          ("grondal", "hagersten_liljeholmen"),
 "ekensbergsvagen124":     ("grondal", "hagersten_liljeholmen"),
 "fargargardstorget8":     ("tullgarden", "sodermalm"),
 "hornsgatan152":          ("hornstull", "sodermalm"),
 "gotlandsgatan64":        ("sofo", "sodermalm"),
 "ludvigsbergsgatan35":    ("mariatorget", "sodermalm"),
 "olausmagnusvag57":       ("hammarbyhojden", "skarpnack"),
 "siljansvagen78":         ("arstaberg", "enskede_arsta_vantor"),
 "lotterivagen2":          ("hagerstensasen", "hagersten_liljeholmen"),
 "odengatan12a":           ("larkstaden", "ostermalm"),
 "tomtebogatan49a":        ("birkastan", "vasastan"),
 "asogatan167a":           ("sofo", "sodermalm"),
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
 # -- tillkommen 2026-12-16 pa begaran (grenen friends)
 "katrinebergsbacken36":    ("liljeholmen", "hagersten_liljeholmen"),
}

# A generous search band. The objects lie at 54-112 m2 and 2-3 rooms; the band
# covers all of them with margin so that one fetch serves every object in the
# pool.
SEARCH = dict(minLivingArea=45, maxLivingArea=125, minRooms=1, maxRooms=5)



def url(area_id, page=1):
    """A search result for a submarket. `page` is 1-based.

    Page with `page`, not with `offset`. Booli accepts an offset in the query
    string without complaint and without using it: the GraphQL query behind the
    page stays at offset 0 and the same thirty-five rows come back. With `page`
    it steps as it should (page=2 gives offset 35).
    """
    q = ["areaIds=%d" % area_id, "objectType=L%C3%A4genhet"]
    q += ["%s=%s" % (k, v) for k, v in sorted(SEARCH.items())]
    if page > 1:
        q.append("page=%d" % page)
    return "https://www.booli.se/sok/slutpriser?" + "&".join(q)
