# -*- coding: utf-8 -*-
"""Faktabas per objekt. Uppdateras när annonsdata ändras (se fingerprint i build_report.py)."""

OBJEKT = [
 dict(
  slug="folkungagatan118",
  namn="Folkungagatan 118",
  omrade="Södermalm, Stockholm",
  rubrik="3 rok, 73 kvm, våning 5 av 5",
  maklare="Widerlöv & Co",
  url_booli="https://www.booli.se/bostad/149202",
  url_byra="https://widerlov.se/bostader/folkungagatan-118",
  utgangspris=8450000, boarea=73, biarea=0, rum="3", avgift=2662, drift=989,
  vaning="5 av 5", hiss="Ja", balkong="Ja + bokningsbar takterrass", byggar="1937 (värdeår 1953)",
  energi="F – 172 kWh/kvm/år",
  forening="Brf Beckbrännaren Mindre 27", orgnr="716417-8886",
  mark="Äganderätt", mark_ok=True,
  storlek_forening="32 bostadsrätter (1 777 kvm) + 4 lokaler (353 kvm), totalyta 2 130 kvm",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 294 kr"),
    ("Soliditet", "79 %"),
    ("Sparande / kvm totalyta", "-252 kr (fönsterrenovering)"),
    ("Räntekänslighet", "2,95 %"),
    ("Årsavgift / kvm bostadsrättsyta", "439 kr"),
    ("Genomsnittlig skuldränta", "3,13 %"),
    ("Fastighetslån totalt", "3,8 Mkr"),
    ("Årsavgifternas andel av intäkter", "44,0 %"),
  ],
  underhall_gjort="Stambyte 2002–2012, takterrass 2018, tvättstuga 2022, gård 2024, "
                  "fjärrvärmecentral 2024, fönsterrenovering 2025, ventilationsarbeten 2025.",
  underhall_plan="Fasadrenovering (mäklaren anger 2026, underhållsplanen 2029). Underhållsplan 2021–2071, "
                 "uppdaterad 2025. Inga avgiftshöjningar planerade.",
  utsikt="Utsikt över takåsar och lummig grönska; trädkantad gata mot Vita bergen/Barnängen.",
  ljus="Översta våningen (5 av 5) i hörnet Folkungagatan/Borgmästargatan i ett funkishus från 1937 med, som annonsen uttrycker det, 'högt i tak, raka linjer och generösa fönsterpartier'. Stora spröjsade fönster med stenbänkar, fri sikt över takåsarna och inget hus som skymmer. Balkong samt "
        "föreningens takterrass i soligt söderläge. Hörnläget innebär fönster åt mer än ett väderstreck – kontrollera vid visning exakt vilka, och hur solen vandrar över dagen.",
  ljus_betyg="Mycket god",
  ljus_kort="Översta våningen, hörnläge, stora spröjsade fönsterpartier",
  skick="Renoverat badrum med golvvärme och tvättmaskin, fungerande öppen spis, fiskbensparkett i ek, "
        "höga fönster med stenkarmar. Köket är originalklassiskt och tål en uppgradering.",
  risker=[
    ("Lokalberoende i intäktsbasen", "Hög", "Hyresintäkter från de fyra lokalerna (961 tkr) är större än "
     "samtliga årsavgifter (781 tkr). Årsavgifterna täcker bara 44 % av intäkterna. Det förklarar den "
     "mycket låga avgiften – men om lokalerna står tomma eller hyrorna faller måste avgiften höjas "
     "kraftigt. En halvering av lokalintäkterna motsvarar teoretiskt en avgiftshöjning på ca 60 %."),
    ("Energiklass F", "Medel", "172 kWh/kvm/år är sämst i urvalet. Fönsterrenoveringen 2025 hjälper, men "
     "energiprestandan pressar värmekostnaden i föreningen (171 kr/kvm/år) och kan bli en fråga om "
     "EU:s krav på energiprestanda skärps för flerbostadshus."),
    ("Fasadrenovering framför sig", "Medel", "Enligt underhållsplanen ligger fasadrenovering närmast i tiden. "
     "Föreningen gick 1,5 Mkr back 2025 och sparandet var negativt (-252 kr/kvm). Belåningen är dock så "
     "låg (1 294 kr/kvm) att den kan lånefinansieras utan dramatik."),
    ("Översta våningen i ett hus från 1937", "Låg", "Kontrollera tak, takfönster och eventuella fuktspår, samt "
     "hur den bokningsbara takterrassen är tätad och vem som ansvarar för dess underhåll."),
    ("Gatuläge", "Låg", "Folkungagatan är en genomfartsgata. Kontrollera bullernivån mot gatan vid visning – "
     "lägenheten ligger dock högst upp, vilket normalt dämpar."),
  ],
  styrkor=[
    "Föreningen äger marken och har mycket låg belåning (1 294 kr/kvm) samt hög soliditet (79 %).",
    "Extremt låg avgift: 2 662 kr/mån för 73 kvm (438 kr/kvm/år) inklusive värme, vatten och bredband.",
    "Riktiga tre rum – sovrum, arbetsrum och sällskapsyta utan att något behöver byggas om.",
    "Högt, fritt ljusinsläpp: översta våningen i hörnläge med generösa, spröjsade fönsterpartier.",
    "Grönaste utblicken av Södermalmsobjekten: trädkronor och takåsar, nära Vitabergsparken och Nytorget.",
    "Stambyte gjort 2002–2012, fönster 2025, fjärrvärme 2024 – de dyra posterna är avklarade.",
  ],
  komparabler=[
    ("Beckbrännarbacken 7", "3 rok", "82 kvm", "9 600 000 kr", "117 100 kr/kvm", "2026-08-27"),
    ("Gotlandsgatan 67", "3 rok", "74 kvm", "8 600 000 kr", "116 200 kr/kvm", "2026-08-27"),
    ("Tegelviksgatan 18", "3 rok", "80 kvm", "8 500 000 kr", "106 300 kr/kvm", "2026-08-28"),
    ("Katarina Bangata 49", "3 rok", "72 kvm", "9 800 000 kr", "136 100 kr/kvm", "2026-08-23"),
    ("Södermannagatan 52", "3 rok", "70 kvm", "9 500 000 kr", "135 700 kr/kvm", "2026-08-26"),
    ("Hallandsgatan 32", "3 rok", "75 kvm", "10 750 000 kr", "143 300 kr/kvm", "2026-08-28"),
  ],
  pris_motiv="Utgångspriset (115 800 kr/kvm) ligger under områdets nivå och är satt som lockpris – "
             "budgivningen var redan igång efter åtta dagar. Jämförbara treor 70–82 kvm på östra Södermalm "
             "har gått på 106 000–143 000 kr/kvm de senaste veckorna, med tyngdpunkt kring 116 000–136 000. "
             "Kombinationen översta våningen med hiss, balkong, fungerande öppen spis, mycket låg avgift och "
             "en finansiellt stark förening motiverar den övre halvan av intervallet; energiklass F och "
             "gatuläget drar ned. Rimligt slutpris 9,3–9,8 Mkr (127 000–134 000 kr/kvm).",
  renovering="Ingen kritisk renovering. Badrummet är renoverat. Köket är funktionellt men omodernt – "
             "en köksrenovering i egen regi kostar 250–400 tkr och är ren uppsida, inte ett måste.",
 ),

 dict(
  slug="mjolnarvagen26",
  namn="Mjölnarvägen 26",
  omrade="Kvarnholmen, Nacka",
  rubrik="3 rok, 80 + 35 kvm, vindsvåning med tornrum",
  maklare="Nestor Fastighetsmäkleri",
  url_booli="https://www.booli.se/bostad/583143",
  url_byra="https://nestorfastighetsmakleri.se/objekt/nestor-fastighetsmakleri-mjolnarvagen-26-"
           "vindsvaning-med-tornrum-och-utsikt-over-djurgarden/",
  utgangspris=9995000, boarea=80, biarea=35, rum="3", avgift=4679, drift=1679,
  vaning="4 av 4", hiss="Ja", balkong="Söderterrass", byggar="1913 (totalrenoverat 2012)",
  energi="Ej redovisad i annonsen",
  forening="Brf Saltsjöns Hamnkontor", orgnr="769623-7598",
  mark="Äganderätt (fastigheten Sicklaön 38:7, byggnad och mark)", mark_ok=True,
  storlek_forening="7 bostadsrätter (667 kvm lägenhetsyta) + 1 lokal (Glasscafé SNÖ, 50 kvm). "
                   "Föreningen registrerad 2012. Delägare i Stora Kvarnens samfällighet (garage).",
  ar_ar="2024",
  nyckeltal=[
    ("Fastighetslån totalt", "5 239 960 kr"),
    ("Beräknad skuld / kvm lägenhetsyta", "ca 7 860 kr"),
    ("Soliditet", "89 %"),
    ("Årets resultat", "-58 286 kr (2023: -230 038 kr)"),
    ("Kassa och bank", "226 758 kr"),
    ("Fond för yttre underhåll", "221 318 kr"),
    ("Genomsnittlig skuldränta (beräknad)", "ca 4,9 %"),
    ("Beräknad räntekänslighet", "ca 11 % per procentenhet"),
  ],
  underhall_gjort="Huset uppfört 1912–1913 som kontor och laboratorium; genomgick 2012 en omfattande "
                  "renovering till befintligt skick. Lägenheten renoverad 2012 (Kvänum-kök, marmor, "
                  "integrerad Miele, inbyggda högtalare).",
  underhall_plan="Styrelsen skriver i årsredovisningen: 'Eftersom byggnaden är nybyggd planeras inget "
                 "större underhåll under de närmaste tre åren.' Den skrivningen är från 2024 och avser en "
                 "byggnad som renoverades 2012 – dvs. 14 år sedan.",
  utsikt="Fri utsikt över Saltsjön och Djurgården – vatten och grönska i samma blickfång. Den bästa "
         "utblicken i hela urvalet.",
  ljus="Vindsvåning högst upp (4 av 4) i frontläge mot vattnet. Annonsen beskriver 'tilltagen takhöjd och ljusinsläpp genom tre fönster i fil med fri utsikt över Saltsjön och Djurgården'. "
        "Därtill tornrummet med fönster åt flera håll och en solig terrass i söderläge. Ingenting skymmer vare sig sikt eller ljus. Baksidan av samma sak: stora glasytor i söder under ett vindstak, utan redovisad solavskärmning, kan ge besvärande sommarvärme.",
  ljus_betyg="Utmärkt",
  ljus_kort="Vindsvåning i frontläge, tre fönster i fil, söderterrass",
  skick="Genomgående hög standard från renoveringen 2012: Kvänum-kök med bänkskivor i albansk marmor, "
        "integrerade Miele-vitvaror, fiskbensparkett, glasat duschrum, inbyggda högtalare.",
  risker=[
    ("Mycket liten förening – 7 medlemmar", "Hög", "Sju lägenheter delar på alla kostnader. Ett enda betalnings"
     "avbrott, en tvist eller ett oväntat underhållsbehov slår igenom med ca 14 % per medlem. Styrelse"
     "arbetet bärs av ett fåtal personer och den tekniska förvaltningen sköts 'till större delen i egen "
     "regi' – sårbart om nyckelpersoner flyttar."),
    ("Högst belåning per kvm bland de föreningar som äger marken", "Hög", "5,24 Mkr i lån på 667 kvm lägenhetsyta "
     "motsvarar ca 7 860 kr/kvm, mot 1 294–5 421 kr/kvm för övriga. Räntekostnaden 2024 var 258 659 kr, "
     "vilket motsvarar ca 4,9 % snittränta – klart högre än de andra föreningarnas 2,5–4,2 %."),
    ("Mycket tunn likviditet", "Hög", "226 758 kr i kassa och 221 318 kr i yttre fond. Det räcker inte till en "
     "oplanerad tak-, tätskikts- eller fasadåtgärd på ett hus från 1913. Ett underhållsbehov måste "
     "finansieras med lån eller avgiftshöjning – och avgiften är redan hög (4 679 kr/mån)."),
    ("Låg avskrivningstakt döljer förslitning", "Medel", "Avskrivningarna är 123 245 kr/år på en byggnad bokförd "
     "till 48,9 Mkr, dvs. ca 0,25 % per år (motsvarar 400 års avskrivningstid). Föreningen redovisar "
     "därmed ett bättre resultat än vad det faktiska slitaget motiverar – och gick ändå back både 2023 "
     "och 2024."),
    ("Ingen energideklaration i annonsen", "Medel", "Energiprestanda saknas helt i underlaget. Begär den innan bud – "
     "ett tungt murat hus från 1913 med stora fönsterytor och vindsvåning kan ha höga uppvärmnings"
     "kostnader, och värme ingår i avgiften."),
    ("Servitut och samfällighet", "Låg", "Servitut avseende ytan mellan fastigheten och grannfastigheten Silo III, "
     "samt delägarskap i Stora Kvarnens samfällighetsförening (garage, 1 483 kr/mån extra). Läs "
     "servitutsavtalet – det kan begränsa framtida användning av gårdsytan."),
    ("Läge utanför Stockholms stad", "Medel", "Kvarnholmen är trivsamt men perifert. Pendling sker med buss över "
     "Kvarnholmsförbindelsen eller med Sjövägen linje 80 till Nybroplan. Skolutbudet byggs fortfarande ut "
     "(en ny grundskola för 700 elever ingår i planprogrammet men är inte klar). Service och "
     "utbud byggs alltså fortfarande ut i takt med planprogrammet – räkna med bil eller buss för "
     "allt utöver närbutik och kafé."),
  ],
  styrkor=[
    "Överlägset bäst utsikt: Saltsjön och Djurgården, söderterrass, tornrum.",
    "Föreningen äger marken och har hög soliditet (89 %).",
    "115 kvm golvyta totalt – ovanligt rymligt för priset per kvadratmeter räknat på hela ytan.",
    "Hög och tidlös inredningsstandard från 2012, inget renoveringsbehov på kort sikt.",
    "Kvarnholmen är lugnt: låg trafik, vatten, klippor och promenadstråk direkt utanför porten.",
    "Tre fönster i fil mot vattnet, tornrum och söderterrass – ljusinsläpp i urvalets toppskikt.",
  ],
  komparabler=[
    ("Mjölnarvägen 34", "3 rok", "88 kvm", "8 050 000 kr", "91 500 kr/kvm", "2026-08-17"),
    ("Mjölnarvägen 22", "3 rok", "84,5 kvm", "7 300 000 kr", "86 400 kr/kvm", "2026-08-10"),
    ("Mjölnarvägen 18", "3 rok", "83,5 kvm", "7 100 000 kr", "85 000 kr/kvm", "2026-08-11"),
    ("Siloplatsen 10 (vån 11)", "4 rok", "106 kvm", "11 450 000 kr", "108 000 kr/kvm", "2026-08-25"),
    ("Siloplatsen 2 (vån 6)", "4 rok", "104 kvm", "9 825 000 kr", "94 500 kr/kvm", "2026-08-27"),
    ("Tre Kronors väg 35", "4 rok", "92 kvm", "8 750 000 kr", "95 100 kr/kvm", "2026-08-24"),
  ],
  pris_motiv="Detta är det objekt där utgångspriset avviker mest från marknaden. 124 900 kr/kvm på boarean "
             "ska jämföras med ett Kvarnholmen där högsta noterade nivå de senaste sex månaderna är "
             "108 000 kr/kvm (Siloplatsen 10, nyproduktion på våning 11) och där grannhusen på Mjölnarvägen "
             "handlas på 85 000–92 000 kr/kvm. Räknat på hela golvytan om 115 kvm blir utgångspriset "
             "86 900 kr/kvm, vilket är i linje med områdets bättre objekt – men biarea betalas normalt inte "
             "fullt ut. Lägenheten är unik (tornrum, terrass, sjöutsikt) och förtjänar ett tydligt påslag, "
             "men den lilla föreningens svaga likviditet och höga belåning drar åt andra hållet. Rimligt "
             "slutpris 8,3–8,8 Mkr, dvs. 104 000–110 000 kr/kvm på boarean.",
  renovering="Ingen kritisk renovering. Kontrollera dock terrassens tätskikt och takanslutningar före bud – "
             "det är den enskilt dyraste posten om något är fel (150–400 tkr).",
 ),

 dict(
  slug="atlasgatan11",
  namn="Atlasgatan 11",
  omrade="Vasastan (Atlas), Stockholm",
  rubrik="2,5 rok, 72 kvm, våning 2 av 5",
  maklare="Fastighetsbyrån",
  url_booli="https://www.booli.se/annons/6234000",
  url_byra="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/"
           "objekt/?objektID=3494999",
  utgangspris=8995000, boarea=72, biarea=0, rum="2,5", avgift=3773, drift=None,
  vaning="2 av 5", hiss="Ja", balkong="Ja, söderläge mot gård", byggar="1928 (värdeår 1930)",
  energi="149 kWh/kvm/år (deklaration 2020)",
  forening="Brf Tendern 8", orgnr="716408-9414",
  mark="Äganderätt", mark_ok=True,
  storlek_forening="19 bostadsrätter (1 046 kvm) + 1 lokal (28 kvm, kontor), totalyta 1 074 kvm",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 601 kr"),
    ("Soliditet", "62 %"),
    ("Sparande / kvm totalyta", "92 kr"),
    ("Räntekänslighet", "2,48 %"),
    ("Årsavgift / kvm bostadsrättsyta", "647 kr"),
    ("Genomsnittlig skuldränta", "2,92 %"),
    ("Fastighetslån totalt", "1 675 000 kr"),
    ("Årsavgifternas andel av intäkter", "91,2 %"),
  ],
  underhall_gjort="Fjärrvärme 1989 och ny anläggning 2018, stambyte och nya eldragningar 1994, "
                  "balkonger mot gård 2006, hissrenovering 2015, fiber 2015, fönster mot gård 2017, "
                  "säkerhetsdörrar 2022, OVK 2022, spaltventiler 2023, taksäkerhet 2025, "
                  "entrédörr 2026, stamspolning april/maj 2026.",
  underhall_plan="Underhållsplan upprättad 2024, löper till 2073. Planen anger stamspolning 2026, "
                 "'inget större arbete planerat' 2027, OVK 2028, energideklaration 2029, målning takplåt "
                 "2030. Styrelsen bekräftar i augusti 2026 att inga större renoveringar planeras och att "
                 "inga avgiftsjusteringar är beslutade.",
  utsikt="Balkong i söderläge mot grönskande innergård med nyplanterade träd och buskar. Gatusidan mot "
         "Atlasgatan är lugn. Vasaparken och Rörstrandsgatan inom några minuters promenad.",
  ljus="Urvalets svagaste ljusläge. Våning 2 av 5 i en sluten kvartersstruktur, med fönster mot Atlasgatan och mot innergården och balkongen i söderläge mot gården. Mäklaren talar om 'ett fint ljusflöde mellan rummen' i den genomgående planlösningen – men det handlar om sikt genom "
        "lägenheten, inte om direkt solinstrålning. Två trappor upp i en gård omgiven av fyra- till femvåningshus når solen in bara under en del av dagen. Detta är objektets tydligaste avvikelse från ert ljuskrav, och den går inte att bedöma på bild: gå på visning mitt på dagen och en gång till på eftermiddagen.",
  ljus_betyg="Måttlig",
  ljus_kort="Våning 2 av 5 mot sluten gård – begränsad solinstrålning",
  skick="Genomgående välskött genomgångslägenhet med modernt kök, badrum med tvättmaskin och fungerande "
        "öppen spis. Planlösningen tillåter ombyggnad till tre rum.",
  risker=[
    ("Låg våning – urvalets svagaste ljusläge", "Hög", "Våning 2 av 5 ger mindre dagsljus och ingen "
     "utsikt över tak. Söderbalkongen mot gården kompenserar delvis, men i en sluten gård omgiven av "
     "fyra- till femvåningshus når solen in bara under en del av dagen. Det är objektets tydligaste "
     "avvikelse från ert krav på mycket ljus, och den går inte att bedöma på bild. Kontrollera insyn "
     "från gården vid samma tillfälle."),
    ("2,5 rum idag", "Medel", "Det halva rummet begränsar användningen och påverkar andrahandsvärdet: bostaden "
     "säljs vidare som 2,5:a om ingenting görs. Mäklaren anger att planlösningen tillåter en ombyggnad "
     "till tre rum – begär ritning och kontrollera att ingen bärande vägg eller ventilationsstam är i "
     "vägen, att styrelsen godkänner åtgärden, och att inget rum blir utan eget fönster."),
    ("Liten förening", "Låg", "19 lägenheter innebär att varje enskild kostnad slår igenom med drygt 5 % per "
     "lägenhet. Föreningens ekonomi är dock den starkaste i urvalet, vilket väger upp."),
    ("Sparandet är måttligt", "Medel", "92 kr/kvm och år i sparande är lågt i absoluta tal. Med en underhållsplan "
     "till 2073 och en fastighet från 1928 kommer det att behöva höjas – men från en belåning på "
     "1 601 kr/kvm finns gott om utrymme."),
    ("Gasledning i fastigheten", "Låg", "Driftkostnadsposten 'övrigt (gas)' förekommer i området och föreningen "
     "har dragit ny gasledning från gatustam 2015. Kontrollera gasanläggningens status och om spisen är "
     "gasdriven."),
  ],
  styrkor=[
    "Finansiellt starkaste föreningen i urvalet: 1 675 000 kr i totala lån, 62 % soliditet, positivt "
    "resultat 2025 och amortering enligt plan (85 tkr/år).",
    "Låg räntekänslighet (2,48 %) – en procentenhets ränteuppgång kräver bara 2,5 % avgiftshöjning.",
    "Årsavgifterna utgör 91,2 % av intäkterna: nästan ingen exponering mot lokalhyresmarknaden.",
    "Föreningen äger marken.",
    "Tydlig uppsida: 2,5 rum kan bli 3 rum, vilket lyfter både brukbarhet och värde.",
    "Atlasområdet är ett av Stockholms mest efterfrågade kvarter med utmärkt skolutbud (Vasa Real, "
    "Matteusskolan) och närhet till Vasaparken.",
  ],
  komparabler=[
    ("Väringgatan 27", "2 rok", "71 kvm", "8 655 000 kr", "121 900 kr/kvm", "2026-08-26"),
    ("Torsgatan 42B", "2 rok", "70,5 kvm", "9 200 000 kr", "130 500 kr/kvm", "2026-08-23"),
    ("Sveavägen 122", "2 rok", "72 kvm", "9 100 000 kr", "126 400 kr/kvm", "2026-08-26"),
    ("Bråvallagatan 10", "3 rok", "69 kvm", "9 800 000 kr", "142 000 kr/kvm", "2026-08-25"),
    ("Rådmansgatan 76C", "3 rok", "67 kvm", "9 200 000 kr", "137 300 kr/kvm", "2026-08-31"),
    ("Kungstensgatan 35", "3 rok", "72 kvm", "12 750 000 kr", "177 100 kr/kvm", "2026-08-21"),
  ],
  pris_motiv="Vasastan ligger på 133 779 kr/kvm i genomsnitt (tre månader t.o.m. augusti 2026, "
             "+10,3 % på tolv månader). Jämförbara 67–72 kvm i Vasastan har gått på 121 900–142 000 kr/kvm, "
             "med toppnoteringar upp mot 177 000 för prime-adresser. Utgångspriset 124 900 kr/kvm ligger "
             "under snittet. Den låga våningen drar ned; den exceptionellt starka föreningen, den låga "
             "räntekänsligheten, söderbalkongen och möjligheten att göra tre rum drar upp. Rimligt "
             "slutpris 9,4–9,9 Mkr (131 000–137 500 kr/kvm), med 10,1 Mkr som absolut tak.",
  renovering="Ingen kritisk renovering. Ombyggnad till tre rum: 150–300 tkr beroende på om ventilation och "
             "el behöver dras om. Räkna den som frivillig uppsida, inte som ett måste.",
 ),

 dict(
  slug="robertalmstromsgatan10",
  namn="Robert Almströmsgatan 10",
  omrade="Vasastan (Birkastan), Stockholm",
  rubrik="3 rok, 54 + 18 kvm, vindsvåning 6 av 6",
  maklare="Notar",
  url_booli="https://www.booli.se/bostad/4206738",
  url_byra="https://www.notar.se/kopa-bostad/objekt/OBJ5P7XWKP2X298WJX5BV",
  utgangspris=8995000, boarea=54, biarea=18, rum="3", avgift=2249, drift=1250,
  vaning="6 av 6 (hiss ända upp)", hiss="Ja", balkong="Sydvästterrass med elmarkis och vindsensor",
  byggar="1929 (vindsvåning nyproducerad av Innovation Design)",
  energi="E – 152 kWh/kvm/år (deklaration 2019-10-16)",
  forening="Brf Stengodset 20", orgnr="769609-9451",
  mark="Äganderätt (föreningen svarar 'Ja' på om den äger marken)", mark_ok=True,
  storlek_forening="37 bostadsrätter + 1 lokal med hyresrätt. Äkta förening, registrerad 2003, "
                   "förvärvade fastigheten 2003.",
  ar_ar="2025",
  nyckeltal=[
    ("Bostadsrättens indirekta nettoskuld", "107 097 kr"),
    ("Andelstal (avgifter)", "2,26341 %"),
    ("Beräknad nettoskuld i föreningen", "ca 4,7 Mkr"),
    ("Överlåtelseavgift", "2 072 kr (betalas av köparen)"),
    ("Pantsättningsavgift", "888 kr"),
    ("Månadsavgift", "2 249 kr + obligatorisk balkongavgift 493 kr"),
    ("Energiprestanda", "152 kWh/kvm/år, klass E"),
    ("Kommande avgiftsändringar", "Inga planerade (styrelsen 2026-08-31)"),
  ],
  underhall_gjort="Stambyte och elstigar 2005, fasadrenovering mot gatan samt takplåt 2006–2007, "
                  "trapphus 2009, ventilationskanaler och don 2012–2013, tvättstuga 2013 och 2015, "
                  "fönsterrenovering 2014, nya källarförråd 2015, cykelparkering 2018, OVK utan "
                  "anmärkning 2023, upprustning av innergård 2024, fönstermålning i söderläge samt "
                  "stamspolning av samtliga stammar och stick 2025.",
  underhall_plan="Styrelsen uppger 2026-08-31 att föreningen 'i dagsläget inte har någon större renovering "
                 "planerad som kräver annan finansiering än egen kassa' och att inga avgiftsändringar är "
                 "planerade.",
  utsikt="Panoramafönster och takkupor mot takåsar, lokala landmärken och k-märkta fastigheter – helt "
         "befriat från insyn. Takutsikt snarare än grönska; Rödabergsparken, Vasaparken och Karlbergs "
         "slottspark ligger dock inom promenadavstånd.",
  ljus="Urvalets ljusaste bostad tillsammans med Bastugatan 55. Vindsvåning högst upp (6 av 6), 3,3 m till nock, panoramafönster som enligt annonsen 'skänker omättligt med ljus', och stora fönster i takkupor åt flera håll: ett insynsfritt morgonljus mot Filadelfiakyrkan och Rörstrands "
        "slott, ett annat mot föreningens grönskande innergård. Terrassen ligger i sydväst med sol från tidig morgon till kväll. Att elmarkis med vindsensor redan är installerad säger något om hur mycket sol den får.",
  ljus_betyg="Utmärkt",
  ljus_kort="Panoramafönster, takkupor åt flera håll, sydvästterrass",
  skick="Nyproducerad vindsvåning av Innovation Design. Handtäljd ekparkett med vattenburen golvvärme och "
        "dimbara spotlights i samtliga rum, 3,3 m till nock, änglatrappor, platsbyggt kök med "
        "carraramarmor och mässingsdetaljer, kombiugn, diskmaskin, vinkyl, braskamin, badrum med "
        "fiskbensmönstrad marmor, två sovrum med inbyggda garderober.",
  risker=[
    ("Nyinredd vindsvåning – den klassiska riskprofilen", "Hög", "Vindskonverteringar har en överrepresentation av "
     "fel kring tätskikt, takfönster, kondens, sommarvärme och stegljud mot underliggande lägenhet. Begär "
     "slutbesiktning, entreprenadhandlingar, garantibevis och uppgift om garantitidens utgång. Fråga "
     "särskilt om kylning/solavskärmning och om takfönstren är av lågenergityp."),
    ("54 kvm boarea och 18 kvm biarea", "Medel", "Priset per kvadratmeter boarea (166 574 kr) är urvalets högsta. "
     "Biarean är fullt användbar golvyta men värderas normalt lägre. Kontrollera i mätbeviset hur ytan är "
     "fördelad och hur stor del av ytan som ligger under snedtak."),
    ("Obligatorisk balkongavgift", "Medel", "493 kr/mån utöver avgiften, dvs. 2 742 kr/mån i praktiken. Det höjer "
     "den faktiska avgiften med 22 % jämfört med den som anges i annonsen."),
    ("Årsredovisningen är inte publik", "Hög", "Byrån publicerar inte årsredovisningen på annonssidan och Vitecs "
     "dokumentserver kräver inloggning. Analysen bygger därför på mäklarens objektsdata: indirekt "
     "nettoskuld 107 097 kr vid andelstal 2,26341 %, vilket motsvarar ca 4,7 Mkr i nettoskuld för "
     "föreningen. Begär årsredovisning 2025 och stadgar före bud."),
    ("Energiklass E från 2019", "Låg", "Deklarationen är från oktober 2019 och närmar sig tioårsgränsen. "
     "152 kWh/kvm/år är medelmåttigt."),
    ("Bilplatskö", "Låg", "Sju egna parkeringsplatser med kö, ca 1 700 kr/mån. Boendeparkering i övrigt."),
  ],
  styrkor=[
    "Klart bäst skick i urvalet – nyproducerad standard, ingenting behöver göras.",
    "Låg avgift även med balkongavgiften inräknad (2 742 kr/mån för 72 kvm golvyta).",
    "Hiss ända upp till lägenhetsplanet, vilket är ovanligt för vindsvåningar och en påtaglig "
    "vardagsfördel.",
    "Föreningen äger marken, är en äkta förening och har mycket låg indirekt nettoskuld (107 097 kr).",
    "Stambyte 2005 och stamspolning 2025 – de tyngsta posterna är gjorda och inga större projekt planeras.",
    "Tre riktiga rum från dag ett: sovrum, gästrum eller arbetsrum, och sällskapsyta.",
    "Urvalets ljusaste bostad tillsammans med Bastugatan 55: panoramafönster, takkupor åt flera håll "
    "och en sydvästterrass med sol från morgon till kväll.",
  ],
  komparabler=[
    ("Tomtebogatan 22", "3 rok", "60 kvm", "9 860 000 kr", "164 300 kr/kvm", "2026-08-28"),
    ("Sigtunagatan 19", "3 rok", "56 kvm", "9 650 000 kr", "172 300 kr/kvm", "2026-08-25"),
    ("Norrbackagatan 27A", "2 rok", "38 kvm", "6 200 000 kr", "163 200 kr/kvm", "2026-08-25"),
    ("Rörstrandsgatan 10 (vån 6)", "2 rok", "82+4 kvm", "13 850 000 kr", "168 900 kr/kvm", "2026-08-28"),
    ("Birkagatan 17A", "1 rok", "35 kvm", "5 560 000 kr", "158 900 kr/kvm", "2026-08-25"),
    ("Väringgatan 27", "2 rok", "71 kvm", "8 655 000 kr", "121 900 kr/kvm", "2026-08-26"),
  ],
  pris_motiv="Birkastan ligger på 145 314 kr/kvm i snitt för de 35 senaste noteringarna, och mindre "
             "lägenheter i toppskick handlas på 155 000–175 000 kr/kvm. Utgångspriset 166 574 kr/kvm på "
             "boarean är därmed marknadsmässigt satt, inte ett lockpris – och räknat på hela golvytan om "
             "72 kvm blir det 124 900 kr/kvm, vilket är billigt för Birkastan. Skicket och den låga "
             "avgiften motiverar en premie; vindskonverteringsrisken och den låga boarean motiverar en "
             "rabatt. Rimligt slutpris 9,2–9,7 Mkr (170 000–180 000 kr/kvm boarea, 128 000–135 000 kr/kvm "
             "golvyta).",
  renovering="Ingen kritisk renovering – bostaden är nyproducerad. Budgetera i stället 30–50 tkr för en "
             "oberoende överlåtelsebesiktning med fuktkontroll av tak och takfönster.",
 ),

 dict(
  slug="katarinabangata33",
  namn="Katarina Bangata 33",
  omrade="Södermalm, Stockholm",
  rubrik="2 rok, 80 kvm (62 + 18 loft), vindsvåning 5 av 5",
  maklare="Erik Olsson Fastighetsförmedling",
  url_booli="https://www.booli.se/annons/6044162",
  url_byra="https://www.erikolsson.se/homes/Lagenhet-2rum-Katarina-Bangata-33-Sodermalm-"
           "Stockholm-kommun-5993019",
  utgangspris=11895000, boarea=80, biarea=0, rum="2", avgift=2995, drift=680,
  vaning="5 av 5", hiss="Ja, hela vägen upp", balkong="Privat takterrass", byggar="1914",
  energi="E – 124 kWh/kvm/år (deklaration 2018-04-20)",
  forening="Brf Bondetorpet 33", orgnr="769604-0281",
  mark="TOMTRÄTT – avgäldsperioden började 2018 och löper till 2028", mark_ok=False,
  storlek_forening="26 bostadsrätter + 1 lokal. Äkta förening. Gemensam tvättstuga, två innergårdar, "
                   "övernattningslägenhet (300 kr/dygn).",
  ar_ar="Mäklarens föreningsuppgifter, kontrollerade med styrelsen 2026-03-23",
  nyckeltal=[
    ("Fastighetslån", "0 kr – föreningen är helt skuldfri"),
    ("Andelstal (avgifter)", "3,4021 %"),
    ("Indirekt nettoskuld", "0 kr"),
    ("Månadsavgift", "2 995 kr (449 kr/kvm/år)"),
    ("Senaste avgiftshöjning", "+10 % från 2026-01-01"),
    ("Överlåtelseavgift", "1 480 kr (betalas av köparen)"),
    ("Markupplåtelse", "Tomträtt, avgäldsperiod 2018–2028"),
    ("Energiprestanda", "124 kWh/kvm/år, klass E"),
  ],
  underhall_gjort="Enligt mäklaren är 'stora renoveringar redan genomförda'. Föreningen hänvisar i övrigt "
                  "till årsredovisningen, som inte publiceras öppet.",
  underhall_plan="Styrelsen uppger 2026-03-23 att inga nya beslut finns, men att 'avgiftshöjningar kan "
                 "komma p.g.a. förändrat intäkts- och utgiftsläge 2026 och framöver'. Föreningen bekräftar "
                 "samtidigt att avgäldsperioden sträcker sig till 2028.",
  utsikt="Takterrass med utsikt över Södermalms takåsar och Katarina kyrka. Takutsikt snarare än grönska.",
  ljus="Vindsvåning 5 av 5 med ljusinsläpp via utgången till takterrassen, takfönster över badkaret och fönster i sovrummet på övre plan. Motbilden är hård: ett av rummen på nedre plan saknar fönster helt, och delar av övre planet ligger under snedtak. En bostad där ett av rummen är utan dagsljus är svår "
        "att förena med ert krav på mycket ljus.",
  ljus_betyg="God – med förbehåll",
  ljus_kort="Takfönster och terrassdörr – men ett rum helt utan fönster",
  skick="Exklusivt renoverad vindsvåning: kök med marmorbänkskiva och köksö, två badrum varav ett med "
        "badkar under takfönster, helkaklat badrum på entréplan, master suite på övre plan.",
  risker=[
    ("Tomträtt – uppfyller inte ert grundkrav", "Kritisk", "Fastigheten är upplåten med tomträtt. Nuvarande "
     "avgäldsperiod började 2018 och löper ut 2028, vilket innebär omförhandling om drygt två år. "
     "Stockholms stad beräknar numera avgälden som 3,25 % av 30 % av markens taxeringsvärde, och de "
     "omräkningar som slagit igenom från december 2025 har på sina håll inneburit höjningar upp till "
     "126 %. Höjningen fasas in över fem år men har inget tak. Detta är den enskilt största dolda "
     "kostnaden i hela urvalet."),
    ("Den låga avgiften är delvis en illusion", "Hög", "2 995 kr/mån ser mycket lågt ut, men den bygger på att "
     "föreningen är skuldfri och betalar dagens avgäld. En avgäldshöjning slår rakt in i avgiften eftersom "
     "föreningen inte har några lån att amortera bort. Å andra sidan har en skuldfri förening full "
     "lånekapacitet att möta höjningen – kostnaden kommer ändå, men kan spridas över tid."),
    ("Ett fönsterlöst rum räknas in i boytan", "Medel", "'Ett extra rum utan fönster finns också på nedre plan – "
     "perfekt som ett mysigt barnrum, gästrum eller hemmakontor.' Ett rum utan fönster är inte ett "
     "godkänt sovrum enligt Boverkets byggregler. Reellt är detta en tvåa med sovloft – och ett rum "
     "helt utan dagsljus går rakt emot ert krav på mycket ljus."),
    ("Areauppgifterna spretar", "Hög", "Mätbeviset anger 80 kvm (62 kvm entréplan + 18 kvm loft inklusive trappa), "
     "medan mäklarbilden anger 70 kvm och säljtexten talar om 'cirka 90 kvadratmeter golvyta'. Tre olika "
     "siffror i samma underlag. Utgå från mätbevisets 80 kvm och betala inte för 90."),
    ("Lång marknadstid utan bud", "Medel", "Uppdraget tecknades 2026-03-16 och objektet publicerades på byråns "
     "hemsida 2026-07-31. Med 7 074 sidvisningar på Booli och inga registrerade bud är signalen tydlig: "
     "marknaden anser att priset är för högt."),
    ("Avgiftshöjning redan gjord", "Medel", "Avgifterna höjdes med 10 % från januari 2026 och styrelsen flaggar för "
     "att fler höjningar kan komma."),
  ],
  styrkor=[
    "Helt skuldfri förening – ingen räntekänslighet alls i dagsläget.",
    "Hiss hela vägen upp till vindsvåningen.",
    "Privat takterrass med utsikt över Katarina kyrka.",
    "Hög och genomarbetad inredningsstandard, två badrum.",
    "Mycket attraktivt läge mitt på Södermalm, nära Nytorget och Vitabergsparken.",
  ],
  komparabler=[
    ("Katarina Bangata 49", "3 rok", "72 kvm", "9 800 000 kr", "136 100 kr/kvm", "2026-08-23"),
    ("Närkesgatan 2 (vån 6)", "2 rok", "65+10 kvm", "11 250 000 kr", "173 100 kr/kvm", "2026-08-23"),
    ("Södermannagatan 52 (vån 5)", "3 rok", "70 kvm", "9 500 000 kr", "135 700 kr/kvm", "2026-08-26"),
    ("Södermannagatan 45", "3,5 rok", "82 kvm", "11 500 000 kr", "140 200 kr/kvm", "2026-08-30"),
    ("Bysistorget 8", "3 rok", "77 kvm", "10 000 000 kr", "129 900 kr/kvm", "2026-08-28"),
    ("Maria Prästgårdsgata 26", "3 rok", "67 kvm", "9 950 000 kr", "148 500 kr/kvm", "2026-08-26"),
  ],
  pris_motiv="Utgångspriset 148 688 kr/kvm ligger i toppskiktet för Södermalm, där jämförbara objekt i "
             "samma storleksklass gått på 130 000–148 500 kr/kvm och där bara riktiga toppvåningar med "
             "utsikt nått 173 000. Räknat på mätbevisets 80 kvm motsvarar ett marknadsmässigt pris "
             "130 000–140 000 kr/kvm, dvs. 10,4–11,2 Mkr. Från det ska dras dels att den ena hälften av "
             "ytan är loft och ett rum saknar fönster, dels tomträttsrisken inför 2028. En rabatt på "
             "5–10 % för tomträtten är rimlig. Rimligt slutpris 9,6–10,3 Mkr. Objektet uppfyller dock "
             "inte ert krav på att föreningen ska äga marken och redovisas därför endast kortfattat.",
  renovering="Ingen kritisk renovering – bostaden är genomrenoverad.",
 ),

 dict(
  slug="johannesplan1",
  namn="Johannes Plan 1",
  omrade="Norrmalm, Stockholm",
  rubrik="2 rok, 74 kvm, våning 4",
  maklare="Behrer & Partners",
  url_booli="https://www.booli.se/bostad/4095611",
  url_byra="https://www.behrer.se/objekt/johannes-plan-1/",
  utgangspris=10500000, boarea=74, biarea=0, rum="2", avgift=4673, drift=1083,
  vaning="4", hiss="Ja", balkong="Ja, söderläge", byggar="1885 (värdeår 1982)",
  energi="E",
  forening="Brf Johannes Plan 1-3", orgnr="769603-4730",
  mark="Äganderätt", mark_ok=True,
  storlek_forening="27 bostadsrätter (2 658 kvm) + 4 lokaler (712 kvm), totalyta 3 370 kvm. "
                   "Äkta förening, bildad 1998, förvärvade fastigheten 2000.",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 421 kr (2024: 9 109 kr)"),
    ("Soliditet", "89 % – uppblåst av uppskrivningsfond om 71,0 Mkr"),
    ("Sparande / kvm totalyta", "382 kr"),
    ("Räntekänslighet", "7,72 %"),
    ("Årsavgift / kvm bostadsrättsyta", "703 kr"),
    ("Genomsnittlig skuldränta", "2,52 %"),
    ("Fastighetslån totalt", "14 408 500 kr"),
    ("Årsavgifternas andel av intäkter", "40,7 %"),
  ],
  underhall_gjort="Fasadrenovering mot gatan 2006, ny fjärrvärmecentral 2007, passersystem 2017, "
                  "stamspolning och utbyte av trasiga rörstammar 2019–2020, radonsanering med flera "
                  "mätningar 2020–2023, nytt tak och plåtarbeten 2022, tätskikt kungsbalkonger 2022–2023, "
                  "gårdsfasad ny puts 2022–2023, tätskikt gård 2022–2023, fönsterrenovering gårdssidan "
                  "2022–2023, OVK 2023, byte av 5 utdömda balkonger 2023, radonsug 2024, byte och relining "
                  "av avloppsrör i nedre källare 2025, fönsterrenovering mot gatan 2025, spolning och "
                  "filmning av avloppsrör 2025.",
  underhall_plan="2026–2027: åtgärder på kungsbalkonger, eventuell relining av stammar, byte av "
                 "lysrörsarmaturer. Hissbesiktning aviserad inom några år. Underhållsplan upprättad 2023, "
                 "uppdaterad 2026, löper till 2072.",
  utsikt="Söderbalkong över Stockholms takåsar och kyrktorn. Johannes kyrka med kyrkogård och park ligger "
         "direkt intill, vilket ger grönska mitt i city – men det är en park, inte en utblick över natur.",
  ljus="Bäst fönster av de objekt som inte ligger högst upp i huset. Takhöjd ca 3,5 m och, med annonsens ord, 'ett ljust och generöst sällskapsrum med två högresta fönster'; pardörrar leder ut till en söderbalkong med sol och fri sikt över Stockholms silhuett. Våning 4 – annonsen anger inte "
        "husets totala antal våningar, så kontrollera vid visning om något grannhus skuggar mot söder.",
  ljus_betyg="Mycket god",
  ljus_kort="3,5 m takhöjd, två högresta fönster, söderbalkong",
  skick="Takhöjd ca 3,5 m, kakelugn, stuckatur, bevarad originalparkett. Renoverat badrum med golvvärme "
        "och komfortgolvvärme, renoverat kök med Ilve-spis, diskmaskin och marmorbänkskivor.",
  risker=[
    ("Radon", "Hög", "Föreningen har haft en pågående radonsanering med upprepade mätningar och åtgärder "
     "2020–2023 samt installation av radonsug 2024. Begär de senaste mätprotokollen för just denna "
     "lägenhet innan bud – radon under 200 Bq/m3 ska kunna styrkas skriftligt."),
    ("Endast två rum", "Medel", "74 kvm men bara ett sovrum. För två personer räcker ytan gott, men det "
     "begränsar flexibiliteten och andrahandsvärdet: en bostad som köps som tvåa och används som trea "
     "säljs också som tvåa. Takhöjden på 3,5 m och de generösa rummen gör en avskiljning möjlig – "
     "kontrollera stuckatur, fönstersättning och styrelsens inställning, och att ingen del av bostaden "
     "blir utan eget fönster."),
    ("Kraftigt lokalberoende", "Hög", "Fyra lokaler om 712 kvm – 21 % av ytan men ca 59 % av intäkterna. "
     "Årsavgifterna täcker bara 40,7 % av rörelseintäkterna. En vakans i en av lokalerna får stort "
     "genomslag på avgiften."),
    ("Soliditeten är bokföringsmässigt uppblåst", "Medel", "89 % soliditet ser starkt ut, men förändringen från "
     "67 % till 89 % beror på övergången från K2 till K3 och en uppskrivningsfond om 71,0 Mkr. Det är en "
     "omvärdering av fastigheten, inte kassa. Den ansamlade förlusten är fortfarande -21,6 Mkr och "
     "föreningen redovisade -12,3 Mkr (2023) och -14,6 Mkr (2022) i resultat."),
    ("Hög räntekänslighet", "Hög", "7,72 % – en procentenhets högre snittränta kräver nästan 8 % avgiftshöjning. "
     "Snitträntan är i dag låg (2,52 %) vilket innebär att det finns mer att förlora än att vinna när "
     "lånen villkorsändras."),
    ("Hög avgift", "Medel", "4 673 kr/mån för 74 kvm motsvarar 758 kr/kvm/år – näst högst i urvalet."),
    ("Läge", "Medel", "Norrmalm är den minst gröna och mest urbana adressen i urvalet. Närhet till Kungsgatan och "
     "Sveavägen innebär trafik och nattliv. Kontrollera ljudnivån kvällstid, särskilt från balkongen."),
  ],
  styrkor=[
    "Sekelskiftesarkitektur av hög klass: 3,5 m takhöjd, kakelugn, stuckatur, originalparkett.",
    "Föreningen äger marken och amorterade 9 Mkr under 2025 – belåningen per kvm nästan halverades.",
    "Sparandet är starkast i urvalet (382 kr/kvm) och resultatet vände till +1,37 Mkr 2025.",
    "Mycket genomarbetad underhållshistorik 2019–2025: tak, balkonger, fasad, fönster, avloppsstammar.",
    "Söderbalkong och park direkt utanför.",
    "Utmärkt skolutbud (Adolf Fredriks musikklasser, Norra Real) och oslagbar kollektivtrafik.",
  ],
  komparabler=[
    ("Johannes Plan 1 (vån 4, samma typ)", "2 rok", "74 kvm", "10 275 000 kr", "138 900 kr/kvm", "2021-05-25"),
    ("Johannes Plan 3", "3 rok", "94 kvm", "13 700 000 kr", "145 700 kr/kvm", "2026-04-17"),
    ("Regeringsgatan 78", "2 rok", "63 kvm", "9 200 000 kr", "146 000 kr/kvm", "2026-06-27"),
    ("Wallingatan 31", "3 rok", "80 kvm", "11 100 000 kr", "138 800 kr/kvm", "2026-06-15"),
    ("Tegnérgatan 5", "3 rok", "77 kvm", "12 350 000 kr", "160 400 kr/kvm", "2026-05-15"),
    ("Blekholmsterrassen 9", "2 rok", "71 kvm", "10 000 000 kr", "140 800 kr/kvm", "2026-08-14"),
  ],
  pris_motiv="Den starkaste jämförelsen finns i huset självt: en 2 rok om 74 kvm på våning 4 – med all "
             "sannolikhet samma lägenhet – såldes 2021-05-25 för 10 275 000 kr (138 900 kr/kvm). "
             "Utgångspriset i dag, 141 892 kr/kvm, ligger 2 % över den nivån. Norrmalm som helhet ligger på "
             "128 829 kr/kvm i genomsnitt för de senaste noteringarna, medan de bättre adresserna når "
             "140 000–160 000. Priset är alltså varken lockpris eller övervärderat – det är realistiskt "
             "satt. Radonfrågan, det kommande balkongarbetet och den höga avgiften motiverar att lägga sig "
             "i den nedre delen av intervallet. Rimligt slutpris 10,0–10,5 Mkr.",
  renovering="Ingen kritisk renovering av ytskikt. En frivillig avskiljning av ett tredje rum kostar "
             "50–150 tkr, men den ska i så fall göras utan att något rum blir utan eget fönster – de "
             "två högresta fönstren är bostadens främsta kvalitet. Avsätt därutöver en reserv om "
             "radonmätningen efter tillträde skulle visa förhöjda värden.",
 ),

 dict(
  slug="bastugatan55",
  namn="Bastugatan 55, 5 tr",
  omrade="Södermalm (Mariaberget), Stockholm",
  rubrik="2 rok, 64 + 13 kvm, vindsvåning med takterrass",
  maklare="Ett Mäkleri",
  url_booli="https://www.booli.se/annons/6221977",
  url_byra="https://www.ettmakleri.se/objekt/bastugatan-55-5-tr-sodermalm/",
  utgangspris=11500000, boarea=64, biarea=13, rum="2", avgift=5537, drift=748,
  vaning="5 av 5", hiss="Ja", balkong="Egen takterrass", byggar="1905 (huset färdigställt 1905–06)",
  energi="115 kWh/kvm/år (deklaration 2023-06-07)",
  forening="Brf Skinnarviksberget", orgnr="716403-2232",
  mark="Äganderätt", mark_ok=True,
  storlek_forening="39 bostadsrätter (2 917 kvm) + 5 lokaler (306 kvm) + 28 garageplatser. "
                   "Totalyta 3 573 kvm. Fastighetsbeståndet omfattar husen B55, T46, T48 och K10.",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 279 kr"),
    ("Soliditet", "0 % – eget kapital -4 875 857 kr"),
    ("Balanserat resultat", "-10 252 601 kr"),
    ("Sparande / kvm totalyta", "163 kr"),
    ("Räntekänslighet", "5,80 %"),
    ("Årsavgift / kvm bostadsrättsyta", "725 kr (+11,7 % mot 2024)"),
    ("Genomsnittlig skuldränta", "4,15 %"),
    ("Fastighetslån totalt", "12 481 214 kr"),
  ],
  underhall_gjort="Totalrenovering av de äldre husen T48 och B55 år 1975 med el- och rörstambyte, "
                  "takomläggning, fasadputs och nya hissar. Därefter: tätskikt gårdsbjälklag 2008, "
                  "fönsterrenovering med energiglas 2010, ventilationssystem 2013, tak K10 2014, "
                  "värmesystem 2017, fasadputs 2018–2020, nytt låssystem 2019, fasader T46/K10 2020, "
                  "hissmodernisering och trapphus B55 2021–2022, IMD el 2022, garageportar 2023, "
                  "hissmaskineri T48 2023, fönsterrenovering 2024, fönstermålning 2024–2025.",
  underhall_plan="2026: målning av entrépartier, FRAMTAGANDE AV UNDERLAG (FÖRSTUDIE) FÖR STAMBYTE, "
                 "fastighetsnära insamling enligt nya sopsorteringskrav, reparation av T48:s fasad samt "
                 "åtgärder på tak och avvattning. Underhållsplanen uppdaterades 2025.",
  utsikt="Vidsträckt utsikt åt tre väderstreck över Riddarfjärden, Stockholms takåsar, kyrktorn och "
         "landmärken. Skinnarviksberget och Ivar Los park ligger direkt utanför porten – både grönska och "
         "vatten i blickfånget. Den absoluta utsiktstoppen i urvalet tillsammans med Mjölnarvägen.",
  ljus="Urvalets ljusaste bostad tillsammans med Robert Almströmsgatan 10, och den enda med redovisade 'fönster i tre väderstreck' i den öppna köks- och vardagsrumslösningen. Därtill imponerande takhöjd under synliga takbjälkar och takfönster som ger dagsljus även i badrummet. "
        "Annonsens 'fantastiska ljusinsläpp' är för en gångs skull en rimlig beskrivning.",
  ljus_betyg="Utmärkt",
  ljus_kort="Fönster i tre väderstreck plus takfönster, hög takhöjd",
  skick="Unik vindsvåning med synliga takbjälkar, hög takhöjd och rikligt dagsljus. Öppen köks- och "
        "vardagsrumslösning med braskamin och köksö, sovrum med utgång till terrassen och angränsande "
        "badrum med bastu. Gott om förvaring, delvis på loft. Takterrassen totalrenoverad 2025–2026.",
  risker=[
    ("Negativt eget kapital", "Kritisk", "Föreningens egna kapital är -4 875 857 kr och det balanserade resultatet "
     "-10 252 601 kr. Soliditeten redovisas som 0 %. Tillgångarna (9,1 Mkr bokfört) understiger skulderna "
     "(14,0 Mkr). Det är delvis en bokföringseffekt i en gammal förening med lågt bokfört fastighetsvärde, "
     "men det innebär också att föreningen saknar bokförd buffert och har begränsad förmåga att ta upp nya "
     "lån på fördelaktiga villkor."),
    ("Stambyte på väg – den stora obekanta posten", "Kritisk", "Rörstambytet i B55 och T48 gjordes 1975. Under 2026 "
     "tar föreningen fram en förstudie för stambyte. Ett fullständigt stambyte i ett bestånd om 3 573 kvm "
     "kostar erfarenhetsmässigt 12 000–18 000 kr/kvm, dvs. storleksordningen 43–64 Mkr. Med andelstalet "
     "2,67 % motsvarar det 1,15–1,7 Mkr för denna lägenhet, antingen som avgiftshöjning eller som "
     "kapitaltillskott. Detta är inte prissatt i utgångspriset."),
    ("Återkommande vattenskador på just takterrasser", "Hög", "Årsredovisningen listar renovering av takterrass "
     "efter vattenskada för lägenhet 11 i B55 (2013), lägenhet 58 i T46 samt totalrenovering av takterrass "
     "för lägenhet 12 i B55 (2025–2026). Annonsen anger att denna lägenhets takterrass totalrenoverats "
     "2025–2026 efter vattenskada. Att terrassen precis är åtgärdad är positivt för just detta objekt, men "
     "mönstret visar ett systematiskt konstruktionsproblem i huset. Begär skadeanmälningar, "
     "besiktningsprotokoll och garantihandlingar för den utförda renoveringen."),
    ("Högst avgift i urvalet", "Hög", "5 537 kr/mån för 64 kvm boarea motsvarar 1 038 kr/kvm/år. Årsavgifterna i "
     "föreningen höjdes med 11,7 % mellan 2024 och 2025 (från 649 till 725 kr/kvm)."),
    ("Hög räntekostnad", "Hög", "Snittränta 4,15 % – klart högst i urvalet – på 12,48 Mkr i lån. Räntekänsligheten "
     "är 5,80 %. Föreningen omförhandlade under 2025 1,9 Mkr på ett år för att möjliggöra ytterligare "
     "amortering, vilket är ansvarsfullt men också ett tecken på att kassan är ansträngd."),
    ("Budgivningen har redan passerat vår smärtgräns", "Hög", "Högsta bud enligt annonsen är 10 400 000 kr efter "
     "19 dagar på marknaden, dvs. 162 500 kr/kvm."),
  ],
  styrkor=[
    "Sannolikt den mest spektakulära bostaden i urvalet: utsikt åt tre håll över Riddarfjärden.",
    "Föreningen äger marken.",
    "Skinnarviksberget och Ivar Los park utanför porten – grönska och bad inom två minuter.",
    "Bäst energiprestanda i urvalet (115 kWh/kvm/år).",
    "Takterrassen är nyrenoverad, hissen moderniserad 2022, fönstren renoverade 2010 och 2024.",
    "Bastu i badrummet och braskamin.",
    "Fönster i tre väderstreck och takfönster – urvalets bästa ljusinsläpp tillsammans med "
    "Robert Almströmsgatan 10.",
  ],
  komparabler=[
    ("Heleneborgsgatan 24", "3 rok", "74 kvm", "11 500 000 kr", "155 400 kr/kvm", "2026-08-27"),
    ("Maria Prästgårdsgata 26", "3 rok", "67 kvm", "9 950 000 kr", "148 500 kr/kvm", "2026-08-26"),
    ("Heleneborgsgatan 3", "3,5 rok", "77 kvm", "10 700 000 kr", "139 000 kr/kvm", "2026-08-24"),
    ("Närkesgatan 2 (vån 6)", "2 rok", "65+10 kvm", "11 250 000 kr", "173 100 kr/kvm", "2026-08-23"),
    ("Krukmakargatan 2", "2,5 rok", "61 kvm", "7 900 000 kr", "129 500 kr/kvm", "2026-08-21"),
    ("Bysistorget 8", "3 rok", "77 kvm", "10 000 000 kr", "129 900 kr/kvm", "2026-08-28"),
  ],
  pris_motiv="Utgångspriset 179 688 kr/kvm är urvalets högsta och överstiger allt som sålts på Södermalm "
             "de senaste sex månaderna utom enstaka toppvåningar (Närkesgatan 2 på 173 100 kr/kvm). "
             "Utsikten och terrassen motiverar en tydlig premie mot Mariabergets normalnivå på "
             "129 500–155 400 kr/kvm, men föreningens finansiella läge gör det motsatta: negativt eget "
             "kapital, 4 279 kr/kvm i skuld, 4,15 % snittränta, en avgift som redan höjts 11,7 % och en "
             "stambytesförstudie som startar 2026. Den framtida stambyteskostnaden på uppskattningsvis "
             "1,15–1,7 Mkr för denna andel ska dras av från vad man är beredd att betala i dag. Rimligt "
             "slutpris 9,8–10,4 Mkr (153 000–162 500 kr/kvm). Budet ligger redan på 10,4 Mkr – vilket "
             "innebär att taket är nått.",
  renovering="Ingen kritisk renovering av bostaden. Men avsätt mentalt 1,15–1,7 Mkr för andelen i ett "
             "kommande stambyte – den kostnaden är reell även om den kommer som avgiftshöjning i stället "
             "för som faktura.",
 ),

 dict(
  slug="kvarngatan22",
  namn="Kvarngatan 22",
  omrade="Södermalm (Kvarnberget), Stockholm",
  rubrik="2 rok, 91 + 14 kvm, vindsvåning med takterrass och två balkonger",
  maklare="Alicia Edelman",
  url_booli="https://www.booli.se/annons/6171764",
  url_byra="https://aliciaedelman.se/bostad/lagenhet/kvarngatan-22-stockholm-obj5phkf5m3hcm9vxjtbp",
  utgangspris=None, boarea=91, biarea=14, rum="2", avgift=5679, drift=708,
  vaning="3 av 4", hiss="Nej", balkong="Två balkonger + takterrass", byggar="1840 (värdeår 1960)",
  energi="E – 121 kWh/kvm/år (deklaration 2020-02-10)",
  forening="Brf Nederland mindre 13", orgnr="716416-3466",
  mark="Äganderätt (fastigheten förvärvad 1975 för 1 100 000 kr)", mark_ok=True,
  storlek_forening="7 bostadsrätter (437,5 kvm boarea): 6 st 2 rok och 1 st 3 rok. Inga lokaler, ingen "
                   "hyresrätt. Äkta förening, registrerad 1975, stadgar registrerade 2018. "
                   "11 medlemmar vid årsskiftet.",
  ar_ar="2024",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 775 kr (2023: 1 840 kr)"),
    ("Soliditet", "55,7 % (2023: 53,3 %)"),
    ("Sparande / kvm", "162 kr"),
    ("Räntekänslighet", "3,1 %"),
    ("Årsavgift / kvm bostadsrättsyta", "573 kr"),
    ("Årsavgifternas andel av intäkter", "99,1 %"),
    ("Fastighetslån totalt", "ca 777 000 kr"),
    ("Genomsnittlig skuldränta", "2,75 %"),
    ("Resultat efter finansiella poster", "+51 tkr (2023: +58 tkr)"),
    ("Taxeringsvärde 2022", "19,8 Mkr, varav mark 13,6 Mkr"),
  ],
  underhall_gjort="Skorstensrenovering 2022 (samt radonsanering 158 tkr och skorstensplattform 37 tkr), "
                  "ny varmvattenberedare 2021, OVK, ventilationsåtgärder, energideklaration och "
                  "stamspolning inklusive filmning utan anmärkning 2020, målning av takplåt 2018, "
                  "balkongbygge och nya balkongdörrar 2017, trapphusrenovering 2016, "
                  "fönsterrenovering 2010.",
  underhall_plan="Föreningen har en aktuell underhållsplan och uppger att inga större renoveringar är "
                 "planerade. Stamspolning och filmning planeras 2026/2027. Vid filmningen 2020 bedömdes "
                 "stammarna behöva relining eller byte om cirka 10–20 år, dvs. någon gång 2030–2040. "
                 "Årsavgifterna var oförändrade under 2024 och inga avgiftsändringar är beslutade "
                 "(avstämt med styrelsen 2026-04-29).",
  utsikt="Takterrass och två balkonger högt uppe på Kvarnberget, med utsikt över Södermalms takåsar och "
         "trädkronor. Grönskan når upp i terrasshöjd – på bilderna står trädkronorna i nivå med "
         "räcket. Kullerstensgator och äldre bebyggelse runt knuten; Mariatorget, Mariaberget och "
         "Monteliusvägen inom några minuters promenad.",
  ljus="Vindsvåning under synliga takbjälkar där ljuset, med annonsens ord, 'faller in från flera håll'. "
       "Kupfönster åt skilda väderstreck, ljusa ytskikt och tre egna uteplatser – två balkonger och en "
       "takterrass – gör bostaden ovanligt ljus för att vara ett hus från 1840. Två förbehåll: stora "
       "delar av ytan ligger under snedtak, och annonsen anger våning 3 samtidigt som huset uppges ha "
       "fyra våningsplan. Kontrollera vid visning vad som ligger ovanför bostaden och hur snedtaket "
       "påverkar den användbara ljusa ytan.",
  ljus_betyg="Mycket god",
  ljus_kort="Kupfönster åt flera håll, två balkonger och takterrass",
  skick="Genomarbetad vindsvåning med stark karaktär: öppen planlösning mellan vardagsrum och kök under "
        "synliga träbjälkar och putsade tegelpartier, öppen spis som blickfång, kök med köksö, generösa "
        "arbetsytor och plats för matbord vid fönsterpartiet. Sovrum under snedtak med garderobsvägg, "
        "plus ett flexibelt rum som kan användas som extra sovrum, arbetsrum eller gästrum. Rymligt "
        "badrum med dusch, kommod och tvättmaskin, separat gäst-wc samt bastu.",
  risker=[
    ("Inget utgångspris publicerat – och 75 dagar på marknaden", "Medel", "Varken Booli eller byråns annonssida "
     "anger något utgångspris; objektet har legat 75 dagar med 4 244 sidvisningar och inga registrerade "
     "bud. En bostad som marknadsförs utan pris under så lång tid signalerar antingen en säljare med hög "
     "reservationsnivå eller en osäker prisbild. Begär säljarens prisförväntan skriftligen innan ni "
     "lägger tid på objektet."),
    ("Ingen hiss – våning 3 i ett hus från 1840", "Hög", "Huset har fyra våningsplan och saknar hiss helt. "
     "Det är den enda bostaden i urvalet utan hiss, och det påverkar både vardagen och "
     "andrahandsvärdet i ett segment där hiss är närmast standard."),
    ("Direktverkande el och självdragsventilation", "Hög", "Uppvärmningen sker med direktverkande el och "
     "ventilationen är självdrag. Elen ingår inte i årsavgiften – hushållselen anges schablonmässigt till "
     "5 500 kr/år, vilket är lågt räknat för 105 kvm golvyta som värms med el. Energiklass E och "
     "121 kWh/kvm/år. I ett hus från 1840 med snedtak innebär kombinationen både hög rörlig kostnad och "
     "begränsad möjlighet att åtgärda utan att föreningen byter uppvärmningssystem."),
    ("Mycket liten förening – 7 lägenheter", "Hög", "Sju bostadsrätter delar på allt. Varje oväntad kostnad slår "
     "igenom med i storleksordningen 14 % per medlem, och styrelsearbetet bärs av ett fåtal personer. "
     "Föreningens nyckeltal är samtidigt bland urvalets bästa, vilket väger upp – men marginalen för "
     "misstag är liten."),
    ("Avgiften stämmer inte med föreningens egen nyckeltalsredovisning", "Medel", "Årsredovisningen anger 573 kr/kvm "
     "och år i årsavgift för 2024. Denna lägenhet betalar 5 679 kr/mån, vilket på 91 kvm boarea motsvarar "
     "749 kr/kvm och år – 31 % över föreningens snitt. Byrån anger dessutom andelen i föreningen till "
     "0,2363 %, vilket är orimligt för en förening med sju lägenheter och sannolikt ska läsas som 23,63 %. "
     "Begär andelstalet och den senaste avgiftsavin skriftligen och kontrollera vilken yta avgiften "
     "beräknas på."),
    ("Stambytet ligger inom innehavstiden", "Hög", "Vid stamspolning och filmning 2020 bedömdes stammarna behöva "
     "relining eller byte om 10–20 år. Med sju medlemmar i ett hus från 1840 blir andelen per lägenhet "
     "betydande även vid en måttlig totalkostnad. Föreningen har låg belåning och full lånekapacitet, men "
     "kostnaden kommer."),
    ("Balanserat underskott", "Medel", "Årsredovisningen innehåller en upplysning om förlust: det balanserade "
     "underskottet beror på större underhåll som inte aktiverats för avskrivning. Det är i sig en "
     "bokföringseffekt i en liten gammal förening och inte ett tecken på obestånd – soliditeten är "
     "55,7 % och stigande – men det innebär att bufferten är bokförd som förbrukad."),
    ("2 rum på 91 kvm", "Medel", "Ytan är generös men rumsantalet lågt, och en stor del ligger under snedtak. Det "
     "gör priset per användbar kvadratmeter högre än det ser ut, och begränsar köparkretsen vid en "
     "framtida försäljning."),
    ("Radonsanering 2022", "Medel", "Föreningen genomförde radonsanering 2022 för 158 tkr. Begär mätprotokoll "
     "efter åtgärd för just denna lägenhet – en vindsvåning med självdrag har normalt låga värden, men "
     "det ska styrkas skriftligt."),
  ],
  styrkor=[
    "Föreningen äger marken och har mycket låg belåning: 1 775 kr/kvm och ca 777 tkr i totala lån.",
    "Årsavgifterna utgör 99,1 % av rörelseintäkterna – ingen exponering alls mot lokalhyresmarknaden, "
    "bäst i hela urvalet.",
    "Låg räntekänslighet (3,1 %) och en snittränta på 2,75 % med årlig amortering.",
    "Positivt resultat både 2023 och 2024, stigande soliditet och ett sparande på 162 kr/kvm.",
    "Tre egna uteplatser: takterrass och två balkonger, med grönska i terrasshöjd.",
    "Vindsvåning med ljus från flera håll, synliga takbjälkar, öppen spis och bastu.",
  ],
  komparabler=[
    ("Hornsgatan 70", "4 rok", "102 kvm", "15 000 000 kr", "147 100 kr/kvm", "2026-08-14"),
    ("Ansgariegatan 1", "3 rok", "105 kvm", "14 180 000 kr", "135 000 kr/kvm", "2026-08-24"),
    ("Hornsgatan 68", "3,5 rok", "105 kvm", "13 300 000 kr", "126 700 kr/kvm", "2026-08-19"),
    ("Pålsundsgatan 1B", "3 rok", "87 kvm", "10 925 000 kr", "125 600 kr/kvm", "2026-08-25"),
    ("Swedenborgsgatan 27", "4 rok", "105 kvm", "12 150 000 kr", "115 700 kr/kvm", "2026-08-26"),
    ("Timmermansgatan 12", "4 rok", "105 kvm", "11 400 000 kr", "108 600 kr/kvm", "2026-08-26"),
  ],
  pris_motiv="Utan utgångspris får bedömningen göras helt från jämförbara objekt. På Mariaberget och "
             "Kvarnberget har lägenheter kring 87–105 kvm gått på 108 600–147 100 kr/kvm de senaste "
             "veckorna, med tyngdpunkt kring 115 000–135 000. Takterrassen, de två balkongerna, den öppna "
             "spisen, bastun och vindskaraktären motiverar den övre halvan av det spannet. Emot talar tre "
             "konkreta saker: ingen hiss, endast två rum på 91 kvm, och direktverkande el i ett hus från "
             "1840. Räknat på hela golvytan om 105 kvm ger vårt intervall 100 000–110 000 kr/kvm, vilket "
             "är rimligt för Södermalm. Rimligt slutpris 10,5–11,5 Mkr (115 000–126 000 kr/kvm boarea). "
             "Eftersom inget utgångspris finns bör ni själva sätta taket före första kontakten och hålla "
             "det.",
  renovering="Ingen kritisk renovering – bostaden är genomarbetad och inflyttningsklar. Den post som kan "
             "bli aktuell på sikt är uppvärmningen: att komplettera direktverkande el med luft-luftvärme "
             "eller förbättra isoleringen i snedtaken kostar 50–150 tkr och sänker den rörliga kostnaden. "
             "Räkna den som frivillig.",
 ),

 dict(
  slug="frejgatan37",
  namn="Frejgatan 37",
  omrade="Vasastan, Stockholm",
  rubrik="3 rok, 104 kvm, våning 6 av 6 – etage med vindsplan",
  maklare="HusmanHagberg",
  url_booli="https://www.booli.se/bostad/305588",
  url_byra="https://www.husmanhagberg.se/objekt/frejgatan-37-6tr-vasastan/OBJ5PGQBX536FVMTQFTB8",
  utgangspris=10500000, boarea=104, biarea=0, rum="3", avgift=5404, drift=None,
  vaning="6 av 6", hiss="Ja", balkong="Ja, ca 7 kvm i sydvästläge", byggar="1980",
  energi="D – 95 kWh/kvm/år (deklaration 2019-03-26)",
  forening="Brf Geten 30", orgnr="716460-1952",
  mark="TOMTRÄTT – avgälden löper i tioårsperioder, nuvarande avtal t.o.m. 2028/10", mark_ok=False,
  storlek_forening="48 bostadsrätter + 1 hyresrätt + 3 lokaler, adresserna Frejgatan 33–39. Bostadsyta "
                   "4 376 kvm, lokalyta 599 kvm, total byggnadsyta 5 395 kvm inklusive garage om 420 kvm "
                   "med 27 bilplatser. Äkta förening; byrån anger att den bildades 2001.",
  ar_ar="Mäklarens objektsdata; styrelsens svar 2026-06-25 (årsredovisning 2025 ej publikt åtkomlig)",
  nyckeltal=[
    ("Fastighetslån", "0 kr – föreningen är skuldfri"),
    ("Kassa", "ca 11 000 000 kr"),
    ("Indirekt nettoskuld", "0 kr"),
    ("Andel av årsavgift", "2,3894 %"),
    ("Insatsandel", "2,566 %"),
    ("Lokalhyror 2025", "2 289 325 kr"),
    ("Garageintäkter 2025", "658 000 kr"),
    ("Hyresrätt 2025", "112 266 kr"),
    ("Månadsavgift", "5 404 kr (623 kr/kvm/år) inkl. värme, VA, TV, bredband och telefoni"),
    ("Energiprestanda", "95 kWh/kvm/år, klass D"),
  ],
  underhall_gjort="Övervakningskameror på gård och i garage samt omdisponering av cykel- och "
                  "sopsorteringsrum 2026, golvbrunnar i källare, målning av entrépartier och ny tvättmaskin "
                  "2024, reviderad underhållsplan samt ventilationsåtgärder 2023, stamspolning, nya "
                  "termostater och OVK 2022, laddboxar i garaget, fönsterrenovering samt skalskydd 2021, "
                  "balkongrenovering, ombyggnad av lokal, byte av synliga horisontella huvudavloppsrör i "
                  "källaren samt ny energideklaration och OVK 2019, stamspolning 2017, nytt "
                  "ventilationssystem 2015, gårdsrenovering 2014, hissmodernisering med säkerhetsdörrar "
                  "2009.",
  underhall_plan="Underhållsplanen reviderades 2023. Styrelsen uppger 2026-06-25 att inga "
                 "avgiftsförändringar är planerade. Byrån redovisar ingen förteckning över kommande "
                 "åtgärder – begär underhållsplanen i sin helhet före bud.",
  utsikt="Balkongen om ca 7 kvm i sydvästläge har fri utsikt över Döbelnsgatan och grönskan i "
         "Vanadislunden, med Stefanskyrkan i blickfånget. Trädkronorna i Vanadislunden ligger i höjd med "
         "balkongen. Samtliga fönster och balkongen vetter mot Döbelnsgatan.",
  ljus="Högst upp i huset (6 av 6) i ett etage där vardagsrummet har cirka 5 meter till nock, takfönster "
       "och stora fönsterpartier mot balkongen; det övre vindsplanet har ytterligare takfönster och stora "
       "fönster i takkupa. Rymden och takhöjden är bostadens starkaste kort. Den avgörande invändningen "
       "står i byråns egen text: 'Samtliga fönster och balkongen i våningen vetter mot Döbelnsgatan.' "
       "Bostaden har alltså ljus från ett enda väderstreck – sydväst – vilket ger eftermiddags- och "
       "kvällsljus men inget morgonljus, och ingen genomgående planlösning. Takfönstren kompenserar "
       "delvis, men detta är inte samma sak som Bastugatan 55:s fönster i tre väderstreck.",
  ljus_betyg="Mycket god",
  ljus_kort="5 m takhöjd och takfönster – men fönster åt endast ett väderstreck",
  skick="Ursprungligt skick med tydligt renoveringsbehov. Entréplanet har två rum, kök och ett rymligt "
        "helkaklat badrum; väggen mellan köket och det intilliggande rummet är nedtagen men kan enligt "
        "byrån återställas. Eldstad i vardagsrummet och en spiraltrappa upp till vindsplanet, där det "
        "finns ett öppet halvrum mot vardagsrummet, ett master bedroom med stora fönster i takkupa, "
        "klädkammare och separat toalett. Byrån skriver rakt ut att här finns 'stor potential att efter "
        "en renovering skapa ett unikt boende' – bilderna visar en tom bostad med slitna men hela ytskikt.",
  risker=[
    ("Tomträtt – uppfyller inte ert grundkrav", "Kritisk", "Marken är upplåten med tomträtt och avgälden löper i "
     "tioårsperioder. Nuvarande avtal gäller till och med oktober 2028, alltså omförhandling om drygt två "
     "år – samma tidsfönster som Katarina Bangata 33. Stockholms stad beräknar numera avgälden som 3,25 % "
     "av 30 % av markens taxeringsvärde, och omräkningar som slagit igenom från december 2025 har på sina "
     "håll inneburit höjningar på upp till 126 %. Att föreningen är skuldfri gör den väl rustad att möta "
     "höjningen, men kostnaden landar ändå i årsavgiften."),
    ("Budgivningen har redan ätit upp er marginal", "Hög", "Utgångspriset är 10,5 Mkr, men högsta bud var "
     "11 540 000 kr den 1 september 2026 – 110 962 kr/kvm. Med er ram på 12,0 Mkr för bud plus renovering "
     "återstår då under 0,5 Mkr, och detta är det enda objektet i urvalet där annonsen själv beskriver "
     "bostaden som ett renoveringsobjekt. Räkningen går inte ihop annat än om ni renoverar i mycket små "
     "etapper över flera år."),
    ("Renoveringsbehovet är inte kvantifierat i underlaget", "Hög", "Byrån anger varken kökets eller badrummets "
     "ålder, och den nedtagna väggen mellan kök och rum måste bedömas på plats. En genomgripande "
     "renovering av kök och ytskikt i en bostad på 104 kvm i två plan ligger erfarenhetsmässigt på "
     "0,8–1,8 Mkr om den handlas upp, väsentligt mindre i egen regi. Skaffa er en egen bedömning innan "
     "ni budar – det är den post som avgör om objektet över huvud taget ryms i ramen."),
    ("Kraftigt lokal- och garageberoende", "Hög", "Föreningen redovisar 2 289 325 kr i lokalhyror, 658 000 kr i "
     "garageintäkter och 112 266 kr från hyresrätten för 2025, tillsammans drygt 3,0 Mkr. Årsavgifterna "
     "för 4 376 kvm bostadsyta uppgår vid nuvarande nivå till uppskattningsvis 2,7 Mkr. Det innebär att "
     "under halva intäktsbasen kommer från medlemmarna – samma struktur som Brf Beckbrännaren Mindre 27 "
     "och Brf Johannes Plan 1-3. Den låga avgiften vilar alltså delvis på den kommersiella "
     "hyresmarknaden. Kontrollera hyreskontraktens löptider."),
    ("Ljus från endast ett väderstreck", "Medel", "Samtliga fönster och balkongen vetter mot Döbelnsgatan. Det ger "
     "eftermiddags- och kvällsljus men inget morgonljus, och gör den stora takhöjden till bostadens enda "
     "verkliga ljuskälla på förmiddagen. Detta är avgörande för ert ljuskriterium och måste provas på "
     "plats vid två olika tider."),
    ("Årsredovisningen är inte publikt åtkomlig", "Hög", "Byråns dokumentlänkar går till Vitecs dokumentserver "
     "och kräver inloggning; nedladdning nekas. Analysen bygger därför på byråns strukturerade "
     "objektsdata och styrelsens svar 2026-06-25. Begär årsredovisning 2025, stadgar, underhållsplan och "
     "tomträttsavtalet i original före bud."),
    ("Byggår 1980 och energiklass D", "Medel", "Huset är från 1980 och saknar den sekelskiftesarkitektur som bär "
     "prisnivån på övriga Vasastanobjekt i urvalet. Energideklarationen är från mars 2019 och närmar sig "
     "tioårsgränsen; 95 kWh/kvm/år är samtidigt näst bäst i urvalet."),
  ],
  styrkor=[
    "Skuldfri förening med cirka 11 Mkr i kassa – ingen räntekänslighet alls i dagsläget.",
    "104 kvm och urvalets största boarea, i etage med cirka 5 meter takhöjd i nock.",
    "Balkong om ca 7 kvm i sydvästläge rakt mot Vanadislundens trädkronor – grön utblick i ögonhöjd.",
    "Takfönster på båda planen och stora fönsterpartier mot balkongen.",
    "Hiss ända upp, garage med 27 platser och laddboxar, stora gemensamma utrymmen.",
    "Renoveringsbehovet är ren uppsida för ett händigt par – ni köper potentialen i stället för någon "
    "annans smak.",
  ],
  komparabler=[
    ("Observatoriegatan 6", "3 rok", "106 kvm", "14 200 000 kr", "134 000 kr/kvm", "2026-08-28"),
    ("Luntmakargatan 69", "3 rok", "97 kvm", "12 175 000 kr", "125 500 kr/kvm", "2026-08-31"),
    ("Dalagatan 78B", "3 rok", "99 kvm", "13 650 000 kr", "137 900 kr/kvm", "2026-08-11"),
    ("Hagagatan 18", "3 rok", "100 kvm", "13 250 000 kr", "132 500 kr/kvm", "2026-07-15"),
    ("Döbelnsgatan 16B", "4 rok", "94 kvm", "11 450 000 kr", "121 800 kr/kvm", "2026-08-23"),
    ("Atlasgatan 12", "3 rok", "112 + 12 kvm", "11 350 000 kr", "101 300 kr/kvm", "2026-07-17"),
  ],
  pris_motiv="Utgångspriset 10,5 Mkr motsvarar 100 962 kr/kvm, vilket är lågt satt för Vasastan – "
             "jämförbara treor på 95–110 kvm har gått på 125 500–164 900 kr/kvm de senaste månaderna, med "
             "tyngdpunkt kring 132 000–138 000. Tre faktorer förklarar rabatten och ska räknas av: "
             "tomträtten med omförhandling 2028 (normalt 5–10 %), byggåret 1980 i ett kvarter där priset "
             "bärs av sekelskiftesbestånd, och ett uttalat renoveringsbehov. Från en normalnivå på "
             "132 000 kr/kvm ger det ungefär 105 000–115 000 kr/kvm, dvs. 11,0–11,8 Mkr. Marknaden har "
             "redan bekräftat den bedömningen: högsta bud 11 540 000 kr (110 962 kr/kvm). För er är det "
             "praktiska taket lägre än det marknadsmässiga, eftersom renoveringen ska rymmas i samma ram "
             "om 12,0 Mkr – vi sätter det till 11,5 Mkr. Objektet uppfyller dessutom inte ert krav på att "
             "föreningen ska äga marken och redovisas därför kortfattat.",
  renovering="Ingen renovering är kritisk för att kunna flytta in – badrummet är helkaklat och köket "
             "fungerar – men bostaden säljs uttalat som ett renoveringsobjekt. Räkna med 0,8–1,8 Mkr för "
             "en genomgripande renovering av kök och ytskikt i två plan om arbetet handlas upp, "
             "väsentligt mindre i egen regi. Väggen mellan kök och intilliggande rum måste återställas "
             "eller planeras bort medvetet.",
 ),

 dict(
  slug="nybrogatan73a",
  namn="Nybrogatan 73A",
  omrade="Östermalm, Stockholm",
  rubrik="3 rok, 61 kvm, våning 1, balkong mot gård",
  maklare="Fastighetsbyrån",
  url_booli="https://www.booli.se/bostad/687790",
  url_byra="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/"
           "objekt/?objektID=3377723",
  utgangspris=None, boarea=61, biarea=0, rum="3", avgift=1449, drift=573,
  vaning="1 (av okänt antal)", hiss="Ja", balkong="Ja, balkong mot gård från stora sovrummet",
  byggar="1879 (årsredovisningen anger 1882, värdeår 1930)",
  energi="F – 160 kWh/kvm/år (deklaration 2018, giltig t.o.m. 2028)",
  forening="Bf Rådjuret u.p.a", orgnr="702001-8466",
  mark="Äganderätt (fastigheten Rådjuret 16, förvärvad av föreningen 1920)", mark_ok=True,
  storlek_forening="26 lägenheter upplåtna med bostadsrätt + 1 hyresrätt + 6 lokaler (196 kvm). "
                   "Bostadsrättsyta ca 2 190 kvm. Föreningen registrerad 1920-01-31.",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "0 kr"),
    ("Fastighetslån totalt", "0 kr"),
    ("Räntekänslighet", "0,0 %"),
    ("Soliditet", "97,3 %"),
    ("Kassa och bank", "1 546 772 kr"),
    ("Sparande / kvm", "26 kr"),
    ("Årsavgift / kvm bostadsrättsyta", "262 kr"),
    ("Energikostnad / kvm", "281 kr (2022: 183 kr)"),
    ("Årsavgifternas andel av intäkter", "40,7 %"),
    ("Årets resultat", "-76 208 kr (2024: -119 552 kr)"),
  ],
  underhall_gjort="Stambyte 1997, ny fjärrvärmeanläggning 1998, balkonger 1992, fasadrenovering 1993. "
                  "Under 2010-talet: omläggning av tak, renovering av hissarna, säkerhetsdörrar, "
                  "vindsvåningar (5 st) och renovering av gårdshuset/ateljén 2011, fönsterrenovering och "
                  "omlagda gårdar 2012, åtgärdad taksäkerhet 2017, renovering av vatten- och värmesystem "
                  "2017, fasadrenovering 2018 och fasad mot Nybrogatan 71 år 2019, injustering av "
                  "värmesystemet 2021, ny huvudvattenledning till gatan 2023, ny undercentral 2024. "
                  "Lägenheten: kök renoverat 2025, badrum renoverat 2026.",
  underhall_plan="Underhållsplan på 50 år framtagen 2024. Årsredovisningen redovisar endast löpande "
                 "underhåll under året och namnger inget kommande projekt. Årsavgifterna höjdes 10 % "
                 "från 2024-07-01 och var oförändrade 2025. OVK godkänd 2022, radonmätning 2021.",
  utsikt="Fönstren vetter mot föreningens gård och mellangård, över det låga gårdshusets (ateljéns) "
         "plåttak och ned mot en innergård med en stor blommande buske och marktäckande murgröna. "
         "Grönskan är en välskött stadsgård, inte natur – men den ligger nära, och den är den enda "
         "utblicken bostaden har.",
  ljus="Samtliga fönster i planlösningen vetter åt ett och samma väderstreck, mot gården, och bostaden "
       "ligger enligt annonsen på våning 1. Det är den svagaste ljuspositionen i urvalet tillsammans med "
       "Atlasgatan 11. Tre saker räddar ändå ljuset, och alla tre syns i bildmaterialet: sekelskiftets "
       "generösa fönsterhöjder med stenbänkar, en takhöjd som bär in ljuset långt i rummen, och ett "
       "gårdsläge som faktiskt får direkt sol – balkongbilderna är tagna i fullt solljus och köksfönstret "
       "kastar skarpa skuggor in i rummet. Gårdshuset framför är lågt, vilket ger fri himmel över taket. "
       "Kontrollera ändå på plats hur många timmar solen står på fönstren, och vid vilken tid på dagen.",
  ljus_betyg="Måttlig",
  ljus_kort="Våning 1, fönster åt endast ett väderstreck – men solig gård och höga fönster",
  skick="Genomgående mycket gott. Köket är renoverat 2025 med vitmålad ramluckeinredning, stenbänkskiva, "
        "induktionshäll, inbyggnadsugn och diskmaskin, öppet mot sällskapsrummet via en köksö. Badrummet "
        "är renoverat 2026 med storformatigt marmorliknande kakel, ekinredning, handdukstork och "
        "kombinerad tvättmaskin/torktumlare. Sekelskiftesstommen är bevarad: rik stuckatur och takrosett, "
        "fungerande kakelugn, spegeldörrar, breda ljusa golvplankor och walk-in closet.",
  risker=[
    ("Föreningen är en bostadsförening, inte en bostadsrättsförening", "Kritisk", "Bf Rådjuret u.p.a bildades 1920 "
     "och regleras enligt årsredovisningen av lagen om ekonomiska föreningar (2018:672) – inte av "
     "bostadsrättslagen. Ni köper formellt en andel med nyttjanderätt, inte en bostadsrätt, även om "
     "annonsen använder ordet bostadsrätt. Praktiskt betyder det tre saker: bostadsrättslagens "
     "skyddsregler gäller inte automatiskt utan bara det som står i stadgarna, vissa banker har "
     "striktare villkor eller lägre belåningsgrad för andelar i bostadsförening, och köparkretsen vid en "
     "framtida försäljning är något smalare. Stäm av finansieringen med er bank innan bud, och läs "
     "stadgarna från 2020 i original – den kopia byrån publicerar är inskannad och gick inte att läsa "
     "maskinellt."),
    ("Stambytet från 1997 är föreningens stora obesvarade fråga", "Hög", "Stammarna byttes för 29 år sedan. "
     "Normal livslängd är 40–60 år, vilket lägger nästa stambyte inom er sannolika innehavstid. "
     "Föreningen har visserligen noll i skuld och 1,55 Mkr i kassa, men sparandet är bara 26 kr/kvm och "
     "år och resultatet har varit negativt tre år i rad (-76, -120 och -542 tkr). En 50-årig "
     "underhållsplan togs fram 2024 – begär den i sin helhet och be styrelsen ange var stambyte, fönster "
     "och tak ligger i tiden och till vilken kostnad. Skuldfriheten är en styrka just för att den ger "
     "lånekapacitet, men den ersätter inte ett sparande."),
    ("Halva intäktsbasen är hyror – och fyra av sex lokalkontrakt löper ut 2026-09-30", "Hög", "Årsavgifterna "
     "svarar för 40,7 % av rörelseintäkterna. Hyror från de sex lokalerna och den kvarvarande "
     "hyresrätten gav 733 290 kr mot 573 999 kr i årsavgifter. Enligt årsredovisningens kontraktslista "
     "löper lokal 123, 124, 126 och 127 ut 2026-09-30 – alltså inom några veckor – och tre av dem hyrs "
     "av samma bolag, Brandt Ramar AB. Om kontrakten inte förnyas på minst samma nivå slår det direkt "
     "mot avgiften. Begär skriftligt besked om omförhandlingsläget innan bud. Detta är objektets "
     "enskilt största ekonomiska risk."),
    ("Våning 1 och fönster åt ett enda väderstreck", "Hög", "Er kravlista sätter mycket ljus och gärna översta "
     "eller näst översta våningen högt. Det här objektet är motsatsen: nedersta bostadsplanet, samtliga "
     "fönster mot gård åt ett håll. Det ger också insyn från gården och mer ljud från gårdslivet. Ljus "
     "och våningsplan är det enda av era kriterier som inte går att renovera fram i efterhand."),
    ("Energiklass F och en energikostnad som stiger snabbt", "Hög", "160 kWh/kvm och år, mot 80 för en ny "
     "byggnad. Energideklarationen är från 2018-12-21 och gäller till 2028. Föreningens energikostnad "
     "har gått från 183 till 281 kr/kvm på fyra år, +53 %, och fjärrvärmenotan steg 16 % bara mellan "
     "2024 och 2025 (461 925 till 536 803 kr). Värme och vatten ingår i avgiften, så kostnaden landar i "
     "föreningen – och därmed förr eller senare i avgiften. Åtgärdsförslag har lämnats i "
     "energideklarationen; begär dem."),
    ("Rumsantalet är omtvistat i underlaget", "Medel", "Annonsen säljer 3 rum, men byråns egen faktatext anger "
     "att bostaden i föreningens register är registrerad som 2 rum och kök. Planritningen visar två "
     "sovrum och ett sällskapsrum, men sällskapsrummet är genomgångsrum mellan hallen och det stora "
     "sovrummet, och köket är öppet mot det. På 61 kvm är det en fungerande trea för två personer, men "
     "skillnaden påverkar både jämförelsen mot marknaden och vad ni kan marknadsföra bostaden som den "
     "dag ni själva säljer."),
    ("Inget utgångspris är publicerat", "Låg", "Objektet ligger som snart till salu på Booli och som på gång i "
     "byråns system, med en dag på marknaden. Varken pris, jämförelsepris eller visningstid finns "
     "angivna. Ni har alltså ingen prissignal alls att förhålla er till, och budgivningens startpunkt "
     "är okänd."),
    ("Fem av 27 lägenheter hyrs ut i andra hand", "Medel", "Andrahandsuthyrningen är hög för en förening av den "
     "här storleken. Det påverkar sammansättningen i huset och styrelsens rekryteringsbas – styrelsen "
     "består i dag av tre ledamöter och en suppleant, sedan en suppleant flyttade i september 2025."),
  ],
  styrkor=[
    "Urvalets starkaste balansräkning: noll kronor i fastighetslån, 0 % räntekänslighet och 1,55 Mkr i "
    "kassa. Ingen annan förening som äger marken är helt skuldfri.",
    "Urvalets överlägset lägsta avgift: 1 449 kr/mån för 61 kvm, dvs. 285 kr/kvm och år, inklusive "
    "värme, vatten samt tv och bredband. Näst lägsta i urvalet är 438 kr/kvm.",
    "Lägst total månadskostnad av samtliga tio objekt – ca 11 900 kr/mån vid ett köp på 10,2 Mkr, mot "
    "16 300–24 700 kr för de dyraste alternativen.",
    "Kök renoverat 2025 och badrum renoverat 2026 – ingen renovering krävs, varken kritisk eller "
    "önskvärd på kort sikt.",
    "Genuin sekelskiftesstomme av det slag som håller värdet på Östermalm: rik stuckatur, takrosett, "
    "fungerande kakelugn, spegeldörrar och höga fönster.",
    "Föreningen äger marken, taxeringsvärdet är 125,4 Mkr och sex lokaler plus en hyresrätt kan på sikt "
    "omvandlas eller säljas – en reell dold tillgång bakom varje andel.",
    "Egen balkong i soligt gårdsläge, hiss i huset och ett av Stockholms bästa serviceslägen.",
  ],
  komparabler=[
    ("Nybrogatan 65", "2 rok", "57 kvm", "10 025 000 kr", "175 900 kr/kvm", "2026-08-19"),
    ("Nybrogatan 77", "3 rok", "68 kvm", "9 850 000 kr", "144 900 kr/kvm", "2026-05-25"),
    ("Östermalmsgatan 84", "3 rok", "62 kvm", "10 100 000 kr", "162 900 kr/kvm", "2026-06-15"),
    ("Karlavägen 18", "3 rok", "62 kvm", "9 830 000 kr", "158 500 kr/kvm", "2026-08-26"),
    ("Sibyllegatan 50A", "2 rok", "65 kvm", "10 070 000 kr", "154 900 kr/kvm", "2026-08-18"),
    ("Styrmansgatan 35A", "2 rok", "60 kvm", "9 350 000 kr", "155 800 kr/kvm", "2026-08-27"),
  ],
  pris_motiv="Inget utgångspris finns, så hela bedömningen får bäras av jämförelserna. Östermalm ligger "
             "på 128 286 kr/kvm som områdessnitt (Svensk Mäklarstatistik, tre månader), men mindre "
             "lägenheter i sekelskifteshus handlas klart högre: de sex referensobjekten ovan – samtliga "
             "två- och treor på 57–68 kvm inom några kvarter – gick på 144 900–175 900 kr/kvm med "
             "medianen kring 157 000. Grannhuset Nybrogatan 77, en trea på 68 kvm, gick på 144 900 "
             "kr/kvm i maj; Nybrogatan 65 på 175 900 kr/kvm i augusti. Uppåt talar den skuldfria "
             "föreningen och avgiften: 1 449 kr/mån mot normalt 3 200–3 800 kr för 61 kvm på Östermalm "
             "är en besparing på omkring 24 tkr om året, vilket kapitaliserat motsvarar ungefär en halv "
             "miljon i köpeskilling. Dit ska läggas färdigrenoverat kök och badrum och en intakt "
             "sekelskiftesinteriör. Nedåt talar våning 1 med fönster åt ett enda väderstreck, "
             "energiklass F, ett stambyte från 1997 som ännu inte är planerat, lokalberoendet med fyra "
             "kontrakt som löper ut i september 2026, och att föreningen är en bostadsförening och inte "
             "en bostadsrättsförening. Sammantaget landar vi på 154 000–167 000 kr/kvm, dvs. ett rimligt "
             "slutpris på 9,4–10,2 Mkr.",
  renovering="Ingen kritisk och ingen önskvärd renovering. Kök 2025 och badrum 2026 är de två dyra "
             "posterna och båda är gjorda. Det som återstår är smakfrågor. För ett händigt par är det "
             "här objektet paradoxalt nog det minst intressanta i urvalet: det finns ingenting kvar att "
             "göra, och därmed ingen uppsida att renovera fram.",
 ),

 dict(
  slug="heleneborgsgatan38",
  namn="Heleneborgsgatan 38",
  omrade="Södermalm (Högalid), Stockholm",
  rubrik="3 rok, 85 kvm, våning 4 av 5",
  maklare="Bjurfors",
  url_booli="https://www.booli.se/annons/6245717",
  url_byra="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/sodermalm-hogalid/"
           "heleneborgsgatan-38",
  utgangspris=None, boarea=85, biarea=0, rum="3", avgift=3893, drift=700,
  vaning="4 av 5", hiss="Ja", balkong="Ja", byggar="1929 (värdeår 1944)",
  energi="F – 158 kWh/kvm/år",
  forening="Brf Borren 350", orgnr="716419-2382",
  mark="Äganderätt (fastigheten Borren 35)", mark_ok=True,
  storlek_forening="41 bostadsrätter + 1 hyreslägenhet om totalt 2 422 kvm, samt 2 lokaler om "
                   "240 kvm. Totalyta 2 662 kvm, 62 medlemmar. Föreningen registrerad 1985.",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "0 kr"),
    ("Fastighetslån totalt", "0 kr"),
    ("Soliditet", "97 %"),
    ("Sparande / kvm totalyta", "101 kr"),
    ("Räntekänslighet", "0,0 %"),
    ("Årsavgift / kvm bostadsrättsyta", "481 kr"),
    ("Kassa och bank", "1 659 055 kr"),
    ("Årsavgifternas andel av intäkter", "69,5 %"),
  ],
  underhall_gjort="Fasad och tvättstuga 1990, fjärrvärme och nya badrumsstammar 1991, elstammar 1995, "
                  "fönsterrenovering 2004, hissar 2014, tak och nya balkonger 2015, OVK och "
                  "energideklaration 2018, nya vatten- och avloppsstammar i kök 2019, stamspolning, "
                  "asbestsanering och ventilbyte i värmesystemet 2022, bredband 2025.",
  underhall_plan="Årsredovisningen anger för 2026 översyn och åtgärd av ventilationen samt målning och "
                 "renovering av fönster. Mäklarens frågedokument går längre och anger för de närmaste "
                 "två åren fasadrenovering, delar av rören i källaren och delar av värmesystemet – med "
                 "uttrycklig reservation för avgiftshöjning vid ny upplåning. De två uppgifterna "
                 "stämmer inte överens och måste stämmas av mot underhållsplanen 2022–2071.",
  utsikt="Panorama över Riddarfjärden, Norr Mälarstrand och Stadshuset åt ena hållet och över "
         "Långholmens skogsklädda klippor, Pålsundet och Mälarvarvet åt det andra. Vatten och skog i "
         "samma blickfång, och trädkronorna nedanför huset når nästan upp i balkongräckets höjd. "
         "Långholmens naturreservat ligger fem minuters promenad bort, Högalidsparken lika nära.",
  ljus="Våning 4 av 5 i ett hörnläge med fönster åt två väderstreck och 2,8 meters takhöjd. "
       "Fönstren är stora, spröjsade originalfönster med breda stenbänkar, och eftersom huset ligger "
       "överst på Heleneborgsbranten finns ingenting som skymmer – ljuset kommer in över öppet vatten, "
       "vilket ger ett ovanligt jämnt och rikligt dagsljus. Reservationen är väderstrecken: mäklaren "
       "anger norr och öster, och bildmaterialet bekräftar att huvudutblicken är nordlig. Det betyder "
       "morgonsol i det östra hörnrummet och mycket ljus men lite direkt sol i de norra rummen. "
       "Balkongen vetter mot Långholmen i nordväst och bör få kvällssol sommarhalvåret. Detta är den "
       "enskilt viktigaste sak att verifiera på plats.",
  ljus_betyg="Mycket god",
  ljus_kort="Våning 4 av 5, hörnläge, fönster åt två väderstreck över öppet vatten",
  skick="Genuint tidstypisk 1920-talslägenhet i originalskick i det mesta utom köket. Fiskbensparkett "
        "i sällskapsrummen och breda, ljuslutade furugolv i hall och sovrum, bevarade "
        "spegeldörrar med mässingsbeslag, foder och taklister, 2,8 m takhöjd. Köket är renoverat i "
        "modern vit stil med greppfria luckor, stenskiva, induktionshäll och inbyggd ugn, men är smalt "
        "och saknar diskmaskin (installation möjlig). Badrummet är helkaklat och fullt brukbart men "
        "härrör i praktiken från stambytet 1991: undertaksplattor, dekorbård, duschdraperi, ingen plats "
        "för både badkar och tvättmaskin. Tapeter, sättningssprickor i takvinklar och elinstallationer "
        "är omoderna men i ordning.",
  risker=[
    ("Priset kolliderar med er ram", "Hög", "Heleneborgsgatan är ett premiumstråk även med Södermalmsmått. "
     "Treor och fyror på 74–95 kvm har det senaste halvåret gått på 137 500–161 900 kr/kvm på samma "
     "gata, mot 114 207 kr/kvm för Södermalm som helhet. På 85 kvm motsvarar medianen omkring "
     "12,5 Mkr. Vår bedömning på 11,3–12,2 Mkr ligger under den nivån just på grund av "
     "renoveringsbehovet – men den övre halvan av intervallet äter upp hela er ram på 12,0 Mkr och "
     "lämnar noll kronor till badrummet. Detta är det första objektet i urvalet där budgeten, och "
     "inte objektet, är den bindande restriktionen."),
    ("Badrumsstammarna är från 1991", "Hög", "Köksstammarna byttes 2019 och elstammarna 1995, men "
     "badrumsstammarna är 35 år gamla och är den sista stora posten som återstår. Ett stambyte med "
     "badrumsrenovering i ett hus på 2 662 kvm ligger i storleksordningen 10–16 Mkr, mot en kassa på "
     "1,66 Mkr och en yttre fond på 2,39 Mkr. Det måste lånefinansieras. Er andel på 3,41 % av ett "
     "projekt om 12 Mkr motsvarar cirka 410 tkr, och en nyupplåning på 10 Mkr skulle motsvara en "
     "avgiftshöjning i storleksordningen 35–50 %. Det är inte nära förestående – underhållsplanen går "
     "till 2071 – men det är den enda verkliga svagheten i en annars mycket stark förening."),
    ("Två olika besked om vad som är planerat", "Hög", "Årsredovisningen anger för 2026 endast ventilation och "
     "fönstermålning. Mäklarens frågedokument anger fasadrenovering, rör i källaren och delar av "
     "värmesystemet inom två år, och tillägger att avgiften kan höjas på grund av ny upplåning. "
     "Fasaden är från 1990. Ett fasadarbete på den här byggnaden ligger grovt på 3–6 Mkr. Begär "
     "underhållsplanen och styrelsens beslutsunderlag skriftligen innan bud."),
    ("Energiklass F och självdragsventilation", "Medel", "158 kWh/kvm och år mot 79 för nybyggnadskravet. "
     "Värmekostnaden har stigit från 146 till 185 kr/kvm totalyta mellan 2022 och 2025, alltså 27 % på "
     "tre år, och energikostnaden totalt från 214 till 256 kr/kvm. Ventilationen är självdrag, och vid "
     "energideklarationen 2018 var OVK endast delvis utförd (10 %). Deklarationen går ut 2028-12-08 "
     "och en ny måste då göras."),
    ("Norrläge i huvudutblicken", "Hög", "Det som ger den fantastiska utsikten – öppenheten mot Riddarfjärden "
     "– innebär också att de rum som har utsikten vetter mot norr. Ljusmängden blir hög och jämn, men "
     "direkt sol får ni i det östra hörnrummet på morgonen och på balkongen på kvällen, inte i "
     "sällskapsrummen mitt på dagen. Om ni med 'mycket ljus' menar solljus snarare än dagsljus är det "
     "här objektets svaga punkt."),
    ("Avgiften stämmer inte med andelstalet", "Medel", "Andelstalet anges till 3,40819 %. På föreningens "
     "årsavgifter för 2025 (1 138 104 kr) motsvarar det cirka 3 230 kr i månaden, och på den "
     "redovisade nivån 481 kr/kvm och år för 83 kvm cirka 3 330 kr. Annonsen anger 3 893 kr plus "
     "115 kr för bredband och 70 kr till balkongfonden. Skillnaden är 15–20 % och kan bero på en "
     "avgiftshöjning för 2026 som ännu inte syns i redovisningen – men den ska förklaras före bud."),
    ("Areauppgifterna skiljer sig", "Låg", "Annonsen anger 85 kvm, medan föreningens eget register anger "
     "83 kvm. Två kvadratmeter är i sig marginellt, men på den här prisnivån är det ungefär 280 tkr. "
     "Begär mätbeviset. Energideklarationen anger dessutom sex våningsplan ovan mark medan annonsen "
     "anger våning 4 av 5 – kontrollera vad som ligger ovanför."),
  ],
  styrkor=[
    "Helt skuldfri förening som dessutom äger marken – tillsammans med Bf Rådjuret u.p.a den enda "
    "kombinationen i urvalet. Noll kronor i fastighetslån och 0,0 % räntekänslighet.",
    "Soliditeten på 97 % är äkta. Till skillnad från Brf Johannes Plan 1-3 och Bf Rådjuret u.p.a vilar "
    "den inte på en uppskrivningsfond: byggnaden är bokförd till 12,8 Mkr mot ett taxeringsvärde på "
    "111,2 Mkr, alltså ett stort dolt övervärde i stället för ett uppskrivet.",
    "Urvalets bästa utblick vid sidan av Mjölnarvägen 26 och Bastugatan 55 – Riddarfjärden och "
    "Stadshuset åt ett håll, Långholmens skog och Pålsundet åt det andra, med trädkronor i "
    "balkonghöjd.",
    "Riktiga tre rum på 85 kvm – urvalets näst största bostad – med 2,8 m takhöjd, bevarad "
    "fiskbensparkett, spegeldörrar och originalfönster.",
    "1,66 Mkr i kassa, 2,39 Mkr i yttre fond och en outnyttjad fastighetsinteckning om 5 Mkr: "
    "föreningen kan finansiera ett större underhåll utan att först behöva ta upp nya pantbrev.",
    "Balkong, hiss, 41 lägenheter – stor nog att inte vara sårbar, liten nog att vara överblickbar – "
    "samt gästlägenhet, snickarbod och åtta p-platser varav två med laddning.",
    "Renoveringsbehovet är precis av det slag ni sagt er vilja ha: ytskikt och badrum, inget "
    "byggnadstekniskt. Köket, som är den dyraste posten, är redan gjort.",
  ],
  komparabler=[
    ("Heleneborgsgatan 30B", "3,5 rok", "86 kvm", "13 350 000 kr", "155 200 kr/kvm", "2026-06-17"),
    ("Heleneborgsgatan 24", "3 rok", "74 kvm", "11 500 000 kr", "155 400 kr/kvm", "2026-08-27"),
    ("Heleneborgsgatan 11B", "4 rok", "95 kvm", "14 050 000 kr", "147 900 kr/kvm", "2026-04-14"),
    ("Heleneborgsgatan 3", "3,5 rok", "77 kvm", "10 700 000 kr", "139 000 kr/kvm", "2026-08-24"),
    ("Heleneborgsgatan 14", "3 rok", "74 kvm", "10 175 000 kr", "137 500 kr/kvm", "2026-06-03"),
    ("Heleneborgsgatan 3", "2,5 rok", "75 kvm", "9 585 000 kr", "127 800 kr/kvm", "2026-06-25"),
  ],
  pris_motiv="Inget utgångspris är publicerat – objektet ligger ute som 'på förhand' hos Bjurfors och "
             "som 'snart till salu' på Booli. Bedömningen får därför bäras helt av jämförelserna, och "
             "de är ovanligt bra: samtliga sex referensobjekt ligger på samma gata. Södermalm som "
             "helhet ligger på 114 207 kr/kvm, men Heleneborgsgatan gör inte det. Treor och fyror på "
             "74–95 kvm har de senaste sex månaderna gått på 127 800–161 900 kr/kvm, med medianen för "
             "de fyra jämförbara treorna och trerumshalvorna kring 147 000. Uppåt talar utsikten, som "
             "på den här gatan är en prissättande faktor i sig, våning 4 av 5 med hiss, balkong, "
             "85 kvm med riktiga tre rum och 2,8 m takhöjd – och framför allt en helt skuldfri "
             "förening som äger marken. Nedåt talar badrummet från 1991, omoderna ytskikt, "
             "energiklass F, självdrag och att huvudutblicken vetter mot norr. Vi landar på "
             "133 000–143 500 kr/kvm, alltså ett rimligt slutpris på 11,3–12,2 Mkr. Notera att vårt "
             "takbud sätts lägre än intervallets övre ände: vid 12,0 Mkr är hela er ram förbrukad, och "
             "badrummet måste då vänta.",
  renovering="Ingen kritisk renovering – bostaden är fullt beboelig som den är, och köket, den dyraste "
             "posten, är redan gjort. Två poster ligger nära i tid. Badrummet är från stambytet 1991 "
             "och bör göras om; i egen regi med anlitad tätskikts- och elentreprenör kostar det "
             "250–350 tkr, på totalentreprenad 350–500 tkr. Ytskikt – tapeter, målning, slipning av "
             "furugolven, eventuellt eluttag och belysning – ligger på 150–250 tkr om ni gör det "
             "själva. Sammanlagt 400–600 tkr som är ren uppsida snarare än ett måste, men som inte "
             "ryms om budet går över 11,4 Mkr.",
 ),

 dict(
  slug="tulegatan25",
  namn="Tulegatan 25",
  omrade="Vasastan (Sibirien), Stockholm",
  rubrik="2 rok, 63 + 8 kvm, vindsvåning 4 av 4 med terrass",
  maklare="Edward & Partners",
  url_booli="https://www.booli.se/annons/6251648",
  url_byra="https://edwardpartners.se/bostader/tulegatan-25",
  utgangspris=None, boarea=63, biarea=8, rum="2", avgift=5560, drift=None,
  vaning="4 av 4", hiss="Ja, till våningsplan", balkong="Privat terrass i sydvästläge",
  byggar="1891 (värdeår 1998)",
  energi="E – 134 kWh/kvm/år",
  forening="Brf Thuleborg", orgnr="702002-4035",
  mark="Äganderätt (fastigheten Grundläggaren 6)", mark_ok=True,
  storlek_forening="27 bostadsrätter om totalt 1 892 kvm i två hus – gathus (nr 25) och gårdshus "
                   "(nr 25A), båda från 1891. Inga lokaler alls. 29 medlemmar. Bildad 1919 som "
                   "bostadsförening, ombildad till bostadsrättsförening i juli 2023.",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 421 kr"),
    ("Soliditet", "33,1 % (uppskriven)"),
    ("Sparande / kvm", "214 kr"),
    ("Räntekänslighet", "8,5 %"),
    ("Årsavgift / kvm bostadsrättsyta", "995 kr"),
    ("Genomsnittlig skuldränta", "2,64 %"),
    ("Fastighetslån totalt", "15,93 Mkr"),
    ("Årsavgifternas andel av intäkter", "99,3 %"),
    ("Likvida medel inkl. avräkningskonto", "845 336 kr"),
    ("Årets resultat", "+17 305 kr (2024: -556 045 kr)"),
  ],
  underhall_gjort="Rörstambyte 2008–2009, fönsterrenovering 2010–2011, värmepanna 2012, injustering "
                  "av värmesystemet 2013–2022, putsning av gathusets gårdsfasad 2014–2015 och 2019, "
                  "fiber 2018, byte av värmestamledning 2018–2019, total innegårdsrenovering med nytt "
                  "bjälklag, tätskikt, dagvattenrör och nya källarförråd 2019–2021, ny underhållsplan "
                  "2022, terrassrenovering 2024, hissmodernisering 2024–2025, "
                  "tillgänglighetsanpassningar 2025.",
  underhall_plan="För 2026 anger årsredovisningen fyra punkter ur underhållsplanen från 2022: "
                 "upphandling av fasadrenovering mot gatan, spolning av avloppsstammar, inventering "
                 "av fönster inför ommålning samt förberedelse för fastighetsnära "
                 "förpackningsinsamling 2027. Ingen avgiftshöjning gjordes inför 2026; styrelsen "
                 "skriver att avgifterna framöver justeras schablonmässigt med 2–3 % per år.",
  utsikt="Terrassen i sydväst och fönstren i två väderstreck ger fri sikt över Vasastans tak, kupor "
         "och skorstenar. Det är en stadsvy, inte en naturvy: ingen park, inget vatten och inga "
         "trädkronor i blickfånget. Grönskan finns i stället nere på föreningens innergård, som "
         "byggdes om helt 2019–2021 och i dag har planteringar, klätterväxter över pergola, utekök "
         "och en bokningsbar sittgrupp – men den ser ni när ni går ut, inte när ni tittar ut. "
         "Vasaparken och Observatorielunden ligger 5–10 minuters promenad bort.",
  ljus="Vindsvåning högst upp med hiss ända upp till våningsplanet. Fönster åt två väderstreck, "
       "takfönster i sällskapsdelen och en öppen planlösning mellan kök, matplats och vardagsrum gör "
       "att ljuset går rakt igenom bostaden. Terrassdörren i sydväst ger eftermiddags- och "
       "kvällssol, och bildmaterialet bekräftar annonsens beskrivning: sol på terrassen, ljusa rum "
       "och synliga takstolar under vitt snedtak. Två reservationer. Annonsen namnger bara det ena "
       "väderstrecket (sydväst, mot terrassen) – det andra måste ni kontrollera på plats. Och "
       "snedtaken innebär att fönstren sitter lågt i fasadlivet: sovrummet under kraftig taklutning "
       "har märkbart mindre fönster än sällskapsdelen.",
  ljus_betyg="Mycket god",
  ljus_kort="Vindsvåning 4 av 4, fönster åt två väderstreck, terrass i sydväst",
  skick="Genomgående renoverad vindsvåning i gott skick. Öppen planlösning mellan kök, matplats och "
        "vardagsrum under synliga takstolar, ekgolv, vitt kök med köksö, bardisk och integrerade "
        "vitvaror, och en fullt fungerande öppen spis med murad, putsad hätta. Badrummet är "
        "helkaklat och rymligt med både tvättmaskin och torktumlare. Sovrummet ligger under snedtak "
        "med garderobsvägg. Utanför köket ligger den privata terrassen i sydvästläge. Ingenting "
        "behöver göras för att flytta in – och det finns heller inte mycket kvar att göra.",
  risker=[
    ("Urvalets högsta föreningsskuld", "Hög", "8 421 kr/kvm bostadsrättsyta är högst av samtliga tolv "
     "föreningar, och mer än sex gånger nivån i Brf Beckbrännaren Mindre 27. Föreningens lån uppgår "
     "till 15,93 Mkr på 1 892 kvm, och mäklaren anger lägenhetens indirekta skuldsättning till "
     "549 941 kr. Räntekänsligheten är 8,5 %: varje procentenhet högre snittränta kräver en "
     "avgiftshöjning på 8,5 % för att kassaflödet ska hållas intakt. Amorteringen 2025 var 100 tkr, "
     "vilket i den takten motsvarar 159 år."),
    ("Samtliga lån villkorsändras under 2026", "Hög", "Alla tre lånen hos Nordea sätts om i år: 0,74 Mkr "
     "den 26 mars, 7,33 Mkr den 16 december och 7,87 Mkr den 30 december. Den genomsnittliga "
     "skuldräntan är i dag 2,64 % – det är därför hela skulden redovisas som kortfristig i "
     "balansräkningen. En omsättning till 3,5 % kostar föreningen cirka 137 tkr per år och till "
     "4,0 % cirka 216 tkr, vilket med räntekänsligheten ovan motsvarar en avgiftshöjning på "
     "7–12 %. Det sker efter tillträde, inte före."),
    ("Fasadrenovering handlas upp i år, och pantutrymmet är i princip slut", "Hög", "Årsredovisningen anger "
     "upphandling av fasadrenovering mot gatan som första punkt för 2026. Sparandet är 214 kr/kvm, "
     "alltså cirka 405 tkr per år, och de likvida medlen 845 tkr. Ett fasadarbete på ett putsat "
     "gathus från 1891 ligger grovt på 3–6 Mkr, vilket alltså måste lånefinansieras. Problemet är "
     "att uttagna fastighetsinteckningar uppgår till 16,04 Mkr mot lån på 15,93 Mkr: det finns "
     "115 tkr kvar i pantutrymme. Ny upplåning kräver nya pantbrev och 2 % stämpelskatt. Er andel av "
     "ett projekt om 4 Mkr är cirka 140 tkr, men den verkliga effekten kommer via avgiften."),
    ("Soliditeten på 33 % är en uppskrivning, inte pengar", "Hög", "Det egna kapitalet på 8,18 Mkr består "
     "av en uppskrivningsfond för marken om 17,0 Mkr och en balanserad förlust om -9,91 Mkr. Marken "
     "skrevs upp från 7 till 17 Mkr under 2024, vilket ensamt lyfte soliditeten från -9,3 % till "
     "32,4 %. Rensat för uppskrivningen är det egna kapitalet cirka -8,8 Mkr. Motvikten är reell: "
     "taxeringsvärdet är 96 Mkr (mark 65, byggnad 31) mot 23,8 Mkr i bokfört värde, så övervärdet "
     "finns där – men det är inte likviditet, och det löser inte pantbrevsfrågan."),
    ("Urvalets högsta avgift per kvadratmeter", "Hög", "5 560 kr i månaden plus obligatoriskt "
     "bredbandstillägg om 159 kr motsvarar 1 089 kr/kvm och år – högst av alla tolv objekt, och "
     "nästan fyra gånger Nybrogatan 73A:s nivå. Föreningens egen redovisade nivå är 995 kr/kvm "
     "inklusive bredband, upp från 634 kr 2022: en höjning på 57 % på tre år. Ingen höjning gjordes "
     "inför 2026, men styrelsen aviserar 2–3 % per år framöver, och till det kommer effekten av "
     "ränteomsättningen och fasaden."),
    ("Vattenskada i december 2025", "Medel", "Årsredovisningen noterar kortfattat att 'en vattenskada "
     "inträffade i december och åtgärder påbörjades', utan att ange var eller vad den kostar. "
     "Föreningen renoverade en terrass 2024 och besiktigade vindsvåningarnas mekaniska fläktar "
     "2025. På en vindsvåning med egen terrass är det tre uppgifter som hör ihop och som ska "
     "besvaras skriftligen före bud."),
    ("Två rum på 63 kvm under snedtak", "Medel", "Bostaden har ett sovrum. Ytan är mätt 'enligt uppmätning', "
     "men snedtaken gör att den möblerbara golvytan är mindre än siffran antyder, och de 8 kvm "
     "biarea specificeras inte i annonsen. För ett par som vill ha ett arbetsrum eller ett extra "
     "sovrum finns ingen ombyggnadspotential här – planlösningen är redan utnyttjad, och takstolarna "
     "är bärande."),
    ("Motstridiga uppgifter i handlingarna", "Låg", "Årsredovisningen skriver att fastigheten 'bebyggdes "
     "1981' medan energideklarationen och föreningens egen beskrivning anger 1891 – sannolikt ett "
     "korrekturfel, men värdeåret 1998 är det som styr taxeringen. Energideklarationen anger fem "
     "våningsplan ovan mark och årsredovisningen nämner nya ledstänger 'mellan våning 4 och 5 i "
     "gathuset', medan annonsen anger våning 4 av 4. Kontrollera vad som ligger ovanför bostaden."),
  ],
  styrkor=[
    "Föreningen äger marken och har inga lokaler alls: 99,3 % av intäkterna kommer från "
    "medlemmarna. Det är urvalets renaste intäktsstruktur – ingen vakansrisk, ingen dold position i "
    "den kommersiella hyresmarknaden.",
    "De dyra posterna är gjorda. Rörstambyte 2008–2009, fönster 2010–2011, innergård med nytt "
    "bjälklag och tätskikt 2019–2021, hissmodernisering 2024–2025. Skulden är priset för ett "
    "underhåll som redan är utfört, inte för ett som återstår – till skillnad från Brf "
    "Skinnarviksberget, som har både skulden och stambytet framför sig.",
    "Tydlig vändning 2025: resultatet gick från -556 tkr till +17 tkr, sparandet från -108 till "
    "+214 kr/kvm och räntekostnaderna från 638 till 454 tkr.",
    "Ljuset. Vindsvåning högst upp med hiss ända upp, fönster åt två väderstreck, takfönster, öppen "
    "planlösning och en privat terrass i sydvästläge – det bästa solläget i urvalet vid sidan av "
    "Robert Almströmsgatan 10.",
    "Bostaden kräver ingen renovering alls: fungerande öppen spis, synliga takstolar, ekgolv, kök "
    "med köksö och ett rymligt badrum med både tvättmaskin och torktumlare.",
    "Innergården, helrenoverad 2019–2021, med planteringar, klätterväxter över pergola, utekök och "
    "en bokningsbar sittgrupp – grönskan finns, men på gården och inte i fönstren.",
    "Läget mellan Rådmansgatan och Odenplan, med Vasaparken och Observatorielunden inom gångavstånd "
    "och tunnelbana åt två håll.",
  ],
  komparabler=[
    ("Tulegatan 25A (samma förening)", "2 rok", "41 kvm", "6 150 000 kr", "150 000 kr/kvm", "2026-06-10"),
    ("Tulegatan 25 (samma förening)", "2 rok", "57 kvm", "6 900 000 kr", "121 100 kr/kvm", "2026-03-29"),
    ("Tulegatan 47, vån 6", "2 rok", "60 kvm", "7 850 000 kr", "130 800 kr/kvm", "2026-05-17"),
    ("Torsgatan 42B, vån 5", "2 rok", "70,5 kvm", "9 200 000 kr", "130 500 kr/kvm", "2026-08-23"),
    ("Upplandsgatan 24B, vån 5", "2 rok", "55 kvm", "8 525 000 kr", "155 000 kr/kvm", "2026-08-26"),
    ("Frejgatan 101", "2 rok", "58,8 kvm", "8 965 000 kr", "152 500 kr/kvm", "2026-09-03"),
  ],
  pris_motiv="Inget utgångspris är publicerat – annonsen anger 'pris på begäran' och objektet lades "
             "ut samma dag som denna rapport uppdaterades. Bedömningen vilar därför helt på "
             "jämförelserna, och de två mest träffsäkra ligger i samma hus: en tvåa om 41 kvm gick "
             "på 150 000 kr/kvm i juni och en tvåa om 57 kvm på 121 100 kr/kvm i mars. Skillnaden "
             "mellan dem är storlekseffekten, och den placerar en normal tvåa i Brf Thuleborg kring "
             "125 000–135 000 kr/kvm – alltså under Vasastans 133 779 kr/kvm, vilket är rimligt "
             "givet avgiften och skulden. Uppåt talar det som är genuint ovanligt: vindsvåning "
             "högst upp med hiss ända upp, egen terrass i sydvästläge, fungerande öppen spis och en "
             "bostad som inte behöver någonting. Sådana objekt betalas i östra Vasastan på "
             "150 000–155 000 kr/kvm, vilket Upplandsgatan 24B och Frejgatan 101 visar. Nedåt talar "
             "avgiften på 1 089 kr/kvm och år, urvalets högsta, och en förening med 8 421 kr/kvm i "
             "skuld där hela lånestocken sätts om i år – tillsammans motsvarar det en "
             "kapitaliserad merkostnad på 0,5–0,8 Mkr jämfört med en normalt belånad förening. Vi "
             "landar på 132 000–144 000 kr/kvm boarea, alltså 8,3–9,1 Mkr, vilket räknat på "
             "golvytan om 71 kvm motsvarar 117 000–128 000 kr/kvm. Takbudet sätts till 9,4 Mkr: "
             "över den nivån betalar ni terrassen två gånger.",
  renovering="Ingen renovering krävs, och det är i det här fallet lika mycket en invändning som en "
             "fördel. Kök, badrum och ytskikt är gjorda, planlösningen är öppen och redan "
             "utnyttjad, och takstolarna är bärande – det finns ingen ombyggnadsuppsida att skapa "
             "värde ur för ett händigt par. Ni betalar hela renoveringen i köpeskillingen. De enda "
             "poster vi ser är terrassens trädäck och planteringslådor på sikt, och eventuellt "
             "platsbyggd förvaring under snedtaken, sammanlagt 50–150 tkr i egen regi.",
 ),

 dict(
  slug="bellmansgatan15",
  namn="Bellmansgatan 15",
  omrade="Södermalm (Mariatorget), Stockholm",
  rubrik="2,5 rok, 70 kvm, våning 5 av 6 med två balkonger – möjlig trea",
  maklare="Alicia Edelman",
  url_booli="https://www.booli.se/annons/6251849",
  url_byra="https://aliciaedelman.se/bostad/lagenhet/bellmansgatan-15-stockholm-obj5nxtknw3hcmcjm7hb7",
  utgangspris=None, boarea=70, biarea=0, rum="2,5", avgift=3658, drift=533,
  vaning="5 av 6", hiss="Ja", balkong="Två balkonger (vardagsrum + sovrum)",
  byggar="1929–1930 (värdeår 1930)",
  energi="E – 125 kWh/kvm/år (deklaration 2018-03-21, giltig till 2028-03-21)",
  forening="Brf Magdalena 4", orgnr="716417-8803",
  mark="Äganderätt (fastigheten Magdalena 4, förvärvad av föreningen 2002)", mark_ok=True,
  storlek_forening="43 bostadsrätter (2 917 kvm), 5 bostadsrättslokaler och 1 hyreslokal "
                   "(tillsammans 1 342 kvm). Byggnadernas totalyta 4 259 kvm. 57 medlemmar vid "
                   "årsskiftet, två överlåtelser under 2025. Äkta förening.",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm upplåten bostadsrätt", "1 560 kr (2024: 1 560 kr)"),
    ("Räntebärande skuld / kvm bostadsyta", "2 266 kr (beräknat av oss)"),
    ("Soliditet", "38 % (2024: 40 %)"),
    ("Sparande / kvm totalyta", "57 kr (2024: 72 kr)"),
    ("Räntekänslighet", "2,59 %"),
    ("Årsavgift / kvm upplåten bostadsrätt", "601 kr"),
    ("Årsavgifternas andel av intäkterna", "97,3 %"),
    ("Genomsnittlig skuldränta", "3,47 % (2024: 4,07 %)"),
    ("Fastighetslån totalt", "6,61 Mkr (oförändrat sedan 2024)"),
    ("Resultat efter finansiella poster", "+83 tkr (2024: +118 tkr)"),
    ("Fond för yttre underhåll", "2,14 Mkr (avsättning 0,63 Mkr föreslås 2026)"),
    ("Kassa och bank", "54 tkr + 525 tkr på klientmedels- och sparkonto"),
  ],
  underhall_gjort="Fasadskador reparerade 2021. Ventilationsåtgärder efter OVK, målning av smide på "
                  "vädringsbalkonger och byte av äldre elcentraler 2022. Byte av radiatorventiler "
                  "2022–2023 och magnetventiler 2023. Nya drivlinor till hissarna och förbättrad "
                  "taksäkerhet 2024. Fasadrenovering av ljusschaktet mot S:t Paulsgatan, radonmätning, "
                  "stamspolning och byte av kallvattenpump 2025. Uppvärmning via fjärrvärme, "
                  "ventilationen är FTX.",
  underhall_plan="Underhållsplan upprättad 2023, löper till 2072 och uppdaterades 2026. Enda "
                 "namngivna post är fasadrenovering mot Bellmansgatan 2027. Årsredovisningen anger "
                 "under händelser efter räkenskapsårets slut att årsavgiften höjs med 6 % från "
                 "2026-05-01 och att ett nytt lån om 500 000 kr tas upp 2026-03-16. Något stambyte "
                 "finns varken i det utförda underhållet eller i planen.",
  utsikt="Två balkonger åt skilda håll ger två helt olika utblickar. Vardagsrummets balkong vetter mot "
         "lummig grönska med Maria Magdalena kyrka som fond – på bilderna står trädkronorna i höjd med "
         "räcket. Sovrummets balkong öppnar sig över Van der Nootska palatset från 1600-talet och "
         "Södermalms takåsar. Mariatorget ligger runt hörnet, och Mariaberget, Monteliusvägen och "
         "Söder Mälarstrand nås på några minuters promenad.",
  ljus="Våning 5 av 6 med hiss i ett kulturmärkt tjugotalshus ritat av Birger Ljungar. Två balkonger "
       "åt skilda väderstreck innebär att bostaden har fönster åt mer än ett håll, vilket är det som "
       "avgör hur länge dagsljuset räcker över dagen. Annonsen beskriver 'ett generöst ljusinsläpp' "
       "med djupa fönsternischer och flera fönsterpartier i vardagsrummet, och även badrummets "
       "duschdel har ett högt placerat fönster. Två förbehåll: huset har sex våningsplan, så det "
       "finns en våning ovanför, och byrån anger inte exakt vilka väderstreck balkongerna vetter "
       "mot. Kontrollera båda vid visning.",
  ljus_betyg="Mycket god",
  ljus_kort="Näst översta våningen, två balkonger åt skilda håll, djupa fönsternischer",
  skick="Välhållen sekelskifteskänsla i tjugotalsstomme: fiskbensparkett genomgående, profilerade "
        "snickerier, djupa fönsternischer och en öppen spis som blickfång i genomgångsrummet. Köket "
        "byggdes om omkring 2013 och ligger i öppen anslutning till vardagsrummet, med vita luckor, "
        "arbetsbänk i trä, vitt kakel, öppna hyllplan och grått klinkergolv med golvvärme. Badrummet "
        "byggdes om och ut samtidigt: vitt kakel, mörk mosaik med golvvärme, separat duschdel med "
        "takdusch bakom glasparti, tvättmaskin och fönster. Sovrummet har garderobsvägg och egen "
        "balkong. Källarförråd ingår.",
  risker=[
    ("Inget stambyte någonsin – i ett hus från 1929", "Kritisk", "Detta är objektets tyngsta post. Varken det "
     "utförda underhållet 2021–2025 eller underhållsplanens närmaste post nämner stambyte eller "
     "relining. Att föreningen stamspolade 2025 tyder på att stammarna är original. För 43 "
     "lägenheter och 4 259 kvm totalyta ligger ett fullt stambyte i storleksordningen 25–40 Mkr, "
     "vilket på den här lägenhetens andel om 1,697 % motsvarar 0,4–0,7 Mkr – som avgiftshöjning "
     "eller kapitaltillskott. Begär stamspolningens filmningsprotokoll och styrelsens skriftliga "
     "besked om när stammarna bedöms behöva bytas."),
    ("Fasadrenovering 2027 utan synlig finansiering", "Hög", "Fasaden mot Bellmansgatan ska renoveras 2027. "
     "Sparandet är 57 kr/kvm totalyta, alltså cirka 243 tkr per år, och kassan på balansdagen var "
     "54 tkr plus cirka 525 tkr på klientmedels- och sparkonto. Yttre fonden på 2,14 Mkr är "
     "bokföringsmässig, inte likvid. Projektet kommer att kräva nyupplåning eller avgiftshöjning – "
     "och föreningen har redan tagit båda: 6 % höjning från 2026-05-01 och ett nytt lån om 500 tkr "
     "i mars 2026."),
    ("2,5 rum – ett sovrum, och trean måste byggas tillbaka", "Medel", "Byrån säljer bostaden som 'möjlig "
     "3:a' och visar en alternativ planlösning, men det är i praktiken en återställning: en tidigare "
     "säljare rev väggen mellan köket och det gamla sovrummet för att skapa dagens öppna kök. "
     "Arbetet är fullt genomförbart för ett händigt par (80–150 tkr i egen regi), men "
     "kontrollera att styrelsen godkänner det, att inget rum blir utan eget fönster och att "
     "ombyggnaden 2013 är dokumenterad och godkänd – särskilt badrummets utbyggnad, där "
     "våtrumsintyg ska finnas."),
    ("Nio av tio kronor i årsavgift – men en tredjedel från lokalägare", "Medel", "Att 97,3 % av "
     "intäkterna är årsavgifter ser ut som urvalets renaste struktur, och är det också jämfört med "
     "hyresberoende föreningar. Men av de 2,48 Mkr i årsavgifter kommer 772 tkr, alltså 31 %, från "
     "fem bostadsrättslokaler – varav en innehas av Sverigefinska Riksförbundet. En "
     "lokalinnehavare betalar avgift oavsett vakans, vilket är betydligt tryggare än en hyresgäst, "
     "men om en lokalägare hamnar på obestånd får föreningen bära avgiften till dess lokalen är "
     "såld vidare."),
    ("Föreningen amorterar inte", "Hög", "Årsredovisningen anger uttryckligen att skulden om fem år "
     "beräknas uppgå till 6 610 000 kr – samma belopp som i dag. Skulden är visserligen låg, men "
     "2,5 Mkr av den villkorsändrades 2026-03-28 från 2,56 %. Återstående 4,11 Mkr ligger på "
     "3,80 % till 2027-08-25. Snitträntan på 3,47 % kommer därmed att stiga, inte falla, om inte "
     "marknadsräntan går ned."),
    ("Soliditet 38 % och en ansamlad förlust på 10,4 Mkr", "Hög", "Det egna kapitalet är 4,81 Mkr, varav "
     "insatser och upplåtelseavgifter 13,09 Mkr och yttre fond 2,14 Mkr – mot en ansamlad förlust "
     "på 10,42 Mkr. I en gammal förening som kostnadsfört underhåll i stället för att aktivera det "
     "är det delvis en bokföringseffekt, och taxeringsvärdet på 145,7 Mkr mot 11,7 Mkr bokfört "
     "visar att substansen finns. Men det innebär också att det inte finns någon bokförd buffert "
     "när fasaden och stammarna ska betalas."),
    ("Energiklass E och en deklaration som löper ut 2028", "Medel", "125 kWh/kvm och år mot kravet 85 för "
     "nybyggnation. Deklarationen är från 2018-03-21 och måste göras om senast 2028-03-21. "
     "Värmekostnaden är 153 kr/kvm totalyta och år och steg från 626 tkr till 654 tkr under 2025. "
     "Åtgärdsförslag har lämnats i deklarationen – begär dem och styrelsens ställningstagande."),
    ("Motstridiga byggnadsår och en anmärkningsvärd slutprisnotering", "Låg", "Byrån anger byggnadsår "
     "1929–1930 medan föreningsbeskrivningen på samma sida anger att fastigheten byggdes 1939; "
     "årsredovisningen anger värdeår 1930. Viktigare: Boolis slutprisregister listar en 2,5:a om "
     "69 kvm på Bellmansgatan 15 såld 2026-06-03 för 12,6 Mkr (182 600 kr/kvm) och en likadan såld "
     "2025-10-31 för 8,22 Mkr (119 100 kr/kvm). Den första noteringen ligger 60 % över "
     "Södermalmssnittet och är antingen ett registerfel eller en helt annan bostad. Är det denna "
     "lägenhet är den köpt i juni och ute till försäljning igen i september – begär "
     "lägenhetsförteckningen och säljarens förvärvsdatum innan ni budar."),
    ("Inget utgångspris – och visning först om tre veckor", "Låg", "Varken Booli eller byråns annonssida "
     "anger något pris; objektet ligger som 'snart till salu' med huvudvisning 27–28 september. Ni "
     "är tidigt ute, vilket är en fördel – men det innebär också att hela prisbilden är er egen "
     "bedömning. Begär säljarens prisförväntan skriftligen innan ni lägger tid på objektet."),
    ("Avgiftens nivå efter höjningen", "Låg", "3 658 kr/mån motsvarar 627 kr/kvm och år mot föreningens "
     "redovisade 601 kr för 2025. Skillnaden är rimlig om avin redan innehåller 6 %-höjningen från "
     "maj 2026, men det ska bekräftas – annars är höjningen ännu inte inräknad och avgiften blir "
     "cirka 3 880 kr. Till avgiften kommer 129 kr/mån för obligatoriskt bredband."),
  ],
  styrkor=[
    "Föreningen äger marken och har låg skuld: 6,61 Mkr totalt, 1 560 kr/kvm upplåten yta.",
    "Räntekänslighet 2,59 % – lägst av samtliga belånade föreningar i urvalet.",
    "97,3 % av intäkterna är årsavgifter; hyresintäkterna är 34 tkr av 2,58 Mkr, alltså närmast "
    "ingen exponering alls mot hyresmarknaden.",
    "Två balkonger åt skilda håll: en mot lummig grönska och Maria Magdalena kyrka, en över Van der "
    "Nootska palatset och takåsarna.",
    "Näst översta våningen med hiss i ett kulturmärkt hus av Birger Ljungar, med fönster åt mer "
    "än ett väderstreck.",
    "Kök och badrum ombyggda 2013 med golvvärme i båda – inget kritiskt renoveringsbehov, men en "
    "tydlig uppsida i att bygga tillbaka trean.",
    "Mariatorget är ett av Södermalms starkaste lägen: tunnelbana, Mariaberget, Monteliusvägen och "
    "Söder Mälarstrand inom promenadavstånd.",
    "Priset lämnar cirka 2 Mkr av er ram på 12,0 Mkr oanvänd.",
  ],
  komparabler=[
    ("Maria Prästgårdsgata 26", "3 rok", "67 kvm", "9 950 000 kr", "148 500 kr/kvm", "2026-08-26"),
    ("Hornsgatan 68", "3 rok", "76 kvm", "9 950 000 kr", "130 900 kr/kvm", "2026-08-19"),
    ("Hornsgatan 70", "2 rok", "76 kvm", "10 260 000 kr", "135 000 kr/kvm", "2026-08-07"),
    ("Sankt Paulsgatan 28B", "3 rok", "62 kvm", "8 300 000 kr", "133 900 kr/kvm", "2026-04-29"),
    ("Torkel Knutssonsgatan 29", "2 rok", "63 kvm", "8 300 000 kr", "131 700 kr/kvm", "2026-04-21"),
    ("Torkel Knutssonsgatan 31", "2 rok", "58 kvm", "6 800 000 kr", "117 200 kr/kvm", "2026-03-18"),
  ],
  pris_motiv="Inget utgångspris är publicerat, så bedömningen görs helt från jämförbara "
             "försäljningar. Runt Mariatorget har tvåor och treor om 58–76 kvm gått på "
             "117 200–148 500 kr/kvm de senaste sex månaderna, med tyngdpunkt kring 131 000–135 000 – "
             "alltså 15–20 % över Södermalms genomsnitt på 114 207 kr/kvm, vilket är normalt för just "
             "det här stråket. Uppåt talar två balkonger åt skilda håll, näst översta våningen med hiss, "
             "fungerande öppen spis, gjort kök och badrum, en förening som äger marken med låg skuld "
             "och lägsta räntekänsligheten bland de belånade – och själva adressen, som handlas i den "
             "övre halvan av Södermalm. Nedåt talar att bostaden i dag ger ett enda sovrum, att "
             "stammarna aldrig bytts i ett hus från 1929, att fasaden ska göras 2027 utan synlig "
             "finansiering och att avgiften redan höjts 6 %. Vi landar på 131 000–141 000 kr/kvm, "
             "alltså 9,2–9,9 Mkr. Takbudet sätts till 10,2 Mkr – över den nivån betalar ni för ett "
             "tredje rum som ännu inte finns.",
  renovering="Ingen kritisk eller omedelbar renovering. Kök och badrum är från omkring 2013 och "
             "fungerar, men börjar närma sig halva livslängden – räkna med en köksuppgradering inom "
             "fem till tio år. Den enda åtgärd vi rekommenderar på kort sikt är just den ni själva är "
             "bäst lämpade för: att återställa väggen mellan kök och det tidigare sovrummet enligt "
             "byråns alternativa planlösning och därmed göra bostaden till en riktig trea. Ickebärande "
             "regelvägg med dörr, el och ytskikt kostar 80–150 tkr i egen regi och höjer både "
             "användbarheten och andrahandsvärdet mer än den kostar. Kräver styrelsens godkännande.",
 ),

 dict(
  slug="hantverkargatan81",
  namn="Hantverkargatan 81",
  omrade="Kungsholmen, Stockholm",
  rubrik="3 rok, 84 + 1 kvm, sekelskiftestrea med söderbalkong",
  maklare="Nestor Fastighetsmäkleri",
  url_booli="https://www.booli.se/bostad/419047",
  url_byra="https://nestorfastighetsmakleri.se/objekt/nestor-fastighetsmakleri-hantverkargatan-81-"
           "sekelskiftestrea-med-balkong-i-soder-och-kakelugn/",
  utgangspris=12000000, boarea=84, biarea=1, rum="3", avgift=2637, drift=417,
  vaning="4 tr (av minst 5 + vind)", hiss="Ja", balkong="Ja, söderläge mot gården",
  byggar="1912",
  energi="D – 104 kWh/kvm/år",
  forening="HSB Brf Karlsvik 208 i Stockholm", orgnr="716417-5460",
  mark="Äganderätt (Karlsvik 17 och Karlsvik 38 med tillhörande mark, förvärvade 1910)", mark_ok=True,
  storlek_forening="64 bostadsrätter (ca 5 390 kvm) + 9 lokaler med hyresrätt; totalyta ca 6 330 kvm. "
                   "100 medlemmar vid årsskiftet.",
  ar_ar="2025",
  nyckeltal=[
    ("Skuld / kvm bostadsrättsyta", "1 356 kr"),
    ("Skuld / kvm totalyta", "1 149 kr"),
    ("Soliditet", "71 %"),
    ("Sparande / kvm totalyta", "201 kr"),
    ("Räntekänslighet", "4 %"),
    ("Årsavgift / kvm bostadsrättsyta", "375 kr"),
    ("Genomsnittlig skuldränta", "2,43 %"),
    ("Fastighetslån totalt", "7,28 Mkr"),
    ("Årets resultat", "+850 tkr"),
    ("Årsavgifternas andel av intäkter", "38 %"),
    ("Energikostnad / kvm totalyta", "187 kr"),
    ("Taxeringsvärde / bokfört värde", "255,6 / 26,2 Mkr"),
  ],
  underhall_gjort="Rörstambyte 2003–2004, rökkanaler 2009, ny undercentral 2011, gårdsbjälklag 2012, "
                  "fasad mot gatan 2013, omputsning av fasaderna på Hantverkargatan 81–83 och "
                  "Karlsviksgatan samt plåttak, terrasser, balkonger och trapphus 2018, nya "
                  "stamventiler och stamspolning 2021, takstegar, OVK, översyn av taken samt "
                  "asbestsanering av källaren 2023, stamspolning och källarytskikt 2025. "
                  "Föreningen extraamorterade ett lån under 2025.",
  underhall_plan="Årsredovisningen för 2025 skriver rakt ut: ”Det planerat inga större underhåll de "
                 "kommande 5 åren.” Mäklarens objektsblad säger något annat – att föreningen har "
                 "tagit in offert för hissrenovering på fyra hissar. De två uppgifterna går inte ihop "
                 "och måste redas ut före bud.",
  utsikt="Vardagsrummets burspråk och sovrummen vetter mot Hantverkargatan; köket och balkongen mot "
         "innergården. Annonsen kallar gården lummig, men byråns egna balkongbilder visar en sluten, "
         "hårdgjord gård med putsade fasader och plåttak – ingen grönska syns. Grönskan finns i "
         "stället runt hörnet: Kronobergsparken, Rålambshovsparken och Norr Mälarstrands stråk.",
  ljus="Fönster åt två väderstreck – gata och gård – i ett sekelskifteshus med väl tilltagen takhöjd, "
       "speglade nischer och ett burspråk som ger vardagsrummet ljus från tre håll. Balkongen ligger i "
       "söderläge, vilket innebär att gatufasaden vetter mot norr; kontrollera det på plats. "
       "Bostaden ligger på fjärde trappan men inte högst upp – huset har vindslägenheter ovanför, och "
       "varken annonsen eller Booli anger husets totala antal våningar. Ni får därmed ett bra, men "
       "inte fritt, ljusläge: sikten går in i grannfasaderna över gatan snarare än ut över takåsarna.",
  ljus_betyg="God",
  ljus_kort="Högt upp men ej översta våningen, burspråk, fönster åt gata och gård",
  skick="Välbevarad sekelskiftesplan med genomgående fiskbensparkett, speglade nischer, burspråk och "
        "fungerande kakelugn. Två rymliga sovrum, helkaklat badrum med fönster, badkar och tvättpelare, "
        "samt separat gäst-WC. Köket är ljust och funktionellt med vita luckor och full maskinpark, "
        "men enkelt i utförandet och en självklar uppgradering.",
  risker=[
    ("Priset är hela er ram – och kommer att passeras", "Hög", "Utgångspriset på 12,0 Mkr motsvarar "
     "142 900 kr/kvm och är satt på marknadsnivå, inte som lockpris. Jämförbara treor på centrala "
     "Kungsholmen har gått på 141 000–155 000 kr/kvm sedan juni. En normal budgivning landar därmed "
     "på 12,3–13,0 Mkr, alltså 0,3–1,0 Mkr över er ram, och då är ingenting avsatt för köket. Detta "
     "är objektets avgörande invändning och den enda som inte går att förhandla bort."),
    ("Lokalhyrorna är större än årsavgifterna", "Hög", "Föreningens nio lokaler gav 2 524 tkr i hyra 2025 "
     "mot 2 023 tkr i samtliga årsavgifter. Årsavgifterna står för 38 % av intäkterna – lägst i hela "
     "urvalet. Det förklarar den mycket låga avgiften, men det betyder också att ni tar en position i "
     "Kungsholmens lokalhyresmarknad utan att välja den. Ett halverat lokalhyresflöde motsvarar "
     "teoretiskt en avgiftshöjning på cirka 60 %. Begär kontraktens löptider och hyresgästernas "
     "verksamhet."),
    ("Hissarna – och motsägelsen i underlaget", "Medel", "Mäklaren anger att offert tagits in för renovering "
     "av fyra hissar; årsredovisningen skriven några månader tidigare säger att inget större underhåll "
     "planeras på fem år. Fyra hissar i ett sekelskifteshus kostar erfarenhetsmässigt 4–8 Mkr. "
     "Föreningen klarar det – skulden är bara 7,28 Mkr och soliditeten 71 % – men de uttagna "
     "fastighetsinteckningarna uppgår till 10,47 Mkr, varav 7,28 Mkr redan är belastade. "
     "Pantutrymmet räcker alltså inte hela vägen, och nya inteckningar behöver tas ut."),
    ("Lånen har redan villkorsändrats", "Medel", "Båda Nordealånen låg på 2,43 % med konverteringsdatum "
     "2026-05-19 – ett datum som passerade i våras. Räntan i årsredovisningen är därmed inte längre "
     "aktuell. Fråga vad lånen sattes om till; det påverkar både avgiften och räntekänsligheten."),
    ("Svagast gröna utblick av de tre nytillkomna", "Hög", "Balkongen vetter mot en sluten innergård utan "
     "synlig grönska på byråns egna bilder, och gatusidan är stenstad. Ert första miljökriterium "
     "uppfylls inte från bostaden, bara från kvarteret."),
    ("Självdrag i ett hus från 1912", "Medel", "Ventilationen är självdrag. OVK gjordes 2023, men självdrag i "
     "kombination med tätade fönster ger ofta undertryck och dålig luftomsättning i sovrummen. Fråga "
     "efter OVK-protokollet och om några åtgärdskrav kvarstår."),
    ("Andelstalen går inte ihop med avgiften", "Låg", "Andelstalet för årsavgift anges till 1,49382 %, vilket "
     "på 2025 års årsavgifter motsvarar cirka 2 518 kr/mån. Avin anger 2 637 kr, alltså 1,56 %. "
     "Skillnaden är liten, men be om förklaringen – den kan bero på en avgiftshöjning som inte syns i "
     "årsredovisningen."),
  ],
  styrkor=[
    "Urvalets näst starkaste förening bland de belånade: 1 356 kr/kvm i skuld, 71 % soliditet, "
    "positivt resultat (+850 tkr) och ett sparande på 201 kr/kvm.",
    "Mycket låg avgift: 2 637 kr/mån för 84 kvm (375 kr/kvm/år) inklusive värme, VA, TV, bredband "
    "och telefoni.",
    "Föreningen äger marken och har gjort det sedan 1910.",
    "De tunga posterna är avklarade: stambyte 2003–2004, gårdsbjälklag 2012, fasader 2013 och 2018, "
    "tak, balkonger och trapphus 2018, stamventiler och stamspolning 2021 och 2025.",
    "84 kvm riktiga tre rum med två rymliga sovrum, helkaklat badrum med fönster och badkar, "
    "tvättpelare i lägenheten och separat gäst-WC – ingen ombyggnad krävs.",
    "Sekelskiftesattribut som inte går att bygga tillbaka: takhöjd, burspråk, speglade nischer, "
    "fiskbensparkett och en fungerande kakelugn.",
    "Söderbalkong direkt från köket, och ett läge vid Fridhemsplan med två tunnelbanelinjer, "
    "Kronobergsparken och Norr Mälarstrand inom några minuter.",
  ],
  komparabler=[
    ("Kungsholmsgatan 28", "3 rok", "84 kvm", "12 550 000 kr", "149 400 kr/kvm", "2026-06-11"),
    ("Sankt Göransgatan 78", "3 rok", "80 kvm", "11 850 000 kr", "148 100 kr/kvm", "2026-06-10"),
    ("Fridhemsgatan 66B", "3 rok", "75 kvm", "11 100 000 kr", "148 000 kr/kvm", "2026-07-08"),
    ("Scheelegatan 4", "3 rok", "79 kvm", "11 500 000 kr", "145 600 kr/kvm", "2026-07-07"),
    ("Bergsgatan 49", "3 rok", "82 kvm", "11 600 000 kr", "141 500 kr/kvm", "2026-06-03"),
    ("Kronobergsgatan 18", "3 rok", "84 kvm", "10 100 000 kr", "120 200 kr/kvm", "2026-07-02"),
  ],
  pris_motiv="Utgångspriset på 12,0 Mkr motsvarar 142 900 kr/kvm och är satt mitt i marknaden, inte "
             "under den. Centrala Kungsholmen – Kungsholmsgatan, Sankt Göransgatan, Fridhemsgatan, "
             "Scheelegatan, Bergsgatan – har betalat 141 500–149 400 kr/kvm för treor om 75–84 kvm "
             "sedan juni; Kronobergsgatan 18 på 120 200 kr/kvm är undantaget som visar spridningen "
             "inom stadsdelen. Bostaden hör hemma i den övre delen av det spannet: låg avgift, stark "
             "förening, söderbalkong, fungerande kakelugn och två riktiga sovrum. Nedåt talar att den "
             "inte ligger högst upp, att gården saknar grönska och att köket är enkelt. Rimligt "
             "slutpris blir 12,3–13,0 Mkr (146 000–155 000 kr/kvm). Vårt takbud sätts till 12,0 Mkr – "
             "inte för att bostaden inte är värd mer, utan för att er ram tar slut där. Det är i "
             "praktiken samma sak som att avstå: sannolikheten att vinna budgivningen på 12,0 Mkr är "
             "låg.",
  renovering="Ingen kritisk renovering. Badrummet är helkaklat med fönster, badkar och tvättpelare och "
             "fungerar. Köket är fullt användbart men enkelt – en köksrenovering i egen regi kostar "
             "250–400 tkr och är ren uppsida. Problemet är att det inte finns någon plats för den "
             "kostnaden inom ramen om budgivningen går som förväntat.",
 ),

 dict(
  slug="torstenssonsgatan8",
  namn="Torstenssonsgatan 8",
  omrade="Östermalm, Stockholm",
  rubrik="3 rok, 77 kvm, 1800-talstrea i gatuplan med bygglov för uteplats",
  maklare="Historiska Hem",
  url_booli="https://www.booli.se/annons/6225824",
  url_byra="https://historiskahem.se/objekt/tillsalu-stockholm-ostermalm-torstenssonsgatan-8-"
           "OBJ5PDMCGX2TJLVJSC4BV",
  utgangspris=9900000, boarea=77, biarea=0, rum="3", avgift=5524, drift=555,
  vaning="Gatuplan (ej angiven i annonsen)",
  hiss="Ja, i föreningen", balkong="Nej – bygglov finns för uteplats mot gården",
  byggar="1890 (byggstart 1895 enligt annonsen, värdeår 1930)",
  energi="E – 117 kWh/kvm/år primärenergital",
  forening="Brf Vinteraxet", orgnr="716418-7911",
  mark="Äganderätt", mark_ok=True,
  storlek_forening="28 lägenheter varav 25 med bostadsrätt och 3 med hyresrätt, i två hus om 5 "
                   "respektive 4 våningar. Totalyta 2 414 kvm, varav ca 1 756 kvm bostadsrättsyta. "
                   "Föreningen förvärvade fastigheten Lägret 2 den 2 september 2024.",
  ar_ar="2025",
  nyckeltal=[
    ("Skuld / kvm bostadsrättsyta", "15 015 kr"),
    ("Skuld / kvm totalyta", "10 922 kr"),
    ("Kassa och bank", "25,92 Mkr"),
    ("Nettoskuld (lån minus kassa)", "0,45 Mkr"),
    ("Soliditet", "83,4 %"),
    ("Sparande / kvm totalyta", "-291 kr"),
    ("Räntekänslighet", "16,2 %"),
    ("Årsavgift / kvm bostadsrättsyta", "928 kr"),
    ("Genomsnittlig skuldränta", "ca 2,87 %"),
    ("Fastighetslån totalt", "26,37 Mkr"),
    ("Årets resultat", "-2 249 tkr"),
    ("Årsavgifternas andel av intäkter", "77,6 %"),
  ],
  underhall_gjort="Under 2025 och 2026 genomförs en mycket omfattande upprustning av fastighetens "
                  "infrastruktur: stambyte (cirka två tredjedelar klart), byte av samtliga rörstammar "
                  "i källaren inklusive asbestsanering, nya elstigare i gatu- och gårdshus, nya "
                  "källarförråd, nytt tak på gårdshuset, cirkulerande varmvatten, renovering av "
                  "trapphusen samt två nya hissar. Fiber dras in 2026.",
  underhall_plan="Styrelsen arbetar med en ny långsiktig underhållsplan; den nuvarande upprättades "
                 "2024. Efter det pågående programmet ligger iordningställande av innergården och "
                 "fönsterrenovering om ett till två år. Inga beslutade avgiftshöjningar.",
  utsikt="Vardagsrummet vänder sig mot Torstenssonsgatan genom ett stort rundbågat fönster; matsalen "
         "och köket mot föreningens innergård, som är kullerstensbelagd med gräsytor och ett stort "
         "träd rakt utanför fönstren. Bygglovet gör att den gården kan bli er egen uteplats. Runt "
         "hörnet ligger Strandvägen och Djurgården.",
  ljus="Detta är urvalets tydligaste avvikelse från ert ljuskriterium: bostaden ligger i gatuplan, "
       "inte högst upp. Varken annonsen eller Booli anger något våningsplan, men beskrivningen – "
       "lägenheten var tidigare områdets mjölkbutik, med en i dag igensatt dörr rakt ut mot gatan – "
       "och bilderna på gården i ögonhöjd visar entydigt att det är bottenvåningen. Motvikterna är "
       "ovanligt starka: takhöjden är enorm för en trea, fönstren är storslagna och sitter i djupa "
       "nischer, det finns överljus över dörrarna, och rummen vetter åt två håll – gata i nordväst "
       "och gård. Bilderna visar mycket ljus, men de är tagna en sommardag. Gå på visning i november "
       "innan ni bestämmer er.",
  ljus_betyg="Måttlig",
  ljus_kort="Gatuplan, men 1800-talstakhöjd och stora fönster åt två håll",
  skick="Ovanligt välbevarad 1800-talsinteriör: spegeldörrar, överljus, stuckatur, höga fotlister och "
        "framtagna brädgolv i flera rum, samt en kakelugn i matsalens hörn (ej i bruk, ej trycktestad). "
        "Köket har originalskafferi, gasspis och diskmaskin men vinylmatta på golvet; badrummet har "
        "duschhörna och rosa våtrumsmatta. Nyinstallerad säkerhetsdörr. Bostaden fungerar som den är, "
        "men annonsens hela värdeargument bygger på en ombyggnad.",
  risker=[
    ("Gatuplan", "Hög", "Det är objektets avgörande svaghet mot er kravlista, och den enda som inte går att "
     "renovera bort. Lägg därtill att en bottenvåning på Östermalm normalt handlas 15–30 % under ett "
     "normalplan i samma hus, vilket är en del av förklaringen till det låga utgångspriset."),
    ("Föreningen är ett år gammal", "Hög", "Brf Vinteraxet förvärvade fastigheten den 2 september 2024. "
     "2025 är det första hela räkenskapsåret och det finns ingen historik att bedöma styrelsen mot. "
     "Årsredovisningen konstaterar själv att flera nyckeltal inte är representativa."),
    ("Ombyggnaden finansieras med försäljning av vindsvåningar", "Hög", "Styrelsen skriver att framtida "
     "åtaganden ska finansieras ”med nuvarande kassa och upplåtelser av nya lägenheter”. Under 2025 "
     "gav upplåtelserna 30,4 Mkr, som användes till att amortera ned lånen från 46,9 till 26,4 Mkr. "
     "Kalkylen förutsätter alltså att de vindsvåningar som tillkommer under 2026 går att sälja till "
     "kalkylerat pris. Faller den delen hamnar notan på avgiften eller på ny upplåning. Begär "
     "styrelsens kalkyl och besked om hur många vindsvåningar som är sålda."),
    ("Bruttoskulden är urvalets högsta", "Medel", "26,37 Mkr på 1 756 kvm bostadsrättsyta motsvarar "
     "15 015 kr/kvm – nästan dubbelt så mycket som näst högsta noteringen i urvalet. Motvikten är "
     "verklig och stor: 25,92 Mkr ligger i kassan, så nettoskulden är cirka 0,45 Mkr. Men kassan är "
     "öronmärkt för det pågående arbetet, och när den är förbrukad står bruttoskulden kvar. "
     "Mäklaren anger 7 223 kr/kvm boarea, vilket inte går att härleda ur årsredovisningen – begär "
     "beräkningen."),
    ("Räntekänslighet 16,2 % och omsättning om tre veckor", "Hög", "En procentenhets högre ränta motsvarar "
     "16,2 % högre årsavgift – klart högst i urvalet. Två av de tre SEB-lånen, sammanlagt 17,6 Mkr, "
     "villkorsändras den 28 september 2026. Nuvarande räntor är 2,62 och 3,01 %."),
    ("Avgiften är redan hög", "Medel", "5 524 kr/mån för 77 kvm motsvarar 861 kr/kvm och år – urvalets näst "
     "högsta efter Tulegatan 25 – och det i en förening som samtidigt går med 2,25 Mkr i förlust och "
     "har negativt sparande."),
    ("Badrum och kök står på tur", "Medel", "Badrummet har våtrumsmatta och duschhörna, köket vinylmatta och "
     "gasspis. Ingetdera är kritiskt, men båda ligger nära slutet av sin livslängd. Kontrollera "
     "framför allt om just denna lägenhets stammar ingår i det pågående stambytet – styrelsen anger "
     "att stambytet skett ”i samband med renovering av lägenheterna”, vilket antyder att det görs "
     "lägenhet för lägenhet. Är de inte bytta kommer arbetet in i er bostad och badrummet måste "
     "göras om i samma veva."),
    ("Grönklassning och tvist", "Medel", "Stadsmuseets grönklassning innebär att exteriöra ändringar prövas "
     "hårdare; bygglovet för uteplats finns dock redan. Föreningen driver dessutom en tvist med "
     "Stockholm Vatten om en felfakturering."),
  ],
  styrkor=[
    "Nettoskuldsättningen är i praktiken noll: 26,37 Mkr i lån mot 25,92 Mkr i kassa. Bostadens "
    "indirekta nettoskuld är 14 260 kr – lägst av samtliga belånade föreningar i urvalet.",
    "Soliditet 83,4 %, uppbackad av likvida medel och inte av en uppskrivningsfond.",
    "Föreningen äger marken.",
    "De dyra posterna görs nu och inte om tio år: stammar, elstigare, hissar, tak och trapphus är "
    "under arbete 2025–2026 – ni köper in er efter beslutet, inte före det.",
    "Ovanligt intakt 1800-talsinteriör: stuckatur, spegeldörrar, överljus, höga fotlister, framtagna "
    "brädgolv och en kakelugn – och en takhöjd som inte går att bygga i dag.",
    "Bygglov finns för att öppna mot gården och skapa egen uteplats vid ett stort träd på en "
    "kullerstensgård – ovanligt på Östermalm.",
    "Utgångspriset på 128 600 kr/kvm ligger 20–35 % under vad kvarteret betalar.",
    "Flexibel planlösning: köket kan flyttas så att bostaden får två sovrum i gårdsläge, och det "
    "nuvarande badrummet kan bli tvättstuga.",
  ],
  komparabler=[
    ("Grev Magnigatan 16B", "3 rok", "71 + 16 kvm", "14 650 000 kr", "206 300 kr/kvm", "2026-06-10"),
    ("Skeppargatan 45", "3 rok", "73 kvm", "13 350 000 kr", "182 900 kr/kvm", "2026-08-19"),
    ("Grevgatan 31", "3 rok", "71 kvm", "12 800 000 kr", "180 300 kr/kvm", "2026-08-24"),
    ("Narvavägen 20A", "3 rok", "70 kvm", "12 000 000 kr", "171 400 kr/kvm", "2026-06-17"),
    ("Styrmansgatan 6B", "3 rok", "84 kvm", "13 500 000 kr", "160 000 kr/kvm", "2026-08-20"),
    ("Riddargatan 20", "3 rok", "79 kvm", "10 700 000 kr", "135 400 kr/kvm", "2026-08-25"),
  ],
  pris_motiv="Kvarteret mellan Riddargatan, Skeppargatan och Narvavägen är ett av Östermalms dyraste: "
             "treor om 70–84 kvm har gått på 135 400–206 300 kr/kvm sedan juni, med tyngdpunkt kring "
             "160 000–180 000. Utgångspriset på 128 600 kr/kvm ligger under hela det spannet, och "
             "skillnaden är inte ett misstag – den är priset för gatuplanet, för ett badrum med "
             "våtrumsmatta, för ett kök med vinylmatta och gasspis, och för en förening mitt i ett "
             "tvåårigt ombyggnadsprogram. En rimlig rabatt mot normalplan i gott skick är 20–25 %, "
             "vilket ger 136 000–147 000 kr/kvm eller 10,5–11,3 Mkr. Budgivningen stod på 10,05 Mkr "
             "efter sexton dagar. Takbudet sätts till 11,3 Mkr och inte högre: över den nivån ryms "
             "inte längre den ombyggnad som annonsen själv bygger hela sitt värdeargument på inom er "
             "ram på 12,0 Mkr.",
  renovering="Ingen kritisk eller omedelbar renovering – bostaden är fullt beboelig som den är. Men "
             "annonsen säljer en potential, inte ett färdigt hem, och den potentialen kostar: att "
             "flytta köket till rummet intill vardagsrummet, bygga ett större badrum i hallens "
             "garderobsdel, göra om det nuvarande badrummet till tvättstuga och öppna dörren mot "
             "gården enligt bygglovet är sammantaget 0,8–1,5 Mkr även med mycket eget arbete, "
             "eftersom vatten, avlopp och våtrum kräver behörig entreprenör. Räkna med den kostnaden "
             "när ni sätter ert tak. Kakelugnen måste trycktestas innan den får eldas.",
 ),

 dict(
  slug="pipersvag165",
  namn="Pipers väg 165",
  omrade="Bergshamra, Solna",
  rubrik="3 rok, 112 + 12 kvm i två plan med snedtak och takfönster",
  maklare="Bjurfors Solna Sundbyberg",
  url_booli="https://www.booli.se/annons/6251786",
  url_byra="https://www.bjurfors.se/sv/tillsalu/stockholm/solna/bergshamra/pipers-vag-165",
  utgangspris=None, boarea=112, biarea=12, rum="3", avgift=6721, drift=None,
  vaning="2 av 2 (bostaden går över två plan)", hiss="Ja", balkong="Ja, mot trädgården",
  byggar="1940 (totalombyggt 2017–2018)",
  energi="E – energideklaration 2020-12-18",
  forening="BRF Brunnsvikens Park", orgnr="769633-2753",
  mark="Äganderätt (friköpt)", mark_ok=True,
  storlek_forening="21 lägenheter, inga hyresrätter. Totalyta 1 896 kvm. Föreningen bildades 2016 och "
                   "lägenheterna färdigställdes för inflyttning 2017–2018.",
  ar_ar="Ingen årsredovisning publicerad",
  nyckeltal=[
    ("Fastighetslån totalt", "14,48 Mkr"),
    ("Beräknad skuld / kvm totalyta", "ca 7 640 kr"),
    ("Antal lägenheter", "21"),
    ("Totalyta", "1 896 kvm"),
    ("Årsavgift / kvm", "720 kr"),
    ("Soliditet", "ej publik"),
    ("Sparande / kvm", "ej publik"),
    ("Räntekänslighet", "ej publik"),
    ("Genomsnittlig skuldränta", "ej publik"),
    ("Överlåtelseavgift", "1 480 kr"),
  ],
  underhall_gjort="Fastigheten byggdes om i sin helhet 2016–2018. Därefter redovisar föreningen "
                  "stamspolning 2026, slipning och lackning av entréporten 2025, OVK och "
                  "hissbesiktning 2024, hissbesiktning 2023 och omlackering av annexets ytterdörrar "
                  "2022.",
  underhall_plan="Endast hissbesiktning 2026 anges. Det finns ingen publicerad underhållsplan och "
                 "ingen redovisad plan för fönsterbyte, trots att fastigheten har tvåglasfönster och "
                 "energiklass E.",
  utsikt="Urvalets grönaste närmiljö tillsammans med Heleneborgsgatan 38. Balkongen vetter ut över "
         "föreningens egen trädgård med pergola, fruktträd, odlingslådor och stora gräsytor, och "
         "byråns bild från balkongen visar trädkronor i hela blickfånget. Runt knuten ligger "
         "Brunnsviken, Bergianska trädgården, Hagaparken och Nationalstadsparken. Detta är den enda "
         "adressen i urvalet där grönskan är park och natur snarare än gata och gård.",
  ljus="Entréplanet har 2,90 m takhöjd och en öppen planlösning där kök och vardagsrum går i fil med "
       "fönster åt flera håll och balkongdörr mot trädgården; byråns bilder visar direkt sol djupt in "
       "i rummen. Övervåningen ligger under snedtak med takfönster och ger den vindsvåningskaraktär "
       "ni efterfrågar. Byggnaden är låg och omgiven av stora träd, vilket ger ett mjukt, grönt ljus "
       "men också innebär att lövverket skuggar sommartid – kontrollera på plats vad det betyder i "
       "juli respektive november. Balkongen har eftermiddags- och kvällssol.",
  ljus_betyg="Mycket god",
  ljus_kort="Två plan, 2,90 m takhöjd, snedtak med takfönster, fönster åt flera håll",
  skick="Genomgående hög standard från ombyggnaden 2017–2018 och därefter ytterligare renoverad: "
        "Ballingslöv-kök med fristående köksö, bänkskiva i kompositsten och Mora Rexx-blandare, två "
        "badrum med golvvärme – ett med dusch och tvättmöjligheter på entréplan, ett med både badkar "
        "och dusch på övervåningen – samt inredd klädkammare. Bostaden behöver ingenting.",
  risker=[
    ("Objektet är inte till salu, och underlaget är tunt", "Hög", "Bjurfors listar bostaden som ”På förhand”, "
     "vilket innebär att den kan komma att säljas men inte ligger ute. Varken pris, "
     "driftkostnad eller årsredovisning är publicerade, och föreningens ekonomi bygger på Boolis "
     "föreningsuppgifter. Månadsavgiften är däremot publicerad – på Booli, inte på byråns sida – och "
     "är <b>6 721 kr</b>, alltså 720 kr/kvm och år. Det är 32 % högre än den nivå som tidigare "
     "härleddes ur en tredjepartsuppgift, och flyttar objektet från urvalets billigare halva till "
     "dess dyrare. Innan något bud måste årsredovisning och energideklaration begäras in – "
     "föreningsbedömningen nedan kan fortfarande förskjutas av dem."),
    ("Tunn och svårbedömd marknad", "Hög", "Hela Bergshamra registrerade 18 slutpriser på två månader. "
     "Beståndet är i huvudsak 1940- och 1960-talshus som handlas på 50 000–79 000 kr/kvm. Ett "
     "genomrenoverat premiumobjekt i ett litet bestånd har därmed ett litet köparunderlag: den enda "
     "jämförbara försäljningen på gatan i det övre skiktet, Pipers väg 6, gick 11,1 % under "
     "utgångspriset. Det som är en fördel när ni köper är en nackdel när ni ska sälja."),
    ("Liten och ung förening", "Hög", "21 lägenheter delar på allt; ett bortfall motsvarar cirka 4,8 %. "
     "Föreningen bildades 2016 och har ingen historik att bedöma. Skulden om 14,48 Mkr motsvarar "
     "cirka 7 640 kr/kvm totalyta – näst högst i urvalet efter Brf Vinteraxet, och utan den kassa som "
     "i Vinteraxets fall balanserar den."),
    ("Energiklass E och tvåglasfönster i ett hus från 1940", "Hög", "Ombyggnaden 2017–2018 gick uppenbarligen "
     "inte på fönstren. Ett fönsterbyte i ett 1940-talshus med bevarad karaktär är dyrt, och det "
     "finns inte i någon publicerad underhållsplan. Deklarationen är dessutom från december 2020 och "
     "behöver läsas i sin helhet, inte bara som klassbokstav."),
    ("Garantitiderna på ombyggnaden har gått ut", "Medel", "Det utförda underhållet består i praktiken bara av "
     "besiktningar. Det är naturligt i ett hus som byggdes om 2017–2018 – men femårsgarantierna löpte "
     "ut 2022–2023. Begär slutbesiktningsprotokoll och garantibesiktningsprotokoll från ombyggnaden, "
     "särskilt för tak, takfönster och de två våtrummen."),
    ("Sommarvärme under snedtaket", "Låg", "Övervåningen med snedtak och takfönster ger det ljus ni vill ha "
     "och den värme som följer med det. Fråga efter solavskärmning och om takfönstren är av "
     "lågenergityp."),
    ("Den extra entrédörren", "Låg", "Övervåningen har en egen ytterdörr, som byrån beskriver som en "
     "möjlighet till inneboende eller uthyrning. Kontrollera i stadgarna och med styrelsen vad som "
     "faktiskt är tillåtet, och att bostaden inte i praktiken är två sammanslagna lägenheter med de "
     "avgifts- och andelstalsfrågor det medför."),
    ("Läget är inte Stockholms innerstad", "Medel", "Bergshamra ligger i Solna, tolv minuter från T-Centralen "
     "med röda linjen. Kommunikationerna är goda och naturen överlägsen, men utbudet av service, "
     "restauranger och kultur är ett förortscentrums – och prisutvecklingen följer inte "
     "innerstadens."),
  ],
  styrkor=[
    "Urvalets grönaste utblick tillsammans med Heleneborgsgatan 38, och den enda adressen där "
    "grönskan är park och natur: egen trädgård med fruktträd utanför balkongen, Brunnsviken, "
    "Bergianska trädgården och Nationalstadsparken runt knuten.",
    "112 + 12 kvm över två plan med 2,90 m takhöjd – urvalets näst största bostad, och den ger både "
    "riktiga sovrum och flera flexibla rum.",
    "Övervåningen under snedtak med takfönster ger vindsvåningskänslan ni sökt, med hiss i huset.",
    "Bostaden är genomrenoverad och behöver ingenting: Ballingslöv-kök med köksö, två badrum med "
    "golvvärme, tvättmöjligheter i bostaden och inredd klädkammare.",
    "Föreningen äger marken (friköpt) och är äkta.",
    "Gemensamt gym, relaxavdelning med bastu och dubbeldusch, gästövernattning, tvättstuga och "
    "cykelrum ingår i avgiften – ovanligt för 21 lägenheter.",
    "Priset per kvadratmeter är en tredjedel till hälften av innerstadens, vilket lämnar den största "
    "marginalen i urvalet mot er ram på 12,0 Mkr.",
  ],
  komparabler=[
    ("Pipers väg 6", "5 rok", "107 kvm", "12 000 000 kr", "112 100 kr/kvm", "2026-06-03"),
    ("Pipers väg 77", "4 rok", "100 kvm", "8 725 000 kr", "87 300 kr/kvm", "2026-04-30"),
    ("Violstigen 3", "4 rok", "161 kvm", "11 050 000 kr", "87 000 kr/kvm", "2025-11-11"),
    ("Pipers väg 165 (2 rok, samma förening)", "2 rok", "43 kvm", "3 550 000 kr",
     "83 300 kr/kvm", "2025-07-15"),
    ("Ripstigen 6", "4 rok", "90 kvm", "7 095 000 kr", "78 800 kr/kvm", "2026-05-11"),
    ("Carl Malmstens väg 20", "4 rok", "89 kvm", "6 900 000 kr", "77 500 kr/kvm", "2026-05-13"),
  ],
  pris_motiv="Inget pris är publicerat, så bedömningen görs helt ur jämförbara försäljningar. "
             "Bergshamras allmänna bestånd om 85–100 kvm har gått på 50 300–87 300 kr/kvm det "
             "senaste året. Brf Brunnsvikens Park ligger i det övre skiktet: en tvåa i samma "
             "förening gick på 83 300 kr/kvm i juli 2025, och stora lägenheter handlas normalt något "
             "lägre per kvadratmeter än små. Pipers väg 6 på 112 100 kr/kvm är den enda noteringen "
             "över 100 000 och gick samtidigt 11,1 % under utgångspriset – vi lutar oss inte mot den. "
             "Rimligt slutpris blir 79 000–88 000 kr/kvm på boarean, alltså 8,8–9,8 Mkr, vilket "
             "motsvarar 71 000–79 000 kr/kvm räknat på hela golvytan om 124 kvm. Takbudet sätts till "
             "10,0 Mkr. <b>Det intervallet är inte längre aktuellt.</b> Bedömningen gjordes under "
             "förutsättningen att avgiften låg kring den härledda nivån, med den uttryckliga "
             "reservationen att en väsentligt högre avgift drar hela intervallet nedåt. Den "
             "publicerade avgiften är 6 721 kr mot antagna 5 100, alltså 1 621 kr i månaden mer – "
             "kapitaliserat omkring 390 tkr. Intervallet räknas om i modellen.",
  renovering="Ingen renovering alls behövs. Bostaden är genomrenoverad 2017–2018 med påkostade "
             "materialval, två badrum med golvvärme och ett kök som inte behöver röras. Den enda "
             "post vi ser framför oss ligger hos föreningen och inte hos er: tvåglasfönstren och "
             "energiklass E pekar mot ett fönsterprojekt som ännu inte är planerat.",
 ),

 dict(
  slug="disponentgatan6",
  namn="Disponentgatan 6",
  omrade="Lilla Essingen, Stockholm",
  rubrik="3 rok, 86 kvm, vindsvåning 6 av 6",
  maklare="Erik Olsson Fastighetsförmedling",
  url_booli="https://www.booli.se/bostad/588513",
  url_byra="https://www.erikolsson.se/homes/Lagenhet-3rum-Disponentgatan-6-Lilla-Essingen-"
           "Stockholm-kommun-6011186",
  utgangspris=None, boarea=86, biarea=0, rum="3", avgift=5613, drift=583,
  vaning="6 av 6", hiss="Ja", balkong="Ja, balkong i soligt läge mot Mälaren",
  byggar="1932 (total ombyggnad 1986)",
  energi="D – 116 kWh/kvm/år (deklaration 2019-10-24, giltig till 2029-10-24)",
  forening="Brf Montebello 1", orgnr="769606-4539",
  mark="Äganderätt – friköpt mark (fastigheten Montebello 1)", mark_ok=True,
  storlek_forening="27 bostadslägenheter (26 bostadsrätter, 1 hyresrätt om 62 kvm) + 1 lokal om "
                   "332 kvm uthyrd till ICA-handlare. Bostadsrättsyta 1 911 kvm, lokalyta 332 kvm, "
                   "taxerad total yta 2 389 kvm. Lägenhetsfördelning: 20 tvåor, 6 treor, 1 fyra. "
                   "Föreningen bildad 2000, förvärvade fastigheten 2006.",
  ar_ar="2025",
  nyckeltal=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 710 kr"),
    ("Nettoskuld / kvm bostadsrättsyta", "3 794 kr"),
    ("Soliditet (K2, ingen uppskrivning)", "83,7 %"),
    ("Sparande / kvm totalyta", "626 kr"),
    ("Räntekänslighet", "6,1 %"),
    ("Årsavgift / kvm bostadsrättsyta", "767 kr"),
    ("Genomsnittlig skuldränta", "1,72 %"),
    ("Fastighetslån totalt", "9,0 Mkr"),
    ("Årets resultat", "+1 033 687 kr"),
    ("Årsavgifternas andel av intäkter", "52,9 %"),
  ],
  underhall_gjort="Huset genomgick 1986 en total ombyggnad där <b>samtliga V/A-stammar och "
                  "elledningar byttes</b> – stambytet är alltså gjort, för 40 år sedan. "
                  "Fjärrvärmeundercentralen byttes i sin helhet 2014 liksom frånluftsfläkten, och "
                  "belysningen konverteras löpande till LED sedan 2015. Under 2025 renoverades "
                  "hissen med nya nollvoltskontakter på varje våningsplan, källargången ommålades, "
                  "gården vid Icas lastkaj fick ny asfalt och Icas obligatoriska OVK genomfördes. "
                  "I lägenheten är kök och samtliga ytskikt totalrenoverade 2015, badrumsinredningen "
                  "utbytt 2016 och kyl och frys utbytta 2020.",
  underhall_plan="Föreningen upprättade under 2025 en underhållsplan enligt K3 som omfattar 50 år. "
                 "Styrelsen skriver att <b>inga större renoveringar är planerade under 2026</b>. "
                 "Det som faktiskt händer 2026 är administrativt: ny ekonomisk förvaltare från "
                 "1 januari (Fastighetsskötsel AB tillsammans med Nordstaden Stockholm AB) och "
                 "övergång till K3-regelverket. Hela lånestocken om 9,0 Mkr villkorsändras dock i "
                 "januari 2026 och redovisas därför som kortfristig skuld.",
  utsikt="Vindsvåningen ligger högst upp i huset med balkongen mot Mälaren: glittrande vatten, "
         "trädkronor, färgglada takåsar och Essingeledens broar i fonden. Lilla Essingen är i "
         "praktiken en park med hus på – strandpromenaden, badbryggorna och Essingeparken ligger "
         "hundra meter bort, och byråns egna bilder visar pilträd som hänger ut över vattnet vid "
         "bryggan nedanför. Utblicken kombinerar vatten och grönska på ett sätt som i övrigt bara "
         "Heleneborgsgatan 38, Bastugatan 55 och Mjölnarvägen 26 gör i detta urval.",
  ljus="Högst upp i huset, med hiss ända upp. Annonsen beskriver "
       "'stora fönsterpartier i två väderstreck', djupa fönsternischer och en balkong i soligt läge; "
       "köket har två stora fönsterpartier, båda sovrummen stora fönsterpartier, och badrummet "
       "dagsljus genom ett generöst takfönster – i praktiken ljus i varje rum utom hallen. "
       "Kombinationen översta våningen, två väderstreck och fri sikt över vatten åt minst ett håll "
       "är det som gör ljuset till urvalets toppskikt. Mäklaren anger också 'tyst läge och skyddad "
       "från insyn', vilket är rimligt när ingenting står högre. Två saker att kontrollera på plats: "
       "exakt vilka två väderstreck det rör sig om, och hur mycket av ytan som ligger under snedtak. "
       "Notera också att energideklarationen anger sju våningsplan ovan mark medan annonsen anger "
       "våning 6 av 6 – be om besked om vad som ligger ovanför bostaden.",
  ljus_betyg="Utmärkt",
  ljus_kort="Översta våningen, fönster åt två väderstreck, balkong mot vattnet, takfönster i badrum",
  skick="Smakfullt renoverad och inflyttningsklar. Köket och samtliga ytskikt gjordes om 2015: "
        "vita luckor, liggande kakel, bänkskiva i marmor, köksö med plats för tre barstolar, "
        "vinkyl och integrerad diskmaskin, kyl och frys. Badrummet har grönt klinkergolv med "
        "golvvärme, dusch med glasvägg, tvättmaskin med arbetsbänk och dagsljus genom takfönster; "
        "inredningen byttes 2016. Ekparkett i vardagsrum och båda sovrummen, platsbyggda garderober "
        "med skjutdörrar, källarförråd. Öppen planlösning mellan kök och vardagsrum. Bostaden är en "
        "av bara sex treor i föreningen – de övriga tjugo lägenheterna är tvåor. Notera att "
        "annonsen ännu bara innehåller balkong-, fasad- och områdesbilder – ingen enda interiörbild "
        "är publicerad, så skicket är beskrivet av mäklaren och inte visat.",
  risker=[
    ("Hela lånestocken villkorsändras i januari 2026", "Hög", "De två Swedbanklånen – 5,0 Mkr bundet till "
     "2026-01-23 till <b>1,130 %</b> och 4,0 Mkr bundet till 2026-01-28 till 2,458 % – ger en "
     "snittränta på 1,72 %, urvalets lägsta med bred marginal. Den räntan är på väg bort: hela "
     "skulden redovisas som kortfristig och förvaltningsberättelsen anger att januarilånet "
     "villkorsändras till tre månaders räntebindning. Går snitträntan till 3,25 % ökar "
     "räntekostnaden med cirka 138 tkr per år. Det är den enskilt viktigaste siffran att fråga om, "
     "men proportionerna är beskedliga: räntekänsligheten är 6,1 % per procentenhet, och 2025 års "
     "överskott på 1,03 Mkr täcker höjningen mer än sju gånger om utan att avgiften behöver röras."),
    ("Hög avgift – men nu förklarad", "Medel", "767 kr/kvm och år är urvalets fjärde högsta avgift. "
     "Årsredovisningen visar varför, och förklaringen är gynnsam snarare än oroande: föreningen "
     "tar medvetet in mer än den behöver och använder överskottet till att amortera 1,0 Mkr per år "
     "(både 2024 och 2025) och till ett sparande på 626 kr/kvm – urvalets högsta. Skulden har fallit "
     "från 6 490 till 4 710 kr/kvm bostadsrättsyta i fyra steg sedan 2022. Ni betalar alltså inte "
     "för höga kostnader utan för snabb skuldnedbetalning. Det är ändå en verklig månadskostnad ni "
     "inte kan förhandla bort, och 2 950 kr/mån mer än Folkungagatan 118 tar ut för 73 kvm."),
    ("Stambytet är gjort 1986 – och därmed 40 år gammalt", "Medel", "Total ombyggnad 1986 med byte av "
     "samtliga V/A-stammar och elledningar. Det tar bort den stora osäkerheten, men flyttar den "
     "framåt snarare än bort: stammar håller normalt 50–60 år, så nästa byte ligger inom "
     "10–20 år och finns rimligen i den 50-årsplan föreningen upprättade 2025. Begär planen och "
     "läs vad den säger om stammar, fasad, tak och fönster. Förutsättningarna är goda – 12,75 Mkr "
     "outnyttjat pantutrymme, 4,32 Mkr i yttre fond och ett taxeringsvärde på 95,4 Mkr mot 57,5 Mkr "
     "bokfört – men arbetet ska bäras av 26 bostadsrätter."),
    ("Lokalberoendet är verkligt men måttligt", "Medel", "Årsavgifterna står för 52,9 % av "
     "rörelseintäkterna 2025; rensat för en engångspost om 230 tkr i återbetald moms är andelen "
     "57,7 %. ICA-lokalen om 332 kvm drar in 887 598 kr, vilket motsvarar 2 673 kr/kvm och år – "
     "en marknadsmässig nivå, inte ett gammalt underprissatt kontrakt. Skulle hyran falla helt bort "
     "krävs teoretiskt en avgiftshöjning på cirka 60 %. Kontrollera kontraktets löptid, "
     "indexklausul och uppsägningsvillkor. Butiksentrén ligger i husets hörn, med varutransporter "
     "tidiga mornar och kyl- och ventilationsaggregat på gården – lägenheten ligger fem trappor "
     "upp, vilket dämpar det mesta, men lyssna vid visning."),
    ("Radonhalten är inte mätt", "Medel", "Energideklarationen anger uttryckligen att radonmätning inte är "
     "utförd. I ett hus från 1932 med ett uppvärmt källarplan är det en rimlig sak att begära före "
     "bud, särskilt eftersom bostaden ligger högst upp och därmed sannolikt är den minst utsatta – "
     "men uppgiften saknas helt."),
    ("Energiklass D, men inget projekt i sikte", "Låg", "116 kWh/kvm och år i primärenergital mot ett "
     "nybyggnadskrav på 89 – men också mot ett referensvärde för liknande byggnader på 168, "
     "alltså klart bättre än jämförbart bestånd. Deklarationen löper till 2029-10-24, "
     "ventilationen är FTX och F med godkänd OVK utan anmärkning, och undercentralen är från 2014. "
     "Energiexperten föreslår en enda åtgärd: perlatorer och snålspolande duschmunstycken, "
     "13 008 kWh/år till 0,3 kr per sparad kWh. Vare sig fönsterbyte eller tilläggsisolering finns "
     "på listan. Det är ovanligt lite att göra i ett hus från 1932."),
    ("Objektet är ännu inte till salu", "Låg", "Annonsen ligger som 'snart till salu' sedan 2026-09-04, "
     "utan utgångspris (mäklarens värdering är inte publicerad), utan visningstider och utan en "
     "enda interiörbild. Prisbedömningen vilar därför på jämförbara försäljningar och på mäklarens "
     "ordval, inte på ett pris eller på bilder av bostaden."),
  ],
  styrkor=[
    "Föreningen äger marken – friköpt, bekräftat i årsredovisningen.",
    "Vindsvåning högst upp (6 av 6) med hiss ända upp, fönster åt två väderstreck och en balkong "
    "i soligt läge rakt ut mot Mälaren.",
    "Utblicken förenar vatten och grönska: glittrande vatten, trädkronor och takåsar, med "
    "strandpromenad, badbryggor och Essingeparken hundra meter bort.",
    "<b>Urvalets högsta sparande: 626 kr/kvm</b>, stigande fyra år i rad (426, 496, 527, 626) – "
    "och ett resultat på +1,03 Mkr på en omsättning om 2,77 Mkr.",
    "Föreningen amorterar 1,0 Mkr per år av egen kraft. Skulden har fallit från 6 490 till "
    "4 710 kr/kvm bostadsrättsyta sedan 2022, och nettoskulden är 3 794 kr/kvm.",
    "Soliditet 83,7 % utan uppskrivningsfond: redovisningen är K2 till anskaffningsvärde, och "
    "taxeringsvärdet på 95,4 Mkr står mot 57,5 Mkr bokfört. Ren revisionsberättelse.",
    "Stambytet är utfört – samtliga V/A-stammar och elledningar byttes vid ombyggnaden 1986.",
    "Styrelsen anger att inga större renoveringar är planerade under 2026, och en underhållsplan "
    "på 50 år upprättades 2025.",
    "Inflyttningsklar: kök och ytskikt 2015, badrumsinredning 2016, ekparkett, golvvärme och "
    "dagsljus i badrummet. Ingen renovering krävs.",
    "Riktiga tre rum med två stora sovrum, och en av bara sex treor i föreningen.",
    "Vårt prisintervall lämnar cirka 1,8 Mkr av er ram outnyttjad.",
  ],
  komparabler=[
    ("Luxgatan 11", "3 rok", "81 kvm", "9 625 000 kr", "118 800 kr/kvm", "2026-06-12"),
    ("Primusgatan 20", "4 rok", "97 kvm", "10 495 000 kr", "108 200 kr/kvm", "2026-06-10"),
    ("Primusgatan 108", "3 rok", "96 kvm", "12 035 000 kr", "125 400 kr/kvm", "2026-04-16"),
    ("Luxgatan 11", "3 rok", "73 kvm", "7 650 000 kr", "104 800 kr/kvm", "2026-04-28"),
    ("Disponentgatan 6 (samma hus)", "3 rok", "72 kvm", "6 600 000 kr", "91 700 kr/kvm", "2026-03-22"),
    ("Disponentgatan 6 (samma hus)", "3 rok", "81 kvm", "8 200 000 kr", "101 200 kr/kvm", "2025-12-03"),
  ],
  pris_motiv="Inget utgångspris är publicerat, så bedömningen görs helt ur slutpriser. Lilla "
             "Essingen har under de senaste sex månaderna handlat treor och fyror om 70–110 kvm på "
             "72 000–125 400 kr/kvm med medianen kring 95 000 – alltså cirka 15 % under "
             "Kungsholmens stadsdelssnitt på 112 116 kr/kvm. Två av noteringarna kommer från samma "
             "hus: 72 kvm på 91 700 kr/kvm i mars 2026 och 81 kvm på 101 200 kr/kvm i december "
             "2025. Den här bostaden ska ligga tydligt över båda: den är husets översta våning, den "
             "har balkongen och utsikten som mäklaren kallar öns bästa, fönster åt två väderstreck "
             "och ett kök och badrum som är gjorda. Öns toppnoteringar – Luxgatan 11 på 118 800 och "
             "Primusgatan 108 på 125 400 kr/kvm – visar var taket ligger, men båda gäller "
             "lägenheter i modernare hus. <b>Intervallet är höjt sedan föregående körning.</b> Då "
             "drogs det ned av tre saker: en ogranskad förening, ett oredovisat stambyte och en "
             "avgift som inte gick att förklara. Årsredovisningen för 2025 löser alla tre. "
             "Stambytet är gjort 1986, föreningen har urvalets högsta sparande och en soliditet på "
             "83,7 % utan uppskrivning, och den höga avgiften visar sig finansiera 1,0 Mkr i årlig "
             "amortering. Kvar som prisdämpare står avgiften i sig – 2 950 kr/mån mer än "
             "Folkungagatan 118 tar för 73 kvm – och ränteomsättningen i januari 2026. Rimligt "
             "slutpris blir 108 100–118 600 kr/kvm, alltså 9,3–10,2 Mkr, med takbud 10,5 Mkr.",
  renovering="Ingen kritisk och ingen omedelbar renovering. Köket och ytskikten är från 2015 och "
             "badrumsinredningen från 2016 – båda har alltså ett drygt decennium kvar innan de "
             "ens är aktuella. För ett händigt par finns här ingen uppenbar uppsida att renovera "
             "fram; det är i stället ett objekt där ni betalar för att slippa. Den enda posten vi "
             "ser är föreningens och ligger 10–20 år bort: stammarna från 1986.",
 ),
]
