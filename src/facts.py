# -*- coding: utf-8 -*-
"""The fact base, one entry per object. All amounts in SEK.

Updated when listing data changes -- see the fingerprints in build_report.py.

ALL is everything we have ever analysed; ACTIVE is what still stands in the
saved list on Booli. Task.md says a property that falls out of the list should
no longer appear in the report and no longer be re-analysed, but that its
evidence is to be kept, and those are not the same thing: the departed objects
are by now final prices in precisely the neighbourhoods we compare against, and
the sold ones among them are the only verdict we have on how well the model
hits. Delete them and the backtest would shrink every time the list changes.

Departed objects carry active=False and left_list_on=<the day they vanished>;
objects that arrived with a list update carry added_on=<date>. Both fields sit
here and not in the cache: the cache answers whether an object has been seen
before by this code, which goes wrong as soon as it runs twice -- after the
first build everything is "oförändrat", and the report would claim that zero
objects had arrived.

Everything below that a reader sees -- names, risk wording, strengths, price
reasoning, association prose -- is Swedish, because it is printed verbatim.
The keys and the commentary are English.

New production sold at a fixed price carries fast_pris=True, and asking_price
is then that fixed price: everything the buyer pays the association, which is
the insats plus the upplåtelseavgift where the price list splits the two.
fast_pris keeps it out of J's asking-price reading (common/asking.py) and
turns the maximum bid into a test of the price against the justified value.
fee is the base monthly fee in the price list, without the TV, electricity
and hot water some developers bill on top: that is what the comparables' fees
on Booli are. Before the association has accounts, its figures come from the
kostnadskalkyl (kalla="kostnadskalkyl") or the economic plan, and the loans
behind them are usually not placed yet -- FORENINGSRISK says so with
lan_ej_placerade, see forening._betygsmatt().
"""

ALL = [
 dict(
  slug="folkungagatan118", active=False, left_list_on="2026-09-17",
  name="Folkungagatan 118",
  district="Södermalm, Stockholm",
  heading="3 rok, 73 kvm, våning 5 av 5",
  agent="Widerlöv & Co",
  url_booli="https://www.booli.se/bostad/149202",
  url_agency="https://widerlov.se/bostader/folkungagatan-118",
  asking_price=8450000, living_area=73, secondary_area=0, rooms="3", fee=2662, running_costs=989,
  floor="5 av 5", lift="Ja", balcony="Ja + bokningsbar takterrass", build_year="1937 (värdeår 1953)",
  energy="F – 172 kWh/kvm/år",
  association="Brf Beckbrännaren Mindre 27", org_number="716417-8886",
  land="Äganderätt", owns_land=True,
  association_size="32 bostadsrätter (1 777 kvm) + 4 lokaler (353 kvm), totalyta 2 130 kvm",
  accounts_year="2025",
  forening=dict(sparande_kvm=-252, skuld_kvm=1294, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 294 kr"),
    ("Soliditet", "79 %"),
    ("Sparande / kvm totalyta", "-252 kr (fönsterrenovering)"),
    ("Räntekänslighet", "2,95 %"),
    ("Årsavgift / kvm bostadsrättsyta", "439 kr"),
    ("Genomsnittlig skuldränta", "3,13 %"),
    ("Fastighetslån totalt", "3,8 Mkr"),
    ("Årsavgifternas andel av intäkter", "44,0 %"),
  ],
  maintenance_done="Stambyte 2002–2012, takterrass 2018, tvättstuga 2022, gård 2024, "
                  "fjärrvärmecentral 2024, fönsterrenovering 2025, ventilationsarbeten 2025.",
  maintenance_plan="Fasadrenovering (mäklaren anger 2026, underhållsplanen 2029). Underhållsplan 2021–2071, "
                 "uppdaterad 2025. Inga avgiftshöjningar planerade.",
  view="Utsikt över takåsar och lummig grönska; trädkantad gata mot Vita bergen/Barnängen.",
  light="Översta våningen (5 av 5) i hörnet Folkungagatan/Borgmästargatan i ett funkishus från 1937 med, som annonsen uttrycker det, 'högt i tak, raka linjer och generösa fönsterpartier'. Stora spröjsade fönster med stenbänkar, fri sikt över takåsarna och inget hus som skymmer. Balkong samt "
        "föreningens takterrass i soligt söderläge. Hörnläget innebär fönster åt mer än ett väderstreck – kontrollera vid visning exakt vilka, och hur solen vandrar över dagen.",
  light_rating="Mycket god",
  light_short="Översta våningen, hörnläge, stora spröjsade fönsterpartier",
  condition="Renoverat badrum med golvvärme och tvättmaskin, fungerande öppen spis, fiskbensparkett i ek, "
        "höga fönster med stenkarmar. Köket är originalklassiskt och tål en uppgradering.",
  risks=[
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
  strengths=[
    "Föreningen äger marken och har mycket låg belåning (1 294 kr/kvm) samt hög soliditet (79 %).",
    "Extremt låg avgift: 2 662 kr/mån för 73 kvm (438 kr/kvm/år) inklusive värme, vatten och bredband.",
    "Riktiga tre rum – sovrum, arbetsrum och sällskapsyta utan att något behöver byggas om.",
    "Högt, fritt ljusinsläpp: översta våningen i hörnläge med generösa, spröjsade fönsterpartier.",
    "Grönaste utblicken av Södermalmsobjekten: trädkronor och takåsar, nära Vitabergsparken och Nytorget.",
    "Stambyte gjort 2002–2012, fönster 2025, fjärrvärme 2024 – de dyra posterna är avklarade.",
  ],
  comparables=[
    ("Beckbrännarbacken 7", "3 rok", "82 kvm", "9 600 000 kr", "117 100 kr/kvm", "2026-08-27"),
    ("Gotlandsgatan 67", "3 rok", "74 kvm", "8 600 000 kr", "116 200 kr/kvm", "2026-08-27"),
    ("Tegelviksgatan 18", "3 rok", "80 kvm", "8 500 000 kr", "106 300 kr/kvm", "2026-08-28"),
    ("Katarina Bangata 49", "3 rok", "72 kvm", "9 800 000 kr", "136 100 kr/kvm", "2026-08-23"),
    ("Södermannagatan 52", "3 rok", "70 kvm", "9 500 000 kr", "135 700 kr/kvm", "2026-08-26"),
    ("Hallandsgatan 32", "3 rok", "75 kvm", "10 750 000 kr", "143 300 kr/kvm", "2026-08-28"),
  ],
  price_reason="Utgångspriset (115 800 kr/kvm) ligger under områdets nivå och är satt som lockpris – "
             "budgivningen var redan igång efter åtta dagar. Jämförbara treor 70–82 kvm på östra Södermalm "
             "har gått på 106 000–143 000 kr/kvm de senaste veckorna, med tyngdpunkt kring 116 000–136 000. "
             "Kombinationen översta våningen med hiss, balkong, fungerande öppen spis, mycket låg avgift och "
             "en finansiellt stark förening motiverar den övre halvan av intervallet; energiklass F och "
             "gatuläget drar ned.",
  renovation="Ingen kritisk renovering. Badrummet är renoverat. Köket är funktionellt men omodernt – "
             "en köksrenovering i egen regi kostar 250–400 tkr och är ren uppsida, inte ett måste.",
 ),

 dict(
  slug="mjolnarvagen26",
  name="Mjölnarvägen 26",
  district="Kvarnholmen, Nacka",
  heading="3 rok, 80 + 35 kvm, vindsvåning med tornrum",
  agent="Nestor Fastighetsmäkleri",
  url_booli="https://www.booli.se/bostad/583143",
  url_agency="https://nestorfastighetsmakleri.se/objekt/nestor-fastighetsmakleri-mjolnarvagen-26-"
           "vindsvaning-med-tornrum-och-utsikt-over-djurgarden/",
  asking_price=9995000, living_area=80, secondary_area=35, rooms="3", fee=4679, running_costs=1679,
  floor="4 av 4", lift="Ja", balcony="Söderterrass", build_year="1913 (totalrenoverat 2012)",
  energy="Ej redovisad i annonsen",
  association="Brf Saltsjöns Hamnkontor", org_number="769623-7598",
  land="Äganderätt (fastigheten Sicklaön 38:7, byggnad och mark)", owns_land=True,
  association_size="<b>7 bostadsrätter</b> (667 kvm lägenhetsyta) + 1 lokal (Glasscafé SNÖ, 50 kvm, "
                   "avtal tills vidare). Total markyta 829 kvm enligt taxeringsbeskedet. Sju "
                   "medlemmar, och <b>ingen enda överlåtelse under 2025</b>. Föreningen "
                   "registrerad 2012-02-24 och delägare i Stora Kvarnens samfällighetsförening, "
                   "som äger och förvaltar garaget; utdelningen därifrån var 87 tkr 2025. Ett "
                   "servitut reglerar ytan mellan fastigheten och grannfastigheten Silo III.",
  accounts_year="2025",
  forening=dict(skuld_kvm=7856, namnare="bostadsrattsyta", kalla="arsredovisning",
                anm="beraknad av oss pa 667 kvm lagenhetsyta"),
  key_figures=[
    ("Fastighetslån totalt", "5 239 960 kr – oförändrat, ingen amortering 2024 eller 2025"),
    ("Skuld / kvm lägenhetsyta", "7 856 kr (beräknat av oss på 667 kvm)"),
    ("Soliditet", "89 % (oförändrad fyra år i rad)"),
    ("Årets resultat", "−26 663 kr (2024: −58 286 kr, 2023: −230 038 kr)"),
    ("Resultat före avskrivningar", "+96 500 kr – förlusten är bokföringsmässig"),
    ("Genomsnittlig skuldränta", "3,38 % (2024: 4,94 %)"),
    ("Räntekänslighet (beräknad)", "11,1 % per procentenhet"),
    ("Årsavgift / kvm lägenhetsyta", "711 kr (473 964 kr på 667 kvm)"),
    ("Hyresintäkternas andel", "26 % (165 388 kr av 639 352 kr)"),
    ("Utdelning från samfälligheten", "87 290 kr (2024: 69 369 kr)"),
  ],
  maintenance_done="Huset uppfört 1912–1913 som kontor och laboratorium; genomgick 2012 en omfattande "
                  "renovering till befintligt skick. Lägenheten renoverad 2012 (Kvänum-kök, marmor, "
                  "integrerad Miele, inbyggda högtalare).",
  maintenance_plan="Styrelsen skriver i årsredovisningen för 2025: 'Eftersom byggnaden är relativt "
                 "nyrenoverad planeras inget större underhåll under de närmaste tre åren.' "
                 "Skrivningen är alltså aktuell och inte ett år gammal – men den avser en byggnad "
                 "från 1912–13 som renoverades 2012, det vill säga för fjorton år sedan, och den "
                 "har stått med samma innebörd i flera årsredovisningar i rad. Avsättningen till "
                 "yttre fond är 0,1 % av taxeringsvärdet om året, vilket är en mycket låg nivå.",
  view="Fri utsikt över Saltsjön och Djurgården – vatten och grönska i samma blickfång. Den bästa "
         "utblicken i hela urvalet.",
  light="Vindsvåning högst upp (4 av 4) i frontläge mot vattnet. Annonsen beskriver 'tilltagen takhöjd och ljusinsläpp genom tre fönster i fil med fri utsikt över Saltsjön och Djurgården'. "
        "Därtill tornrummet med fönster åt flera håll och en solig terrass i söderläge. Ingenting skymmer vare sig sikt eller ljus. Baksidan av samma sak: stora glasytor i söder under ett vindstak, utan redovisad solavskärmning, kan ge besvärande sommarvärme.",
  light_rating="Utmärkt",
  light_short="Vindsvåning i frontläge, tre fönster i fil, söderterrass",
  condition="Genomgående hög standard från renoveringen 2012: Kvänum-kök med bänkskivor i albansk marmor, "
        "integrerade Miele-vitvaror, fiskbensparkett, glasat duschrum, inbyggda högtalare. "
        "<b>Arean är mätt och intygad</b>: mätbeviset från 2022-04-01, hämtat ur mäklarens "
        "dokumentvalv, anger boarea 80 kvm och golvyta 115 kvm enligt SS 21054:2020. "
        "Skillnaden är ytan under snedtak, och ett loft om 7 kvm är inte mätvärt eftersom "
        "rumshöjden understiger 1,90 m.",
  risks=[
    ("Mätbeviset namnger en annan förening än årsredovisningen", "Låg", "Mätbeviset från 2022 "
     "avser \"Lägenhet nr. 1401 i Brf Hamninloppet\" på Mjölnarvägen 26, 4 tr, medan "
     "årsredovisningen och Boolis föreningskoppling säger Brf Saltsjöns Hamnkontor "
     "(769623-7598). Adress, våningsplan och area stämmer, så sannolikt är det ett skrivfel "
     "hos mätföretaget eller ett äldre föreningsnamn – men det är en uppgift som ska stämma i "
     "ett köpeavtal. Be mäklaren bekräfta vilken förening andelen tillhör."),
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
  strengths=[
    "Överlägset bäst utsikt: Saltsjön och Djurgården, söderterrass, tornrum.",
    "Föreningen äger marken och har hög soliditet (89 %).",
    "115 kvm golvyta totalt – ovanligt rymligt för priset per kvadratmeter räknat på hela ytan.",
    "Hög och tidlös inredningsstandard från 2012, inget renoveringsbehov på kort sikt.",
    "Kvarnholmen är lugnt: låg trafik, vatten, klippor och promenadstråk direkt utanför porten.",
    "Tre fönster i fil mot vattnet, tornrum och söderterrass – ljusinsläpp i urvalets toppskikt.",
  ],
  comparables=[
    ("Mjölnarvägen 34", "3 rok", "88 kvm", "8 050 000 kr", "91 500 kr/kvm", "2026-08-17"),
    ("Mjölnarvägen 22", "3 rok", "84,5 kvm", "7 300 000 kr", "86 400 kr/kvm", "2026-08-10"),
    ("Mjölnarvägen 18", "3 rok", "83,5 kvm", "7 100 000 kr", "85 000 kr/kvm", "2026-08-11"),
    ("Siloplatsen 10 (vån 11)", "4 rok", "106 kvm", "11 450 000 kr", "108 000 kr/kvm", "2026-08-25"),
    ("Siloplatsen 2 (vån 6)", "4 rok", "104 kvm", "9 825 000 kr", "94 500 kr/kvm", "2026-08-27"),
    ("Tre Kronors väg 35", "4 rok", "92 kvm", "8 750 000 kr", "95 100 kr/kvm", "2026-08-24"),
  ],
  price_reason="Detta är det objekt där utgångspriset avviker mest från marknaden. 124 900 kr/kvm på boarean "
             "ska jämföras med ett Kvarnholmen där högsta noterade nivå de senaste sex månaderna är "
             "108 000 kr/kvm (Siloplatsen 10, nyproduktion på våning 11) och där grannhusen på Mjölnarvägen "
             "handlas på 85 000–92 000 kr/kvm. Räknat på hela golvytan om 115 kvm blir utgångspriset "
             "86 900 kr/kvm, vilket är i linje med områdets bättre objekt – men biarea betalas normalt inte "
             "fullt ut. Lägenheten är unik (tornrum, terrass, sjöutsikt) och förtjänar ett tydligt påslag, "
             "men den lilla föreningens svaga likviditet och höga belåning drar åt andra hållet.",
  renovation="Ingen kritisk renovering. Kontrollera dock terrassens tätskikt och takanslutningar före bud – "
             "det är den enskilt dyraste posten om något är fel (150–400 tkr).",
 ),

 dict(
  slug="atlasgatan11", active=False, left_list_on="2026-09-17",
  name="Atlasgatan 11",
  district="Vasastan (Atlas), Stockholm",
  heading="2,5 rok, 72 kvm, våning 2 av 5",
  agent="Fastighetsbyrån",
  url_booli="https://www.booli.se/annons/6234000",
  url_agency="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/"
           "objekt/?objektID=3494999",
  asking_price=8995000, living_area=72, secondary_area=0, rooms="2,5", fee=3773, running_costs=None,
  floor="2 av 5", lift="Ja", balcony="Ja, söderläge mot gård", build_year="1928 (värdeår 1930)",
  energy="149 kWh/kvm/år (deklaration 2020)",
  association="Brf Tendern 8", org_number="716408-9414",
  land="Äganderätt", owns_land=True,
  association_size="19 bostadsrätter (1 046 kvm) + 1 lokal (28 kvm, kontor), totalyta 1 074 kvm",
  accounts_year="2025",
  forening=dict(sparande_kvm=92, skuld_kvm=1601, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 601 kr"),
    ("Soliditet", "62 %"),
    ("Sparande / kvm totalyta", "92 kr"),
    ("Räntekänslighet", "2,48 %"),
    ("Årsavgift / kvm bostadsrättsyta", "647 kr"),
    ("Genomsnittlig skuldränta", "2,92 %"),
    ("Fastighetslån totalt", "1 675 000 kr"),
    ("Årsavgifternas andel av intäkter", "91,2 %"),
  ],
  maintenance_done="Fjärrvärme 1989 och ny anläggning 2018, stambyte och nya eldragningar 1994, "
                  "balkonger mot gård 2006, hissrenovering 2015, fiber 2015, fönster mot gård 2017, "
                  "säkerhetsdörrar 2022, OVK 2022, spaltventiler 2023, taksäkerhet 2025, "
                  "entrédörr 2026, stamspolning april/maj 2026.",
  maintenance_plan="Underhållsplan upprättad 2024, löper till 2073. Planen anger stamspolning 2026, "
                 "'inget större arbete planerat' 2027, OVK 2028, energideklaration 2029, målning takplåt "
                 "2030. Styrelsen bekräftar i augusti 2026 att inga större renoveringar planeras och att "
                 "inga avgiftsjusteringar är beslutade.",
  view="Balkong i söderläge mot grönskande innergård med nyplanterade träd och buskar. Gatusidan mot "
         "Atlasgatan är lugn. Vasaparken och Rörstrandsgatan inom några minuters promenad.",
  light="Urvalets svagaste ljusläge. Våning 2 av 5 i en sluten kvartersstruktur, med fönster mot Atlasgatan och mot innergården och balkongen i söderläge mot gården. Mäklaren talar om 'ett fint ljusflöde mellan rummen' i den genomgående planlösningen – men det handlar om sikt genom "
        "lägenheten, inte om direkt solinstrålning. Två trappor upp i en gård omgiven av fyra- till femvåningshus når solen in bara under en del av dagen. Detta är objektets tydligaste avvikelse från ert ljuskrav, och den går inte att bedöma på bild: gå på visning mitt på dagen och en gång till på eftermiddagen.",
  light_rating="Måttlig",
  light_short="Våning 2 av 5 mot sluten gård – begränsad solinstrålning",
  condition="Genomgående välskött genomgångslägenhet med modernt kök, badrum med tvättmaskin och fungerande "
        "öppen spis. Planlösningen tillåter ombyggnad till tre rum.",
  risks=[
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
  strengths=[
    "Finansiellt starkaste föreningen i urvalet: 1 675 000 kr i totala lån, 62 % soliditet, positivt "
    "resultat 2025 och amortering enligt plan (85 tkr/år).",
    "Låg räntekänslighet (2,48 %) – en procentenhets ränteuppgång kräver bara 2,5 % avgiftshöjning.",
    "Årsavgifterna utgör 91,2 % av intäkterna: nästan ingen exponering mot lokalhyresmarknaden.",
    "Föreningen äger marken.",
    "Tydlig uppsida: 2,5 rum kan bli 3 rum, vilket lyfter både brukbarhet och värde.",
    "Atlasområdet är ett av Stockholms mest efterfrågade kvarter med utmärkt skolutbud (Vasa Real, "
    "Matteusskolan) och närhet till Vasaparken.",
  ],
  comparables=[
    ("Väringgatan 27", "2 rok", "71 kvm", "8 655 000 kr", "121 900 kr/kvm", "2026-08-26"),
    ("Torsgatan 42B", "2 rok", "70,5 kvm", "9 200 000 kr", "130 500 kr/kvm", "2026-08-23"),
    ("Sveavägen 122", "2 rok", "72 kvm", "9 100 000 kr", "126 400 kr/kvm", "2026-08-26"),
    ("Bråvallagatan 10", "3 rok", "69 kvm", "9 800 000 kr", "142 000 kr/kvm", "2026-08-25"),
    ("Rådmansgatan 76C", "3 rok", "67 kvm", "9 200 000 kr", "137 300 kr/kvm", "2026-08-31"),
    ("Kungstensgatan 35", "3 rok", "72 kvm", "12 750 000 kr", "177 100 kr/kvm", "2026-08-21"),
  ],
  price_reason="Vasastan ligger på 133 779 kr/kvm i genomsnitt (tre månader t.o.m. augusti 2026, "
             "+10,3 % på tolv månader). Jämförbara 67–72 kvm i Vasastan har gått på 121 900–142 000 kr/kvm, "
             "med toppnoteringar upp mot 177 000 för prime-adresser. Utgångspriset 124 900 kr/kvm ligger "
             "under snittet. Den låga våningen drar ned; den exceptionellt starka föreningen, den låga "
             "räntekänsligheten, söderbalkongen och möjligheten att göra tre rum drar upp.",
  renovation="Ingen kritisk renovering. Ombyggnad till tre rum: 150–300 tkr beroende på om ventilation och "
             "el behöver dras om. Räkna den som frivillig uppsida, inte som ett måste.",
 ),

 dict(
  slug="robertalmstromsgatan10", active=False, left_list_on="2026-09-17",
  name="Robert Almströmsgatan 10",
  district="Vasastan (Birkastan), Stockholm",
  heading="3 rok, 54 + 18 kvm, vindsvåning 6 av 6",
  agent="Notar",
  url_booli="https://www.booli.se/bostad/4206738",
  url_agency="https://www.notar.se/kopa-bostad/objekt/OBJ5P7XWKP2X298WJX5BV",
  asking_price=8995000, living_area=54, secondary_area=18, rooms="3", fee=2249, running_costs=1250,
  floor="6 av 6 (hiss ända upp)", lift="Ja", balcony="Sydvästterrass med elmarkis och vindsensor",
  build_year="1929 (vindsvåning nyproducerad av Innovation Design)",
  energy="E – 152 kWh/kvm/år (deklaration 2019-10-16)",
  association="Brf Stengodset 20", org_number="769609-9451",
  land="Äganderätt (föreningen svarar 'Ja' på om den äger marken)", owns_land=True,
  association_size="37 bostadsrätter + 1 lokal med hyresrätt. Äkta förening, registrerad 2003, "
                   "förvärvade fastigheten 2003.",
  accounts_year="2025",
  forening=dict(skuld_kvm=None, namnare=None, andel_skuld_kr=107097, matt="netto",
                kalla="arsredovisning",
                anm="arsredovisningen anger bostadens indirekta nettoskuld och ingen "
                    "bruttoskuld per kvm"),
  key_figures=[
    ("Bostadsrättens indirekta nettoskuld", "107 097 kr"),
    ("Andelstal (avgifter)", "2,26341 %"),
    ("Beräknad nettoskuld i föreningen", "ca 4,7 Mkr"),
    ("Överlåtelseavgift", "2 072 kr (betalas av köparen)"),
    ("Pantsättningsavgift", "888 kr"),
    ("Månadsavgift", "2 249 kr + obligatorisk balkongavgift 493 kr"),
    ("Energiprestanda", "152 kWh/kvm/år, klass E"),
    ("Kommande avgiftsändringar", "Inga planerade (styrelsen 2026-08-31)"),
  ],
  maintenance_done="Stambyte och elstigar 2005, fasadrenovering mot gatan samt takplåt 2006–2007, "
                  "trapphus 2009, ventilationskanaler och don 2012–2013, tvättstuga 2013 och 2015, "
                  "fönsterrenovering 2014, nya källarförråd 2015, cykelparkering 2018, OVK utan "
                  "anmärkning 2023, upprustning av innergård 2024, fönstermålning i söderläge samt "
                  "stamspolning av samtliga stammar och stick 2025.",
  maintenance_plan="Styrelsen uppger 2026-08-31 att föreningen 'i dagsläget inte har någon större renovering "
                 "planerad som kräver annan finansiering än egen kassa' och att inga avgiftsändringar är "
                 "planerade.",
  view="Panoramafönster och takkupor mot takåsar, lokala landmärken och k-märkta fastigheter – helt "
         "befriat från insyn. Takutsikt snarare än grönska; Rödabergsparken, Vasaparken och Karlbergs "
         "slottspark ligger dock inom promenadavstånd.",
  light="Urvalets ljusaste bostad tillsammans med Bastugatan 55. Vindsvåning högst upp (6 av 6), 3,3 m till nock, panoramafönster som enligt annonsen 'skänker omättligt med ljus', och stora fönster i takkupor åt flera håll: ett insynsfritt morgonljus mot Filadelfiakyrkan och Rörstrands "
        "slott, ett annat mot föreningens grönskande innergård. Terrassen ligger i sydväst med sol från tidig morgon till kväll. Att elmarkis med vindsensor redan är installerad säger något om hur mycket sol den får.",
  light_rating="Utmärkt",
  light_short="Panoramafönster, takkupor åt flera håll, sydvästterrass",
  condition="Nyproducerad vindsvåning av Innovation Design. Handtäljd ekparkett med vattenburen golvvärme och "
        "dimbara spotlights i samtliga rum, 3,3 m till nock, änglatrappor, platsbyggt kök med "
        "carraramarmor och mässingsdetaljer, kombiugn, diskmaskin, vinkyl, braskamin, badrum med "
        "fiskbensmönstrad marmor, två sovrum med inbyggda garderober.",
  risks=[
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
  strengths=[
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
  comparables=[
    ("Tomtebogatan 22", "3 rok", "60 kvm", "9 860 000 kr", "164 300 kr/kvm", "2026-08-28"),
    ("Sigtunagatan 19", "3 rok", "56 kvm", "9 650 000 kr", "172 300 kr/kvm", "2026-08-25"),
    ("Norrbackagatan 27A", "2 rok", "38 kvm", "6 200 000 kr", "163 200 kr/kvm", "2026-08-25"),
    ("Rörstrandsgatan 10 (vån 6)", "2 rok", "82+4 kvm", "13 850 000 kr", "168 900 kr/kvm", "2026-08-28"),
    ("Birkagatan 17A", "1 rok", "35 kvm", "5 560 000 kr", "158 900 kr/kvm", "2026-08-25"),
    ("Väringgatan 27", "2 rok", "71 kvm", "8 655 000 kr", "121 900 kr/kvm", "2026-08-26"),
  ],
  price_reason="Birkastan ligger på 145 314 kr/kvm i snitt för de 35 senaste noteringarna, och mindre "
             "lägenheter i toppskick handlas på 155 000–175 000 kr/kvm. Utgångspriset 166 574 kr/kvm på "
             "boarean är därmed marknadsmässigt satt, inte ett lockpris – och räknat på hela golvytan om "
             "72 kvm blir det 124 900 kr/kvm, vilket är billigt för Birkastan. Skicket och den låga "
             "avgiften motiverar en premie; vindskonverteringsrisken och den låga boarean motiverar en "
             "rabatt.",
  renovation="Ingen kritisk renovering – bostaden är nyproducerad. Budgetera i stället 30–50 tkr för en "
             "oberoende överlåtelsebesiktning med fuktkontroll av tak och takfönster.",
 ),

 dict(
  slug="katarinabangata33", active=False, left_list_on="2026-10-08",
  name="Katarina Bangata 33",
  district="Södermalm, Stockholm",
  heading="2 rok, 80 kvm (62 + 18 loft), vindsvåning 5 av 5",
  agent="Erik Olsson Fastighetsförmedling",
  url_booli="https://www.booli.se/annons/6044162",
  url_agency="https://www.erikolsson.se/homes/Lagenhet-2rum-Katarina-Bangata-33-Sodermalm-"
           "Stockholm-kommun-5993019",
  asking_price=None, living_area=80, secondary_area=0, rooms="2", fee=2995, running_costs=680,
  floor="5 av 5", lift="Ja, hela vägen upp", balcony="Privat takterrass", build_year="1914",
  energy="E – 124 kWh/kvm/år (deklaration 2018-04-20)",
  association="Brf Bondetorpet 33", org_number="769604-0281",
  land="TOMTRÄTT – avgäldsperioden började 2018 och löper till 2028", owns_land=False,
  association_size="26 bostadsrätter + 1 lokal. Äkta förening. Gemensam tvättstuga, två innergårdar, "
                   "övernattningslägenhet (300 kr/dygn).",
  accounts_year="2025",
  forening=dict(sparande_kvm=54, skuld_kvm=0, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Fastighetslån", "0 kr – föreningen är helt skuldfri (bekräftat i årsredovisningen)"),
    ("Räntekänslighet", "0 %"),
    ("Soliditet", "hela balansräkningen är eget kapital: 33,7 Mkr"),
    ("Sparande / kvm totalyta", "54 kr (2024: 117 kr, 2023: 179 kr)"),
    ("Årets resultat", "−315,7 tkr (2024: −428,0 tkr)"),
    ("Tomträttsavgäld", "509 300 kr/år – oförändrad sedan infasningen 2019–2023"),
    ("Energikostnad / kvm totalyta", "228 kr (2024: 238 kr)"),
    ("Andelstal (avgifter)", "3,4021 %"),
    ("Månadsavgift", "2 995 kr (449 kr/kvm/år)"),
    ("Avgiftshöjningar", "+10 % från 2025-01-01 och +15 % från 2026-01-01"),
    ("Överlåtelseavgift", "1 480 kr (betalas av köparen)"),
    ("Markupplåtelse", "Tomträtt, avgäldsperiod 2018–2028, uppsägning tidigast 2038"),
    ("Energiprestanda", "124 kWh/kvm/år mot kravets 88, klass E"),
  ],
  maintenance_done="<b>Årsredovisningen för 2025 är läst</b>, och den ger underhållshistoriken år "
                  "för år: stödmur och cykelrum 2019, gårdsrenovering, nytt nyckelsystem, "
                  "gårdslounge och uppgraderat bredband 2020, renovering av föreningslokalen och "
                  "en förstudie om stammarna 2021–2022, nya gatuportar med dörrautomatik och "
                  "hissrenovering 2022, byte av sopkärl 2023, ommålning av tak 2024, och under "
                  "2025 OVK, byte av hisselektronik och styrkort, skyddsplåt på gårdsmuren samt "
                  "värmeoptimering av undercentralen. Efter tunnelborrningen för en kraftledning "
                  "under Södermalm besiktigades huset i augusti 2025 utan att skador "
                  "konstaterades.",
  maintenance_plan="<b>Styrelsen beslutade i september 2025 om en stamrenovering genom relining</b>, "
                 "efter utvärdering av tre anbud. Projektet är i planeringsfas och arbetet "
                 "beräknas starta tredje kvartalet 2026. Kostnaden framgår inte av "
                 "årsredovisningen. Fasadmålning står som ej beslutad. Det mäklaren och "
                 "styrelsen sade i mars 2026 – att inga nya beslut fanns – stämmer alltså inte "
                 "med föreningens egen handling: beslutet om relining var då ett halvår "
                 "gammalt.",
  view="Takterrass med utsikt över Södermalms takåsar och Katarina kyrka. Takutsikt snarare än grönska.",
  light="Vindsvåning 5 av 5 med ljusinsläpp via utgången till takterrassen, takfönster över badkaret och fönster i sovrummet på övre plan. Motbilden är hård: ett av rummen på nedre plan saknar fönster helt, och delar av övre planet ligger under snedtak. En bostad där ett av rummen är utan dagsljus är svår "
        "att förena med ert krav på mycket ljus.",
  light_rating="God",
  light_short="Takfönster och terrassdörr – men ett rum helt utan fönster",
  condition="Exklusivt renoverad vindsvåning: kök med marmorbänkskiva och köksö, två badrum varav ett med "
        "badkar under takfönster, helkaklat badrum på entréplan, master suite på övre plan.",
  risks=[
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
    ("Avgiften har höjts 10 % + 15 % på två år, och en relining är beslutad", "Hög",
     "Årsredovisningen säger två saker som mäklarens uppgifter inte gör. Avgifterna höjdes "
     "med <b>10 % från januari 2025 och ytterligare 15 % från januari 2026</b> – sammantaget "
     "omkring 27 % – och inte bara 10 % en gång. Och <b>styrelsen beslutade redan i september "
     "2025 om en stamrenovering genom relining</b>, med byggstart tredje kvartalet 2026; "
     "kostnaden är inte redovisad. En skuldfri förening kan låna till den, men det är då en "
     "skuldfri förening som slutar vara skuldfri, och det är just skuldfriheten som bär den "
     "låga avgiften. Till det kommer att förskolan Tellus förhandlade ned sin hyra i det nya "
     "treårsavtalet från oktober 2025 – helårseffekten av den sänkningen syns först 2026."),
  ],
  strengths=[
    "Helt skuldfri förening – ingen räntekänslighet alls i dagsläget.",
    "Hiss hela vägen upp till vindsvåningen.",
    "Privat takterrass med utsikt över Katarina kyrka.",
    "Hög och genomarbetad inredningsstandard, två badrum.",
    "Mycket attraktivt läge mitt på Södermalm, nära Nytorget och Vitabergsparken.",
  ],
  comparables=[
    ("Katarina Bangata 49", "3 rok", "72 kvm", "9 800 000 kr", "136 100 kr/kvm", "2026-08-23"),
    ("Närkesgatan 2 (vån 6)", "2 rok", "65+10 kvm", "11 250 000 kr", "173 100 kr/kvm", "2026-08-23"),
    ("Södermannagatan 52 (vån 5)", "3 rok", "70 kvm", "9 500 000 kr", "135 700 kr/kvm", "2026-08-26"),
    ("Södermannagatan 45", "3,5 rok", "82 kvm", "11 500 000 kr", "140 200 kr/kvm", "2026-08-30"),
    ("Bysistorget 8", "3 rok", "77 kvm", "10 000 000 kr", "129 900 kr/kvm", "2026-08-28"),
    ("Maria Prästgårdsgata 26", "3 rok", "67 kvm", "9 950 000 kr", "148 500 kr/kvm", "2026-08-26"),
  ],
  price_reason="<b>Utgångspriset är indraget.</b> Annonsen låg på 11 895 000 kr men "
             "redovisar sedan 2026-09-19 inget pris alls; bostaden har legat 18 dagar "
             "på Booli. Den prisbilden som ändå går att teckna: 11 895 000 kr "
             "motsvarade 148 688 kr/kvm, i toppskiktet för Södermalm, där "
             "jämförbara objekt i samma storleksklass gått på 130 000–148 500 kr/kvm och där bara riktiga toppvåningar med "
             "utsikt nått 173 000. Kvadratmeterpriset ska räknas på mätbevisets 80 kvm och inte på "
             "annonsens 90 – det indragna utgångspriset var satt på den högre siffran och ser därför billigare ut "
             "än det är. Från prisbilden ska dras dels att den ena hälften av "
             "ytan är loft och ett rum saknar fönster, dels tomträttsrisken inför 2028. En rabatt på "
             "5–10 % för tomträtten är rimlig. Objektet uppfyller dock "
             "inte ert krav på att föreningen ska äga marken och redovisas därför endast kortfattat.",
  renovation="Ingen kritisk renovering – bostaden är genomrenoverad.",
 ),

 dict(
  slug="johannesplan1", active=False, left_list_on="2026-09-17",
  name="Johannes Plan 1",
  district="Norrmalm, Stockholm",
  heading="2 rok, 74 kvm, våning 4",
  agent="Behrer & Partners",
  url_booli="https://www.booli.se/bostad/4095611",
  url_agency="https://www.behrer.se/objekt/johannes-plan-1/",
  asking_price=10500000, living_area=74, secondary_area=0, rooms="2", fee=4673, running_costs=1083,
  floor="4", lift="Ja", balcony="Ja, söderläge", build_year="1885 (värdeår 1982)",
  energy="E",
  association="Brf Johannes Plan 1-3", org_number="769603-4730",
  land="Äganderätt", owns_land=True,
  association_size="27 bostadsrätter (2 658 kvm) + 4 lokaler (712 kvm), totalyta 3 370 kvm. "
                   "Äkta förening, bildad 1998, förvärvade fastigheten 2000.",
  accounts_year="2025",
  forening=dict(sparande_kvm=382, skuld_kvm=5421, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 421 kr (2024: 9 109 kr)"),
    ("Soliditet", "89 % – uppblåst av uppskrivningsfond om 71,0 Mkr"),
    ("Sparande / kvm totalyta", "382 kr"),
    ("Räntekänslighet", "7,72 %"),
    ("Årsavgift / kvm bostadsrättsyta", "703 kr"),
    ("Genomsnittlig skuldränta", "2,52 %"),
    ("Fastighetslån totalt", "14 408 500 kr"),
    ("Årsavgifternas andel av intäkter", "40,7 %"),
  ],
  maintenance_done="Fasadrenovering mot gatan 2006, ny fjärrvärmecentral 2007, passersystem 2017, "
                  "stamspolning och utbyte av trasiga rörstammar 2019–2020, radonsanering med flera "
                  "mätningar 2020–2023, nytt tak och plåtarbeten 2022, tätskikt kungsbalkonger 2022–2023, "
                  "gårdsfasad ny puts 2022–2023, tätskikt gård 2022–2023, fönsterrenovering gårdssidan "
                  "2022–2023, OVK 2023, byte av 5 utdömda balkonger 2023, radonsug 2024, byte och relining "
                  "av avloppsrör i nedre källare 2025, fönsterrenovering mot gatan 2025, spolning och "
                  "filmning av avloppsrör 2025.",
  maintenance_plan="2026–2027: åtgärder på kungsbalkonger, eventuell relining av stammar, byte av "
                 "lysrörsarmaturer. Hissbesiktning aviserad inom några år. Underhållsplan upprättad 2023, "
                 "uppdaterad 2026, löper till 2072.",
  view="Söderbalkong över Stockholms takåsar och kyrktorn. Johannes kyrka med kyrkogård och park ligger "
         "direkt intill, vilket ger grönska mitt i city – men det är en park, inte en utblick över natur.",
  light="Bäst fönster av de objekt som inte ligger högst upp i huset. Takhöjd ca 3,5 m och, med annonsens ord, 'ett ljust och generöst sällskapsrum med två högresta fönster'; pardörrar leder ut till en söderbalkong med sol och fri sikt över Stockholms silhuett. Våning 4 – annonsen anger inte "
        "husets totala antal våningar, så kontrollera vid visning om något grannhus skuggar mot söder.",
  light_rating="Mycket god",
  light_short="3,5 m takhöjd, två högresta fönster, söderbalkong",
  condition="Takhöjd ca 3,5 m, kakelugn, stuckatur, bevarad originalparkett. Renoverat badrum med golvvärme "
        "och komfortgolvvärme, renoverat kök med Ilve-spis, diskmaskin och marmorbänkskivor.",
  risks=[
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
  strengths=[
    "Sekelskiftesarkitektur av hög klass: 3,5 m takhöjd, kakelugn, stuckatur, originalparkett.",
    "Föreningen äger marken och amorterade 9 Mkr under 2025 – belåningen per kvm nästan halverades.",
    "Sparandet är starkast i urvalet (382 kr/kvm) och resultatet vände till +1,37 Mkr 2025.",
    "Mycket genomarbetad underhållshistorik 2019–2025: tak, balkonger, fasad, fönster, avloppsstammar.",
    "Söderbalkong och park direkt utanför.",
    "Utmärkt skolutbud (Adolf Fredriks musikklasser, Norra Real) och oslagbar kollektivtrafik.",
  ],
  comparables=[
    ("Johannes Plan 1 (vån 4, samma typ)", "2 rok", "74 kvm", "10 275 000 kr", "138 900 kr/kvm", "2021-05-25"),
    ("Johannes Plan 3", "3 rok", "94 kvm", "13 700 000 kr", "145 700 kr/kvm", "2026-04-17"),
    ("Regeringsgatan 78", "2 rok", "63 kvm", "9 200 000 kr", "146 000 kr/kvm", "2026-06-27"),
    ("Wallingatan 31", "3 rok", "80 kvm", "11 100 000 kr", "138 800 kr/kvm", "2026-06-15"),
    ("Tegnérgatan 5", "3 rok", "77 kvm", "12 350 000 kr", "160 400 kr/kvm", "2026-05-15"),
    ("Blekholmsterrassen 9", "2 rok", "71 kvm", "10 000 000 kr", "140 800 kr/kvm", "2026-08-14"),
  ],
  price_reason="Den starkaste jämförelsen finns i huset självt: en 2 rok om 74 kvm på våning 4 – med all "
             "sannolikhet samma lägenhet – såldes 2021-05-25 för 10 275 000 kr (138 900 kr/kvm). "
             "Utgångspriset i dag, 141 892 kr/kvm, ligger 2 % över den nivån. Norrmalm som helhet ligger på "
             "128 829 kr/kvm i genomsnitt för de senaste noteringarna, medan de bättre adresserna når "
             "140 000–160 000. Priset är alltså varken lockpris eller övervärderat – det är realistiskt "
             "satt. Radonfrågan, det kommande balkongarbetet och den höga avgiften motiverar att lägga sig "
             "i den nedre delen av intervallet.",
  renovation="Ingen kritisk renovering av ytskikt. En frivillig avskiljning av ett tredje rum kostar "
             "50–150 tkr, men den ska i så fall göras utan att något rum blir utan eget fönster – de "
             "två högresta fönstren är bostadens främsta kvalitet. Avsätt därutöver en reserv om "
             "radonmätningen efter tillträde skulle visa förhöjda värden.",
 ),

 dict(
  slug="bastugatan55", active=False, left_list_on="2026-09-17",
  name="Bastugatan 55, 5 tr",
  district="Södermalm (Mariaberget), Stockholm",
  heading="2 rok, 64 + 13 kvm, vindsvåning med takterrass",
  agent="Ett Mäkleri",
  url_booli="https://www.booli.se/annons/6221977",
  url_agency="https://www.ettmakleri.se/objekt/bastugatan-55-5-tr-sodermalm/",
  asking_price=11500000, living_area=64, secondary_area=13, rooms="2", fee=5537, running_costs=748,
  floor="5 av 5", lift="Ja", balcony="Egen takterrass", build_year="1905 (huset färdigställt 1905–06)",
  energy="115 kWh/kvm/år (deklaration 2023-06-07)",
  association="Brf Skinnarviksberget", org_number="716403-2232",
  land="Äganderätt", owns_land=True,
  association_size="39 bostadsrätter (2 917 kvm) + 5 lokaler (306 kvm) + 28 garageplatser. "
                   "Totalyta 3 573 kvm. Fastighetsbeståndet omfattar husen B55, T46, T48 och K10.",
  accounts_year="2025",
  forening=dict(sparande_kvm=163, skuld_kvm=4279, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 279 kr"),
    ("Soliditet", "0 % – eget kapital -4 875 857 kr"),
    ("Balanserat resultat", "-10 252 601 kr"),
    ("Sparande / kvm totalyta", "163 kr"),
    ("Räntekänslighet", "5,80 %"),
    ("Årsavgift / kvm bostadsrättsyta", "725 kr (+11,7 % mot 2024)"),
    ("Genomsnittlig skuldränta", "4,15 %"),
    ("Fastighetslån totalt", "12 481 214 kr"),
  ],
  maintenance_done="Totalrenovering av de äldre husen T48 och B55 år 1975 med el- och rörstambyte, "
                  "takomläggning, fasadputs och nya hissar. Därefter: tätskikt gårdsbjälklag 2008, "
                  "fönsterrenovering med energiglas 2010, ventilationssystem 2013, tak K10 2014, "
                  "värmesystem 2017, fasadputs 2018–2020, nytt låssystem 2019, fasader T46/K10 2020, "
                  "hissmodernisering och trapphus B55 2021–2022, IMD el 2022, garageportar 2023, "
                  "hissmaskineri T48 2023, fönsterrenovering 2024, fönstermålning 2024–2025.",
  maintenance_plan="2026: målning av entrépartier, FRAMTAGANDE AV UNDERLAG (FÖRSTUDIE) FÖR STAMBYTE, "
                 "fastighetsnära insamling enligt nya sopsorteringskrav, reparation av T48:s fasad samt "
                 "åtgärder på tak och avvattning. Underhållsplanen uppdaterades 2025.",
  view="Vidsträckt utsikt åt tre väderstreck över Riddarfjärden, Stockholms takåsar, kyrktorn och "
         "landmärken. Skinnarviksberget och Ivar Los park ligger direkt utanför porten – både grönska och "
         "vatten i blickfånget. Den absoluta utsiktstoppen i urvalet tillsammans med Mjölnarvägen.",
  light="Urvalets ljusaste bostad tillsammans med Robert Almströmsgatan 10, och den enda med redovisade 'fönster i tre väderstreck' i den öppna köks- och vardagsrumslösningen. Därtill imponerande takhöjd under synliga takbjälkar och takfönster som ger dagsljus även i badrummet. "
        "Annonsens 'fantastiska ljusinsläpp' är för en gångs skull en rimlig beskrivning.",
  light_rating="Utmärkt",
  light_short="Fönster i tre väderstreck plus takfönster, hög takhöjd",
  condition="Unik vindsvåning med synliga takbjälkar, hög takhöjd och rikligt dagsljus. Öppen köks- och "
        "vardagsrumslösning med braskamin och köksö, sovrum med utgång till terrassen och angränsande "
        "badrum med bastu. Gott om förvaring, delvis på loft. Takterrassen totalrenoverad 2025–2026.",
  risks=[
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
  strengths=[
    "Sannolikt den mest spektakulära bostaden i urvalet: utsikt åt tre håll över Riddarfjärden.",
    "Föreningen äger marken.",
    "Skinnarviksberget och Ivar Los park utanför porten – grönska och bad inom två minuter.",
    "Bäst energiprestanda i urvalet (115 kWh/kvm/år).",
    "Takterrassen är nyrenoverad, hissen moderniserad 2022, fönstren renoverade 2010 och 2024.",
    "Bastu i badrummet och braskamin.",
    "Fönster i tre väderstreck och takfönster – urvalets bästa ljusinsläpp tillsammans med "
    "Robert Almströmsgatan 10.",
  ],
  comparables=[
    ("Heleneborgsgatan 24", "3 rok", "74 kvm", "11 500 000 kr", "155 400 kr/kvm", "2026-08-27"),
    ("Maria Prästgårdsgata 26", "3 rok", "67 kvm", "9 950 000 kr", "148 500 kr/kvm", "2026-08-26"),
    ("Heleneborgsgatan 3", "3,5 rok", "77 kvm", "10 700 000 kr", "139 000 kr/kvm", "2026-08-24"),
    ("Närkesgatan 2 (vån 6)", "2 rok", "65+10 kvm", "11 250 000 kr", "173 100 kr/kvm", "2026-08-23"),
    ("Krukmakargatan 2", "2,5 rok", "61 kvm", "7 900 000 kr", "129 500 kr/kvm", "2026-08-21"),
    ("Bysistorget 8", "3 rok", "77 kvm", "10 000 000 kr", "129 900 kr/kvm", "2026-08-28"),
  ],
  price_reason="Utgångspriset 179 688 kr/kvm är urvalets högsta och överstiger allt som sålts på Södermalm "
             "de senaste sex månaderna utom enstaka toppvåningar (Närkesgatan 2 på 173 100 kr/kvm). "
             "Utsikten och terrassen motiverar en tydlig premie mot Mariabergets normalnivå på "
             "129 500–155 400 kr/kvm, men föreningens finansiella läge gör det motsatta: negativt eget "
             "kapital, 4 279 kr/kvm i skuld, 4,15 % snittränta, en avgift som redan höjts 11,7 % och en "
             "stambytesförstudie som startar 2026. Den framtida stambyteskostnaden på uppskattningsvis "
             "1,15–1,7 Mkr för denna andel ska dras av från vad man är beredd att betala i dag. "
             "Budet låg vid insamlingen redan i nivå med modellens övre gräns.",
  renovation="Ingen kritisk renovering av bostaden. Men avsätt mentalt 1,15–1,7 Mkr för andelen i ett "
             "kommande stambyte – den kostnaden är reell även om den kommer som avgiftshöjning i stället "
             "för som faktura.",
 ),

 dict(
  slug="kvarngatan22",
  name="Kvarngatan 22",
  district="Södermalm (Kvarnberget), Stockholm",
  heading="2 rok, 91 + 14 kvm, vindsvåning med takterrass och två balkonger",
  agent="Alicia Edelman",
  url_booli="https://www.booli.se/annons/6171764",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/kvarngatan-22-stockholm-obj5phkf5m3hcm9vxjtbp",
  asking_price=None, living_area=91, secondary_area=14, rooms="2", fee=5679, running_costs=708,
  floor="3 av 4", lift="Nej", balcony="Två balkonger + takterrass", build_year="1840 (värdeår 1960)",
  energy="E – 121 kWh/kvm/år (deklaration 2020-02-10)",
  association="Brf Nederland mindre 13", org_number="716416-3466",
  land="Äganderätt (fastigheten förvärvad 1975 för 1 100 000 kr)", owns_land=True,
  association_size="7 bostadsrätter (437,5 kvm boarea): 6 st 2 rok och 1 st 3 rok. Inga lokaler, ingen "
                   "hyresrätt. Äkta förening, registrerad 1975, stadgar registrerade 2018. "
                   "11 medlemmar vid årsskiftet.",
  accounts_year="2024",
  forening=dict(sparande_kvm=162, skuld_kvm=1775, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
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
  maintenance_done="Skorstensrenovering 2022 (samt radonsanering 158 tkr och skorstensplattform 37 tkr), "
                  "ny varmvattenberedare 2021, OVK, ventilationsåtgärder, energideklaration och "
                  "stamspolning inklusive filmning utan anmärkning 2020, målning av takplåt 2018, "
                  "balkongbygge och nya balkongdörrar 2017, trapphusrenovering 2016, "
                  "fönsterrenovering 2010.",
  maintenance_plan="Föreningen har en aktuell underhållsplan och uppger att inga större renoveringar är "
                 "planerade. Stamspolning och filmning planeras 2026/2027. Vid filmningen 2020 bedömdes "
                 "stammarna behöva relining eller byte om cirka 10–20 år, dvs. någon gång 2030–2040. "
                 "Årsavgifterna var oförändrade under 2024 och inga avgiftsändringar är beslutade "
                 "(avstämt med styrelsen 2026-04-29).",
  view="Takterrass och två balkonger högt uppe på Kvarnberget, med utsikt över Södermalms takåsar och "
         "trädkronor. Grönskan når upp i terrasshöjd – på bilderna står trädkronorna i nivå med "
         "räcket. Kullerstensgator och äldre bebyggelse runt knuten; Mariatorget, Mariaberget och "
         "Monteliusvägen inom några minuters promenad.",
  light="Vindsvåning under synliga takbjälkar där ljuset, med annonsens ord, 'faller in från flera håll'. "
       "Kupfönster åt skilda väderstreck, ljusa ytskikt och tre egna uteplatser – två balkonger och en "
       "takterrass – gör bostaden ovanligt ljus för att vara ett hus från 1840. Två förbehåll: stora "
       "delar av ytan ligger under snedtak, och annonsen anger våning 3 samtidigt som huset uppges ha "
       "fyra våningsplan. Kontrollera vid visning vad som ligger ovanför bostaden och hur snedtaket "
       "påverkar den användbara ljusa ytan.",
  light_rating="Mycket god",
  light_short="Kupfönster åt flera håll, två balkonger och takterrass",
  condition="Genomarbetad vindsvåning med stark karaktär: öppen planlösning mellan vardagsrum och kök under "
        "synliga träbjälkar och putsade tegelpartier, öppen spis som blickfång, kök med köksö, generösa "
        "arbetsytor och plats för matbord vid fönsterpartiet. Sovrum under snedtak med garderobsvägg, "
        "plus ett flexibelt rum som kan användas som extra sovrum, arbetsrum eller gästrum. Rymligt "
        "badrum med dusch, kommod och tvättmaskin, separat gäst-wc samt bastu.",
  risks=[
    ("Inget utgångspris publicerat – och {dagar} dagar på marknaden", "Medel", "Varken Booli eller byråns annonssida "
     "anger något utgångspris; objektet har legat {dagar} dagar med 4 244 sidvisningar och inga registrerade "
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
  strengths=[
    "Föreningen äger marken och har mycket låg belåning: 1 775 kr/kvm och ca 777 tkr i totala lån.",
    "Årsavgifterna utgör 99,1 % av rörelseintäkterna – ingen exponering alls mot lokalhyresmarknaden, "
    "bäst i hela urvalet.",
    "Låg räntekänslighet (3,1 %) och en snittränta på 2,75 % med årlig amortering.",
    "Positivt resultat både 2023 och 2024, stigande soliditet och ett sparande på 162 kr/kvm.",
    "Tre egna uteplatser: takterrass och två balkonger, med grönska i terrasshöjd.",
    "Vindsvåning med ljus från flera håll, synliga takbjälkar, öppen spis och bastu.",
  ],
  comparables=[
    ("Hornsgatan 70", "4 rok", "102 kvm", "15 000 000 kr", "147 100 kr/kvm", "2026-08-14"),
    ("Ansgariegatan 1", "3 rok", "105 kvm", "14 180 000 kr", "135 000 kr/kvm", "2026-08-24"),
    ("Hornsgatan 68", "3,5 rok", "105 kvm", "13 300 000 kr", "126 700 kr/kvm", "2026-08-19"),
    ("Pålsundsgatan 1B", "3 rok", "87 kvm", "10 925 000 kr", "125 600 kr/kvm", "2026-08-25"),
    ("Swedenborgsgatan 27", "4 rok", "105 kvm", "12 150 000 kr", "115 700 kr/kvm", "2026-08-26"),
    ("Timmermansgatan 12", "4 rok", "105 kvm", "11 400 000 kr", "108 600 kr/kvm", "2026-08-26"),
  ],
  price_reason="Utan utgångspris får bedömningen göras helt från jämförbara objekt. På Mariaberget och "
             "Kvarnberget har lägenheter kring 87–105 kvm gått på 108 600–147 100 kr/kvm de senaste "
             "veckorna, med tyngdpunkt kring 115 000–135 000. Takterrassen, de två balkongerna, den öppna "
             "spisen, bastun och vindskaraktären motiverar den övre halvan av det spannet. Emot talar tre "
             "konkreta saker: ingen hiss, endast två rum på 91 kvm, och direktverkande el i ett hus från "
             "1840. Räknat på hela golvytan om {golvyta} kvm i stället för på boarean motsvarar "
             "prisbilden {j_golv}, vilket är rimligt för Södermalm — och det är det talet som är "
             "jämförbart med raderna ovan, eftersom en snedtaksvåning betalas efter vad man faktiskt "
             "går omkring på. Eftersom inget utgångspris finns bör ni själva sätta taket "
             "före första kontakten och hålla det.",
  renovation="Ingen kritisk renovering – bostaden är genomarbetad och inflyttningsklar. Den post som kan "
             "bli aktuell på sikt är uppvärmningen: att komplettera direktverkande el med luft-luftvärme "
             "eller förbättra isoleringen i snedtaken kostar 50–150 tkr och sänker den rörliga kostnaden. "
             "Räkna den som frivillig.",
 ),

 dict(
  slug="frejgatan37", active=False, left_list_on="2026-09-17",
  name="Frejgatan 37",
  district="Vasastan, Stockholm",
  heading="3 rok, 104 kvm, våning 6 av 6 – etage med vindsplan",
  agent="HusmanHagberg",
  url_booli="https://www.booli.se/bostad/305588",
  url_agency="https://www.husmanhagberg.se/objekt/frejgatan-37-6tr-vasastan/OBJ5PGQBX536FVMTQFTB8",
  asking_price=10500000, living_area=104, secondary_area=0, rooms="3", fee=5404, running_costs=None,
  floor="6 av 6", lift="Ja", balcony="Ja, ca 7 kvm i sydvästläge", build_year="1980",
  energy="D – 95 kWh/kvm/år (deklaration 2019-03-26)",
  association="Brf Geten 30", org_number="716460-1952",
  land="TOMTRÄTT – avgälden löper i tioårsperioder, nuvarande avtal t.o.m. 2028/10", owns_land=False,
  association_size="48 bostadsrätter + 1 hyresrätt + 3 lokaler, adresserna Frejgatan 33–39. Bostadsyta "
                   "4 376 kvm, lokalyta 599 kvm, total byggnadsyta 5 395 kvm inklusive garage om 420 kvm "
                   "med 27 bilplatser. Äkta förening; byrån anger att den bildades 2001.",
  accounts_year="Mäklarens objektsdata; styrelsens svar 2026-06-25 (årsredovisning 2025 ej publikt åtkomlig)",
  forening=dict(skuld_kvm=0, namnare="bostadsrattsyta", matt="netto",
                kalla="styrelsesvar",
                anm="skuldfri enligt styrelsens svar 2026-06-25, indirekt nettoskuld 0 kr; "
                    "arsredovisningen ar inte publikt atkomlig"),
  key_figures=[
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
  maintenance_done="Övervakningskameror på gård och i garage samt omdisponering av cykel- och "
                  "sopsorteringsrum 2026, golvbrunnar i källare, målning av entrépartier och ny tvättmaskin "
                  "2024, reviderad underhållsplan samt ventilationsåtgärder 2023, stamspolning, nya "
                  "termostater och OVK 2022, laddboxar i garaget, fönsterrenovering samt skalskydd 2021, "
                  "balkongrenovering, ombyggnad av lokal, byte av synliga horisontella huvudavloppsrör i "
                  "källaren samt ny energideklaration och OVK 2019, stamspolning 2017, nytt "
                  "ventilationssystem 2015, gårdsrenovering 2014, hissmodernisering med säkerhetsdörrar "
                  "2009.",
  maintenance_plan="Underhållsplanen reviderades 2023. Styrelsen uppger 2026-06-25 att inga "
                 "avgiftsförändringar är planerade. Byrån redovisar ingen förteckning över kommande "
                 "åtgärder – begär underhållsplanen i sin helhet före bud.",
  view="Balkongen om ca 7 kvm i sydvästläge har fri utsikt över Döbelnsgatan och grönskan i "
         "Vanadislunden, med Stefanskyrkan i blickfånget. Trädkronorna i Vanadislunden ligger i höjd med "
         "balkongen. Samtliga fönster och balkongen vetter mot Döbelnsgatan.",
  light="Högst upp i huset (6 av 6) i ett etage där vardagsrummet har cirka 5 meter till nock, takfönster "
       "och stora fönsterpartier mot balkongen; det övre vindsplanet har ytterligare takfönster och stora "
       "fönster i takkupa. Rymden och takhöjden är bostadens starkaste kort. Den avgörande invändningen "
       "står i byråns egen text: 'Samtliga fönster och balkongen i våningen vetter mot Döbelnsgatan.' "
       "Bostaden har alltså ljus från ett enda väderstreck – sydväst – vilket ger eftermiddags- och "
       "kvällsljus men inget morgonljus, och ingen genomgående planlösning. Takfönstren kompenserar "
       "delvis, men detta är inte samma sak som Bastugatan 55:s fönster i tre väderstreck.",
  light_rating="Mycket god",
  light_short="5 m takhöjd och takfönster – men fönster åt endast ett väderstreck",
  condition="Ursprungligt skick med tydligt renoveringsbehov. Entréplanet har två rum, kök och ett rymligt "
        "helkaklat badrum; väggen mellan köket och det intilliggande rummet är nedtagen men kan enligt "
        "byrån återställas. Eldstad i vardagsrummet och en spiraltrappa upp till vindsplanet, där det "
        "finns ett öppet halvrum mot vardagsrummet, ett master bedroom med stora fönster i takkupa, "
        "klädkammare och separat toalett. Byrån skriver rakt ut att här finns 'stor potential att efter "
        "en renovering skapa ett unikt boende' – bilderna visar en tom bostad med slitna men hela ytskikt.",
  risks=[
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
  strengths=[
    "Skuldfri förening med cirka 11 Mkr i kassa – ingen räntekänslighet alls i dagsläget.",
    "104 kvm och urvalets största boarea, i etage med cirka 5 meter takhöjd i nock.",
    "Balkong om ca 7 kvm i sydvästläge rakt mot Vanadislundens trädkronor – grön utblick i ögonhöjd.",
    "Takfönster på båda planen och stora fönsterpartier mot balkongen.",
    "Hiss ända upp, garage med 27 platser och laddboxar, stora gemensamma utrymmen.",
    "Renoveringsbehovet är ren uppsida för ett händigt par – ni köper potentialen i stället för någon "
    "annans smak.",
  ],
  comparables=[
    ("Observatoriegatan 6", "3 rok", "106 kvm", "14 200 000 kr", "134 000 kr/kvm", "2026-08-28"),
    ("Luntmakargatan 69", "3 rok", "97 kvm", "12 175 000 kr", "125 500 kr/kvm", "2026-08-31"),
    ("Dalagatan 78B", "3 rok", "99 kvm", "13 650 000 kr", "137 900 kr/kvm", "2026-08-11"),
    ("Hagagatan 18", "3 rok", "100 kvm", "13 250 000 kr", "132 500 kr/kvm", "2026-07-15"),
    ("Döbelnsgatan 16B", "4 rok", "94 kvm", "11 450 000 kr", "121 800 kr/kvm", "2026-08-23"),
    ("Atlasgatan 12", "3 rok", "112 + 12 kvm", "11 350 000 kr", "101 300 kr/kvm", "2026-07-17"),
  ],
  price_reason="Utgångspriset 10,5 Mkr motsvarar 100 962 kr/kvm, vilket är lågt satt för Vasastan – "
             "jämförbara treor på 95–110 kvm har gått på 125 500–164 900 kr/kvm de senaste månaderna, med "
             "tyngdpunkt kring 132 000–138 000. Tre faktorer förklarar rabatten och ska räknas av: "
             "tomträtten med omförhandling 2028 (normalt 5–10 %), byggåret 1980 i ett kvarter där priset "
             "bärs av sekelskiftesbestånd, och ett uttalat renoveringsbehov. Tillsammans drar de ned "
             "kvadratmeterpriset långt under kvarterets normalnivå på 132 000 kr/kvm, och marknaden har "
             "redan visat hur långt: högsta bud 11 540 000 kr, alltså 110 962 kr/kvm. För er är det "
             "praktiska taket lägre än det marknadsmässiga, eftersom renoveringen ska rymmas i samma ram "
             "om 12,0 Mkr. Objektet uppfyller dessutom inte ert krav på att "
             "föreningen ska äga marken och redovisas därför kortfattat.",
  renovation="Ingen renovering är kritisk för att kunna flytta in – badrummet är helkaklat och köket "
             "fungerar – men bostaden säljs uttalat som ett renoveringsobjekt. Räkna med 0,8–1,8 Mkr för "
             "en genomgripande renovering av kök och ytskikt i två plan om arbetet handlas upp, "
             "väsentligt mindre i egen regi. Väggen mellan kök och intilliggande rum måste återställas "
             "eller planeras bort medvetet.",
 ),

 dict(
  slug="nybrogatan73a", active=False, left_list_on="2026-09-17",
  name="Nybrogatan 73A",
  district="Östermalm, Stockholm",
  heading="3 rok, 61 kvm, våning 1, balkong mot gård",
  agent="Fastighetsbyrån",
  url_booli="https://www.booli.se/bostad/687790",
  url_agency="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/"
           "objekt/?objektID=3377723",
  asking_price=None, living_area=61, secondary_area=0, rooms="3", fee=1449, running_costs=573,
  floor="1 (av okänt antal)", lift="Ja", balcony="Ja, balkong mot gård från stora sovrummet",
  build_year="1879 (årsredovisningen anger 1882, värdeår 1930)",
  energy="F – 160 kWh/kvm/år (deklaration 2018, giltig t.o.m. 2028)",
  association="Bf Rådjuret u.p.a", org_number="702001-8466",
  land="Äganderätt (fastigheten Rådjuret 16, förvärvad av föreningen 1920)", owns_land=True,
  association_size="26 lägenheter upplåtna med bostadsrätt + 1 hyresrätt + 6 lokaler (196 kvm). "
                   "Bostadsrättsyta ca 2 190 kvm. Föreningen registrerad 1920-01-31.",
  accounts_year="2025",
  forening=dict(sparande_kvm=26, skuld_kvm=0, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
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
  maintenance_done="Stambyte 1997, ny fjärrvärmeanläggning 1998, balkonger 1992, fasadrenovering 1993. "
                  "Under 2010-talet: omläggning av tak, renovering av hissarna, säkerhetsdörrar, "
                  "vindsvåningar (5 st) och renovering av gårdshuset/ateljén 2011, fönsterrenovering och "
                  "omlagda gårdar 2012, åtgärdad taksäkerhet 2017, renovering av vatten- och värmesystem "
                  "2017, fasadrenovering 2018 och fasad mot Nybrogatan 71 år 2019, injustering av "
                  "värmesystemet 2021, ny huvudvattenledning till gatan 2023, ny undercentral 2024. "
                  "Lägenheten: kök renoverat 2025, badrum renoverat 2026.",
  maintenance_plan="Underhållsplan på 50 år framtagen 2024. Årsredovisningen redovisar endast löpande "
                 "underhåll under året och namnger inget kommande projekt. Årsavgifterna höjdes 10 % "
                 "från 2024-07-01 och var oförändrade 2025. OVK godkänd 2022, radonmätning 2021.",
  view="Fönstren vetter mot föreningens gård och mellangård, över det låga gårdshusets (ateljéns) "
         "plåttak och ned mot en innergård med en stor blommande buske och marktäckande murgröna. "
         "Grönskan är en välskött stadsgård, inte natur – men den ligger nära, och den är den enda "
         "utblicken bostaden har.",
  light="Samtliga fönster i planlösningen vetter åt ett och samma väderstreck, mot gården, och bostaden "
       "ligger enligt annonsen på våning 1. Det är den svagaste ljuspositionen i urvalet tillsammans med "
       "Atlasgatan 11. Tre saker räddar ändå ljuset, och alla tre syns i bildmaterialet: sekelskiftets "
       "generösa fönsterhöjder med stenbänkar, en takhöjd som bär in ljuset långt i rummen, och ett "
       "gårdsläge som faktiskt får direkt sol – balkongbilderna är tagna i fullt solljus och köksfönstret "
       "kastar skarpa skuggor in i rummet. Gårdshuset framför är lågt, vilket ger fri himmel över taket. "
       "Kontrollera ändå på plats hur många timmar solen står på fönstren, och vid vilken tid på dagen.",
  light_rating="Måttlig",
  light_short="Våning 1, fönster åt endast ett väderstreck – men solig gård och höga fönster",
  condition="Genomgående mycket gott. Köket är renoverat 2025 med vitmålad ramluckeinredning, stenbänkskiva, "
        "induktionshäll, inbyggnadsugn och diskmaskin, öppet mot sällskapsrummet via en köksö. Badrummet "
        "är renoverat 2026 med storformatigt marmorliknande kakel, ekinredning, handdukstork och "
        "kombinerad tvättmaskin/torktumlare. Sekelskiftesstommen är bevarad: rik stuckatur och takrosett, "
        "fungerande kakelugn, spegeldörrar, breda ljusa golvplankor och walk-in closet.",
  risks=[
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
  strengths=[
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
  comparables=[
    ("Nybrogatan 65", "2 rok", "57 kvm", "10 025 000 kr", "175 900 kr/kvm", "2026-08-19"),
    ("Nybrogatan 77", "3 rok", "68 kvm", "9 850 000 kr", "144 900 kr/kvm", "2026-05-25"),
    ("Östermalmsgatan 84", "3 rok", "62 kvm", "10 100 000 kr", "162 900 kr/kvm", "2026-06-15"),
    ("Karlavägen 18", "3 rok", "62 kvm", "9 830 000 kr", "158 500 kr/kvm", "2026-08-26"),
    ("Sibyllegatan 50A", "2 rok", "65 kvm", "10 070 000 kr", "154 900 kr/kvm", "2026-08-18"),
    ("Styrmansgatan 35A", "2 rok", "60 kvm", "9 350 000 kr", "155 800 kr/kvm", "2026-08-27"),
  ],
  price_reason="Inget utgångspris finns, så hela bedömningen får bäras av jämförelserna. Östermalm ligger "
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
             "en bostadsrättsförening.",
  renovation="Ingen kritisk och ingen önskvärd renovering. Kök 2025 och badrum 2026 är de två dyra "
             "posterna och båda är gjorda. Det som återstår är smakfrågor. För ett händigt par är det "
             "här objektet paradoxalt nog det minst intressanta i urvalet: det finns ingenting kvar att "
             "göra, och därmed ingen uppsida att renovera fram.",
 ),

 dict(
  slug="heleneborgsgatan38", active=False, left_list_on="2026-09-23",
  name="Heleneborgsgatan 38",
  district="Södermalm (Högalid), Stockholm",
  heading="3 rok, 85 kvm, våning 4 av 5",
  agent="Bjurfors",
  url_booli="https://www.booli.se/annons/6245717",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/sodermalm-hogalid/"
           "heleneborgsgatan-38",
  asking_price=10200000, living_area=85, secondary_area=0, rooms="3", fee=3893, running_costs=700,
  floor="4 av 5", lift="Ja", balcony="Ja", build_year="1929 (värdeår 1944)",
  energy="F – 158 kWh/kvm/år",
  association="Brf Borren 350", org_number="716419-2382",
  land="Äganderätt (fastigheten Borren 35)", owns_land=True,
  association_size="41 bostadsrätter + 1 hyreslägenhet om totalt 2 422 kvm, samt 2 lokaler om "
                   "240 kvm. Totalyta 2 662 kvm, 62 medlemmar. Föreningen registrerad 1985.",
  accounts_year="2025",
  forening=dict(sparande_kvm=101, skuld_kvm=0, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "0 kr"),
    ("Fastighetslån totalt", "0 kr"),
    ("Soliditet", "97 %"),
    ("Sparande / kvm totalyta", "101 kr"),
    ("Räntekänslighet", "0,0 %"),
    ("Årsavgift / kvm bostadsrättsyta", "481 kr"),
    ("Kassa och bank", "1 659 055 kr"),
    ("Årsavgifternas andel av intäkter", "69,5 %"),
  ],
  maintenance_done="Fasad och tvättstuga 1990, fjärrvärme och nya badrumsstammar 1991, elstammar 1995, "
                  "fönsterrenovering 2004, hissar 2014, tak och nya balkonger 2015, OVK och "
                  "energideklaration 2018, nya vatten- och avloppsstammar i kök 2019, stamspolning, "
                  "asbestsanering och ventilbyte i värmesystemet 2022, bredband 2025.",
  maintenance_plan="Årsredovisningen anger för 2026 översyn och åtgärd av ventilationen samt målning och "
                 "renovering av fönster. Mäklarens frågedokument går längre och anger för de närmaste "
                 "två åren fasadrenovering, delar av rören i källaren och delar av värmesystemet – med "
                 "uttrycklig reservation för avgiftshöjning vid ny upplåning. De två uppgifterna "
                 "stämmer inte överens och måste stämmas av mot underhållsplanen 2022–2071.",
  view="Panorama över Riddarfjärden, Norr Mälarstrand och Stadshuset åt ena hållet och över "
         "Långholmens skogsklädda klippor, Pålsundet och Mälarvarvet åt det andra. Vatten och skog i "
         "samma blickfång, och trädkronorna nedanför huset når nästan upp i balkongräckets höjd. "
         "Långholmens naturreservat ligger fem minuters promenad bort, Högalidsparken lika nära.",
  light="Våning 4 av 5 i ett hörnläge med fönster åt två väderstreck och 2,8 meters takhöjd. "
       "Fönstren är stora, spröjsade originalfönster med breda stenbänkar, och eftersom huset ligger "
       "överst på Heleneborgsbranten finns ingenting som skymmer – ljuset kommer in över öppet vatten, "
       "vilket ger ett ovanligt jämnt och rikligt dagsljus. Reservationen är väderstrecken: mäklaren "
       "anger norr och öster, och bildmaterialet bekräftar att huvudutblicken är nordlig. Det betyder "
       "morgonsol i det östra hörnrummet och mycket ljus men lite direkt sol i de norra rummen. "
       "Balkongen vetter mot Långholmen i nordväst och bör få kvällssol sommarhalvåret. Detta är den "
       "enskilt viktigaste sak att verifiera på plats.",
  light_rating="Mycket god",
  light_short="Våning 4 av 5, hörnläge, fönster åt två väderstreck över öppet vatten",
  condition="Genuint tidstypisk 1920-talslägenhet i originalskick i det mesta utom köket. Fiskbensparkett "
        "i sällskapsrummen och breda, ljuslutade furugolv i hall och sovrum, bevarade "
        "spegeldörrar med mässingsbeslag, foder och taklister, 2,8 m takhöjd. Köket är renoverat i "
        "modern vit stil med greppfria luckor, stenskiva, induktionshäll och inbyggd ugn, men är smalt "
        "och saknar diskmaskin (installation möjlig). Badrummet är helkaklat och fullt brukbart men "
        "härrör i praktiken från stambytet 1991: undertaksplattor, dekorbård, duschdraperi, ingen plats "
        "för både badkar och tvättmaskin. Tapeter, sättningssprickor i takvinklar och elinstallationer "
        "är omoderna men i ordning.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 22 september 2026 till "
     "13 800 000 kr, <b>35,3 % över utgångspriset</b> på 10 200 000 kr – 162 400 kr/kvm för "
     "en trea om 85 kvm med hiss och balkong. Budgivningen gick alltså precis dit riskraden nedan varnade för. Bostaden går inte "
     "att buda på och står nedtonad på sin plats i rangordningen. Den står kvar därför att "
     "slutpriset nu är en datapunkt i Zinkensdamm och Rosenlund och en av de observationer "
     "modellen prövas emot. Riskerna nedan står kvar som de skrevs – de gällde bostaden och "
     "gäller den fortfarande, men de är nu köparens och inte era."),
    ("Utgångspriset är satt under marknaden – budgivningen avgör", "Hög", "Utgångspriset om "
     "10,2 Mkr ({publicerad}) motsvarar 120 000 kr/kvm. Heleneborgsgatan är ett premiumstråk även "
     "med Södermalmsmått: treor och fyror på 74–95 kvm har det senaste halvåret gått på "
     "137 500–161 900 kr/kvm på samma gata, mot 114 207 kr/kvm för Södermalm som helhet. "
     "Utgångspriset ligger alltså en bit under vad kvarteret betalar, och under modellens egen "
     "nedre gräns. Räkna med att det budas upp, och att den övre halvan av intervallet äter upp "
     "hela er ram på 12,0 Mkr och lämnar noll kronor till badrummet. Detta är det objekt i urvalet "
     "där budgeten, och inte objektet, tydligast är den bindande restriktionen – men det är "
     "budgivningen och inte annonsen som avgör var det landar."),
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
  strengths=[
    "Helt skuldfri förening som dessutom äger marken – <b>den enda i urvalet</b> "
    "kombinationen i urvalet. Noll kronor i fastighetslån och 0,0 % räntekänslighet.",
    "Soliditeten på 97 % är äkta. Till skillnad från Brf Hvilan (Roslagsgatan 37) och Brf Thuleborg (Tulegatan 25) vilar "
    "den inte på en uppskrivningsfond: byggnaden är bokförd till 12,8 Mkr mot ett taxeringsvärde på "
    "111,2 Mkr, alltså ett stort dolt övervärde i stället för ett uppskrivet.",
    "Urvalets bästa utblick vid sidan av Mjölnarvägen 26 och Eknäsvägen 8B – Riddarfjärden och "
    "Stadshuset åt ett håll, Långholmens skog och Pålsundet åt det andra, med trädkronor i "
    "balkonghöjd.",
    "Riktiga tre rum på 85 kvm med 2,8 m takhöjd, bevarad "
    "fiskbensparkett, spegeldörrar och originalfönster.",
    "1,66 Mkr i kassa, 2,39 Mkr i yttre fond och en outnyttjad fastighetsinteckning om 5 Mkr: "
    "föreningen kan finansiera ett större underhåll utan att först behöva ta upp nya pantbrev.",
    "Balkong, hiss, 41 lägenheter – stor nog att inte vara sårbar, liten nog att vara överblickbar – "
    "samt gästlägenhet, snickarbod och åtta p-platser varav två med laddning.",
    "Renoveringsbehovet är precis av det slag ni sagt er vilja ha: ytskikt och badrum, inget "
    "byggnadstekniskt. Köket, som är den dyraste posten, är redan gjort.",
  ],
  comparables=[
    ("Heleneborgsgatan 30B", "3,5 rok", "86 kvm", "13 350 000 kr", "155 200 kr/kvm", "2026-06-17"),
    ("Heleneborgsgatan 24", "3 rok", "74 kvm", "11 500 000 kr", "155 400 kr/kvm", "2026-08-27"),
    ("Heleneborgsgatan 11B", "4 rok", "95 kvm", "14 050 000 kr", "147 900 kr/kvm", "2026-04-14"),
    ("Heleneborgsgatan 3", "3,5 rok", "77 kvm", "10 700 000 kr", "139 000 kr/kvm", "2026-08-24"),
    ("Heleneborgsgatan 14", "3 rok", "74 kvm", "10 175 000 kr", "137 500 kr/kvm", "2026-06-03"),
    ("Heleneborgsgatan 3", "2,5 rok", "75 kvm", "9 585 000 kr", "127 800 kr/kvm", "2026-06-25"),
  ],
  price_reason="Utgångspriset om 10,2 Mkr publicerades {publicerad}. "
             "Jämförelserna är ovanligt bra: samtliga sex referensobjekt ligger på samma gata. Södermalm som "
             "helhet ligger på 114 207 kr/kvm, men Heleneborgsgatan gör inte det. Treor och fyror på "
             "74–95 kvm har de senaste sex månaderna gått på 127 800–161 900 kr/kvm, med medianen för "
             "de fyra jämförbara treorna och trerumshalvorna kring 147 000. Uppåt talar utsikten, som "
             "på den här gatan är en prissättande faktor i sig, våning 4 av 5 med hiss, balkong, "
             "85 kvm med riktiga tre rum och 2,8 m takhöjd – och framför allt en helt skuldfri "
             "förening som äger marken. Nedåt talar badrummet från 1991, omoderna ytskikt, "
             "energiklass F, självdrag och att huvudutblicken vetter mot norr. Utgångspriset på "
             "120 000 kr/kvm ligger under båda ändarna av det spannet och är satt för att dra "
             "budgivare, inte för att spegla vad bostaden kostar.",
  renovation="Ingen kritisk renovering – bostaden är fullt beboelig som den är, och köket, den dyraste "
             "posten, är redan gjort. Två poster ligger nära i tid. Badrummet är från stambytet 1991 "
             "och bör göras om; i egen regi med anlitad tätskikts- och elentreprenör kostar det "
             "250–350 tkr, på totalentreprenad 350–500 tkr. Ytskikt – tapeter, målning, slipning av "
             "furugolven, eventuellt eluttag och belysning – ligger på 150–250 tkr om ni gör det "
             "själva. Sammanlagt 400–600 tkr som är ren uppsida snarare än ett måste – men de ryms "
             "bara om budet stannar en bra bit under er ram, och prisbilden nedan gör det inte.",
 ),

 dict(
  slug="tulegatan25", active=False, left_list_on="2026-09-23",
  name="Tulegatan 25",
  district="Vasastan (Sibirien), Stockholm",
  heading="2 rok, 63 + 8 kvm, vindsvåning 4 av 4 med terrass",
  agent="Edward & Partners",
  url_booli="https://www.booli.se/annons/6251648",
  url_agency="https://edwardpartners.se/bostader/tulegatan-25",
  asking_price=None, living_area=63, secondary_area=8, rooms="2", fee=5560, running_costs=None,
  floor="4 av 4", lift="Ja, till våningsplan", balcony="Privat terrass i sydvästläge",
  build_year="1891 (värdeår 1998)",
  energy="E – 134 kWh/kvm/år",
  association="Brf Thuleborg", org_number="702002-4035",
  land="Äganderätt (fastigheten Grundläggaren 6)", owns_land=True,
  association_size="27 bostadsrätter om totalt 1 892 kvm i två hus – gathus (nr 25) och gårdshus "
                   "(nr 25A), båda från 1891. Inga lokaler alls. 29 medlemmar. Bildad 1919 som "
                   "bostadsförening, ombildad till bostadsrättsförening i juli 2023.",
  accounts_year="2025",
  forening=dict(sparande_kvm=214, skuld_kvm=8421, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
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
  maintenance_done="Rörstambyte 2008–2009, fönsterrenovering 2010–2011, värmepanna 2012, injustering "
                  "av värmesystemet 2013–2022, putsning av gathusets gårdsfasad 2014–2015 och 2019, "
                  "fiber 2018, byte av värmestamledning 2018–2019, total innegårdsrenovering med nytt "
                  "bjälklag, tätskikt, dagvattenrör och nya källarförråd 2019–2021, ny underhållsplan "
                  "2022, terrassrenovering 2024, hissmodernisering 2024–2025, "
                  "tillgänglighetsanpassningar 2025.",
  maintenance_plan="För 2026 anger årsredovisningen fyra punkter ur underhållsplanen från 2022: "
                 "upphandling av fasadrenovering mot gatan, spolning av avloppsstammar, inventering "
                 "av fönster inför ommålning samt förberedelse för fastighetsnära "
                 "förpackningsinsamling 2027. Ingen avgiftshöjning gjordes inför 2026; styrelsen "
                 "skriver att avgifterna framöver justeras schablonmässigt med 2–3 % per år.",
  view="Terrassen i sydväst och fönstren i två väderstreck ger fri sikt över Vasastans tak, kupor "
         "och skorstenar. Det är en stadsvy, inte en naturvy: ingen park, inget vatten och inga "
         "trädkronor i blickfånget. Grönskan finns i stället nere på föreningens innergård, som "
         "byggdes om helt 2019–2021 och i dag har planteringar, klätterväxter över pergola, utekök "
         "och en bokningsbar sittgrupp – men den ser ni när ni går ut, inte när ni tittar ut. "
         "Vasaparken och Observatorielunden ligger 5–10 minuters promenad bort.",
  light="Vindsvåning högst upp med hiss ända upp till våningsplanet. Fönster åt två väderstreck, "
       "takfönster i sällskapsdelen och en öppen planlösning mellan kök, matplats och vardagsrum gör "
       "att ljuset går rakt igenom bostaden. Terrassdörren i sydväst ger eftermiddags- och "
       "kvällssol, och bildmaterialet bekräftar annonsens beskrivning: sol på terrassen, ljusa rum "
       "och synliga takstolar under vitt snedtak. Två reservationer. Annonsen namnger bara det ena "
       "väderstrecket (sydväst, mot terrassen) – det andra måste ni kontrollera på plats. Och "
       "snedtaken innebär att fönstren sitter lågt i fasadlivet: sovrummet under kraftig taklutning "
       "har märkbart mindre fönster än sällskapsdelen.",
  light_rating="Utmärkt",
  light_short="Vindsvåning 4 av 4, fönster åt två väderstreck, terrass i sydväst",
  condition="Genomgående renoverad vindsvåning i gott skick. Öppen planlösning mellan kök, matplats och "
        "vardagsrum under synliga takstolar, ekgolv, vitt kök med köksö, bardisk och integrerade "
        "vitvaror, och en fullt fungerande öppen spis med murad, putsad hätta. Badrummet är "
        "helkaklat och rymligt med både tvättmaskin och torktumlare. Sovrummet ligger under snedtak "
        "med garderobsvägg. Utanför köket ligger den privata terrassen i sydvästläge. Ingenting "
        "behöver göras för att flytta in – och det finns heller inte mycket kvar att göra.",
  risks=[
    ("Urvalets högsta föreningsskuld", "Hög", "8 421 kr/kvm bostadsrättsyta är högst av samtliga tolv "
     "föreningar, och mer än fem gånger nivån i Brf Loket 35-36 (Sankt Eriksgatan 74). Föreningens "
     "lån uppgår "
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
    ("Urvalets högsta avgift per kvadratmeter för bostaden", "Hög", "5 560 kr i månaden plus "
     "obligatoriskt bredbandstillägg om 159 kr motsvarar 1 089 kr/kvm och år – högst av "
     "samtliga objekt räknat på den här bostadens egen avgift, och nästan tre gånger "
     "Sankt Eriksgatan 74:s nivå. Föreningens egen redovisade nivå är 995 kr/kvm "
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
  strengths=[
    "Föreningen äger marken och har inga lokaler alls: 99,3 % av intäkterna kommer från "
    "medlemmarna. Det är en av urvalets renaste intäktsstrukturer – bara Brf Hoppet Astraea på Teknologgatan 7C ligger högre, med 100,0 % – ingen vakansrisk, ingen dold position i "
    "den kommersiella hyresmarknaden.",
    "De dyra posterna är gjorda. Rörstambyte 2008–2009, fönster 2010–2011, innergård med nytt "
    "bjälklag och tätskikt 2019–2021, hissmodernisering 2024–2025. Skulden är priset för ett "
    "underhåll som redan är utfört, inte för ett som återstår – till skillnad från Brf Loket "
    "35-36 på Sankt Eriksgatan 74, som har både skuldökningen och reliningen framför sig.",
    "Tydlig vändning 2025: resultatet gick från -556 tkr till +17 tkr, sparandet från -108 till "
    "+214 kr/kvm och räntekostnaderna från 638 till 454 tkr.",
    "Ljuset. Vindsvåning högst upp med hiss ända upp, fönster åt två väderstreck, takfönster, "
    "öppen planlösning och en privat terrass i sydvästläge – samma solläge som Roslagsgatan 37, "
    "men utan dess gröna utblick.",
    "Bostaden kräver ingen renovering alls: fungerande öppen spis, synliga takstolar, ekgolv, kök "
    "med köksö och ett rymligt badrum med både tvättmaskin och torktumlare.",
    "Innergården, helrenoverad 2019–2021, med planteringar, klätterväxter över pergola, utekök och "
    "en bokningsbar sittgrupp – grönskan finns, men på gården och inte i fönstren.",
    "Läget mellan Rådmansgatan och Odenplan, med Vasaparken och Observatorielunden inom gångavstånd "
    "och tunnelbana åt två håll.",
  ],
  comparables=[
    ("Tulegatan 25A (samma förening)", "2 rok", "41 kvm", "6 150 000 kr", "150 000 kr/kvm", "2026-06-10"),
    ("Tulegatan 25 (samma förening)", "2 rok", "57 kvm", "6 900 000 kr", "121 100 kr/kvm", "2026-03-29"),
    ("Tulegatan 47, vån 6", "2 rok", "60 kvm", "7 850 000 kr", "130 800 kr/kvm", "2026-05-17"),
    ("Torsgatan 42B, vån 5", "2 rok", "70,5 kvm", "9 200 000 kr", "130 500 kr/kvm", "2026-08-23"),
    ("Upplandsgatan 24B, vån 5", "2 rok", "55 kvm", "8 525 000 kr", "155 000 kr/kvm", "2026-08-26"),
    ("Frejgatan 101", "2 rok", "58,8 kvm", "8 965 000 kr", "152 500 kr/kvm", "2026-09-03"),
  ],
  price_reason="Inget utgångspris är publicerat – annonsen anger 'pris på begäran' och objektet lades "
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
             "kapitaliserad merkostnad på 0,5–0,8 Mkr jämfört med en normalt belånad förening. "
             "Terrassen är värd mycket för er, men den ligger redan i jämförelseobjekten.",
  renovation="Ingen renovering krävs, och det är i det här fallet lika mycket en invändning som en "
             "fördel. Kök, badrum och ytskikt är gjorda, planlösningen är öppen och redan "
             "utnyttjad, och takstolarna är bärande – det finns ingen ombyggnadsuppsida att skapa "
             "värde ur för ett händigt par. Ni betalar hela renoveringen i köpeskillingen. De enda "
             "poster vi ser är terrassens trädäck och planteringslådor på sikt, och eventuellt "
             "platsbyggd förvaring under snedtaken, sammanlagt 50–150 tkr i egen regi.",
 ),

 dict(
  slug="bellmansgatan15", active=False, left_list_on="2026-09-22",
  name="Bellmansgatan 15",
  district="Södermalm (Mariatorget), Stockholm",
  heading="2,5 rok, 70 kvm, våning 5 av 6 med två balkonger – möjlig trea",
  agent="Alicia Edelman",
  url_booli="https://www.booli.se/annons/6251849",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/bellmansgatan-15-stockholm-obj5nxtknw3hcmcjm7hb7",
  asking_price=10000000, living_area=70, secondary_area=0, rooms="2,5", fee=3658, running_costs=533,
  floor="5 av 6", lift="Ja", balcony="Två balkonger (vardagsrum + sovrum)",
  build_year="1929–1930 (värdeår 1930)",
  energy="E – 125 kWh/kvm/år (deklaration 2018-03-21, giltig till 2028-03-21)",
  association="Brf Magdalena 4", org_number="716417-8803",
  land="Äganderätt (fastigheten Magdalena 4, förvärvad av föreningen 2002)", owns_land=True,
  association_size="43 bostadsrätter (2 917 kvm), 5 bostadsrättslokaler och 1 hyreslokal "
                   "(tillsammans 1 342 kvm). Byggnadernas totalyta 4 259 kvm. 57 medlemmar vid "
                   "årsskiftet, två överlåtelser under 2025. Äkta förening.",
  accounts_year="2025",
  forening=dict(sparande_kvm=57, skuld_kvm=1560, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Slutpris", "13 000 000 kr (2026-09-19)"),
    ("Utgångspris", "10 000 000 kr"),
    ("Mot utgångspris", "+30 %"),
    ("Slutpris / kvm bostadsyta", "185 700 kr"),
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
  maintenance_done="Fasadskador reparerade 2021. Ventilationsåtgärder efter OVK, målning av smide på "
                  "vädringsbalkonger och byte av äldre elcentraler 2022. Byte av radiatorventiler "
                  "2022–2023 och magnetventiler 2023. Nya drivlinor till hissarna och förbättrad "
                  "taksäkerhet 2024. Fasadrenovering av ljusschaktet mot S:t Paulsgatan, radonmätning, "
                  "stamspolning och byte av kallvattenpump 2025. Uppvärmning via fjärrvärme, "
                  "ventilationen är FTX.",
  maintenance_plan="Underhållsplan upprättad 2023, löper till 2072 och uppdaterades 2026. Enda "
                 "namngivna post är fasadrenovering mot Bellmansgatan 2027. Årsredovisningen anger "
                 "under händelser efter räkenskapsårets slut att årsavgiften höjs med 6 % från "
                 "2026-05-01 och att ett nytt lån om 500 000 kr tas upp 2026-03-16. Något stambyte "
                 "finns varken i det utförda underhållet eller i planen.",
  view="Två balkonger åt skilda håll ger två helt olika utblickar. Vardagsrummets balkong vetter mot "
         "lummig grönska med Maria Magdalena kyrka som fond – på bilderna står trädkronorna i höjd med "
         "räcket. Sovrummets balkong öppnar sig över Van der Nootska palatset från 1600-talet och "
         "Södermalms takåsar. Mariatorget ligger runt hörnet, och Mariaberget, Monteliusvägen och "
         "Söder Mälarstrand nås på några minuters promenad.",
  light="Våning 5 av 6 med hiss i ett kulturmärkt tjugotalshus ritat av Birger Ljungar. Två balkonger "
       "åt skilda väderstreck innebär att bostaden har fönster åt mer än ett håll, vilket är det som "
       "avgör hur länge dagsljuset räcker över dagen. Annonsen beskriver 'ett generöst ljusinsläpp' "
       "med djupa fönsternischer och flera fönsterpartier i vardagsrummet, och även badrummets "
       "duschdel har ett högt placerat fönster. Två förbehåll: huset har sex våningsplan, så det "
       "finns en våning ovanför, och byrån anger inte exakt vilka väderstreck balkongerna vetter "
       "mot. Kontrollera båda vid visning.",
  light_rating="Mycket god",
  light_short="Näst översta våningen, två balkonger åt skilda håll, djupa fönsternischer",
  condition="Välhållen sekelskifteskänsla i tjugotalsstomme: fiskbensparkett genomgående, profilerade "
        "snickerier, djupa fönsternischer och en öppen spis som blickfång i genomgångsrummet. Köket "
        "byggdes om omkring 2013 och ligger i öppen anslutning till vardagsrummet, med vita luckor, "
        "arbetsbänk i trä, vitt kakel, öppna hyllplan och grått klinkergolv med golvvärme. Badrummet "
        "byggdes om och ut samtidigt: vitt kakel, mörk mosaik med golvvärme, separat duschdel med "
        "takdusch bakom glasparti, tvättmaskin och fönster. Sovrummet har garderobsvägg och egen "
        "balkong. Källarförråd ingår.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 19 september 2026 till 13 000 000 kr, <b>30 % över utgångspriset</b> på 10 000 000 kr – 185 700 kr/kvm för en 2,5:a om 70 kvm med två balkonger, hiss och öppen spis. Bostaden går inte att buda på och ingår inte i rangordningen. Den står kvar i rapporten därför att slutpriset nu är en datapunkt i Mariatorget, alltså i samma pool som Bellmansgatan 19 och Kvarngatan 22 värderas mot, och därför att den är en av de observationer modellen prövas emot. Riskerna nedan står kvar som de skrevs – de gällde bostaden och gäller den fortfarande, men de är nu köparens och inte era."),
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
     "intäkterna är årsavgifter ser ut som en av urvalets renaste strukturer, och är det också jämfört med "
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
  strengths=[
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
    "Maxbudet lämnar {ram_kvar}.",
  ],
  comparables=[
    ("Maria Prästgårdsgata 26", "3 rok", "67 kvm", "9 950 000 kr", "148 500 kr/kvm", "2026-08-26"),
    ("Hornsgatan 68", "3 rok", "76 kvm", "9 950 000 kr", "130 900 kr/kvm", "2026-08-19"),
    ("Hornsgatan 70", "2 rok", "76 kvm", "10 260 000 kr", "135 000 kr/kvm", "2026-08-07"),
    ("Sankt Paulsgatan 28B", "3 rok", "62 kvm", "8 300 000 kr", "133 900 kr/kvm", "2026-04-29"),
    ("Torkel Knutssonsgatan 29", "2 rok", "63 kvm", "8 300 000 kr", "131 700 kr/kvm", "2026-04-21"),
    ("Torkel Knutssonsgatan 31", "2 rok", "58 kvm", "6 800 000 kr", "117 200 kr/kvm", "2026-03-18"),
  ],
  price_reason="<b>Bostaden såldes den 19 september 2026 för 13 000 000 kr, 30 % över "
             "utgångspriset på 10 000 000 kr</b> – 185 700 kr/kvm. Den ingår inte i "
             "rangordningen. Modellens bedömning redovisas i avsnittet om sålda objekt och är "
             "räknad utan bostadens egen affär i poolen; resonemanget nedan är det som stod "
             "innan utfallet var känt, och det är avsiktligt lämnat orört. Utgångspriset "
             "publicerades sent i processen: när underlaget skrevs fanns inget alls. "
             "Runt Mariatorget har tvåor och treor om 58–76 kvm gått på "
             "117 200–148 500 kr/kvm de senaste sex månaderna, med tyngdpunkt kring 131 000–135 000 – "
             "alltså 15–20 % över Södermalms genomsnitt på 114 207 kr/kvm, vilket är normalt för just "
             "det här stråket. Uppåt talar två balkonger åt skilda håll, näst översta våningen med hiss, "
             "fungerande öppen spis, gjort kök och badrum, en förening som äger marken med låg skuld "
             "och lägsta räntekänsligheten bland de belånade – och själva adressen, som handlas i den "
             "övre halvan av Södermalm. Nedåt talar att bostaden i dag ger ett enda sovrum, att "
             "stammarna aldrig bytts i ett hus från 1929, att fasaden ska göras 2027 utan synlig "
             "finansiering och att avgiften redan höjts 6 %. Det tredje rummet finns ännu inte, "
             "och ska inte betalas som om det gjorde det.",
  renovation="Ingen kritisk eller omedelbar renovering. Kök och badrum är från omkring 2013 och "
             "fungerar, men börjar närma sig halva livslängden – räkna med en köksuppgradering inom "
             "fem till tio år. Den enda åtgärd vi rekommenderar på kort sikt är just den ni själva är "
             "bäst lämpade för: att återställa väggen mellan kök och det tidigare sovrummet enligt "
             "byråns alternativa planlösning och därmed göra bostaden till en riktig trea. Ickebärande "
             "regelvägg med dörr, el och ytskikt kostar 80–150 tkr i egen regi och höjer både "
             "användbarheten och andrahandsvärdet mer än den kostar. Kräver styrelsens godkännande.",
 ),

 dict(
  slug="hantverkargatan81", active=False, left_list_on="2026-09-17",
  name="Hantverkargatan 81",
  district="Kungsholmen, Stockholm",
  heading="3 rok, 84 + 1 kvm, sekelskiftestrea med söderbalkong",
  agent="Nestor Fastighetsmäkleri",
  url_booli="https://www.booli.se/bostad/419047",
  url_agency="https://nestorfastighetsmakleri.se/objekt/nestor-fastighetsmakleri-hantverkargatan-81-"
           "sekelskiftestrea-med-balkong-i-soder-och-kakelugn/",
  asking_price=12000000, living_area=84, secondary_area=1, rooms="3", fee=2637, running_costs=417,
  floor="4 tr (av minst 5 + vind)", lift="Ja", balcony="Ja, söderläge mot gården",
  build_year="1912",
  energy="D – 104 kWh/kvm/år",
  association="HSB Brf Karlsvik 208 i Stockholm", org_number="716417-5460",
  land="Äganderätt (Karlsvik 17 och Karlsvik 38 med tillhörande mark, förvärvade 1910)", owns_land=True,
  association_size="64 bostadsrätter (ca 5 390 kvm) + 9 lokaler med hyresrätt; totalyta ca 6 330 kvm. "
                   "100 medlemmar vid årsskiftet.",
  accounts_year="2025",
  forening=dict(sparande_kvm=201, skuld_kvm=1356, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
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
  maintenance_done="Rörstambyte 2003–2004, rökkanaler 2009, ny undercentral 2011, gårdsbjälklag 2012, "
                  "fasad mot gatan 2013, omputsning av fasaderna på Hantverkargatan 81–83 och "
                  "Karlsviksgatan samt plåttak, terrasser, balkonger och trapphus 2018, nya "
                  "stamventiler och stamspolning 2021, takstegar, OVK, översyn av taken samt "
                  "asbestsanering av källaren 2023, stamspolning och källarytskikt 2025. "
                  "Föreningen extraamorterade ett lån under 2025.",
  maintenance_plan="Årsredovisningen för 2025 skriver rakt ut: ”Det planerat inga större underhåll de "
                 "kommande 5 åren.” Mäklarens objektsblad säger något annat – att föreningen har "
                 "tagit in offert för hissrenovering på fyra hissar. De två uppgifterna går inte ihop "
                 "och måste redas ut före bud.",
  view="Vardagsrummets burspråk och sovrummen vetter mot Hantverkargatan; köket och balkongen mot "
         "innergården. Annonsen kallar gården lummig, men byråns egna balkongbilder visar en sluten, "
         "hårdgjord gård med putsade fasader och plåttak – ingen grönska syns. Grönskan finns i "
         "stället runt hörnet: Kronobergsparken, Rålambshovsparken och Norr Mälarstrands stråk.",
  light="Fönster åt två väderstreck – gata och gård – i ett sekelskifteshus med väl tilltagen takhöjd, "
       "speglade nischer och ett burspråk som ger vardagsrummet ljus från tre håll. Balkongen ligger i "
       "söderläge, vilket innebär att gatufasaden vetter mot norr; kontrollera det på plats. "
       "Bostaden ligger på fjärde trappan men inte högst upp – huset har vindslägenheter ovanför, och "
       "varken annonsen eller Booli anger husets totala antal våningar. Ni får därmed ett bra, men "
       "inte fritt, ljusläge: sikten går in i grannfasaderna över gatan snarare än ut över takåsarna.",
  light_rating="God",
  light_short="Högt upp men ej översta våningen, burspråk, fönster åt gata och gård",
  condition="Välbevarad sekelskiftesplan med genomgående fiskbensparkett, speglade nischer, burspråk och "
        "fungerande kakelugn. Två rymliga sovrum, helkaklat badrum med fönster, badkar och tvättpelare, "
        "samt separat gäst-WC. Köket är ljust och funktionellt med vita luckor och full maskinpark, "
        "men enkelt i utförandet och en självklar uppgradering.",
  risks=[
    ("Priset är hela er ram – och kommer att passeras", "Hög", "Utgångspriset på 12,0 Mkr motsvarar "
     "142 900 kr/kvm och är satt på marknadsnivå, inte som lockpris. Jämförbara treor på centrala "
     "Kungsholmen har gått på 141 000–155 000 kr/kvm sedan juni. En normal budgivning landar därmed "
     "över er ram – se prisbilden nedan – och då är ingenting avsatt för köket. Detta "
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
    ("Ingen grönska i utsikten", "Hög", "Balkongen vetter mot en sluten innergård utan "
     "synlig grönska på byråns egna bilder, och gatusidan är stenstad. Ert andra miljökriterium, "
     "natur i utsikten, uppfylls inte från bostaden, bara från kvarteret."),
    ("Självdrag i ett hus från 1912", "Medel", "Ventilationen är självdrag. OVK gjordes 2023, men självdrag i "
     "kombination med tätade fönster ger ofta undertryck och dålig luftomsättning i sovrummen. Fråga "
     "efter OVK-protokollet och om några åtgärdskrav kvarstår."),
    ("Andelstalen går inte ihop med avgiften", "Låg", "Andelstalet för årsavgift anges till 1,49382 %, vilket "
     "på 2025 års årsavgifter motsvarar cirka 2 518 kr/mån. Avin anger 2 637 kr, alltså 1,56 %. "
     "Skillnaden är liten, men be om förklaringen – den kan bero på en avgiftshöjning som inte syns i "
     "årsredovisningen."),
  ],
  strengths=[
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
  comparables=[
    ("Kungsholmsgatan 28", "3 rok", "84 kvm", "12 550 000 kr", "149 400 kr/kvm", "2026-06-11"),
    ("Sankt Göransgatan 78", "3 rok", "80 kvm", "11 850 000 kr", "148 100 kr/kvm", "2026-06-10"),
    ("Fridhemsgatan 66B", "3 rok", "75 kvm", "11 100 000 kr", "148 000 kr/kvm", "2026-07-08"),
    ("Scheelegatan 4", "3 rok", "79 kvm", "11 500 000 kr", "145 600 kr/kvm", "2026-07-07"),
    ("Bergsgatan 49", "3 rok", "82 kvm", "11 600 000 kr", "141 500 kr/kvm", "2026-06-03"),
    ("Kronobergsgatan 18", "3 rok", "84 kvm", "10 100 000 kr", "120 200 kr/kvm", "2026-07-02"),
  ],
  price_reason="Utgångspriset på 12,0 Mkr motsvarar 142 900 kr/kvm och är satt mitt i marknaden, inte "
             "under den. Centrala Kungsholmen – Kungsholmsgatan, Sankt Göransgatan, Fridhemsgatan, "
             "Scheelegatan, Bergsgatan – har betalat 141 500–149 400 kr/kvm för treor om 75–84 kvm "
             "sedan juni; Kronobergsgatan 18 på 120 200 kr/kvm är undantaget som visar spridningen "
             "inom stadsdelen. Bostaden hör hemma i den övre delen av det spannet: låg avgift, stark "
             "förening, söderbalkong, fungerande kakelugn och två riktiga sovrum. Nedåt talar att den "
             "inte ligger högst upp, att gården saknar grönska och att köket är enkelt. Den övre "
             "gränsen nedan går över er ram – inte för att bostaden inte är värd det, utan för att ramen "
             "tar slut först. Att bjuda till ramen och inte längre är i praktiken samma sak som "
             "att avstå.",
  renovation="Ingen kritisk renovering. Badrummet är helkaklat med fönster, badkar och tvättpelare och "
             "fungerar. Köket är fullt användbart men enkelt – en köksrenovering i egen regi kostar "
             "250–400 tkr och är ren uppsida. Problemet är att det inte finns någon plats för den "
             "kostnaden inom ramen om budgivningen går som förväntat.",
 ),

 dict(
  slug="torstenssonsgatan8", active=False, left_list_on="2026-09-17",
  name="Torstenssonsgatan 8",
  district="Östermalm, Stockholm",
  heading="3 rok, 77 kvm, 1800-talstrea i gatuplan med bygglov för uteplats",
  agent="Historiska Hem",
  url_booli="https://www.booli.se/annons/6225824",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-ostermalm-torstenssonsgatan-8-"
           "OBJ5PDMCGX2TJLVJSC4BV",
  asking_price=9900000, living_area=77, secondary_area=0, rooms="3", fee=5524, running_costs=555,
  floor="Gatuplan (ej angiven i annonsen)",
  lift="Ja, i föreningen", balcony="Nej – bygglov finns för uteplats mot gården",
  build_year="1890 (byggstart 1895 enligt annonsen, värdeår 1930)",
  energy="E – 117 kWh/kvm/år primärenergital",
  association="Brf Vinteraxet", org_number="716418-7911",
  land="Äganderätt", owns_land=True,
  association_size="28 lägenheter varav 25 med bostadsrätt och 3 med hyresrätt, i två hus om 5 "
                   "respektive 4 våningar. Totalyta 2 414 kvm, varav ca 1 756 kvm bostadsrättsyta. "
                   "Föreningen förvärvade fastigheten Lägret 2 den 2 september 2024.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-291, skuld_kvm=256, namnare="bostadsrattsyta", matt="netto",
                kalla="arsredovisning",
                anm="nettoskuld 0,45 Mkr pa 1 756 kvm; bruttoskulden ar 26,37 Mkr och "
                    "urvalets hogsta, men 25,92 Mkr av den ligger i kassan. Kassan ar "
                    "oronmarkt for det pagaende arbetet och bruttoskulden star kvar nar "
                    "den ar forbrukad - det ar en risk, och den star kvar som risk"),
  key_figures=[
    ("Skuld / kvm bostadsrättsyta", "15 015 kr"),
    ("Skuld / kvm totalyta", "10 922 kr"),
    ("Kassa och bank", "25,92 Mkr"),
    ("Nettoskuld (lån minus kassa)", "0,45 Mkr"),
    ("Nettoskuld / kvm bostadsrättsyta", "256 kr (0,45 Mkr på 1 756 kvm)"),
    ("Soliditet", "83,4 %"),
    ("Sparande / kvm totalyta", "-291 kr"),
    ("Räntekänslighet", "16,2 %"),
    ("Årsavgift / kvm bostadsrättsyta", "928 kr"),
    ("Genomsnittlig skuldränta", "ca 2,87 %"),
    ("Fastighetslån totalt", "26,37 Mkr"),
    ("Årets resultat", "-2 249 tkr"),
    ("Årsavgifternas andel av intäkter", "77,6 %"),
  ],
  maintenance_done="Under 2025 och 2026 genomförs en mycket omfattande upprustning av fastighetens "
                  "infrastruktur: stambyte (cirka två tredjedelar klart), byte av samtliga rörstammar "
                  "i källaren inklusive asbestsanering, nya elstigare i gatu- och gårdshus, nya "
                  "källarförråd, nytt tak på gårdshuset, cirkulerande varmvatten, renovering av "
                  "trapphusen samt två nya hissar. Fiber dras in 2026.",
  maintenance_plan="Styrelsen arbetar med en ny långsiktig underhållsplan; den nuvarande upprättades "
                 "2024. Efter det pågående programmet ligger iordningställande av innergården och "
                 "fönsterrenovering om ett till två år. Inga beslutade avgiftshöjningar.",
  view="Vardagsrummet vänder sig mot Torstenssonsgatan genom ett stort rundbågat fönster; matsalen "
         "och köket mot föreningens innergård, som är kullerstensbelagd med gräsytor och ett stort "
         "träd rakt utanför fönstren. Bygglovet gör att den gården kan bli er egen uteplats. Runt "
         "hörnet ligger Strandvägen och Djurgården.",
  light="Detta är urvalets tydligaste avvikelse från ert ljuskriterium: bostaden ligger i gatuplan, "
       "inte högst upp. Varken annonsen eller Booli anger något våningsplan, men beskrivningen – "
       "lägenheten var tidigare områdets mjölkbutik, med en i dag igensatt dörr rakt ut mot gatan – "
       "och bilderna på gården i ögonhöjd visar entydigt att det är bottenvåningen. Motvikterna är "
       "ovanligt starka: takhöjden är enorm för en trea, fönstren är storslagna och sitter i djupa "
       "nischer, det finns överljus över dörrarna, och rummen vetter åt två håll – gata i nordväst "
       "och gård. Bilderna visar mycket ljus, men de är tagna en sommardag. Gå på visning i november "
       "innan ni bestämmer er.",
  light_rating="Måttlig",
  light_short="Gatuplan, men 1800-talstakhöjd och stora fönster åt två håll",
  condition="Ovanligt välbevarad 1800-talsinteriör: spegeldörrar, överljus, stuckatur, höga fotlister och "
        "framtagna brädgolv i flera rum, samt en kakelugn i matsalens hörn (ej i bruk, ej trycktestad). "
        "Köket har originalskafferi, gasspis och diskmaskin men vinylmatta på golvet; badrummet har "
        "duschhörna och rosa våtrumsmatta. Nyinstallerad säkerhetsdörr. Bostaden fungerar som den är, "
        "men annonsens hela värdeargument bygger på en ombyggnad.",
  risks=[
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
  strengths=[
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
  comparables=[
    ("Grev Magnigatan 16B", "3 rok", "71 + 16 kvm", "14 650 000 kr", "206 300 kr/kvm", "2026-06-10"),
    ("Skeppargatan 45", "3 rok", "73 kvm", "13 350 000 kr", "182 900 kr/kvm", "2026-08-19"),
    ("Grevgatan 31", "3 rok", "71 kvm", "12 800 000 kr", "180 300 kr/kvm", "2026-08-24"),
    ("Narvavägen 20A", "3 rok", "70 kvm", "12 000 000 kr", "171 400 kr/kvm", "2026-06-17"),
    ("Styrmansgatan 6B", "3 rok", "84 kvm", "13 500 000 kr", "160 000 kr/kvm", "2026-08-20"),
    ("Riddargatan 20", "3 rok", "79 kvm", "10 700 000 kr", "135 400 kr/kvm", "2026-08-25"),
  ],
  price_reason="Kvarteret mellan Riddargatan, Skeppargatan och Narvavägen är ett av Östermalms dyraste: "
             "treor om 70–84 kvm har gått på 135 400–206 300 kr/kvm sedan juni, med tyngdpunkt kring "
             "160 000–180 000. Utgångspriset på 128 600 kr/kvm ligger under hela det spannet, och "
             "skillnaden är inte ett misstag – den är priset för gatuplanet, för ett badrum med "
             "våtrumsmatta, för ett kök med vinylmatta och gasspis, och för en förening mitt i ett "
             "tvåårigt ombyggnadsprogram. En rimlig rabatt mot normalplan i gott skick är 20–25 %, "
             "vilket är den rabatt jämförelserna bär. Budgivningen stod på 10,05 Mkr efter sexton "
             "dagar. Notera att den ombyggnad annonsen bygger hela sitt värdeargument på ska rymmas "
             "inom samma ram som budet.",
  renovation="Ingen kritisk eller omedelbar renovering – bostaden är fullt beboelig som den är. Men "
             "annonsen säljer en potential, inte ett färdigt hem, och den potentialen kostar: att "
             "flytta köket till rummet intill vardagsrummet, bygga ett större badrum i hallens "
             "garderobsdel, göra om det nuvarande badrummet till tvättstuga och öppna dörren mot "
             "gården enligt bygglovet är sammantaget 0,8–1,5 Mkr även med mycket eget arbete, "
             "eftersom vatten, avlopp och våtrum kräver behörig entreprenör. Räkna med den kostnaden "
             "när ni sätter ert tak. Kakelugnen måste trycktestas innan den får eldas.",
 ),

 dict(
  slug="pipersvag165",
  name="Pipers väg 165",
  district="Bergshamra, Solna",
  heading="3 rok, 108 + 16 kvm i två plan med snedtak och takfönster",
  agent="Bjurfors Solna Sundbyberg",
  # Booli moved the advert to a property id on 2026-09-18; the old listing url
  # no longer answers. The address is the same and the page points at the same
  # property.
  url_booli="https://www.booli.se/bostad/4553017",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/solna/bergshamra/pipers-vag-165",
  asking_price=9250000, living_area=108, secondary_area=16, rooms="3", fee=6721, running_costs=None,
  floor="2 av 2 (bostaden går över två plan)", lift="Ja", balcony="Ja, mot trädgården",
  build_year="1940 (totalombyggt 2017–2018)",
  energy="E – primärenergital 115 kWh/kvm/år mot nybyggnadskravet 75 (specifik "
         "energianvändning 154). Fjärrvärme, radonmätning och OVK utförda, åtgärdsförslag "
         "lämnade. Deklarationen är från 2020-12-18 och giltig till 2030-12-18. "
         "Klassbokstaven står inte i sammanfattningen utan är beräknad av oss ur "
         "förhållandet mellan primärenergitalet och kravet.",
  association="BRF Brunnsvikens Park", org_number="769633-2753",
  land="Äganderätt (friköpt)", owns_land=True,
  association_size="21 lägenheter, inga hyresrätter. Totalyta 1 896 kvm. Föreningen bildades 2016 och "
                   "lägenheterna färdigställdes för inflyttning 2017–2018.",
  accounts_year="2024/2025",
  forening=dict(sparande_kvm=101, skuld_kvm=7637, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="rakenskapsaret 2024-07-01--2025-06-30. 14,48 Mkr hos Swedbank, varav "
                    "9,48 Mkr med villkorsandring inom ett ar, mot 0,41 Mkr i kassan"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "7 637 kr (2023/24: 7 758 kr)"),
    ("Räntebärande skuld totalt", "14,48 Mkr hos Swedbank på 2,45–2,75 %; 4,74 Mkr "
     "villkorsändrades i oktober 2025 och 4,74 Mkr i april 2026"),
    ("Kassa", "0,41 Mkr"),
    ("Soliditet", "89 %"),
    ("Räntekänslighet", "9,74 %"),
    ("Genomsnittlig skuldränta", "3,12 %"),
    ("Sparande / kvm totalyta", "101 kr (2023/24: 54 kr)"),
    ("Årsavgift / kvm", "784 kr"),
    ("Antal lägenheter", "21, om totalt 1 896 kvm"),
    ("Överlåtelseavgift", "1 480 kr"),
  ],
  maintenance_done="Fastigheten byggdes om i sin helhet 2016–2018. Därefter redovisar föreningen "
                  "stamspolning 2026, slipning och lackning av entréporten 2025, OVK och "
                  "hissbesiktning 2024, hissbesiktning 2023 och omlackering av annexets ytterdörrar "
                  "2022.",
  maintenance_plan="Föreningen har en underhållsplan från 2021 som sträcker sig till 2070, men den "
                 "är inte publicerad. Bokslutet nämner stamspolning våren 2026 och ingen plan för "
                 "fönsterbyte, trots att fastigheten har tvåglasfönster och energiklass E.",
  view="En av urvalets grönaste närmiljöer. Balkongen vetter ut över "
         "föreningens egen trädgård med pergola, fruktträd, odlingslådor och stora gräsytor, och "
         "byråns bild från balkongen visar trädkronor i hela blickfånget. Runt knuten ligger "
         "Brunnsviken, Bergianska trädgården, Hagaparken och Nationalstadsparken. Detta är den enda "
         "adressen i urvalet där grönskan är park och natur snarare än gata och gård.",
  light="Entréplanet har 2,90 m takhöjd och en öppen planlösning där kök och vardagsrum går i fil"
        " med fönster åt flera håll och balkongdörr mot trädgården; byråns bilder visar direkt "
        "sol djupt in i rummen. Övervåningen ligger under snedtak med takfönster och ger den "
        "vindsvåningskaraktär ni efterfrågar. Byggnaden är låg och omgiven av stora träd, vilket "
        "ger ett mjukt, grönt ljus men ingen öppen utsikt, och innebär att lövverket skuggar "
        "sommartid – kontrollera på plats vad det betyder i juli respektive november. Balkongen "
        "har eftermiddags- och kvällssol.",
  light_rating="God",
  light_short="Två plan, 2,90 m takhöjd, snedtak med takfönster, fönster åt flera håll",
  condition="Genomgående hög standard från ombyggnaden 2017–2018 och därefter ytterligare renoverad: "
        "Ballingslöv-kök med fristående köksö, bänkskiva i kompositsten och Mora Rexx-blandare, två "
        "badrum med golvvärme – ett med dusch och tvättmöjligheter på entréplan, ett med både badkar "
        "och dusch på övervåningen – samt inredd klädkammare. Bostaden behöver ingenting.",
  risks=[
    ("Objektet är inte till salu, och underlaget är tunt", "Hög", "Bjurfors listar bostaden som ”På förhand”, "
     "vilket innebär att den kan komma att säljas men inte ligger ute. Varken pris eller "
     "driftkostnad är publicerade. Föreningens årsredovisning för 2024/25 ligger i mäklarens "
     "valv och är läst. Månadsavgiften är publicerad – på Booli, inte på byråns sida – och "
     "är <b>6 721 kr</b>, alltså 720 kr/kvm och år, vilket placerar objektet i urvalets dyrare "
     "halva."),
    ("Tunn och svårbedömd marknad", "Hög", "Hela Bergshamra registrerade 18 slutpriser på två månader. "
     "Beståndet är i huvudsak 1940- och 1960-talshus som handlas på 50 000–79 000 kr/kvm. Ett "
     "genomrenoverat premiumobjekt i ett litet bestånd har därmed ett litet köparunderlag: den enda "
     "jämförbara försäljningen på gatan i det övre skiktet, Pipers väg 6, gick 11,1 % under "
     "utgångspriset. Det som är en fördel när ni köper är en nackdel när ni ska sälja."),
    ("Liten och ung förening", "Hög", "21 lägenheter delar på allt; ett bortfall motsvarar cirka 4,8 %. "
     "Föreningen bildades 2016 och har ingen historik att bedöma. Skulden om 14,48 Mkr motsvarar "
     "cirka 7 640 kr/kvm totalyta – bland urvalets högsta, och utan någon redovisad kassa som "
     "balanserar den. Brf Ankaret 23 på Alströmergatan 35 ligger högre, men där går siffran "
     "åtminstone att läsa i en årsredovisning."),
    ("Energiklass E och tvåglasfönster i ett hus från 1940", "Hög", "Ombyggnaden 2017–2018 gick uppenbarligen "
     "inte på fönstren. Ett fönsterbyte i ett 1940-talshus med bevarad karaktär är dyrt, och det "
     "finns inte i någon publicerad underhållsplan. <b>Deklarationen är läst</b>, och den "
     "bekräftar klassen: primärenergital 115 mot "
     "nybyggnadskravet 75, alltså drygt halva vägen till klass F, i en byggnad som byggdes om för "
     "åtta år sedan. Åtgärdsförslag har lämnats i deklarationen; vilka de är framgår inte av "
     "sammanfattningen, och de är värda att fråga efter."),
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
  strengths=[
    "En av urvalets grönaste utblickar, och den enda adressen där "
    "grönskan är park och natur: egen trädgård med fruktträd utanför balkongen, Brunnsviken, "
    "Bergianska trädgården och Nationalstadsparken runt knuten.",
    "108 + 16 kvm över två plan med 2,90 m takhöjd – urvalets största bostad, och den ger både "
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
  comparables=[
    ("Pipers väg 6", "5 rok", "107 kvm", "12 000 000 kr", "112 100 kr/kvm", "2026-06-03"),
    ("Pipers väg 77", "4 rok", "100 kvm", "8 725 000 kr", "87 300 kr/kvm", "2026-04-30"),
    ("Violstigen 3", "4 rok", "161 kvm", "11 050 000 kr", "87 000 kr/kvm", "2025-11-11"),
    ("Pipers väg 165 (2 rok, samma förening)", "2 rok", "43 kvm", "3 550 000 kr",
     "83 300 kr/kvm", "2025-07-15"),
    ("Ripstigen 6", "4 rok", "90 kvm", "7 095 000 kr", "78 800 kr/kvm", "2026-05-11"),
    ("Carl Malmstens väg 20", "4 rok", "89 kvm", "6 900 000 kr", "77 500 kr/kvm", "2026-05-13"),
  ],
  price_reason="Utgångspriset är 9 250 000 kr. Bedömningen görs ur jämförbara försäljningar. "
             "Bergshamras allmänna bestånd om 85–100 kvm har gått på 50 300–87 300 kr/kvm det "
             "senaste året. Brf Brunnsvikens Park ligger i det övre skiktet: en tvåa i samma "
             "förening gick på 83 300 kr/kvm i juli 2025, och stora lägenheter handlas normalt något "
             "lägre per kvadratmeter än små. Pipers väg 6 på 112 100 kr/kvm är den enda noteringen "
             "över 100 000 och gick samtidigt 11,1 % under utgångspriset – vi lutar oss inte mot den. "
             "Avgiften är 6 721 kr i månaden, och modellen räknar med den.",
  renovation="Ingen renovering alls behövs. Bostaden är genomrenoverad 2017–2018 med påkostade "
             "materialval, två badrum med golvvärme och ett kök som inte behöver röras. Den enda "
             "post vi ser framför oss ligger hos föreningen och inte hos er: tvåglasfönstren och "
             "energiklass E pekar mot ett fönsterprojekt som ännu inte är planerat.",
 ),

 dict(
  slug="disponentgatan6",
  name="Disponentgatan 6",
  district="Lilla Essingen, Stockholm",
  heading="3 rok, 86 kvm, vindsvåning 6 av 6",
  agent="Erik Olsson Fastighetsförmedling",
  url_booli="https://www.booli.se/bostad/588513",
  url_agency="https://www.erikolsson.se/homes/Lagenhet-3rum-Disponentgatan-6-Lilla-Essingen-"
           "Stockholm-kommun-6011186",
  asking_price=None, living_area=86, secondary_area=0, rooms="3", fee=5613, running_costs=583,
  floor="6 av 6", lift="Ja", balcony="Ja, balkong i soligt läge mot Mälaren",
  build_year="1932 (total ombyggnad 1986)",
  energy="D – 116 kWh/kvm/år (deklaration 2019-10-24, giltig till 2029-10-24)",
  association="Brf Montebello 1", org_number="769606-4539",
  land="Äganderätt – friköpt mark (fastigheten Montebello 1)", owns_land=True,
  association_size="27 bostadslägenheter (26 bostadsrätter, 1 hyresrätt om 62 kvm) + 1 lokal om "
                   "332 kvm uthyrd till ICA-handlare. Bostadsrättsyta 1 911 kvm, lokalyta 332 kvm, "
                   "taxerad total yta 2 389 kvm. Lägenhetsfördelning: 20 tvåor, 6 treor, 1 fyra. "
                   "Föreningen bildad 2000, förvärvade fastigheten 2006.",
  accounts_year="2025",
  forening=dict(sparande_kvm=626, skuld_kvm=3794, namnare="bostadsrattsyta", matt="netto",
                kalla="arsredovisning",
                anm="nettoskuld; bruttoskulden ar 4 710 kr/kvm"),
  key_figures=[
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
  maintenance_done="Huset genomgick 1986 en total ombyggnad där <b>samtliga V/A-stammar och "
                  "elledningar byttes</b> – stambytet är alltså gjort, för 40 år sedan. "
                  "Fjärrvärmeundercentralen byttes i sin helhet 2014 liksom frånluftsfläkten, och "
                  "belysningen konverteras löpande till LED sedan 2015. Under 2025 renoverades "
                  "hissen med nya nollvoltskontakter på varje våningsplan, källargången ommålades, "
                  "gården vid Icas lastkaj fick ny asfalt och Icas obligatoriska OVK genomfördes. "
                  "I lägenheten är kök och samtliga ytskikt totalrenoverade 2015, badrumsinredningen "
                  "utbytt 2016 och kyl och frys utbytta 2020.",
  maintenance_plan="Föreningen upprättade under 2025 en underhållsplan enligt K3 som omfattar 50 år. "
                 "Styrelsen skriver att <b>inga större renoveringar är planerade under 2026</b>. "
                 "Det som faktiskt händer 2026 är administrativt: ny ekonomisk förvaltare från "
                 "1 januari (Fastighetsskötsel AB tillsammans med Nordstaden Stockholm AB) och "
                 "övergång till K3-regelverket. Hela lånestocken om 9,0 Mkr villkorsändras dock i "
                 "januari 2026 och redovisas därför som kortfristig skuld.",
  view="Vindsvåningen ligger högst upp i huset med balkongen mot Mälaren: glittrande vatten, "
         "trädkronor, färgglada takåsar och Essingeledens broar i fonden. Lilla Essingen är i "
         "praktiken en park med hus på – strandpromenaden, badbryggorna och Essingeparken ligger "
         "hundra meter bort, och byråns egna bilder visar pilträd som hänger ut över vattnet vid "
         "bryggan nedanför. Utblicken kombinerar vatten och grönska.",
  light="Högst upp i huset, med hiss ända upp. Annonsen beskriver "
       "'stora fönsterpartier i två väderstreck', djupa fönsternischer och en balkong i soligt läge; "
       "köket har två stora fönsterpartier, båda sovrummen stora fönsterpartier, och badrummet "
       "dagsljus genom ett generöst takfönster – i praktiken ljus i varje rum utom hallen. "
       "Kombinationen översta våningen, två väderstreck och fri sikt över vatten åt minst ett håll "
       "är det som gör ljuset till urvalets toppskikt. Mäklaren anger också 'tyst läge och skyddad "
       "från insyn', vilket är rimligt när ingenting står högre. Två saker att kontrollera på plats: "
       "exakt vilka två väderstreck det rör sig om, och hur mycket av ytan som ligger under snedtak. "
       "Notera också att energideklarationen anger sju våningsplan ovan mark medan annonsen anger "
       "våning 6 av 6 – be om besked om vad som ligger ovanför bostaden.",
  light_rating="Utmärkt",
  light_short="Översta våningen, fönster åt två väderstreck, balkong mot vattnet, takfönster i badrum",
  condition="Smakfullt renoverad och inflyttningsklar. Köket och samtliga ytskikt gjordes om 2015: "
        "vita luckor, liggande kakel, bänkskiva i marmor, köksö med plats för tre barstolar, "
        "vinkyl och integrerad diskmaskin, kyl och frys. Badrummet har grönt klinkergolv med "
        "golvvärme, dusch med glasvägg, tvättmaskin med arbetsbänk och dagsljus genom takfönster; "
        "inredningen byttes 2016. Ekparkett i vardagsrum och båda sovrummen, platsbyggda garderober "
        "med skjutdörrar, källarförråd. Öppen planlösning mellan kök och vardagsrum. Bostaden är en "
        "av bara sex treor i föreningen – de övriga tjugo lägenheterna är tvåor. Notera att "
        "annonsen ännu bara innehåller balkong-, fasad- och områdesbilder – ingen enda interiörbild "
        "är publicerad, så skicket är beskrivet av mäklaren och inte visat.",
  risks=[
    ("Hela lånestocken villkorsändras i januari 2026", "Hög", "De två Swedbanklånen – 5,0 Mkr bundet till "
     "2026-01-23 till <b>1,130 %</b> och 4,0 Mkr bundet till 2026-01-28 till 2,458 % – ger en "
     "snittränta på 1,72 %, urvalets lägsta – men bara 0,3 procentenheter under Brf Vakteln 4-5 och Brf Ankaret 23, som båda ligger strax över två procent. Den räntan är på väg bort: hela "
     "skulden redovisas som kortfristig och förvaltningsberättelsen anger att januarilånet "
     "villkorsändras till tre månaders räntebindning. Går snitträntan till 3,25 % ökar "
     "räntekostnaden med cirka 138 tkr per år. Det är den enskilt viktigaste siffran att fråga om, "
     "men proportionerna är beskedliga: räntekänsligheten är 6,1 % per procentenhet, och 2025 års "
     "överskott på 1,03 Mkr täcker höjningen mer än sju gånger om utan att avgiften behöver röras."),
    ("Hög avgift – men nu förklarad", "Medel", "767 kr/kvm och år hör till urvalets högsta avgifter – nio föreningar ligger över eller strax under. "
     "Årsredovisningen visar varför, och förklaringen är gynnsam snarare än oroande: föreningen "
     "tar medvetet in mer än den behöver och använder överskottet till att amortera 1,0 Mkr per år "
     "(både 2024 och 2025) och till ett sparande på 626 kr/kvm – urvalets högsta. Skulden har fallit "
     "från 6 490 till 4 710 kr/kvm bostadsrättsyta i fyra steg sedan 2022. Ni betalar alltså inte "
     "för höga kostnader utan för snabb skuldnedbetalning. Det är ändå en verklig månadskostnad ni inte kan förhandla bort."),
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
  strengths=[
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
    "Maxbudet lämnar {ram_kvar}.",
  ],
  comparables=[
    ("Luxgatan 11", "3 rok", "81 kvm", "9 625 000 kr", "118 800 kr/kvm", "2026-06-12"),
    ("Primusgatan 20", "4 rok", "97 kvm", "10 495 000 kr", "108 200 kr/kvm", "2026-06-10"),
    ("Primusgatan 108", "3 rok", "96 kvm", "12 035 000 kr", "125 400 kr/kvm", "2026-04-16"),
    ("Luxgatan 11", "3 rok", "73 kvm", "7 650 000 kr", "104 800 kr/kvm", "2026-04-28"),
    ("Disponentgatan 6 (samma hus)", "3 rok", "72 kvm", "6 600 000 kr", "91 700 kr/kvm", "2026-03-22"),
    ("Disponentgatan 6 (samma hus)", "3 rok", "81 kvm", "8 200 000 kr", "101 200 kr/kvm", "2025-12-03"),
  ],
  price_reason="Inget utgångspris är publicerat, så bedömningen görs helt ur slutpriser. Lilla "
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
             "amortering. Kvar som prisdämpare står avgiften i sig och ränteomsättningen i januari 2026.",
  renovation="Ingen kritisk och ingen omedelbar renovering. Köket och ytskikten är från 2015 och "
             "badrumsinredningen från 2016 – båda har alltså ett drygt decennium kvar innan de "
             "ens är aktuella. För ett händigt par finns här ingen uppenbar uppsida att renovera "
             "fram; det är i stället ett objekt där ni betalar för att slippa. Den enda posten vi "
             "ser är föreningens och ligger 10–20 år bort: stammarna från 1986.",
 ),
 dict(
  slug="ekhagsvagen12", added_on="2026-09-17", active=False, left_list_on="2026-10-11",
  name="Ekhagsvägen 12",
  district="Ekhagen, Stockholm",
  heading="4 rok, 101 kvm, etagevåning 1–2 av 3",
  agent="Mäklarhuset Stockholm Innerstan",
  url_booli="https://www.booli.se/annons/6272336",
  url_agency="https://www.maklarhuset.se/bostad/sverige/stockholm/stockholm/ekhagsvagen/676317",
  asking_price=9500000, living_area=101, secondary_area=0, rooms="4", fee=6612, running_costs=1102,
  floor="1+2 av 3", lift="Ja", balcony="Ja, balkong mot Lilla Värtan",
  build_year="1935 (arkitekt Björn Hedvall)",
  energy="E – 132 kWh/kvm/år primärenergital (deklaration 2019-07-03, giltig till 2029-07-03)",
  association="Brf Ekhagentolv", org_number="769603-7535",
  land="Äganderätt – föreningen äger marken (fastigheten Ekollonet 1, förvärvad 2001)", owns_land=True,
  association_size="22 bostadsrätter och 6 lokaler som hyrs ut som förråd till medlemmar. "
                   "Ekonomisk förvaltning SBC. Tre garageplatser, samtliga uthyrda.",
  accounts_year="2025",
  forening=dict(sparande_kvm=332, skuld_kvm=8350, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 350 kr"),
    ("Soliditet", "46 %"),
    ("Sparande / kvm totalyta", "332 kr"),
    ("Räntekänslighet", "9,52 %"),
    ("Årsavgift / kvm bostadsrättsyta", "877 kr"),
    ("Genomsnittlig skuldränta", "2,82 %"),
    ("Årets resultat", "+192 104 kr"),
    ("Årsavgifternas andel av intäkter", "92,5 %"),
  ],
  maintenance_done="Stambyte V/A och byte av elstigar 2004. Bergvärme 2006, uppdaterad 2020. "
                  "Dränering 2011. Fasad-, balkong-, tak- och fönsterrenovering 2017. Tvättstuga "
                  "2021, energiutredning och yttre målning av fönster och dörrar 2023. Under 2024 "
                  "byttes värmesystemet: gaspannan togs bort och ersattes av två luft-vatten"
                  "värmepumpar, tvättstugan energieffektiviserades och trapphusfönstren tätades. "
                  "Stamspolning 2025, trapphusrenovering med nya armaturer 2026. Föreningen anger "
                  "att 2024 års åtgärder sänkt energiförbrukningen med 30–35 %.",
  maintenance_plan="Fönstren energieffektiviseras hösten 2026 – det är nästa post och den enda "
                 "beslutade. Inga beslutade avgiftsförändringar (avstämt med styrelsen "
                 "2026-09-02). Månadsavgiften <b>sänktes</b> med 18 % den 1 januari 2025.",
  view="Det mest sjönära huset i Ekhagen, med fri utsikt rakt över Lilla Värtan. Utanför porten "
         "ligger Nationalstadsparken med Ekhagens ekskogar, skogsstigar, stränder och klippor; "
         "bad och kajakpaddling nås på några minuter och båtklubbarna tar emot ansökningar om "
         "båtplats. Bergianska trädgården, Stora Skuggan och Brunnsviken ligger inom promenad"
         "avstånd. Detta är urvalets mest utpräglade natur- och vattenläge tillsammans med "
         "Pipers väg 165 – men det ligger också längst från innerstaden.",
  light="Hörnlägenhet i två plan. Det övre planet bär de sociala ytorna, där ett stort "
       "fönsterburspråk vetter rakt mot vattnet och gör Lilla Värtan närvarande inne i "
       "bostaden; därifrån nås balkongen. Det nedre planet har entré, allrum, det större "
       "sovrummet med vattenutsikt och ett andra sovrum. Ljuset är alltså gott där det räknas, "
       "men bostaden ligger <b>inte</b> högt: Booli anger våning 1 av 3 och mäklaren 1+2 av 3. "
       "Det är fri sikt över vatten som ger ljuset, inte höjden. Kontrollera vid visning hur "
       "mycket direkt sol balkongen och burspråket får över dagen – läget är österut mot Lilla "
       "Värtan, vilket ger morgonsol snarare än kvällssol.",
  light_rating="Mycket god",
  light_short="Fönsterburspråk och balkong rakt mot vattnet, men våning 1+2 av 3",
  condition="Välplanerad och snyggt renoverad etagevåning. Övre plan har kök och vardagsrum i öppen "
        "planlösning med platsbyggd bokhylla och skorstensfri etanolkamin, stilrent kök med "
        "induktionshäll, ugn och integrerad diskmaskin, samt ett helkaklat badrum med duschhörna "
        "och golvvärme. Nedre plan har entré med stengolv, allrum, två sovrum, walk-in-closet "
        "och ett andra helkaklat badrum med dusch och tvättmaskin. Två separata källarförråd. "
        "Bostaden kräver ingen renovering.",
  risks=[
    ("Två sammanslagna bostadsrätter, inte en", "Hög", "Mäklaren anger att lägenhet 2011 är "
     "uppmätt till 51 kvm och lägenhet 2021 till 50 kvm, och att lägenhetsförteckningen upptar "
     "<b>två</b> objekt om 2 rum och kök på 47 kvm vardera. Insatsandelen anges som 3,84 % + "
     "3,84 %. Ni köper alltså formellt två bostadsrätter som nyttjas som en. Det påverkar "
     "pantsättning, avgiftsuttag, framtida försäljning och vad som gäller om föreningen någon "
     "gång vill se dem separerade. Begär skriftligt besked från styrelsen om sammanslagningen "
     "är godkänd och dokumenterad, och kontrollera hur banken ser på två panter."),
    ("Hög skuld per kvadratmeter och tunn soliditet", "Hög", "8 350 kr/kvm bostadsrättsyta och en "
     "räntekänslighet på 9,52 % – en procentenhets högre ränta kräver nästan tio procents "
     "avgiftshöjning. Soliditeten är 46 %. Snitträntan är i dag 2,82 %, alltså nära botten av "
     "vad den kan bli. Avgiften sänktes visserligen 18 % 2025 och resultatet vände till "
     "+192 tkr, men marginalen är inte stor."),
    ("Fönsterprojekt hösten 2026 utan redovisad finansiering", "Medel", "Föreningen går vidare "
     "med energieffektivisering av fönstren hösten 2026. Sparandet ligger på 332 kr/kvm totalyta "
     "och yttre fonden på 1,05 Mkr. Fråga styrelsen vad projektet är budgeterat till och om det "
     "ska lånefinansieras – med 8 350 kr/kvm i skuld är det inte självklart att det ryms."),
    ("Bostaden ligger inte högt", "Medel", "Våning 1+2 av 3. Ljuset kommer från burspråket och "
     "den fria sikten över vattnet, inte från höjd. För ett par som uttryckligen söker översta "
     "eller näst översta våningen är detta objektets tydligaste avvikelse från kravlistan."),
    ("Läget ligger utanför innerstaden", "Låg", "Ekhagen är en tunn delmarknad – underlaget "
     "räcker knappt till sex månader – och avståndet till city är längre än för allt annat i "
     "urvalet utom Pipers väg 165 och Mjölnarvägen 26. Det är priset för naturläget."),
  ],
  strengths=[
    "Föreningen äger marken (fastigheten Ekollonet 1).",
    "Fri utsikt rakt över Lilla Värtan från det mest sjönära huset i Ekhagen – vatten, "
    "grönska och Nationalstadsparken direkt utanför porten.",
    "101 kvm med fyra rum, två helkaklade badrum och walk-in-closet.",
    "Månadsavgiften sänktes 18 % den 1 januari 2025, och resultatet vände till +192 tkr.",
    "Värmesystemet bytt 2024: gaspannan borta, två luft-vattenvärmepumpar in, energi"
    "förbrukningen ned 30–35 % enligt föreningen.",
    "De dyra posterna är gjorda: stambyte 2004, fasad, balkong, tak och fönster 2017, "
    "bergvärme 2006 och 2020.",
    "Inflyttningsklar – ingen renovering krävs.",
  ],
  price_reason="Utgångspriset på 9 500 000 kr motsvarar 94 100 kr/kvm boarea, vilket är lågt i "
             "kronor per kvadratmeter jämfört med allt annat i urvalet. Det speglar läget: "
             "Ekhagen och Norra Djurgården handlas väsentligt under innerstadsnivå, och "
             "jämförelseobjekten kommer också därifrån. Det som talar upp är det sjönära läget, "
             "de 101 kvadratmetrarna, två badrum och ett skick som inte kräver någonting. Det "
             "som talar ned är skuldsättningen på 8 350 kr/kvm, att bostaden ligger på plan 1+2 "
             "av 3, och framför allt att köpet formellt avser två bostadsrätter. Den sista "
             "punkten är inte prissatt i modellen – den ser 101 kvm som 101 kvm – och bör vägas "
             "in innan bud läggs.",
  renovation="Ingen. Båda badrummen är helkaklade och det ena har golvvärme, köket är "
             "renoverat och ytskikten är genomgående nya. För ett händigt par finns här ingen "
             "uppsida att renovera fram; föreningens fönsterprojekt hösten 2026 är den enda "
             "post som ligger framför.",
 ),
 dict(
  slug="eknasvagen8b", added_on="2026-09-17", active=False, left_list_on="2026-09-28",
  name="Eknäsvägen 8B",
  district="Stora Essingen, Stockholm",
  heading="4 rok, 89 kvm, gavellägenhet 3 av 3",
  agent="Wallin & Co Fastighetsmäklare",
  url_booli="https://www.booli.se/annons/6229300",
  url_agency="https://wallinco.se/till-salu/eknasvagen-8-b-2-tr-gs2-r6k/",
  asking_price=8495000, living_area=89, secondary_area=0, rooms="4", fee=6760, running_costs=664,
  floor="3 av 3", lift="Nej", balcony="Ja, stor balkong med sjöutsikt och eftermiddagssol",
  build_year="1941 (energideklarationen anger nybyggnadsår 1939)",
  energy="E – 120 kWh/kvm/år primärenergital (deklaration giltig till 2029-02-26)",
  association="Brf Vridmaskinen 3", org_number="716418-1674",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="16 medlemmar vid årets slut – en av urvalets minsta föreningar; bland de redovisade är bara Brf Saltsjöns Hamnkontor (Mjölnarvägen 26) mindre. "
                   "Gemensam tvättstuga, två cykelrum, två garage och fem extraförråd. Ett garage "
                   "hyrs ut som lager och ger löpande hyresintäkter.",
  accounts_year="2025",
  forening=dict(sparande_kvm=286, skuld_kvm=5429, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 429 kr"),
    ("Soliditet", "31 %"),
    ("Sparande / kvm totalyta", "286 kr"),
    ("Räntekänslighet", "5,68 %"),
    ("Årsavgift / kvm bostadsrättsyta", "956 kr"),
    ("Genomsnittlig skuldränta", "2,48 %"),
    ("Årets resultat", "−30 342 kr"),
    ("Årsavgifternas andel av intäkter", "88,8 %"),
  ],
  maintenance_done="Huset är stambytt och fasadrenoverat enligt mäklaren. Uppvärmningen sker med "
                  "fjärrvärme och bergvärmepump. Under 2025 amorterades 260 000 kr och samtliga "
                  "lån omförhandlades till lägre ränta; avgasaren till värmepumpen byttes.",
  maintenance_plan="Årsredovisningen redovisar inga beslutade större projekt. Med sexton medlemmar "
                 "och en soliditet på 31 % är det värt att begära underhållsplanen innan bud – "
                 "underlaget i årsredovisningen är kortfattat.",
  view="Gavellägenhet högst upp med strålande sjöutsikt över Mälaren och omgivande grönska. "
         "Fastigheten ligger på en mindre gata utan genomfartstrafik. Badplats, båthamn och "
         "Tvärbanan nås till fots; Stora Essingen ger skärgårdskänsla innanför tullarna med "
         "klippor och småbåtshamn. Utblicken kombinerar vatten och grönska, men huset saknar hiss.",
  light="Det här är urvalets tydligaste ljuslägenhet vid sidan av vindsvåningarna: gavelläge högst "
       "upp i huset med <b>fönster i tre väderstreck</b>, högt och fritt läge utan insyn, takhöjd "
       "om cirka 270 cm och stora fönsterpartier. Den stora balkongen har eftermiddags- och "
       "kvällssol. Tre väderstreck är mer än något annat objekt i urvalet erbjuder, och det är "
       "en egenskap som inte går att bygga in i efterhand. Motvikten är att huset saknar hiss "
       "och att våning 3 av 3 nås till fots.",
  light_rating="Utmärkt",
  light_short="Gavel högst upp, fönster i tre väderstreck, sjöutsikt, stor balkong",
  condition="Vardagsrum och matrum i öppen anslutning med fungerande öppen spis, fiskbensparkett och "
        "bevarade tidstypiska detaljer – fönster med spanjoletter och fönsterbänkar i marmor. "
        "Tre bra sovrum, varav ett med fransk balkong. Badrummet har fönster, dusch och "
        "tvättmaskin; separat wc i anslutning till hallen. <b>Köket är rymligt men har äldre "
        "inredning</b>, och mäklaren anger uppfräschningsbehov i bostaden som helhet. Det är "
        "alltså ett objekt för ett par som vill sätta egen prägel – vilket ni har sagt att ni "
        "vill.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 26 september 2026 till "
     "11 100 000 kr, <b>30,7 % över utgångspriset</b> på 8 495 000 kr – 124 700 kr/kvm. "
     "Bostaden går inte att buda på och står nedtonad på sin plats i rangordningen. "
     "Slutpriset är nu en datapunkt på Stora Essingen, samma pool som Badstrandsvägen 26 "
     "värderas mot, och en av de observationer modellen prövas emot. Riskerna nedan står kvar "
     "som de skrevs – de gällde bostaden och gäller den fortfarande, men de är nu köparens och "
     "inte era."),
    ("Ingen hiss till våning 3 av 3", "Medel", "Huset har ingen hiss. Det drar ned värdet i "
     "modellen, det gör vardagen tyngre med matkassar och cykel, och det är inte något som går "
     "att renovera bort i ett hus från 1941 med sexton medlemmar att dela kostnaden på."),
    ("Sexton medlemmar och 31 % soliditet", "Medel", "Föreningen är en av urvalets minsta. "
     "Varje oförutsedd post fördelas på få personer, och soliditeten på 31 % ger "
     "tunn buffert. Skulden ligger på 5 429 kr/kvm, i mitten av fältet, och räntekänsligheten på "
     "5,68 % är rimlig – men underlaget i årsredovisningen är kortfattat och innehåller ingen "
     "underhållsplan. Begär den."),
    ("Avgiften är hög i förhållande till föreningens storlek", "Medel", "956 kr/kvm och år är "
     "en av urvalets högre årsavgifter per kvadratmeter, och 6 760 kr/mån för 89 kvm. Resultatet "
     "för 2025 var ändå svagt negativt (−30 tkr). Sparandet på 286 kr/kvm är däremot hyggligt, "
     "så pengarna går någonstans."),
    ("Köket och delar av ytskikten behöver göras om", "Låg", "Äldre köksinredning och ett "
     "uttalat uppfräschningsbehov. Räkna med 250–450 tkr för ett kök i egen regi. För er är "
     "detta snarare en möjlighet än ett hinder, men det ska ligga i budgeten vid sidan av budet."),
    ("Läget kräver Tvärbanan eller buss", "Låg", "Stora Essingen har god men inte utmärkt "
     "kollektivtrafik: Tvärbanan och buss 1 nås till fots, men tunnelbana saknas på ön."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "Gavellägenhet högst upp med fönster i tre väderstreck – urvalets bredaste ljusinsläpp.",
    "Strålande sjöutsikt över Mälaren, med bad, båthamn och klippor på gångavstånd.",
    "Fungerande öppen spis, fiskbensparkett, 270 cm takhöjd och bevarade originaldetaljer.",
    "Stor balkong med eftermiddags- och kvällssol.",
    "Fyra rum på 89 kvm – tre riktiga sovrum plus sällskapsytor.",
    "Huset är stambytt och fasadrenoverat, uppvärmning med fjärrvärme och bergvärmepump.",
    "Samtliga lån omförhandlades ned under 2025; snittränta 2,48 %.",
  ],
  price_reason="<b>Bostaden såldes den 26 september 2026 för 11 100 000 kr, 30,7 % över "
             "utgångspriset</b> – 124 700 kr/kvm, och går inte att buda på. Modellens "
             "bedömning redovisas i avsnittet om sålda objekt och är räknad utan bostadens egen "
             "affär i poolen; resonemanget nedan bortser från utfallet. "
             "Utgångspriset på 8 495 000 kr motsvarar 95 400 kr/kvm boarea. Stora Essingen "
             "handlas liksom Lilla Essingen tydligt under Kungsholmens stadsdelssnitt, och "
             "jämförelseobjekten tas därför ur öns egen pool och inte ur Kungsholmens. Det som "
             "talar upp är gavelläget högst upp, tre väderstreck, sjöutsikten, den stora "
             "balkongen och fyra riktiga rum. Det som talar ned är avsaknaden av hiss, en avgift "
             "på 956 kr/kvm och år – urvalets näst högsta – en soliditet på 31 % i en förening "
             "med sexton medlemmar, och "
             "ett kök som behöver göras om.",
  renovation="Köket är den tydliga posten: äldre inredning i ett i övrigt fint hem. 250–450 tkr "
             "i egen regi. Badrummet har fönster och fungerar men är inte nytt. Inget av detta "
             "är kritiskt, och ingenting i föreningens redovisning pekar på ett stort "
             "gemensamt projekt inom kort – men underhållsplanen bör begäras innan bud.",
 ),
 dict(
  slug="lindvallsgatan2", added_on="2026-09-17", active=False, left_list_on="2026-10-11",
  name="Lindvallsgatan 2",
  district="Södermalm Högalid, Stockholm",
  heading="3 rok, 69 kvm, våning 4 av 7",
  agent="Bjurfors Södermalm",
  url_booli="https://www.booli.se/bostad/657445",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/sodermalm-hogalid/lindvallsgatan-2/",
  asking_price=None, living_area=69, secondary_area=0, rooms="3", fee=4478, running_costs=None,
  fee_note=" + 130 kr/mån retroaktiv avgift",
  floor="4 av 7", lift="Ja", balcony="Ja, stor balkong i norrläge mot grönskande innergård",
  build_year="1929",
  energy="E – 154 kWh/kvm/år primärenergital mot ett nybyggnadskrav på 89 (giltig till 2029-06-09)",
  association="Brf Härden 109", org_number="769605-8093",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="57 medlemmar vid utgången av 2024. Föreningen är ombildad från hyresrätt. "
                   "Ekonomisk och teknisk förvaltning: Nytorget Fastigheter AB. På gården finns "
                   "ett växthus för medlemmarna med grill och sittplatser.",
  accounts_year="2024 – ingen årsredovisning för 2025 finns publicerad",
  forening=dict(sparande_kvm=63, skuld_kvm=4688, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 688 kr"),
    ("Soliditet", "80,8 %"),
    ("Sparande / kvm totalyta", "63 kr"),
    ("Räntekänslighet", "5,8 %"),
    ("Årsavgift / kvm bostadsrättsyta", "814 kr"),
    ("Genomsnittlig skuldränta", "4,3 %"),
    ("Belåningsgrad mot bokfört värde", "18,7 %"),
    ("Årsavgifternas andel av intäkter", "80,2 %"),
  ],
  maintenance_done="Årsredovisningen för 2024 redovisar inget planerat underhåll under året "
                  "(posten är noll) och inga större genomförda projekt. Föreningen anger god "
                  "likviditet med drygt 1 Mkr i kassan per 2024-12-31. Bostadens eget badrum är "
                  "nyrenoverat och köket har fått ny bänkskiva i marmor.",
  maintenance_plan="Föreningen såg per 2024 inget behov av att höja avgiften och avsåg binda delar "
                 "av lånet under 2025 för att säkra mot räntehöjningar. Någon underhållsplan "
                 "redovisas inte i årsredovisningen. <b>Begär den, och begär årsredovisningen "
                 "för 2025</b> – underlaget här är ett år äldre än för övriga objekt.",
  view="Balkongen vetter mot en grönskande innergård med uppvuxen växtlighet och föreningens "
         "växthus. Läget är ett stenkast från Hornstull, med Pålsundet, Riddarfjärden och "
         "Årstaviken inom gångavstånd och Långholmens skog och klippbad strax bortom. Det är en "
         "grön och vattennära adress, men utblicken från bostaden är gårdens grönska snarare än "
         "vattnet – för vatten krävs en promenad.",
  light="Våning 4 av 7 med hiss, vilket är högt utan att vara högst upp. Vardagsrummet har två "
       "stora fönster, fiskbensparkett och generös takhöjd, och ligger i öppen planlösning mot "
       "köket. Båda sovrummen vetter mot gården. <b>Balkongen ligger i norrläge</b>, vilket "
       "Bjurfors anger uttryckligen: det ger jämnt dagsljus och sval skugga på sommaren, men "
       "ingen direkt sol på balkongen. Kontrollera vid visning vilka väderstreck vardagsrummets "
       "fönster har – om de vetter mot gatan i söder är ljusbilden en helt annan än om allt "
       "ligger mot gården.",
  light_rating="God",
  light_short="Våning 4 av 7 med hiss, stora fönster och takhöjd – men balkongen ligger i norr",
  condition="Mycket fint skick med bevarade 20-talsdetaljer: fiskbensparkett, spegeldörrar, djupa "
        "fönsternischer och generös takhöjd. Nya ytskikt genomgående. Köket har ny bänkskiva i "
        "marmor och är utrustat med diskmaskin, ugn, spis, kyl och frys, och ligger öppet mot "
        "vardagsrummet. Badrummet är nyrenoverat med vitt kakel, schackrutigt golv, dusch med "
        "glasväggar, golvvärme och tvättmaskin. Det större sovrummet har en hel garderobsvägg "
        "med skjutdörrar och direkt access till balkongen; det mindre har brädgolv i original "
        "och tre garderober. Källarförråd ingår. Ingen renovering krävs.",
  risks=[
    ("Underlaget är ett år gammalt", "Hög", "Den senast publicerade årsredovisningen avser 2024. "
     "Samtliga övriga objekt i urvalet redovisas på 2025 års siffror. Det betyder att vi inte "
     "vet hur föreningen klarade 2025, vad snitträntan blev efter omläggningen, eller om något "
     "projekt beslutats. Snitträntan 2024 var <b>4,3 %</b> – urvalets högsta – och den siffran "
     "är sannolikt lägre i dag, men det är en gissning och inte ett faktum. Begär "
     "årsredovisningen för 2025 innan bud."),
    ("Sparandet faller fyra år i rad", "Medel", "148 → 120 → 75 → 63 kr/kvm totalyta mellan 2021 "
     "och 2024, med planerat underhåll noll under 2024. Resultatet var −220 tkr. Soliditeten på "
     "80,8 % och belåningsgraden på 18,7 % är betryggande, men ett sparande på 63 kr/kvm "
     "finansierar inte mycket underhåll – och något underhåll har föreningen inte heller "
     "utfört. Frågan är vad som väntar."),
    ("Balkongen ligger i norr", "Medel", "Mäklaren anger norrläge. Det är en verklig invändning "
     "mot ert ljuskriterium: balkongen blir en skuggig sittplats snarare än en solig. Grönskan "
     "på gården kompenserar delvis, men direkt sol får ni inte där."),
    ("Retroaktiv avgift och tre olika areauppgifter", "Låg", "Utöver 4 478 kr/mån tas en "
     "retroaktiv avgift om 130 kr/mån ut. Bostaden marknadsförs som 3 rok om 69 kvm men är "
     "registrerad som 2 rok i lägenhetsförteckningen, och arean kommer från föreningens "
     "lägenhetsregister och inte från uppmätning. Kontrollera vad den retroaktiva avgiften "
     "avser och hur länge den löper."),
    ("Objektet ligger 'på förhand' utan pris", "Låg", "Bjurfors marknadsför bostaden som På "
     "Förhand: den är inte formellt ute till försäljning, det finns inget utgångspris och inga "
     "visningstider. Boolis egen värdering ligger på 8 970 000 kr. Prisbedömningen nedan vilar "
     "därför helt på slutpriser i kvarteret."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "Våning 4 av 7 med hiss – högt läge med stora fönster, fiskbensparkett och generös takhöjd.",
    "Stor balkong mot en grönskande innergård med föreningens växthus.",
    "Nyrenoverat badrum med golvvärme och tvättmaskin; kök med ny marmorbänkskiva i öppen "
    "planlösning mot vardagsrummet. Inflyttningsklart.",
    "Soliditet 80,8 % och en belåningsgrad på 18,7 % mot bokfört värde.",
    "Låg avgift i kronor: 4 478 kr/mån för 69 kvm på Södermalm.",
    "Hornstull, Långholmen, Pålsundet och Årstaviken inom gångavstånd.",
  ],
  price_reason="Inget utgångspris är publicerat, så bedömningen görs helt ur slutpriser i "
             "Hornstull. Det är en av urvalets tätaste delmarknader – underlaget räcker till "
             "sexmånadersfönstret med marginal – vilket gör prisbilden ovanligt väl underbyggd. "
             "Det som talar upp är våning 4 av 7 med hiss, balkongen, det nyrenoverade "
             "badrummet, de bevarade 20-talsdetaljerna och ett läge som marknaden betalar "
             "tydligt över Södermalmssnittet för. Det som talar ned är att balkongen ligger i "
             "norr, att bostaden är registrerad som 2 rok, och att föreningens siffror är ett år "
             "gamla med ett fallande sparande och 2024 års snittränta på 4,3 %.",
  renovation="Ingen. Badrummet är nyrenoverat, köket har nya ytor och ytskikten är genomgående "
             "gjorda. Den öppna frågan är föreningens, inte bostadens: ett sparande på 63 kr/kvm "
             "och inget utfört underhåll under 2024 betyder att något ligger framför, och "
             "underhållsplanen bör läsas innan bud.",
 ),
 dict(
  slug="dobelnsgatan87", added_on="2026-09-17", active=False, left_list_on="2026-10-08",
  name="Döbelnsgatan 87",
  district="Vasastan, Stockholm",
  heading="3 rok, 89 kvm, våning 0,5 av 5",
  agent="Tradition Mäkleri",
  url_booli="https://www.booli.se/annons/6268985",
  url_agency="https://tradition.se/bostad/lagenhet/dobelnsgatan-87-stockholm-obj5pwdng22gwg62p4jbk",
  asking_price=9900000, living_area=89, secondary_area=0, rooms="3", fee=4969, running_costs=870,
  fee_note=" + 150 kr/mån terrassavgift",
  floor="0,5 av 5", lift="Nej",
  balcony="Egen stenlagd uteplats mot innergården i sydvästläge",
  build_year="1904",
  energy="E – 105 kWh/kvm/år primärenergital (deklaration 2023-04-20)",
  association="Brf Killingen 11", org_number="702001-1214",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="32 bostadsrätter. Gathus och gårdshus. Föreningen har lån om cirka 3,39 Mkr "
                   "och likvida medel om cirka 538 tkr. Bastu, barnvagnsrum och grönskande "
                   "innergård. Råvindar finns i både gat- och gårdshus.",
  accounts_year="2025",
  forening=dict(sparande_kvm=0, skuld_kvm=1697, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 697 kr"),
    ("Soliditet", "87 %"),
    ("Sparande / kvm totalyta", "0 kr"),
    ("Räntekänslighet", "2,56 %"),
    ("Årsavgift / kvm bostadsrättsyta", "663 kr"),
    ("Genomsnittlig skuldränta", "2,83 %"),
    ("Fastighetslån totalt", "3,39 Mkr"),
    ("Årsavgifternas andel av intäkter", "99,6 %"),
  ],
  maintenance_done="Rörstambyte 1979, elstammar och fönsterrenovering 1996, omläggning av tak "
                  "1998, nya balkonger 2000, ny värmeväxlare 2007, stamspolning 2008, 2015 och "
                  "2021, trapphusrenovering 2014, fasadreparation på gat- och gårdshus 2014, "
                  "samtliga fönster restaurerade och målade 2017, helrenoverad tvättstuga 2018, "
                  "renovering av källarutrymme och byte av expansionskärl 2023. Under 2025 "
                  "utfördes OVK-åtgärder med komplettering av friskluftsventiler samt byte och "
                  "reparation av kranar och ny rördragning i gathusets källare.",
  maintenance_plan="Stamspolning med okulärbesiktning 2026. Inga beslutade avgiftshöjningar "
                 "(avstämt med styrelsen 2026-09-11). Årets förlust om 239 tkr hänförs till "
                 "OVK-arbetet, som finansierades med ett nytt lån om 300 tkr.",
  view="Bostadens stora gårdsvända sovrum har pardörrar ut till en stenlagd uteplats omgiven "
         "av uppvuxen grönska i soligt sydvästläge – ett eget uterum på gården, vilket är "
         "ovanligt i innerstaden. Vardagsrummet och det andra sovrummet vetter mot gatan. "
         "Vanadislundens grönska nås på några minuter och kvarteren kring Roslagsgatan ligger "
         "runt hörnet. Utblicken är alltså gårdens grönska på ena sidan och Döbelnsgatan på den "
         "andra; någon vidare vy finns inte från en halvtrappa upp.",
  light="Det här är objektets svaga punkt. Booli anger våning 0,5 – en halvtrappa upp – i ett hus "
       "med fem våningar, och hiss saknas. Modellen läser ett gatuplansavdrag ur materialet och "
       "tillämpar det. Bostaden har i gengäld generös takhöjd, djupa fönsternischer och stora "
       "fönster åt två håll (gata respektive gård), vilket ger mer ljus än siffran antyder, och "
       "pardörrarna mot uteplatsen släpper in ytterligare. Men detta är inte en ljus bostad i "
       "den mening ni efterfrågar: ingen höjd, ingen fri sikt, och grannhus på båda sidor.",
  light_rating="Mindre god",
  light_short="En halvtrappa upp, ingen hiss, fönster åt gata och gård men ingen höjd",
  condition="<b>Genomgående renoveringsbehov</b> – och det är hela poängen med objektet. Efter nära "
        "trettio år i samma familjs ägo säljs en bevarad sekelskiftesvåning med generös takhöjd, "
        "vackra brädgolv, speglade pardörrar, höga golvsocklar, djupa fönsternischer och rikt "
        "dekorerade taklister. I vardagsrummet står en kakelugn som blickfång; den är inte i "
        "bruk och dess funktion har inte undersökts. Köket är av äldre standard med gasspis och "
        "skafferi, duschrummet likaså. Planlösningen är rymlig med fina siktlinjer: vardagsrum "
        "och ett sovrum mot gatan, kök och det andra sovrummet i lugnt gårdsläge. Separat wc. "
        "Vinds- och källarförråd.",
  risks=[
    ("Våning 0,5 av 5 utan hiss", "Hög", "En halvtrappa upp är det lägsta läget i hela urvalet "
     "vid sidan av Danderydsgatan 28B. Marknaden i det här materialet betalar ett tydligt "
     "avdrag för gatuplan, och modellen tillämpar det. För er väger det tyngre än så: ni har "
     "sagt att ljus och höjd är det som avgör, och här finns ingetdera."),
    ("Sparandet är noll och resultatet negativt", "Medel", "Sparande 0 kr/kvm totalyta 2025, "
     "−21 kr 2024 och −95 kr 2023. Resultatet var −239 tkr och OVK-arbetet finansierades med ett "
     "nytt lån om 300 tkr snarare än ur egen kassa. Föreningen är samtidigt mycket lågt belånad "
     "(1 697 kr/kvm), har 87 % soliditet och hämtar 99,6 % av intäkterna från medlemmarna – det "
     "finns alltså gott om utrymme att låna eller höja avgiften när något behövs. Men den "
     "löpande driften går inte ihop med marginal."),
    ("Renoveringen är omfattande och ska betalas vid sidan av budet", "Medel", "Kök, duschrum "
     "och samtliga ytskikt är av äldre standard. Ett kök i egen regi kostar 250–450 tkr, ett "
     "badrum 200–350 tkr, och ytskikt i 89 kvm med bevarade detaljer ytterligare 150–300 tkr. "
     "Räkna med 0,6–1,1 Mkr utöver köpeskillingen om allt ska göras – och med att ett "
     "grönklassat sekelskifteshus ställer krav på hur det görs."),
    ("Kakelugnen är inte provad", "Låg", "Mäklaren anger uttryckligen att kakelugnen inte är i "
     "bruk och att funktionen inte undersökts. Begär sotarintyg innan ni räknar med eldstad."),
    ("Tvåglasfönster och självdrag i ett hus från 1904", "Låg", "Energiklass E med 105 kWh/kvm "
     "och år. Fönstren restaurerades 2017 men är tvåglas, och ventilationen är självdrag. Det "
     "är normalt för årgången och inte ett problem i sig, men det sätter en gräns för hur varmt "
     "och tätt bostaden kan bli."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "<b>En av urvalets lägsta skulder: 1 697 kr/kvm</b>, soliditet 87 % och 99,6 % av intäkterna "
    "från årsavgifter – ingen lokalexponering alls.",
    "Egen stenlagd uteplats mot grönskande innergård i sydvästläge, med pardörrar från sovrummet.",
    "89 kvm bevarad sekelskiftesvåning: generös takhöjd, brädgolv, speglade pardörrar, djupa "
    "fönsternischer och rikt dekorerade taklister.",
    "Genomgående renoveringsbehov är för ett händigt par en möjlighet att forma hemmet helt "
    "själv – och priset är satt därefter.",
    "Föreningen har råvindar i både gat- och gårdshus, ett framtida värde som inte är realiserat.",
    "Låg avgift: 663 kr/kvm och år.",
  ],
  price_reason="Utgångspriset 9 900 000 kr publicerades först 2026-09-18, tre dagar efter att "
             "annonsen lagts ut utan pris, och motsvarar 111 236 kr/kvm boarea. "
             "Sibirien är en väl underbyggd delmarknad, och "
             "jämförelseobjekten kommer därifrån. Det som talar upp är 89 kvm med tre rum, "
             "uteplatsen mot gården, de bevarade sekelskiftesdetaljerna och en förening med "
             "en av urvalets lägsta skulder. Det som talar ned är tre saker som väger tungt i "
             "det "
             "här materialet: våning 0,5, avsaknaden av hiss, och att bostaden behöver renoveras "
             "från grunden. Modellen drar av för gatuplan och för avsaknad av hiss men ser inte "
             "skicket – renoveringskostnaden nedan ska därför läsas vid sidan av intervallet, "
             "inte inuti det.",
  renovation="Omfattande men inte kritisk, och helt i er egen takt. Kök 250–450 tkr, duschrum "
             "200–350 tkr, ytskikt och snickerier 150–300 tkr – sammanlagt 0,6–1,1 Mkr om allt "
             "görs. Inget av det är akut: bostaden är beboelig som den är. Stammarna byttes "
             "1979 och spolades senast 2021, med ny spolning 2026, vilket betyder att ett "
             "badrumsbygge bör stämmas av med föreningen först.",
 ),
 dict(
  slug="artillerigatan85", added_on="2026-09-17", active=False, left_list_on="2026-09-24",
  name="Artillerigatan 85",
  district="Nedre Gärdet, Stockholm",
  heading="4 rok, 90 kvm, våning 2 av 5",
  agent="Tradition Mäkleri",
  url_booli="https://www.booli.se/bostad/151505",
  url_agency="https://tradition.se/bostad/lagenhet/artillerigatan-85-stockholm-obj5njbxkq34zcjdcxjbz",
  asking_price=None, living_area=90, secondary_area=0, rooms="4", fee=4713, running_costs=562,
  floor="2 av 5", lift="Ja", balcony="Ja, stor hörnbalkong med sol från morgon till kväll",
  build_year="1936",
  energy="F – 174 kWh/kvm/år primärenergital (deklaration 2019-04-10)",
  association="Brf Artilleriberget 10", org_number="769607-6020",
  land="Äganderätt – marken innehas med äganderätt", owns_land=True,
  association_size="30 lägenheter varav 29 upplåtna med bostadsrätt och 1 med hyresrätt (43 kvm), "
                   "samt 3 lokaler upplåtna med hyresrätt som ger cirka 484 tkr per år. "
                   "Föreningen registrerades 2001 och är medlem i Artilleribergets "
                   "samfällighetsförening med en andel på 10,02 %. Takterrass, innergård med "
                   "sittgrupp, planteringar och grill, barnvagnsrum och cykelförråd.",
  accounts_year="2025",
  forening=dict(sparande_kvm=181, skuld_kvm=2291, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "2 291 kr"),
    ("Soliditet", "88 %"),
    ("Sparande / kvm totalyta", "181 kr"),
    ("Räntekänslighet", "3,72 %"),
    ("Årsavgift / kvm bostadsrättsyta", "616 kr"),
    ("Genomsnittlig skuldränta", "3,21 %"),
    ("Fastighetslån totalt", "4,28 Mkr"),
    ("Årsavgifternas andel av intäkter", "65,2 %"),
  ],
  maintenance_done="Fasadputs, takomläggning, balkongrenovering och fönstermålning 2002. "
                  "<b>Rör- och elstambyte 2004.</b> Tätning av rökgångar 2005, fönsterrenovering "
                  "med energiglas 2012, säkerhetsdörrar och ny port 2013, ventilationsåtgärder "
                  "2015 och 2022, renovering av takterrass 2009 och 2021, hörnbalkongerna "
                  "renoverade 2022, fönstermålning 2023. Under 2024 byttes fjärrvärmecentralen, "
                  "radiatorventilerna byttes, värmesystemet injusterades, fuktåtgärder utfördes i "
                  "krypgrunden och soprummet byggdes om för återvinning. Under året gjordes också "
                  "en extra amortering om 100 tkr.",
  maintenance_plan="Underhållsspolning av avloppsstammar 2026. I övrigt anger styrelsen att inga "
                 "större renoveringar ligger i närtid (avstämt 2026-09-09). Årsavgifterna "
                 "justerades +5 % 2025-01-01 och +2 % 2026-01-01.",
  view="Nedre Gärdet är en av innerstadens lugnaste och grönaste adresser: Gärdets fält, "
         "Ladugårdsgärdet och Djurgården ligger inom några minuters promenad, och kvarteret "
         "självt är en funkisstadsdel med planterade gårdar. Hörnbalkongen har sol från tidig "
         "morgon till sen kväll, vilket är ovanligt och beror just på hörnläget. Från våning 2 "
         "av 5 är utblicken gata och kvarter snarare än vy – grönskan finns runt knuten men inte "
         "i fönstret.",
  light="Hörnlägenhet med <b>fönster i två väderstreck</b> i sällskapsdelen och en stor "
       "hörnbalkong som enligt mäklaren har sol från tidig morgon till sen kväll. Takhöjden är "
       "cirka 2,75 m och annonsen beskriver ett genomgående strålande ljusinsläpp. Det som "
       "håller tillbaka betyget är höjden: våning 2 av 5 innebär att grannhusen står högre än "
       "bostaden åt flera håll, och hörnläget kan inte kompensera för det. Hiss finns.",
  light_rating="God",
  light_short="Hörnläge med fönster i två väderstreck och soltimmar hela dagen, men våning 2 av 5",
  condition="Stilfull och välhållen. Välkomnande hall med kapprum, säkerhetsdörr och gäst-wc. Kök "
        "med generösa arbetsytor, plats för mindre matbord och indragen gas (ej i bruk hos "
        "nuvarande ägare); intill köket ett mindre rum som fungerar som barn- eller arbetsrum. "
        "Sällskapsrum med stort fönsterparti och <b>fungerande öppen spis</b>, i anslutning ett "
        "generöst vardagsrum med fönster i två väderstreck. Avskilt stort sovrum med stor "
        "garderob. Kaklat badrum med wc, handfat, dusch och handdukstork – plats finns att "
        "installera badkar. Fiskbensparkett och skjutdörrar genomgående. Vindsförråd.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 23 september 2026 till "
     "12 475 000 kr – 138 600 kr/kvm för en fyra om 90 kvm med hiss, balkong och öppen spis. "
     "Något utgångspris publicerades aldrig, så det finns inget budutfall att mäta mot, bara "
     "priset. Bostaden går inte att "
     "buda på och står nedtonad på sin plats i rangordningen. Slutpriset är nu en datapunkt i "
     "Nedre Gärdet, samma pool som Sandelsgatan 23A värderades mot, och en av de "
     "observationer modellen prövas emot. Riskerna nedan står kvar som de skrevs – de gällde "
     "bostaden och gäller den fortfarande, men de är nu köparens och inte era."),
    ("Energiklass F", "Medel", "174 kWh/kvm och år i primärenergital mot ett nybyggnadskrav på "
     "85 – ett av urvalets tre sämsta energivärden. Fönstren fick energiglas 2012 och "
     "fjärrvärmecentralen byttes 2024, vilket hjälper, men klassen sitter i huset. Om EU:s krav "
     "på energiprestanda för flerbostadshus skärps är det den här sortens hus som träffas först."),
    ("En dryg tredjedel av intäkterna kommer från lokaler", "Medel", "Årsavgifterna står för "
     "65,2 % av rörelseintäkterna; tre lokaler drar in cirka 484 tkr per år och en hyresrätt om "
     "43 kvm ytterligare. Faller lokalhyrorna bort krävs teoretiskt en avgiftshöjning på drygt "
     "50 %. Styrelsen har nyligen omförhandlat och förlängt avtalen med två av lokalhyres"
     "gästerna, vilket är ett gott tecken – kontrollera löptider och indexklausuler."),
    ("Våning 2 av 5", "Medel", "Bostaden ligger lågt i huset. Hörnläget och de två väderstrecken "
     "gör mer för ljuset än våningsplanet gör mot det, men fri sikt finns inte och grannhusen "
     "står högre. Det är den enda egenskapen här som inte går att åtgärda."),
    ("Avloppsstammarna spolas 2026 – och byttes 2004", "Låg", "Underhållsspolning av "
     "avloppsstammar står i planen för 2026. Stambytet gjordes 2004, alltså för drygt tjugo år "
     "sedan, vilket är tidigt i en stams livslängd. Kombinationen är normal förvaltning och "
     "inget varningstecken, men fråga vad spolningen kostar och om den ryms i driften."),
    ("Medlem i samfällighet", "Låg", "Föreningen har en andel på 10,02 % i Artilleribergets "
     "samfällighetsförening, som förvaltar artilleriberget ga:1. Det är en ytterligare part vars "
     "beslut påverkar era kostnader. Begär samfällighetens senaste redovisning."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "Fyra riktiga rum på 90 kvm med fungerande öppen spis och cirka 2,75 m takhöjd.",
    "Stor hörnbalkong med sol från tidig morgon till sen kväll, och fönster i två väderstreck.",
    "<b>Låg skuld: 2 291 kr/kvm</b>, soliditet 88 %, räntekänslighet 3,72 % och en extra "
    "amortering om 100 tkr under 2025.",
    "Låg avgift: 616 kr/kvm och år, 4 713 kr/mån för 90 kvm inklusive värme och vatten.",
    "De dyra posterna är gjorda: stambyte 2004, fasad och tak 2002, fönster med energiglas "
    "2012, ny fjärrvärmecentral 2024.",
    "Hiss, takterrass, planterad innergård med grill och gott om gemensamma utrymmen.",
    "Nedre Gärdet: Ladugårdsgärdet och Djurgården inom några minuters promenad.",
  ],
  price_reason="Inget utgångspris är publicerat. Nedre Gärdet är en egen delmarknad med annan "
             "prisbild än Östermalm i stort, och jämförelseobjekten tas därifrån. Det som talar "
             "upp är fyra riktiga rum på 90 kvm, hörnbalkongen med sol hela dagen, fungerande "
             "öppen spis, hiss och en förening med låg skuld, hög soliditet och de dyra posterna "
             "avklarade. Det som talar ned är våning 2 av 5, energiklass F och att en dryg "
             "tredjedel av föreningens intäkter kommer från lokaler.",
  renovation="Inget kritiskt. Badrummet är kaklat och fungerar men är inte nytt – en "
             "uppgradering med badkar kostar 200–350 tkr och är ren uppsida. Köket är "
             "funktionellt; en modernisering ligger på 250–450 tkr. Bostaden är i övrigt "
             "inflyttningsklar. Föreningens egen post 2026 är stamspolning.",
 ),
 dict(
  slug="riddargatan54", added_on="2026-09-17", active=False, left_list_on="2026-09-23",
  name="Riddargatan 54",
  district="Östermalm, Stockholm",
  heading="2 rok, 76 kvm, våning 3",
  agent="Behrer & Partners",
  url_booli="https://www.booli.se/bostad/706766",
  url_agency="https://www.behrer.se/objekt/riddargatan-54/",
  asking_price=11750000, living_area=76, secondary_area=0, rooms="2", fee=3971, running_costs=333,
  floor="3 (av okänt antal)", lift="Nej",
  balcony="Ja, stor balkong i sydvästläge",
  build_year="1883 enligt Booli, 1895 enligt energideklarationen; föreningen bildad 1974",
  energy="C – 74 kWh/kvm/år primärenergital mot ett nybyggnadskrav på 75 (giltig till 2032-07-22)",
  association="Brf Riddaren", org_number="702002-9612",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="12 lägenheter upplåtna med bostadsrätt samt 2 lokaler som ger goda intäkter. "
                   "En av urvalets minsta föreningar, tillsammans med Brf Nederland mindre 13 "
                   "(Kvarngatan 22) och Brf Saltsjöns Hamnkontor (Mjölnarvägen 26), som båda "
                   "har sju medlemmar. Tvättstuga och bastu i grannfastigheten, gård med "
                   "utemöbler och grill, vinkällare i huset.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-27, skuld_kvm=5924, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 924 kr"),
    ("Soliditet", "76 %"),
    ("Sparande / kvm totalyta", "−27 kr"),
    ("Räntekänslighet", "8,32 %"),
    ("Årsavgift / kvm bostadsrättsyta", "712 kr"),
    ("Genomsnittlig skuldränta", "3,36 %"),
    ("Årets resultat", "−153 331 kr"),
    ("Årsavgifternas andel av intäkter", "37,5 %"),
  ],
  maintenance_done="Stambyte 1980. Föreningen tillämpar partiella stambyten: stammar byts vid "
                  "behov eller när medlemmar renoverar sina badrum. Under 2025 uppdaterades "
                  "värmesystemet med utbyte av stamventiler och cirkulationspumpar i "
                  "undercentralen, och ett partiellt stambyte av avloppsledningen i källaren "
                  "genomfördes.",
  maintenance_plan="Inga beslut om renoveringar finns i dagsläget (avstämt med styrelsen "
                 "2026-09-10). Föreningens egen bedömning av kvarvarande nyttjandetid från 2026: "
                 "stomme 100 år, yttertak 36 år, balkong 26 år, styr och övervakning 25 år, "
                 "fasad 16 år, fönster 16 år, el 16 år, ventilation 15 år. Ingen planerad "
                 "avgiftsförändring.",
  view="Ostört läge på en enkelriktad gata med utsikt över himmel och takåsar; huset mitt emot "
         "används som kontor, vilket gör kvällar och helger tysta. Strandvägen och Kungliga "
         "Djurgårdens grönska ligger ett kvarter bort, liksom Östermalms torg och Stureplan. "
         "Grönskan finns alltså i närheten men inte i utblicken – det är tak och himmel som "
         "syns, inte träd.",
  light="Genomgående planlösning med generöst ljusinsläpp från högresta fönster. Sällskapsrummet "
       "har två högresta fönster och hallen ett stort fönster. Balkongen ligger i sydvästläge "
       "med gott om soltimmar och överblickar himmel och takåsar. Läget på våning 3 vid en "
       "enkelriktad gata med ett kontorshus mitt emot ger både ljus och lugn. Det som håller "
       "tillbaka betyget är att underlaget inte anger husets höjd alls – vi vet att bostaden "
       "ligger på plan 3, men inte om det är högt eller lågt i huset – och att hiss saknas.",
  light_rating="God",
  light_short="Genomgående, högresta fönster, sydvästbalkong – men ingen hiss och okänd hushöjd",
  condition="Stilfull och välhållen sekelskiftesvåning. Välkomnande hall med stort fönster och en "
        "inre halldel som passar som arbetshörna eller bibliotek. Stilrent kök med ljusa luckor, "
        "bänkskiva i svart granit och maskinell utrustning från Miele, med pardörrar ut till den "
        "stora balkongen. Generöst sällskapsrum med två högresta fönster och en kakelugn – "
        "<b>kakelugnen är i dagsläget inte fungerande</b>. Sovrum med hel garderobsvägg. Tidlöst "
        "badrum med vita väggar och mörkgrått klinker, dusch bakom vikbara väggar och wc; "
        "tvättmaskin dold i en garderob vid köket. Klassiska furutiljor, stuckatur och "
        "källarförråd.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 22 september 2026 till "
     "13 450 000 kr, <b>14,5 % över utgångspriset</b> på 11 750 000 kr – 177 000 kr/kvm för "
     "en tvåa om 76 kvm. Bostaden går "
     "inte att buda på och står nedtonad på sin plats i rangordningen. Den står kvar därför "
     "att slutpriset nu är en datapunkt i Nedre Östermalm och en av de observationer modellen "
     "prövas emot. Riskerna nedan står kvar som de skrevs – de gällde bostaden och gäller den "
     "fortfarande, men de är nu köparens och inte era."),
    ("Två rum på 76 kvm till urvalets högsta kvadratmeterpris", "Hög", "Utgångspriset på "
     "11 750 000 kr motsvarar 154 600 kr/kvm – klart högst i urvalet. Ni får två rum och kök, "
     "och föreningens eget register anger dessutom 71 kvm mot mäklarens uppmätta 76. Den "
     "alternativa planritning som skulle ge ett extra rum kräver föreningens godkännande och är "
     "inte klar. För ett par som vill ha arbetsrum vid sidan av sovrummet är det en verklig "
     "begränsning till ett pris som inte lämnar utrymme för besvikelse."),
    ("Ingen hiss", "Hög", "Huset saknar hiss och bostaden ligger på plan 3. I ett objekt som "
     "prissätts över 150 000 kr/kvm är det en påtaglig brist, och den går inte att åtgärda i en "
     "förening med tolv lägenheter."),
    ("Tolv lägenheter och 62,5 % av intäkterna från lokaler", "Hög", "En av urvalets tre "
     "minsta föreningar. "
     "Årsavgifterna står för bara 37,5 % av rörelseintäkterna – <b>lägst i hela urvalet</b> – och "
     "två lokaler bär resten. Det förklarar den låga avgiften på 3 971 kr/mån, men innebär att "
     "en tom lokal får omedelbart genomslag: faller lokalintäkterna bort krävs teoretiskt en "
     "avgiftshöjning på över 160 %. Med tolv medlemmar finns ingen att fördela det på."),
    ("Negativt sparande och negativt resultat", "Medel", "Sparandet var −27 kr/kvm 2025 mot +45 "
     "året före, och resultatet −153 tkr. Föreningen anger höga och delvis oförutsedda "
     "VVS-reparationer som orsak; kostnaderna ökade 239 tkr mot 2024. Skulden ligger på "
     "5 924 kr/kvm och räntekänsligheten på 8,32 %."),
    ("Fasad, fönster, el och ventilation har 15–16 år kvar", "Medel", "Föreningens egen "
     "sammanställning anger kvarvarande nyttjandetid från 2026: ventilation 15 år, fasad, "
     "fönster och el 16 år vardera. Fyra stora poster landar alltså inom ett och samma "
     "decennium, i en förening med tolv medlemmar, negativt sparande och ingen underhållsplan "
     "redovisad. Det är den viktigaste frågan att ställa till styrelsen."),
    ("Kakelugnen fungerar inte", "Låg", "Mäklaren anger att kakelugnen i dagsläget inte är "
     "fungerande. Begär besked om vad som krävs för att ta den i bruk och vad föreningen "
     "tillåter."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "Energiklass C, 74 kWh/kvm och år mot ett nybyggnadskrav på 75 – i praktiken på "
    "nybyggnadsnivå, och urvalets bästa värde räknat som primärenergital.",
    "Stor balkong i sydvästläge med gott om soltimmar, nådd genom pardörrar från köket.",
    "Genomgående planlösning med högresta fönster och klassiska sekelskiftesattribut: "
    "kakelugn, stuckatur och furutiljor.",
    "Mycket lugnt läge – enkelriktad gata och ett kontorshus mitt emot.",
    "Låg avgift i kronor: 3 971 kr/mån för 76 kvm på nedre Östermalm.",
    "Soliditet 76 % och en modern underhållsbild: värmesystemet uppdaterat 2025, partiellt "
    "stambyte i källaren genomfört samma år.",
    "Strandvägen, Djurgården, Östermalms torg och Stureplan inom ett kvarter.",
  ],
  price_reason="Utgångspriset på 11 750 000 kr motsvarar 154 600 kr/kvm boarea – urvalets högsta "
             "i kronor per kvadratmeter – och bostaden ligger redan i budgivning. Den siffran "
             "ska dock läsas mot kvarteret och inte mot urvalet: Nedre Östermalm är urvalets "
             "dyraste delmarknad, och jämförbara tvåor och treor om 68–82 kvm har de senaste sex "
             "månaderna gått på 135 000–209 000 kr/kvm. Modellen räknar om varje sådan rad till "
             "den här bostadens egenskaper, och två drag väger tungt uppåt: huset är från 1895, "
             "och materialets egna medianer visar att sekelskifte betalas cirka 22 % över "
             "1930–50-talsbeståndet per kvadratmeter, och bostaden har både balkong och "
             "kakelugn. Nedåt drar att hiss saknas. Det som talar upp i övrigt är energiklass C, "
             "sydvästbalkongen, det ostörda läget och adressen; det som talar ned är att "
             "föreningen har tolv lägenheter, hämtar 62,5 % av intäkterna från lokaler, sparar "
             "negativt och lägger fyra stora underhållsposter inom samma decennium – ingenting "
             "av detta ser modellen.",
  renovation="Bostaden behöver ingenting. Kök och badrum är gjorda och i gott skick. Två "
             "möjliga projekt finns: att ta kakelugnen i bruk, och att genomföra den alternativa "
             "planlösningen för ett tredje rum – den senare kräver föreningens godkännande och "
             "kostar uppskattningsvis 150–300 tkr. Föreningens poster – fasad, fönster, el och "
             "ventilation – ligger 15–16 år bort enligt föreningens egen bedömning.",
 ),
 dict(
  slug="ostgotagatan19", added_on="2026-09-17",
  name="Östgötagatan 19",
  district="Södermalm, Stockholm",
  heading="3 rok, 80 kvm, våning 1 av 3",
  agent="Historiska Hem",
  url_booli="https://www.booli.se/annons/6264674",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-sodermalm-ostgotagatan-19-OBJ5PHG6M32TJLN5W4BB2/",
  asking_price=10900000, living_area=80, secondary_area=0, rooms="3", fee=6307, running_costs=1130,
  fee_note=" + 276 kr/mån obligatoriskt (bredband och balkong)",
  floor="1 av 3", lift="Nej", balcony="Ja, balkong i anslutning till köket med morgonsol",
  build_year="1885 (arkitekt Erik Lundroth)",
  energy="G – 195 kWh/kvm/år primärenergital mot ett nybyggnadskrav på 74 (giltig till 2031-07-02)",
  association="Brf Sturen Mindre 2", org_number="716416-5537",
  land="Äganderätt – marken innehas med äganderätt", owns_land=True,
  association_size="17 bostadsrätter om totalt 1 277 kvm och 2 lokaler om 75 kvm; total byggnadsyta "
                   "1 352 kvm. Gathus och gårdshus med adresserna Östgötagatan 19 och 19 A. "
                   "Föreningen förvärvade fastigheten 1978. Fastigheten är grönklassad i "
                   "Stockholms stads bebyggelsehistoriska klassificering.",
  accounts_year="2025",
  forening=dict(sparande_kvm=418, skuld_kvm=8059, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 059 kr"),
    ("Sparande / kvm totalyta", "418 kr"),
    ("Räntekänslighet", "8,03 %"),
    ("Årsavgift / kvm bostadsrättsyta", "1 004 kr"),
    ("Genomsnittlig skuldränta", "2,88 %"),
    ("Fastighetslån totalt", "10,3 Mkr"),
    ("Soliditet", "ej redovisad i årsredovisningen"),
    ("Årsavgifternas andel av intäkter", "87 %"),
  ],
  maintenance_done="Stambyte 1985–1986, därefter löpande partiella stambyten – åtta stycken de "
                  "senaste tio åren, och <b>den här lägenhetens stambyte gjordes 2020</b>. "
                  "Säkerhetsdörrar och trapphusmålning 2010, byte av brunn på gården 2012, byte "
                  "av tätskikt på gården 2014–2015, fönsterkarmar delvis 2019, taksäkerhet 2020, "
                  "balkongbyggnation 2020–2021, takbyte och fönstermålning på översta våningen "
                  "2021, godkänd OVK och energideklaration 2021, fjärrvärme och centralt "
                  "varmvatten samt lagning av skorstenar 2022–2023, renovering av takterrass "
                  "2025. Bostaden helrenoverades 2020 tillsammans med Maldini studios.",
  maintenance_plan="Fönsterrenovering på övriga våningar 2026/2027. Inga planerade "
                 "avgiftsförändringar utöver kostnaden för tv och bredband, som höjs vid "
                 "årsskiftet (kontrollerat 2026-09-10).",
  view="Genomgående planlösning i östvästlig riktning, mitt emellan Mosebacke och Nytorget. "
         "Läget är lugnt och tyst både i huset och i kvarteret, med Katarina kyrkogård som en "
         "grön och stillsam oas i närheten. Balkongen nås från köket och har morgonsol över "
         "gården. Grönskan finns i kvarteret men inte som utblick från våning 1 av 3 – det här "
         "är ett stadsläge, inte ett naturläge.",
  light="Genomgående planlösning öst–väst är det som bär ljuset här: fönster åt två håll och "
       "3,2 meter i takhöjd, med fönster i fil i vardagsrummet. Balkongen ger morgonsol. Men "
       "bostaden ligger på <b>våning 1 av 3 utan hiss</b>, i ett slutet kvarter från 1885. Det "
       "betyder att ljuset är gott inne i bostaden men att det saknas höjd, fri sikt och "
       "kvällssol. Det ena sovrummet har uttalat gårdsläge. Mot ert främsta kriterium – mycket "
       "ljus, helst genom fönster mot ett öppet landskap – ger två väderstreck och takhöjden ett "
       "gott ljus, men utsikten är det slutna kvarterets fasader.",
  light_rating="God",
  light_short="Genomgående öst–väst, 3,2 m takhöjd och fönster i fil – men våning 1 av 3",
  condition="Helrenoverad 2020 och genomgående i utmärkt skick, med en konsekvent färgsättning "
        "genom hela bostaden. Köket har skåp med fronter lackade i rosa på Ikea-stommar, "
        "bänkskivor och uppvik i terrazzo, inbyggt skafferi och en matplats med platsbyggda "
        "bänkar; gamla fönster sitter som ljusspridare i väggen mot hallen. Vardagsrummet har "
        "sirliga stuckaturer, fönster i fil och en <b>fullt fungerande rektangulär kakelugn</b>. "
        "Sovrum 1 ligger i fil med vardagsrummet och har husets andra kakelugn, rund och "
        "dekorerad, men den är inte i bruk. Sovrum 2 är ett mindre gårdsvänt rum med inbyggd "
        "garderobsförvaring. Badrummet byggdes vid renoveringen ut till dubbel storlek – "
        "ovanligt stort för huset – och är helkaklat med ljusgröna Winckelmans-plattor på "
        "väggar och golv, stor dusch, handdukstork, vägghängd wc och golvvärme. Brädgolv, "
        "fotpaneler och spegeldörrar genomgående. Rymligt källarförråd.",
  risks=[
    ("Urvalets högsta årsavgift per kvadratmeter i föreningen", "Hög", "1 004 kr/kvm och år – "
     "högst av samtliga föreningar i urvalet. Den här bostaden betalar 6 307 kr/mån för 80 kvm "
     "plus 276 kr i obligatoriska tillägg, vilket motsvarar 946 kr/kvm och år räknat på bostadens egen avgift – bland de högsta i urvalet. "
     "Föreningens skuld ligger på 8 059 kr/kvm och "
     "räntekänsligheten på 8,03 %. Avgiften är alltså inte satt av slarv utan av en skuld som "
     "ska bäras av sjutton lägenheter – men den är en månadskostnad ni inte kan förhandla bort."),
    ("Energiklass G", "Hög", "195 kWh/kvm och år i primärenergital mot ett nybyggnadskrav på 74 "
     "– <b>urvalets sämsta energivärde</b> och den enda G-klassningen. Fjärrvärme drogs in "
     "2022–2023 och fönsterrenovering planeras 2026/2027, vilket kommer att hjälpa, men "
     "grönklassningen begränsar vad som får göras med fasad och fönster. Om EU:s krav på "
     "energiprestanda skärps är det här huset bland de först berörda i urvalet."),
    ("Våning 1 av 3 utan hiss", "Hög", "Bostaden ligger längst ned i huset och hiss saknas. "
     "Modellen drar av för båda. För er väger det tyngre än modellens avdrag: ni har sagt att "
     "ljus via högt läge är det som avgör, och här finns varken höjd eller fri sikt."),
    ("Fönsterrenovering 2026/2027 i ett grönklassat hus", "Medel", "Föreningen ska renovera "
     "fönstren på övriga våningar 2026/2027. I en grönklassad fastighet är fönsterarbeten "
     "dyrare och mer reglerade än normalt. Sparandet på 418 kr/kvm är starkt och resultatet "
     "positivt (+350 tkr), så förutsättningarna finns – men begär kostnadsuppskattningen."),
    ("Partiella stambyten som förvaltningsmodell", "Låg", "Föreningen byter stammar löpande när "
     "medlemmar renoverar. Den här lägenhetens stambyte gjordes 2020, vilket är det bästa "
     "tänkbara läget för en köpare. Men modellen betyder också att föreningen aldrig blir "
     "färdig, och att kostnaden dyker upp där någon renoverar. Fråga hur många stammar som "
     "återstår."),
    ("Grönklassad fastighet", "Låg", "Fastigheten är grönklassad, vilket innebär att den bedöms "
     "särskilt värdefull ur historisk, kulturhistorisk, konstnärlig eller miljömässig synvinkel. "
     "Det skyddar karaktären men begränsar ändringar av fasad, fönster och ibland planlösning. "
     "För er del är bostaden redan renoverad, så det rör i första hand föreningens kostnader."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "3,2 meter i takhöjd, stuckatur, brädgolv, fotpaneler, spegeldörrar och <b>två kakelugnar, "
    "varav en fullt fungerande</b>.",
    "Helrenoverad 2020 med ett ovanligt genomarbetat resultat – och med ett för huset ovanligt "
    "stort badrum med golvvärme.",
    "Genomgående planlösning i östvästlig riktning med fönster i fil.",
    "Den här lägenhetens stambyte är gjort 2020.",
    "Sparande 418 kr/kvm och ett positivt resultat om +350 tkr – föreningen går åt rätt håll.",
    "Balkong med morgonsol mot gården, i ett lugnt och tyst kvarter mellan Mosebacke och "
    "Nytorget.",
  ],
  price_reason="Utgångspriset på 10 900 000 kr motsvarar 136 300 kr/kvm boarea. Katarina/Mosebacke "
             "är en tät delmarknad och prisbilden är därför väl underbyggd. Det som talar upp är "
             "takhöjden, den genomförda renoveringen, kakelugnen, balkongen och ett stambyte som "
             "redan är gjort i just den här lägenheten. Det som talar ned är tre saker som väger "
             "tungt: våning 1 av 3 utan hiss, urvalets högsta årsavgift per kvadratmeter i "
             "föreningen och "
             "urvalets sämsta energiklass. Modellen prissätter de två första men inte den "
             "tredje.",
  renovation="Bostaden behöver ingenting – den är helrenoverad 2020 och badrummet, köket och "
             "samtliga ytskikt är gjorda. Den andra kakelugnen är inte i bruk och kan eventuellt "
             "återställas; begär besked om vad det kräver. Föreningens post är fönsterrenovering "
             "2026/2027.",
 ),
 dict(
  slug="karlbergsvagen78", added_on="2026-09-17", active=False, left_list_on="2026-09-23",
  name="Karlbergsvägen 78",
  district="Vasastan, Stockholm",
  heading="3 rok, 69 kvm, våning 3 av 4 i gårdshus",
  agent="Alicia Edelman Fastighetsmäkleri",
  url_booli="https://www.booli.se/annons/6216032",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/karlbergsvagen-78-stockholm-obj5plpdks2q6l3zrttb0",
  asking_price=8495000, living_area=69, secondary_area=0, rooms="3", fee=5193, running_costs=567,
  floor="3 av 4", lift="Ja", balcony="Ja, stor balkong i soligt söderläge mot innergården",
  build_year="1911",
  energy="E – 117 kWh/kvm/år primärenergital (deklaration 2018-10-18)",
  association="Brf Skålen nr 11", org_number="702001-9944",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="38 lägenheter, samtliga upplåtna med bostadsrätt. Total yta 3 026 kvm varav "
                   "2 922 kvm upplåten med bostadsrätt. Föreningen registrerades 1998. Två "
                   "tvättstugor, cykelrum, barnvagnsrum, hobbyrum, bastu och motionscykel i "
                   "källaren, grönskande förgård med sittgrupp samt bakgård.",
  accounts_year="2025",
  forening=dict(skuld_kvm=2530, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "2 530 kr"),
    ("Belåningsgrad", "5,6 %"),
    ("Årets resultat", "+306 260 kr"),
    ("Räntekänslighet", "3,0 %"),
    ("Årsavgift / kvm bostadsrättsyta", "845 kr"),
    ("Genomsnittlig skuldränta", "2,98 %"),
    ("Fastighetslån totalt", "7,39 Mkr"),
    ("Årsavgifternas andel av intäkter", "93,3 %"),
  ],
  maintenance_done="Elsystemet moderniserades och tak och fasader renoverades fullständigt "
                  "1987–1988. Stambyte sker successivt när medlemmar renoverar kök eller badrum. "
                  "Balkonger byggdes på 22 av 38 lägenheter 2012–2013. Gårdarna rustades "
                  "2020–2023 med nytt tätskikt. Under 2025 relinades en köksstam i gårdshuset, "
                  "stamspolning genomfördes, <b>hissarna renoverades</b> och värmesystemet "
                  "uppgraderades. Under 2026 har ytterligare en köksstam relinats i gathuset, en "
                  "köksstam bytts i en lägenhet och samtliga vindsfönster samt en vindsbalkong "
                  "målats. Banken byttes från Swedbank till Nordea, vilket sänkte "
                  "räntekostnaderna med 85 tkr.",
  maintenance_plan="2026: brandinspektion och sotning av skorstenar, förnyat skalskydd och "
                 "översyn av låssystem. 2028: målning av samtliga fönster. 2029–2030: omläggning "
                 "av gathusets tegeltak. 2030–2035: putsning av fasader. Avgiften höjdes 5 % från "
                 "kvartal två 2026; målsättningen är att därefter återgå till 2–3 % per år "
                 "(kontrollerat 2026-06-08).",
  view="Balkongen vetter i söderläge mot föreningens lugna innergård med grönskande förgård "
         "och sittgrupp. Birkastan är en av Vasastans mest eftertraktade adresser, med "
         "Rörstrandsgatans restaurangstråk runt hörnet och Vasaparken, Karlbergs slottspark och "
         "Karlbergssjön inom promenadavstånd. Utblicken från våning 3 i gårdshuset är gården och "
         "de omgivande husen – grönskan finns i parkerna, inte i fönstret.",
  light="Bostaden ligger i <b>gårdshuset</b>, på våning 3 av 4, med hiss. Det betyder att ljuset "
       "kommer från gården och inte från gatan: mäklaren beskriver ett härligt ljusinsläpp via "
       "stora fönster i vardagsrummet och fönster i båda sovrummen, och balkongen ligger i "
       "soligt söderläge – det är söderläget som räddar ljusbilden. Ett gårdshus i ett slutet "
       "kvarter ger sällan fri sikt, och våning 3 av 4 är nära toppen men inte på den. "
       "Kontrollera vid visning hur högt grannhusen står i förhållande till fönstren.",
  light_rating="God",
  light_short="Våning 3 av 4 med hiss och söderbalkong, men gårdshusläge utan fri sikt",
  condition="Gediget men omodernt – ett utgångsläge snarare än ett färdigt hem, vilket mäklaren "
        "också skriver ut. Välkomnande hall med klädkammare, ljusa väggar och ljust trägolv. "
        "Modernt kök med luckor i trä, svart bänkskiva och full maskinell utrustning inklusive "
        "diskmaskin, micro, kyl och frys, med plats för matgrupp vid fönstret. Luftigt "
        "vardagsrum med stora fönster och utgång till balkongen. Två sovrum, det större med "
        "plats för dubbelsäng, det mindre med garderob. Separat wc och separat duschrum, båda "
        "med ljust kakel och klinker. Vindsförråd. Mäklaren lyfter fram att planlösningen "
        "öppnar för ombyggnad och att en kakelugn eventuellt kan återinstalleras efter "
        "erforderliga tillstånd.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 23 september 2026 till "
     "9 500 000 kr, <b>11,8 % över utgångspriset</b> på 8 495 000 kr – 137 700 kr/kvm för en "
     "trea om 69 kvm. Bostaden går inte att "
     "buda på och står nedtonad på sin plats i rangordningen. Slutpriset är nu en datapunkt i "
     "Birkastan, samma pool som Brävallagatan 9B värderas mot, och en av de observationer "
     "modellen prövas emot. Riskerna nedan står kvar som de skrevs – de gällde bostaden och "
     "gäller den fortfarande, men de är nu köparens och inte era."),
    ("Avgiften har höjts kraftigt flera år i rad", "Medel", "845 kr/kvm och år 2025 mot 695 år "
     "2024, 609 år 2023 och 564 år 2022 – en ökning med 50 % på tre år. Ytterligare 5 % kom "
     "från kvartal två 2026. Styrelsen anger att målet är att återgå till 2–3 % per år, men "
     "uppgift om räntesats inväntades ännu från kassören när mäklaren kontrollerade i juni "
     "2026. Föreningen är samtidigt mycket lågt belånad, så höjningarna har gått till drift och "
     "underhåll snarare än till räntor."),
    ("Löpande relining och partiella stambyten", "Medel", "Föreningen byter stammar successivt "
     "när medlemmar renoverar. Under 2025 relinades en köksstam i gårdshuset, under 2026 "
     "ytterligare en i gathuset plus ett stambyte i en lägenhet. Det betyder att arbetet pågår "
     "och att det kommer att fortsätta – begär besked om hur många stammar som återstår och om "
     "den här lägenhetens kök- och badrumsstammar är åtgärdade."),
    ("Hissrenovering finansierad med nya lån", "Medel", "Skulden steg från 2 095 till "
     "2 530 kr/kvm under 2025 eftersom hissrenoveringen lånefinansierades. Nivån är fortfarande "
     "låg och belåningsgraden bara 5,6 %, men riktningen är uppåt och fyra större poster "
     "– fönstermålning 2028, tegeltak 2029–2030, fasadputs 2030–2035 – ligger framför."),
    ("Gårdshus utan fri sikt", "Medel", "Bostaden ligger i gårdshuset. Söderbalkongen och "
     "våning 3 av 4 ger gott ljus, men fri sikt och utblick finns inte, och grönskan syns inte "
     "från fönstren. Det är objektets tydligaste avvikelse från ert miljökriterium."),
    ("Två separata våtrum av äldre snitt", "Låg", "Separat wc och separat duschrum, båda enkelt "
     "inredda. Att slå ihop dem till ett större badrum är en naturlig uppgradering men kräver "
     "föreningens godkännande och samordning med stamarbetet."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "<b>Mycket låg belåning: 2 530 kr/kvm och en belåningsgrad på 5,6 %</b>, räntekänslighet "
    "3,0 % och 93,3 % av intäkterna från årsavgifter.",
    "Positivt resultat 2025 (+306 tkr) efter bankbyte som sänkte räntekostnaderna med 85 tkr.",
    "Stor balkong i soligt söderläge mot innergården.",
    "Våning 3 av 4 med hiss i ett sekelskifteshus.",
    "Hissarna renoverade 2025 och värmesystemet uppgraderat samma år.",
    "Gediget utgångsläge för ett par som vill sätta egen prägel – planlösningen öppnar för "
    "ombyggnad och en kakelugn kan eventuellt återinstalleras.",
    "Bastu, hobbyrum, två tvättstugor och grönskande förgård.",
    "Birkastan: Rörstrandsgatan runt hörnet, Vasaparken och Karlbergssjön inom promenadavstånd.",
  ],
  price_reason="Utgångspriset på 8 495 000 kr motsvarar 123 100 kr/kvm boarea. Birkastan är en tät "
             "delmarknad och prisbilden vilar på ett brett underlag. Det som talar upp är "
             "söderbalkongen, våning 3 av 4 med hiss, tre rum på 69 kvm och en förening med "
             "en belåningsgrad på 5,6 %, bland urvalets lägsta. Det som talar ned är "
             "gårdshusläget utan fri sikt, "
             "en avgift som stigit 50 % på tre år, och att bostaden är gedigen men inte "
             "renoverad – wc och duschrum är separata och av äldre snitt.",
  renovation="Ingen kritisk renovering. De två våtrummen är den naturliga posten: att slå ihop "
             "separat wc och duschrum till ett badrum kostar 250–400 tkr och kräver föreningens "
             "godkännande samt samordning med det pågående stamarbetet. Köket är modernt och "
             "behöver ingenting. En återinstallerad kakelugn är en möjlig uppsida.",
 ),
 dict(
  slug="alstromergatan35", added_on="2026-09-17", active=False, left_list_on="2026-10-16",
  name="Alströmergatan 35",
  district="Kungsholmen, Stockholm",
  heading="2 rok, 55 + 26 kvm, etage 5–6 av 6",
  agent="Historiska Hem",
  url_booli="https://www.booli.se/annons/6263506",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-kungsholmen-alstromergatan-35-OBJ5PRLH382TJL8PCMTBE/",
  asking_price=6495000, living_area=55, secondary_area=26, rooms="2", fee=3620, running_costs=1272,
  fee_note=" + 99 kr/mån obligatoriskt bredband",
  floor="5+6 av 6", lift="Ja, till våning 5",
  balcony="Ja, balkong i soligt läge från köket",
  build_year="1941–42 (arkitekt Albin Stark)",
  energy="E – 139 kWh/kvm/år primärenergital mot ett nybyggnadskrav på 85 (giltig till 2029-07-15)",
  association="Brf Ankaret 23", org_number="716422-1884",
  land="Äganderätt – föreningen äger marken, inklusive mark runt huset med 15 parkeringsplatser",
  owns_land=True,
  association_size="35 bostadsrätter, total lägenhetsyta 1 215 kvm. Föreningen bildades 1993 och "
                   "äger även marken runt huset med 15 parkeringsplatser, sopstation och "
                   "cykelställ. Förvaltning av Nabo. Tvättstuga i källaren med digital bokning.",
  accounts_year="2025",
  forening=dict(sparande_kvm=37, skuld_kvm=14390, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "14 390 kr"),
    ("Soliditet", "11 %"),
    ("Sparande / kvm totalyta", "37 kr"),
    ("Räntekänslighet", "15,51 %"),
    ("Årsavgift / kvm bostadsrättsyta", "928 kr"),
    ("Genomsnittlig skuldränta", "2,08 %"),
    ("Fastighetslån totalt", "ca 17,5 Mkr"),
    ("Årets resultat", "−1 166 029 kr"),
  ],
  maintenance_done="Balkongrenovering 2003–2004, säkerhetsdörrar och postboxar 2009, nya elstigar "
                  "med 3-fas till samtliga lägenheter 2016, <b>stambyte inklusive nya badrum "
                  "2018</b>, tvättstugan moderniserad och relining i bottenplattan 2019, nytt "
                  "låssystem 2020, relining av stuprör 2022, nya sopkärl 2023, renovering av "
                  "delar av fasaden 2025. I bostaden: nedre badrummet renoverat och stambytt "
                  "2018, övre badrummet 2014, köket 2009. Nuvarande ägare har låtit installera "
                  "kamin med skorsten och ersatt två takfönster.",
  maintenance_plan="Byte av hisstorg samt fortsatt fasadrenovering 2027/2028, vilket enligt "
                 "styrelsen ska finansieras med befintlig kassa. Inga planerade "
                 "avgiftsändringar (avstämt september 2026). Avgifterna höjdes <b>15 % 2025 och "
                 "12 % 2026</b> för att nästan fördubbla amorteringstakten.",
  view="Huset ligger en bit in från gatan mitt i kvarteret Ankaret, omringat av gårdar, vilket "
         "ger ett ovanligt lugnt läge för innerstaden. Från sovloftet under taknocken syns "
         "himlen genom takfönster. Kungsholmen erbjuder bad åt alla håll – Hornsbergs strand, "
         "Rålambshovsparken och Norr Mälarstrand inom promenadavstånd – men utblicken från "
         "bostaden är tak och gårdar, inte vatten eller park.",
  light="Det här är ett av urvalets starkaste ljuslägen. Bostaden ligger <b>högst upp i huset</b>, "
       "plan 5 och 6 av 6, i etage. Vardagsrummet på övervåningen löper genomgående från sida "
       "till sida med ljusinsläpp från takfönster i båda riktningarna, öppet bjälklag, synligt "
       "murverk och en takhöjd som når 378 cm som mest. Sovloftet under taknocken har ytterligare "
       "ett takfönster rakt mot himlen. Från köket på nedre planet nås balkongen i soligt läge "
       "med morgonsol. Hissen går till plan 5, vilket täcker huvudentrén. Invändningen är att "
       "26 av de 81 kvadratmetrarna inte är mätvärd area – ljuset finns, men en del av ytan "
       "ligger under snedtak.",
  light_rating="Mycket god",
  light_short="Högst upp i huset, takfönster i två riktningar, 378 cm takhöjd, balkong i solläge",
  condition="Unikt och välhållet etagehem. Hallen har dubbelgarderob med skjutdörrar i spegelglas, "
        "mörkgröna väggar och svartbetsat trägolv. Köket är inrett med vita skåp från Kvik, "
        "svarta kompositbänkskivor och vitt kakel, med induktionshäll, ugn, diskmaskin och "
        "kyl/frys, och en glasad pardörr ut till balkongen; golvet är svartbetsad fiskbensparkett. "
        "Övervåningens vardagsrum har öppet bjälklag, synligt murverk, brädgolv och en "
        "<b>braskamin</b> installerad av nuvarande ägare. Rummet går att dela av för ett "
        "ytterligare sovrum. Sovloftet rymmer dubbelsäng och förvaring. Två badrum: det nedre med "
        "badkar, wc, handfat och handduksvärmare, renoverat och stambytt 2018; det övre helkaklat "
        "i svart med dusch, wc, handfat och handduksvärmare, renoverat 2014. Vindsförråd.",
  risks=[
    ("Urvalets högsta skuldsättning och lägsta soliditet", "Kritisk", "14 390 kr per kvadratmeter "
     "bostadsrättsyta – nästan dubbelt så högt som näst högsta noteringen i urvalet – och en "
     "soliditet på <b>11 %</b>. Räntekänsligheten är 15,51 %: en procentenhets högre ränta "
     "kräver en avgiftshöjning på över femton procent för att hålla kassaflödet. Snitträntan är "
     "i dag 2,08 %, alltså nära golvet, vilket betyder att risken ligger helt på uppsidan. "
     "Föreningen redovisar förlust fyra år i rad, senast −1,17 Mkr. Det här är den finansiellt "
     "svagaste föreningen i urvalet."),
    ("Avgiften har höjts 15 % och 12 % två år i rad", "Hög", "Höjningarna genomfördes för att "
     "nästan fördubbla amorteringstakten och möjliggöra framtida underhåll. Det är rätt "
     "åtgärd – men den betyder att ni köper in er i en förening som redan tagit ut 29 % mer i "
     "avgift på två år och som fortfarande har 14 390 kr/kvm i skuld. Årsavgiften ligger på "
     "928 kr/kvm och år. Fråga efter amorteringsplanen och hur lång tid nedbetalningen är "
     "beräknad att ta."),
    ("Vindsplanet värms med eldrivna element", "Medel", "Mäklaren anger att uppvärmningen på "
     "vindsplanet sker med eldrivna element, att hushållselen växlar kraftigt mellan årstiderna "
     "och att snittet ligger kring 1 000 kr/mån – 12 000 kr per år. Den kostnaden ligger på er "
     "och inte på föreningen, och den är redovisad i driftskostnaden ovan. I ett rum med 378 cm "
     "takhöjd och takfönster i båda riktningarna är det en post som kan bli större än snittet "
     "en kall vinter."),
    ("26 av 81 kvadratmeter är inte mätvärd area", "Medel", "Bostaden marknadsförs som 55 kvm "
     "boarea plus 26 kvm biarea, där biarean utgörs av ytor under snedtak och loftet. I "
     "lägenhetsförteckningen är bostaden registrerad som <b>1 rum och kök</b>. Modellen räknar "
     "på boarean, alltså 55 kvm, vilket är rätt – men kvadratmeterpriset på den totala golvytan "
     "är en annan och lägre siffra, och det är golvytan ni faktiskt bor på. Kontrollera vad "
     "andelstalet baseras på."),
    ("Hissen går bara till plan 5", "Låg", "Hiss finns till våning 5, alltså till bostadens "
     "entréplan. Övervåningen och loftet nås med invändig trappa, vilket är normalt för ett "
     "etagehem. Byte av hisstorg ligger i planen för 2027/2028."),
  ],
  strengths=[
    "Föreningen äger marken, inklusive mark runt huset med 15 parkeringsplatser.",
    "<b>Högst upp i huset (plan 5–6 av 6)</b> med hiss till entréplanet, takfönster i två "
    "riktningar och 378 cm takhöjd som mest.",
    "Braskamin, öppet bjälklag, synligt murverk och brädgolv – en ovanligt karaktärsfull "
    "vindsvåning i ett funkishus från 1941.",
    "Två badrum, båda renoverade (2018 respektive 2014), och balkong i soligt läge från köket.",
    "Stambyte inklusive nya badrum är gjort 2018, elstigar med 3-fas 2016, relining 2019 och 2022.",
    "Låg avgift i kronor: 3 620 kr/mån för 81 kvm golvyta.",
    "Snittränta 2,08 % – näst lägst i urvalet efter Brf Montebello 1 – och styrelsen anger "
    "att fasad och hisstorg "
    "2027/2028 ska betalas ur befintlig kassa utan ny upplåning.",
    "Mycket lugnt läge mitt i kvarteret, med bad och parker åt alla håll på Kungsholmen.",
  ],
  price_reason="Utgångspriset 6 495 000 kr motsvarar 118 100 kr/kvm boarea, eller 80 200 "
             "kr/kvm om biarean räknas med – lågt för Kungsholmen, och en nivå som speglar "
             "föreningen snarare än bostaden. Övre Kungsholmen är en av urvalets tätaste "
             "delmarknader, med nästan trehundra slutpriser inom sex månader, så prisbilden är "
             "väl underbyggd. Det som talar upp är att bostaden ligger högst upp med takfönster "
             "i två riktningar, 378 cm takhöjd, braskamin, två renoverade badrum och balkong – "
             "en kombination som är svår att hitta. Det som talar ned är föreningen: 14 390 "
             "kr/kvm i skuld, 11 % soliditet, 15,51 % räntekänslighet och fyra förlustår i rad. "
             "Modellen prissätter boarean på 55 kvm och ser inte biarean; den ska vägas in vid "
             "sidan av intervallet.",
  renovation="Bostaden behöver ingenting. Båda badrummen är gjorda, köket är från 2009 och "
             "fungerar, kaminen är installerad och två takfönster är utbytta. Den enda "
             "naturliga posten är att dela av vardagsrummet till ett andra sovrum, vilket "
             "mäklaren anger som möjligt och som kostar 40–80 tkr. Den verkliga kostnadsfrågan "
             "här är inte bostaden utan föreningens skuld.",
 ),
 dict(
  slug="bellmansgatan19", added_on="2026-09-17", active=False, left_list_on="2026-10-08",
  name="Bellmansgatan 19",
  district="Mariatorget, Stockholm",
  heading="3 rok, 82 kvm, våning 2 av 3",
  agent="Tradition Mäkleri",
  url_booli="https://www.booli.se/bostad/575155",
  url_agency="https://tradition.se/bostad/lagenhet/bellmansgatan-19-stockholm-obj5pfh6v22shmvdfjqb6",
  asking_price=None, living_area=82, secondary_area=0, rooms="3", fee=5133, running_costs=442,
  fee_note=" + 25 kr/mån balkongavgift",
  floor="2 av 3", lift="Nej", balcony="Ja, rymlig balkong mot lummig innergård med morgonsol",
  build_year="1896",
  energy="D – 91 kWh/kvm/år primärenergital (deklaration 2025-01-08)",
  association="Brf Paris 11, 12, 13", org_number="716416-5925",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="54 lägenheter upplåtna med bostadsrätt i sex fastigheter från 1896 – tre "
                   "gathus och tre gårdshus på Bellmansgatan 19, 21 och 23. Boyta 3 584 kvm. "
                   "Föreningen bildades och förvärvade fastigheterna 1978. Husen förenas av en "
                   "stor gård som angränsar till Van der Nootska palatset; bastu och festlokal "
                   "finns för medlemmarna.",
  accounts_year="2025",
  forening=dict(sparande_kvm=23, skuld_kvm=3578, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm", "3 578 kr"),
    ("Soliditet", "36 %"),
    ("Sparande / kvm", "23 kr"),
    ("Räntekänslighet", "5 %"),
    ("Årsavgift / kvm upplåten med bostadsrätt", "659 kr"),
    ("Energikostnad / kvm", "277 kr"),
    ("Årets resultat", "−423 210 kr"),
    ("Nettoomsättning", "2,50 Mkr"),
  ],
  maintenance_done="Takvärmeanläggning och snörasskydd 2006, säkerhetsdörrar 2010, målning av tak "
                  "och samtliga trapphus 2011, balkonger byggda på 21:ans och 23:ans "
                  "gårdsfasader 2015, balkongbyggnation på 19:ans gårds- och gathus samt "
                  "fasadrenovering av 19:ans gårdsfasader 2017, renovering av husens ytterdörrar "
                  "2018, renovering av innergårdarna 2019, <b>totalspolning och renovering av "
                  "samtliga avloppsledningar 2021</b>, fjärrvärmeanslutning för varmvatten 2022, "
                  "vattenburna element installerade i alla lägenheter och konvertering från "
                  "direktverkande el 2023, OVK 2025. Under 2026 fasadrenovering av 19:ans fasad "
                  "mot bakgård samt stamspolning.",
  maintenance_plan="Inga beslutade avgiftsändringar enligt mäklaren (kontrollerat 2026-09-13). "
                 "Årsredovisningen anger dock att <b>avgifterna höjdes 10 % från den 1 april "
                 "2026</b> för att möta kostnader och underhåll – höjningen är alltså redan "
                 "genomförd och ligger i den avgift som redovisas här. Under 2025 amorterades "
                 "85 tkr.",
  view="Balkongen ligger mot föreningens stora innergård, som under sommaren är lummig och "
         "angränsar till Van der Nootska palatset. Det höga läget ger enligt mäklaren utsikt "
         "över grönskande träd och buskar samt takåsar. Bellmansgatan är en av Södermalms mest "
         "attraktiva adresser, och Sankt Paulsgatan intill har nyligen blivit gågata. "
         "Mariatorget ligger runt hörnet. Det här är en av urvalets bättre kombinationer av "
         "grönska i utblicken och innerstadsläge.",
  light="Bostaden är <b>genomgående med fönster åt två olika väderstreck</b> och har 3,4 meter i "
       "takhöjd, vilket ger både ljus och rymd. Balkongen mot gården fångar morgon- och "
       "förmiddagssol. Djupa fönsternischer, takrosetter och höga bröstpaneler hör till "
       "årgången. Det som håller tillbaka betyget är höjden: våning 2 av 3, utan hiss. "
       "Mäklaren beskriver läget som högt i förhållande till gården, men två trappor upp i ett "
       "trevåningshus från 1896 ger varken fri sikt eller kvällssol.",
  light_rating="God",
  light_short="Genomgående åt två väderstreck, 3,4 m takhöjd, balkong mot lummig gård – våning 2 av 3",
  condition="Välskött och genomgående i fint skick, med flertalet originaldetaljer bevarade: trägolv "
        "i utmärkt skick, djupa fönsternischer, takrosetter, stuckaturer, höga bröstpaneler, "
        "3,4 meter i takhöjd och speglade dörrar. Stort vardagsrum med en <b>fungerande "
        "kakelugn från byggnadsåret</b>, balkong med utsikt, två väldisponerade sovrum, "
        "platsbyggd förvaring och ett helkaklat badrum med tvättmaskin. Rymligt kök. Enligt "
        "mäklaren finns möjlighet att enkelt få till ett extra sovrum med separat ingång. "
        "Mycket rymligt vindsförråd.",
  risks=[
    ("Sparandet är i praktiken noll", "Hög", "23 kr per kvadratmeter 2025, efter 2 kr 2024 och "
     "7 kr 2023. Resultatet var −423 tkr, varav 506 tkr avskrivningar. Föreningen höjde "
     "avgifterna 10 % från april 2026 just för att möta detta, och amorterade 85 tkr under "
     "2025 – men med 54 lägenheter i sex hus från 1896 är underhållsbehovet stort och "
     "sparandet litet. Begär underhållsplanen och budgeten för 2026."),
    ("Soliditet 36 % med en uppskrivningsfond i botten", "Medel", "Det egna kapitalet innehåller "
     "en uppskrivningsfond om 388 tkr och en balkongfond om 4,29 Mkr, medan det balanserade "
     "resultatet är −4,92 Mkr. Soliditeten på 36 % vilar alltså delvis på poster som inte är "
     "likvida medel. Skulden ligger på 3 578 kr/kvm, vilket är måttligt, och räntekänsligheten "
     "på 5 %."),
    ("Ingen hiss, våning 2 av 3", "Medel", "Huset saknar hiss. Bostaden ligger två trappor upp "
     "i ett trevåningshus, alltså näst översta våningen räknat i plan – men utan fri sikt och "
     "utan kvällssol på balkongen, som ligger mot gården."),
    ("Mäklaren och årsredovisningen säger olika om avgiften", "Medel", "Mäklaren anger att inga "
     "avgiftsändringar är beslutade (kontrollerat 2026-09-13), medan årsredovisningen skriver "
     "att avgifterna höjdes 10 % från den 1 april 2026. Den mest sannolika tolkningen är att "
     "höjningen redan är genomförd och att inga <i>ytterligare</i> höjningar är beslutade – men "
     "be styrelsen bekräfta vilken avgift som gäller och om fler höjningar diskuteras."),
    ("Fasadrenovering pågår 2026", "Låg", "Fasaden mot bakgård på nr 19 renoveras under 2026, "
     "tillsammans med stamspolning. Avloppsledningarna totalrenoverades 2021 och elsystemet "
     "konverterades till vattenburen värme 2023, så de stora posterna är i huvudsak gjorda – "
     "men <b>stammarna i kök och bad har inte bytts</b> i ett hus från 1896, bara spolats och "
     "renoverats. Fråga vad renoveringen 2021 faktiskt omfattade."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "<b>3,4 meter i takhöjd</b> och genomgående planlösning med fönster åt två väderstreck.",
    "Fungerande kakelugn från byggnadsåret 1896, stuckaturer, takrosetter, höga bröstpaneler "
    "och trägolv i utmärkt skick.",
    "Rymlig balkong mot en stor, lummig innergård som angränsar till Van der Nootska palatset.",
    "Energiklass D med 91 kWh/kvm och år – näst bäst i urvalet, efter konverteringen från "
    "direktverkande el till vattenburen fjärrvärme 2023.",
    "Samtliga avloppsledningar totalspolade och renoverade 2021.",
    "Möjlighet att enkelt inreda ett extra sovrum med separat ingång.",
    "Bastu och festlokal för medlemmarna; Mariatorget och Sankt Paulsgatans gågata runt hörnet.",
  ],
  price_reason="Inget utgångspris är publicerat – objektet marknadsförs som kommande försäljning. "
             "Mariatorget är en av urvalets dyraste delmarknader och ligger 15–20 % över "
             "Södermalms stadsdelssnitt; jämförelseobjekten tas därifrån och inte ur stadsdelen. "
             "Det som talar upp är takhöjden på 3,4 m, den fungerande kakelugnen, den "
             "genomgående planlösningen, balkongen mot den lummiga gården och energiklass D. "
             "Det som talar ned är avsaknaden av hiss, våning 2 av 3 och en förening vars "
             "sparande är i praktiken noll och som just höjt avgiften 10 %.",
  renovation="Bostaden behöver ingenting akut – den är välskött och badrummet är helkaklat med "
             "tvättmaskin. Köket är rymligt men inte nytt; en modernisering kostar 250–450 tkr "
             "och är ren uppsida. Det extra sovrummet med separat ingång ligger på 60–120 tkr. "
             "Den öppna frågan är föreningens: stammarna i kök och bad är renoverade och "
             "spolade 2021 men inte utbytta i ett hus från 1896.",
 ),
 dict(
  slug="fleminggatan70", added_on="2026-09-17", active=False, left_list_on="2026-09-19",
  name="Fleminggatan 70",
  district="Kungsholmen, Stockholm",
  heading="3 rok, 73 + 10 kvm, vindsvåning 6 tr",
  agent="Nestor Fastighetsmäkleri",
  url_booli="https://www.booli.se/bostad/575535",
  url_agency="https://nestorfastighetsmakleri.se/objekt/nestor-fastighetsmakleri-fleminggatan-70-ljus-vindslagenhet-med-stora-sociala-ytor/",
  asking_price=None, living_area=73, secondary_area=10, rooms="3", fee=3566, running_costs=458,
  floor="6 av 6", lift="Ja",
  balcony="Booli anger balkong; annonsen nämner tidigare bygglov för terrass från sovrummet",
  build_year="1928",
  energy="E – 124 kWh/kvm/år mot ett nybyggnadskrav på 78 (giltig till 2028-05-13)",
  association="Brf Dykaren 15", org_number="716425-8019",
  land="Äganderätt – föreningen äger kvarteret Dykaren 15 med tillhörande mark", owns_land=True,
  association_size="21 lägenheter med bostadsrätt och två lokaler med hyresrätt. Föreningen "
                   "förvärvade fastigheten 1993. Innergård, cykelförråd, tvättstuga och "
                   "barnvagnsrum.",
  accounts_year="2025",
  forening=dict(sparande_kvm=201, skuld_kvm=2724, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Slutpris", "9 500 000 kr (2026-09-18)"),
    ("Slutpris / kvm bostadsyta", "130 100 kr (114 500 kr räknat på 73 + 10 kvm)"),
    ("Räntebärande skuld / kvm bostadsrättsyta", "2 724 kr"),
    ("Soliditet", "71 %"),
    ("Sparande / kvm totalyta", "201 kr"),
    ("Yttre fond", "2,62 Mkr"),
    ("Årsavgift / kvm bostadsrättsyta", "585 kr"),
    ("Räntekänslighet", "4,66 %"),
    ("Genomsnittlig skuldränta", "2,46 %"),
    ("Fastighetslån totalt", "4,37 Mkr"),
    ("Årets resultat", "+85 469 kr"),
    ("Årsavgifternas andel av intäkter", "60,6 %"),
  ],
  maintenance_done="<b>Stambyte och byte av elstigar 1986.</b> Säkerhetsdörrar och digitalt "
                  "låssystem 2016, rörelsesensorer i trapphuset 2017, OVK 2018 med åtgärder "
                  "2019, förbättrat brandskydd, radonmätning och ny entrédörr till hyreslokalen "
                  "2020, underhåll av tak 2021, upprustning av port, portal och innergård 2022, "
                  "stamspolning 2023, målning av yttertak och ny OVK 2024, "
                  "<b>fönsterrenovering 2025</b>. I början av 2026 gjorde föreningen en extra "
                  "amortering om 200 tkr.",
  maintenance_plan="Hissrenovering 2029. Inga avgiftsförändringar planerade (kontrollerat "
                 "2026-05-11).",
  view="Vindsvåningen ligger över takåsarna med badrummets fönster mot en enligt mäklaren "
         "enastående utsikt, och sovrummen mot en lugn innergård. Fridhemsplan ligger runt "
         "hörnet, och Norr Mälarstrand och Rålambshovsparken nås på kort promenad med "
         "promenadvägar, bad och grönområden. Utblicken från bostaden är stadens tak snarare än "
         "grönska eller vatten – det senare kräver en promenad, men den är kort.",
  light="Vindsvåning högst upp med hiss – kombinationen som bara ett fåtal objekt i urvalet "
       "erbjuder. Vardagsrummet är socialt och ljust disponerat i halvöppen planlösning mot "
       "köket, med ljusinsläpp genom <b>flera fönsterpartier och takfönster</b> och vackert "
       "synliga takbjälkar. Det större sovrummet har två fönsterpartier och det finns ett "
       "tidigare bygglov för terrass från just det rummet. Även badrummet har fönsterparti. "
       "Tydlig vindskaraktär med god takhöjd. Det som håller tillbaka betyget något är att "
       "sovrummen vetter mot gården och att vi inte vet exakt vilka väderstreck takfönstren "
       "har – kontrollera vid visning.",
  light_rating="Mycket god",
  light_short="Vindsvåning högst upp med hiss, takfönster och flera fönsterpartier",
  condition="Ytoptimerat och genomgående med goda materialval. Välkomnande hall. Stilrent kök i "
        "halvöppen planlösning mot vardagsrummet, med mörk bänkskiva, sobert färgade luckor och "
        "full maskinell utrustning inklusive diskmaskin, induktionshäll och vinkyl. Socialt "
        "vardagsrum med synliga takbjälkar och plats för soffgrupp, tv-möblemang och matplats. "
        "Två sovrum – ett större med två fönsterpartier och tidigare bygglov för terrass, ett "
        "mindre. Helkaklat badrum med fönsterparti, vägghängd wc, inkaklat badkar, handdukstork "
        "och kombinerad tvättmaskin/torktumlare. Bostaden kräver ingen renovering.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 18 september 2026 till 9 500 000 kr. Något utgångspris publicerades aldrig, så det finns inget budutfall att mäta mot – bara priset. 130 100 kr/kvm för en vindsvåning om 73 kvm boarea med hiss, eller 114 500 kr/kvm om biytan om 10 kvm räknas med. Bostaden går inte att köpa och ingår inte i rangordningen; den står kvar därför att slutpriset nu är en datapunkt i Övre Kungsholmen, samma pool som Alströmergatan 35 värderas mot."),
    ("Skulden steg 31 % under 2025", "Medel", "Från 2 076 till 2 724 kr/kvm bostadsrättsyta på "
     "ett år. Nivån är fortfarande låg i urvalet och soliditeten är 71 %, resultatet positivt "
     "(+85 tkr) och sparandet 201 kr/kvm efter att ha varit negativt tre år i rad. Föreningen "
     "gjorde dessutom en extra amortering om 200 tkr i början av 2026. Riktningen på "
     "skuldsiffran är ändå värd en fråga: vad finansierades?"),
    ("Knappt 40 % av intäkterna kommer från lokaler", "Medel", "Årsavgifterna står för 60,6 % av "
     "rörelseintäkterna; två lokaler med hyresrätt bär resten. Det förklarar den låga avgiften "
     "på 585 kr/kvm och år, men med tjugoen lägenheter i föreningen får ett hyresbortfall stort "
     "genomslag. Kontrollera kontraktens löptid."),
    ("Hissrenovering 2029", "Medel", "Den enda beslutade posten i underhållsplanen, och en dyr "
     "sådan i en förening med tjugoen lägenheter. Yttre fonden ligger på 2,62 Mkr, vilket är "
     "gott, men begär kostnadsuppskattningen. Hissen är samtidigt det som gör den här bostaden "
     "till vad den är – utan den vore det sex trappor."),
    ("Bostaden är registrerad som 2 rok om 73 kvm", "Medel", "Enligt den ekonomiska planen är "
     "bostaden 73 kvm och 2 rum och kök; den disponeras som 3 rum och kök efter ombyggnation, "
     "och den faktiska uppmätningen ger 73 kvm boarea plus 10 kvm biarea. Modellen räknar på "
     "73 kvm boarea. Kontrollera att ombyggnaden är godkänd av föreningen – annonsen anger att "
     "all omfattande renovering måste godkännas."),
    ("Balkonguppgiften går isär", "Låg", "Booli anger att bostaden har balkong; mäklarens egen "
     "faktaruta nämner ingen balkong utan bara ett tidigare bygglov för terrass från sovrummet. "
     "Reda ut vilket som gäller – det påverkar både värdet och vad ni faktiskt får."),
    ("Stambyte 1986", "Låg", "Stammarna byttes för fyrtio år sedan och spolades 2023. Det är "
     "gjort, men ligger i den senare halvan av en stams livslängd. Fönstren renoverades 2025 "
     "och taket målades 2024, så de yttre posterna är i gott skick."),
  ],
  strengths=[
    "Föreningen äger marken (kvarteret Dykaren 15).",
    "<b>Vindsvåning högst upp med hiss</b> – takfönster, synliga takbjälkar och flera "
    "fönsterpartier.",
    "Låg avgift: 585 kr/kvm och år, 3 566 kr/mån för 83 kvm golvyta, inklusive värme, vatten "
    "och bredband 1000/1000.",
    "Låg skuld (2 724 kr/kvm), soliditet 71 %, positivt resultat och en yttre fond på 2,62 Mkr.",
    "Extra amortering om 200 tkr i början av 2026.",
    "Fönsterrenovering 2025, yttertak målat 2024, stamspolning 2023 – de löpande posterna är "
    "gjorda.",
    "Inflyttningsklar med goda materialval; badrum med fönster, badkar och tvättpelare.",
    "Fridhemsplan runt hörnet, Norr Mälarstrand och Rålambshovsparken på kort promenad.",
  ],
  price_reason="Inget utgångspris är publicerat – objektet ligger som kommande försäljning. Övre "
             "Kungsholmen är en tät delmarknad och prisbilden vilar på ett brett underlag. Det "
             "som talar upp är kombinationen vindsvåning högst upp <i>med hiss</i>, takfönster, "
             "83 kvm golvyta, ett inflyttningsklart skick och en avgift på bara 3 566 kr/mån. "
             "Det som talar ned är att sovrummen vetter mot gården, att bostaden formellt är "
             "2 rok, att knappt 40 % av föreningens intäkter kommer från lokaler och att en "
             "hissrenovering ligger 2029.",
  renovation="Ingen. Kök och badrum är gjorda med goda materialval, och ytskikten är hela. Den "
             "enda uppsidan att bygga är terrassen från sovrummet, där bygglov tidigare funnits "
             "– kostnad 150–350 tkr beroende på utförande, och det kräver både nytt bygglov och "
             "föreningens godkännande. Föreningens post är hissen 2029.",
 ),
 dict(
  slug="danderydsgatan28b", added_on="2026-09-17", active=False, left_list_on="2026-10-16",
  name="Danderydsgatan 28B",
  district="Östermalm, Stockholm",
  heading="2 rok, 62 kvm, våning 0,5 av 4",
  agent="Fantastic Frank",
  url_booli="https://www.booli.se/bostad/4005869",
  url_agency="https://www.fantasticfrank.com/sv/stockholm/bostad/danderydsgatan-28b/",
  asking_price=None, living_area=62, secondary_area=0, rooms="2", fee=3555, running_costs=416,
  floor="0,5 av 4", lift="Ja", balcony="Egen uteplats mot grönskande innergård",
  build_year="1903",
  energy="E – 155 kWh/kvm/år primärenergital mot ett nybyggnadskrav på 105 (giltig till 2029-07-16)",
  association="Brf Vakteln 4-5", org_number="769629-0639",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="89 medlemmar – urvalets största förening. Taxeringsvärde 247 Mkr. "
                   "Föreningen har flera lokaler, varav den större fick ny hyresgäst i "
                   "september 2025. Förvaltning av Nabo.",
  accounts_year="2025",
  forening=dict(sparande_kvm=52, skuld_kvm=8852, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 852 kr"),
    ("Soliditet", "84 %"),
    ("Sparande / kvm totalyta", "52 kr"),
    ("Årsavgift / kvm bostadsrättsyta", "663 kr"),
    ("Räntekänslighet", "13,29 %"),
    ("Genomsnittlig skuldränta", "2,04 %"),
    ("Fastighetslån totalt", "32,6 Mkr"),
    ("Årets resultat", "−792 243 kr"),
    ("Årsavgifternas andel av intäkter", "80,2 %"),
  ],
  maintenance_done="Årsredovisningen för 2025 redovisar i första hand finansiellt arbete: tre lån "
                  "om sammanlagt 28 Mkr omförhandlades i en konkurrensutsatt process till "
                  "10 Mkr hos Danske Bank på 3 år till 2,66 %, 10 Mkr hos Danske Bank på 4 år "
                  "till 2,83 % och 8 Mkr hos SEB på 1 år till 2,38 %. Räntekostnaderna sjönk "
                  "33 tkr mot 2024. Föreningen säkrade också en ny hyresgäst till den större "
                  "lokalen, som stått tom under 2024.",
  maintenance_plan="Styrelsen har påbörjat en översyn av den ekonomiska och tekniska "
                 "förvaltningen och utvärderat nya anbud. Intäkterna från den större lokalen "
                 "väntas öka med cirka 340 tkr under 2026 tack vare helårseffekt och avtalad "
                 "hyreshöjning. Något större underhållsprojekt redovisas inte.",
  view="Bostaden har en egen uteplats mot en grönskande innergård med ostört läge. Lärkstaden "
         "är en av Östermalms lugnaste och mest sammanhållna miljöer, med Engelbrektskyrkan och "
         "Humlegården inom promenadavstånd. Utblicken är gårdens grönska – men eftersom "
         "bostaden ligger en halvtrappa upp är den grönskan i ögonhöjd snarare än nedanför.",
  light="Här går kvaliteterna åt olika håll. Bostaden har <b>fönster i två olika väderstreck</b>, "
       "generös takhöjd, välbevarade originalstuckaturer och det mäklaren kallar ett "
       "beundransvärt ljusinsläpp, plus en egen uteplats mot gården. Men våningsplanet är "
       "<b>0,5 av 4</b> – en halvtrappa upp – vilket är det lägsta läget i urvalet tillsammans "
       "med Döbelnsgatan 87. Marknaden i det här materialet drar av för gatuplan, och modellen "
       "gör detsamma. För er, vars främsta kriterium är mycket ljus genom fönster mot något "
       "öppet, är detta objektets avgörande invändning: en halvtrappa upp ser man gården, "
       "inte himlen.",
  light_rating="Mindre god",
  light_short="Fönster åt två väderstreck och uteplats, men en halvtrappa upp i ett fyravåningshus",
  condition="Stilfull sekelskiftesbostad med inbjudande planlösning. Vacker parkett, rogivande "
        "sovrum med gott om förvaring, <b>öppen spis</b>, generös takhöjd och välbevarade "
        "originalstuckaturer. Egen uteplats mot den grönskande innergården. Föreningen beskrivs "
        "som välskött och fastigheten är från 1903. Underlaget från mäklaren är kortfattat – "
        "annonsen är byggd som bildsida snarare än faktablad – så skicket i detalj behöver "
        "bedömas på plats.",
  risks=[
    ("Hög skuld och stor förlust", "Hög", "8 852 kr per kvadratmeter bostadsrättsyta och ett "
     "resultat på −792 tkr för 2025, efter −1 351 tkr 2024 och −904 tkr 2023. Sparandet ligger "
     "på 52 kr/kvm. Styrelsen arbetar aktivt och har omförhandlat 28 Mkr i lån till 2,38–2,83 % "
     "med god riskspridning, och lokalintäkterna väntas öka cirka 340 tkr under 2026 – men "
     "skulden är hög, förlusterna återkommande och avgiften har höjts från 458 till 663 kr/kvm "
     "på två år."),
    ("Våning 0,5 av 4", "Hög", "En halvtrappa upp. Det är det lägsta läget i urvalet "
     "tillsammans med Döbelnsgatan 87, och det går inte att åtgärda. Modellen drar av för "
     "gatuplan; för er väger det tyngre än så, eftersom ljus via högt läge är det kriterium ni "
     "satt främst."),
    ("Två rum på 62 kvm", "Medel", "Bostaden ger ett sovrum och en sällskapsdel. Det är en av urvalets minsta boarea, och underlaget "
     "nämner ingen möjlighet "
     "till ombyggnad. För ett par "
     "som vill ha både sovrum och arbetsrum är det en begränsning."),
    ("Underlaget från mäklaren är tunt", "Medel", "Annonsen innehåller en kort beskrivning, en "
     "faktaruta och tre dokument. Det saknas rumsbeskrivningar, uppgift om utfört och planerat "
     "underhåll, energideklarationens detaljer och besked om avgiftsförändringar. Begär "
     "föreningens underhållsplan och en fullständig objektsbeskrivning innan bud."),
    ("Energiklass E i ett hus från 1903", "Låg", "155 kWh/kvm och år i primärenergital mot ett "
     "nybyggnadskrav på 105. Radonmätning och OVK är utförda och åtgärdsförslag har lämnats. "
     "Deklarationen löper till 2029."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "Egen uteplats mot en grönskande, ostörd innergård – ovanligt på Östermalm.",
    "Fönster i två väderstreck, generös takhöjd, öppen spis och välbevarade originalstuckaturer.",
    "Hiss finns trots det låga våningsplanet.",
    "Låg avgift i kronor: 3 555 kr/mån för 62 kvm inklusive värme, vatten, kabel-tv och bredband.",
    "Soliditet 84 % och ett taxeringsvärde på 247 Mkr.",
    "Lånestocken omförhandlad 2025 till 2,38–2,83 % med spridning över ett, tre och fyra år – "
    "ingen räntevägg framför.",
    "Lärkstaden: en av Östermalms lugnaste och mest sammanhållna miljöer.",
  ],
  price_reason="Inget utgångspris är publicerat. Lärkstaden är en liten men tät delmarknad och "
             "prisbilden vilar på ett rimligt underlag. Det som talar upp är uteplatsen, "
             "öppna spisen, stuckaturerna, hissen och adressen. Det som talar ned är tungt "
             "vägande: våning 0,5 av 4, två rum på 62 kvm och en förening med 8 852 kr/kvm i "
             "skuld och fyra förlustår i rad. Modellen prissätter gatuplansläget, storleken och "
             "rumsantalet; föreningens balansräkning ligger utanför modellen och ska vägas in "
             "vid sidan av intervallet.",
  renovation="Underlaget räcker inte för att bedöma renoveringsbehovet – mäklaren redovisar "
             "varken kök, badrum eller ytskikt i detalj. Utgå från att ett hus från 1903 med "
             "bevarade originaldetaljer kan kräva både kök och badrum, alltså 450–800 tkr, och "
             "begär en fullständig objektsbeskrivning innan ni räknar. Föreningens egna "
             "underhållsposter är inte redovisade, vilket är den större luckan.",
 ),
 dict(
  slug="narkesgatan2", added_on="2026-09-17", active=False, left_list_on="2026-09-18",
  name="Närkesgatan 2",
  district="Södermalm, Stockholm",
  heading="2 rok, 67 kvm",
  agent="Ej angiven – annonsen är avpublicerad efter avslutad affär",
  url_booli="https://www.booli.se/annons/6253236",
  url_agency="—",
  asking_price=8250000, living_area=67, secondary_area=0, rooms="2", fee=3198, running_costs=467,
  floor="Ej angiven", lift="Ja", balcony="Ja",
  build_year="1926",
  energy="Ej redovisad – annonsen är borttagen",
  association="Ej redovisad i det kvarvarande underlaget", org_number="—",
  land="Ej redovisad", owns_land=True,
  association_size="Ej redovisad. Annonsen togs bort ur Booli när affären avslutades "
                   "2026-09-17, och mäklarens objektsida finns inte kvar.",
  accounts_year="—",
  forening=dict(skuld_kvm=None, namnare=None, kalla="saknas"),
  key_figures=[
    ("Slutpris", "9 050 000 kr"),
    ("Utgångspris", "8 250 000 kr"),
    ("Mot utgångspris", "+9,7 %"),
    ("Slutpris / kvm boarea", "135 100 kr"),
    ("Månadsavgift", "3 198 kr"),
    ("Driftkostnad", "467 kr/mån"),
    ("Byggår", "1926"),
    ("Såld", "2026-09-17"),
  ],
  maintenance_done="Ej redovisat – annonsen är borttagen.",
  maintenance_plan="Ej redovisat.",
  view="Närkesgatan ligger i SoFo-kvarteren vid Nytorget, en av Södermalms mest efterfrågade "
         "adresser, med Nytorget och Vitabergsparken inom några minuters promenad.",
  light="Underlaget anger varken våningsplan eller väderstreck. Booli redovisar hiss, balkong och "
       "eldstad men inget mer.",
  light_rating="Ej bedömd",
  light_short="Underlaget saknar uppgift om våningsplan",
  condition="Ej redovisat – annonsen är borttagen.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 17 september 2026 till 9 050 000 kr, "
     "9,7 % över utgångspriset. Objektet ingår inte i rangordningen och går inte att köpa. Det "
     "står kvar i rapporten av ett annat skäl: slutpriset är nu en datapunkt i Tullgården, "
     "alltså i samma pool som Katarina Bangata 33 värderas mot, och det är en av de "
     "observationer modellen prövas emot."),
  ],
  strengths=[
    "Slutpriset är ett färskt facit i precis den delmarknad vi jämför mot: 135 100 kr/kvm för "
    "en tvåa om 67 kvm med hiss, balkong och eldstad, i ett hus från 1926.",
  ],
  price_reason="Bostaden såldes den 17 september 2026 för 9 050 000 kr, 9,7 % över utgångspriset "
             "på 8 250 000 kr. Den ingår inte i rangordningen. Modellens bedömning redovisas i "
             "avsnittet om sålda objekt och är räknad utan bostadens egen affär i poolen.",
  renovation="Ej redovisat.",
 ),
 dict(
  slug="atlasgatan20", added_on="2026-09-17", active=False, left_list_on="2026-09-23",
  # Namnet bytte 2026-09-22, inte bostaden. Booli och den sparade listan kallade
  # den Atlasgatan 20 till och med listlasningen den 20:e och Sankt Eriksgatan 74
  # darefter; maklarens egen adress har hela tiden varit Sankt Eriksgatan (se
  # url_agency). Huset ar ett horn, och bada adresserna ar dess. Slugen star kvar
  # -- den ar var nyckel till raw/, docs/ och images/ och inte ett pastaende om
  # vad huset heter -- men namnet foljer kallan, for det ar namnet lasaren slar upp.
  name="Sankt Eriksgatan 74",
  district="Vasastan, Stockholm",
  heading="2,5 rok, 77 kvm, våning 2 av 5",
  agent="Alicia Edelman Fastighetsmäkleri",
  url_booli="https://www.booli.se/annons/6253809",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/sankt-eriksgatan-74-stockholm-obj5pvjqpz2q6l73738b2",
  asking_price=8495000, living_area=77, secondary_area=0, rooms="2,5", fee=2432, running_costs=488,
  fee_note=" + 168 kr/mån obligatoriskt bredband",
  floor="2 av 5", lift="Ja",
  balcony="Fransk balkong med vy över Atlasområdets takåsar",
  build_year="1927",
  energy="F – 157 kWh/kvm/år primärenergital (deklaration 2018-11-05)",
  association="Brf Loket 35-36", org_number="769600-6787",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="67 medlemmar vid utgången av 2025. Föreningen omfattar flera fastigheter med "
                   "adresser på Atlasgatan 20 och Sankt Eriksgatan 72–74, med flera uthyrda "
                   "lokaler som svarar för merparten av intäkterna. Cykelförråd, grovsoprum, "
                   "gemensam gård med grill och utemöbler samt tvättstuga med fyra tvättmaskiner, "
                   "torktumlare, torkskåp, torkrum och mangel.",
  accounts_year="2025",
  forening=dict(sparande_kvm=281, skuld_kvm=1685, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 685 kr"),
    ("Soliditet", "91 %"),
    ("Sparande / kvm totalyta", "281 kr"),
    ("Räntekänslighet", "4,0 %"),
    ("Årsavgift / kvm bostadsrättsyta", "422 kr"),
    ("Belåningsgrad mot taxeringsvärde", "3,2 %"),
    ("Kassa och bank", "2,17 Mkr"),
    ("Årsavgifternas andel av intäkter", "38 %"),
  ],
  maintenance_done="Stambyte i kök och badrum 1982–1984, elstigare 1984, tak 1984. Hiss och "
                  "samtliga trapphus 2003, balkonger 2004, fjärrvärmecentral 2012, stamspolning "
                  "2015, hiss och två lokaler 2016. Vid OVK-besiktningen 2018 undersöktes och "
                  "rensades stammarna och fönstren kontrollerades – båda visade sig vara i "
                  "bättre skick än väntat, och radonmätningen godkändes. Fasadarbete mot Sankt "
                  "Eriksgatan och takbyte 2023. <b>Samtliga fönster i fastigheten är nu "
                  "renoverade</b>: mot Atlasgatan 2024 och gårdsfasaden i maj 2025.",
  maintenance_plan="2026: reparationsarbete på Atlastrappan (utredning pågår). <b>2027, kvartal 1: "
                 "stam- och reliningprojektet påbörjas</b> i hela fastigheten, med start på "
                 "Atlasgatan 20. 2027: byte av takfönster och balkongpartier i vindsvåningen. "
                 "2029: gårdsfasadarbete, plåtbeslag samt stuprör och fasad på Atlasgatan 20. "
                 "Avgiften höjdes 8 % från 2025-07-01 och ytterligare 8 % från 2026-01-01, och "
                 "en tredje höjning om 8 % är beslutad från 2027-01-01.",
  view="Den franska balkongen vetter ut över Atlasområdets takåsar med sol från morgon fram "
         "till eftermiddag, och det andra sovrummet har fönster mot den lugna innergården. "
         "Atlasområdet – lilla Paris – är ett av Vasastans mest omtyckta kvarter, med "
         "S:t Eriksplan 150 meter bort, Rörstrandsgatan några minuter bort och Vasaparken runt "
         "hörnet. Utblicken är takåsar, inte grönska.",
  light="Vardagsrummet präglas enligt mäklaren av ett härligt ljusinsläpp via ett stort fönster "
        "och den franska balkongen, som ger rymd och en luftig känsla, med sol från morgon fram "
        "till eftermiddag. Sovrum 2 har ett stort fönster mot innergården. Men bostaden ligger på"
        " <b>våning 2 av 5</b>, och det finns ingen riktig balkong – bara en fransk. Ljusbilden "
        "är alltså god: den franska balkongen ser ut över Atlasområdets takåsar, som är öppet, "
        "och sovrummet åt andra hållet ger ett andra väderstreck. Det som saknas är uteplatsen.",
  light_rating="God",
  light_short="Fönster åt två håll, fransk balkong mot takåsarna med förmiddagssol – men ingen riktig "
              "balkong",
  condition="Harmoniskt och smakfullt renoverad 20-talsbostad. Hallen har platsbyggd garderob, rymlig "
        "klädgarderob och ljus fiskbensparkett. Modernt kök med vita luckor, träbänkskiva, vitt "
        "kakel och en stor köksö på hjul, med full maskinell utrustning. Luftigt vardagsrum med "
        "fiskbensparkett, <b>öppen spis</b> och fransk balkong, med plats för både matgrupp och "
        "soffa. Sovrum 1 ligger bakom spröjsade skjutdörrar och rymmer en 180-säng, med rymlig "
        "klädgarderob och platsbyggda garderober med belysning. Sovrum 2 har stort fönster mot "
        "gården. Rymligt badrum med ljust kakel, mörkt klinker, dusch, spegelskåp och "
        "handdukstork. Vindsförråd. Bostaden är inflyttningsklar.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 22 september 2026 till "
     "10 050 000 kr, <b>18,3 % över utgångspriset</b> på 8 495 000 kr – 130 500 kr/kvm för en "
     "2,5:a om 77 kvm. Bostaden går inte att "
     "buda på och står nedtonad på sin plats i rangordningen. Slutpriset är nu en datapunkt i "
     "Sabbatsberg, samma pool som Västmannagatan 22 värderas mot, och en av de observationer "
     "modellen prövas emot. Riskerna nedan står kvar som de skrevs – de gällde bostaden och "
     "gäller den fortfarande, men de är nu köparens och inte era."),
    ("Stam- och reliningprojekt 2027 som ökar lånen med 6–10 Mkr", "Kritisk", "Föreningen anger "
     "uttryckligen att relining och delvis stambyte utförs i hela fastigheten med start kvartal "
     "ett 2027, och att <b>lånen kommer att öka med cirka 6–10 Mkr</b>. Dagens skuld är "
     "1 685 kr/kvm – urvalets lägsta – men den siffran gäller före projektet. Arbetet börjar "
     "dessutom med <b>Atlasgatan 20</b>, alltså med det här huset: badrumstaket tas bort i varje "
     "lägenhet, rören ovan tak byts och taken återställs, och vatten och avlopp stängs av "
     "periodvis för hela trappan samtidigt. Dusch och toalett hänvisas till källarförråd och "
     "tvättstuga. Ni köper alltså in er i ett hus som ska genomgå arbetet först, och i en "
     "skuldsiffra som är på väg att mångdubblas."),
    ("Tre avgiftshöjningar om 8 % på tre år", "Hög", "+8 % från 2025-07-01, +8 % från "
     "2026-01-01 och ytterligare +8 % beslutat från 2027-01-01 – sammanlagt cirka 26 % på två "
     "och ett halvt år. Dagens avgift på 422 kr/kvm och år är urvalets lägsta, vilket ger gott "
     "om utrymme, men riktningen är entydig och reliningprojektet är ännu inte inräknat."),
    ("62 % av intäkterna kommer från lokaler", "Hög", "Årsavgifterna står för bara 38 % av "
     "rörelseintäkterna – näst lägst i urvalet. Bostadshyran anges till 2 074 kr/kvm och år. "
     "Det är förklaringen till den mycket låga avgiften, men det betyder också att föreningens "
     "ekonomi hänger på lokalmarknaden. Under 2025 byggdes tomställda lokaler om, vilket "
     "bidrog till årets förlust på 444 tkr."),
    ("Energiklass F", "Medel", "157 kWh/kvm och år i primärenergital. Samtliga fönster är nu "
     "renoverade (2024 och 2025) och taket byttes 2023, vilket hjälper, men klassningen från "
     "2018 är ännu inte uppdaterad. Begär en ny deklaration eller räkna med F."),
    ("Bostaden är registrerad som 1 rok", "Medel", "Enligt föreningens information är bostaden "
     "registrerad som 1 rum och kök men disponeras som 3 rok; Booli anger 2,5 rum. Arean på "
     "77 kvm kommer från föreningens uppgift och inte från uppmätning. Kontrollera att "
     "ombyggnaden är godkänd."),
    ("Ingen riktig balkong och våning 2 av 5", "Medel", "En fransk balkong är ett fönster, inte "
     "en uteplats. Kombinerat med våning 2 av 5 är detta objektets svagaste sida mot era "
     "kriterier."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "<b>Urvalets lägsta avgift: 422 kr/kvm och år</b> – 2 432 kr/mån för 77 kvm i Vasastan, "
    "inklusive värme och vatten.",
    "<b>En av urvalets lägsta skulder i dag: 1 685 kr/kvm</b>, soliditet 91 %, belåningsgrad "
    "3,2 % mot "
    "taxeringsvärdet och 2,17 Mkr i kassan.",
    "Sparande 281 kr/kvm och en skuldkvot på 1,6 – väl under gränsen för vad som anses sunt.",
    "Samtliga fönster i fastigheten renoverade 2024–2025 och taket bytt 2023.",
    "Öppen spis, fiskbensparkett och en smakfullt genomförd renovering – inflyttningsklart.",
    "Hiss, och 150 meter till S:t Eriksplan med tunnelbana, buss och flygbuss.",
  ],
  price_reason="Utgångspriset på 8 495 000 kr motsvarar 110 300 kr/kvm boarea, vilket är lågt för "
             "Sabbatsberg/Atlas. Det speglar två saker som modellen ser – våning 2 av 5 och "
             "avsaknaden av riktig balkong – och en tredje som den inte ser: reliningprojektet "
             "2027. Det som talar upp är den mycket låga avgiften, den mycket starka "
             "balansräkningen i dag, öppen spis, hiss och ett skick som inte kräver något. Det "
             "som talar ned är att just det här huset står först i tur för ett stam- och "
             "reliningprojekt som ökar föreningens lån med 6–10 Mkr, att avgiften höjs 8 % en "
             "tredje gång 2027, och att 62 % av intäkterna kommer från lokaler.",
  renovation="Bostaden behöver ingenting – kök, badrum och ytskikt är gjorda och "
             "inflyttningsklara. Renoveringen som ligger framför är föreningens och kommer att "
             "beröra er direkt: reliningprojektet med start kvartal ett 2027 innebär att "
             "badrumstaket tas ned i lägenheten, att rören ovan tak byts och att vatten och "
             "avlopp stängs av periodvis. Kostnaden bärs av föreningen genom ökad upplåning, "
             "men olägenheten bärs av er.",
 ),
 dict(
  slug="gotgatan69", added_on="2026-09-17", active=False, left_list_on="2026-09-29",
  name="Götgatan 69",
  district="Södermalm, Stockholm",
  heading="2,5 rok, 58 kvm, vindsvåning 6 av 6",
  agent="Simon Crest",
  url_booli="https://www.booli.se/annons/6251128",
  url_agency="https://simoncrest.se/object/gotgatan-69/",
  asking_price=8995000, living_area=58, secondary_area=0, rooms="2,5", fee=2937, running_costs=800,
  floor="6 av 6", lift="Ja", balcony="Ja, stor privat terrass",
  build_year="1909 (värdeår 1930)",
  energy="D – 95 kWh/kvm/år primärenergital mot ett nybyggnadskrav på 74 (giltig till 2030-12-08)",
  association="Bf Höken n:o 20 u.p.a.", org_number="702000-9671",
  land="Äganderätt – föreningen äger och förvaltar fastigheten Höken nr 20", owns_land=True,
  association_size="<b>En bostadsförening (u.p.a.), inte en bostadsrättsförening.</b> "
                   "25 bostadslägenheter, 1 bostadslokal och 6 lokaler på adresserna Götgatan 69 "
                   "och Bondegatan 1A. Total byggnadsyta 3 173 kvm varav 2 717 kvm lägenhetsyta "
                   "och 456 kvm lokalyta. 26 medlemmar och 14 delägare. Ekonomisk förvaltning "
                   "Simpleko. Gemensam tvättstuga, samlingsutrymme och gård.",
  accounts_year="2025",
  forening=dict(sparande_kvm=378, skuld_kvm=2347, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm andelsyta", "2 347 kr"),
    ("Soliditet", "55 %"),
    ("Sparande / kvm totalyta", "378 kr"),
    ("Räntekänslighet", "5,27 %"),
    ("Årsavgift / kvm andelsyta", "446 kr"),
    ("Genomsnittlig skuldränta", "2,82 %"),
    ("Årets resultat", "+1 080 784 kr"),
    ("Årsavgifternas andel av intäkter", "33,9 %"),
  ],
  maintenance_done="<b>Stambyte och badrumsrenovering 2009</b> med nya elstigare och 3-fas, "
                  "ytterligare stambyte i våtrum och mekanisk ventilation i lokaler 2014. "
                  "Fönstermålning mot gatan och ombyggnation i källaren 2013. Under 2016 gjordes "
                  "ett samlat lyft: källarrenovering, ventilationsrensning, nytt fast "
                  "telefonnät, omdragen trapphusbelysning, omläggning av tak, ny entréport på "
                  "Bondegatan 1A, trapphusrenovering med stenarbeten och renovering av soprum. "
                  "Trapphusrenovering 2017, tvättstuga och pentry 2018, <b>nya hissar 2019</b>, "
                  "reparation av tätskikt på gården, gårdsmur och fasad mot gatan 2020, "
                  "<b>renovering av samtliga fönster 2023</b>. Under 2025 fräschades gården upp "
                  "med nya cykelställ, trätrall, gårdsbelysning och planteringar.",
  maintenance_plan="Byte av fjärrvärmeväxlare 2026. Till planerat underhåll avsätts årligen minst "
                 "0,3 % av taxeringsvärdet till yttre fond. Vid halvårsskiftet 2025 genomfördes "
                 "en avgiftshöjning om 3 %; inför 2026 beslutade styrelsen om <b>oförändrade "
                 "årsavgifter</b>.",
  view="Terrassen ligger högst upp utan insyn, med utsikt över Södermalms takåsar. Götgatan "
         "erbjuder ett levande stadsmyller med restauranger, caféer, barer och butiker, och "
         "områdets parker och gröna promenadstråk finns på bekvämt avstånd. Utblicken är alltså "
         "tak och himmel – urvalets mest urbana vy, utan grönska i fönstret."
         " Notera att Götgatan är en av Södermalms mest trafikerade gator; kontrollera "
         "ljudnivån vid visning, även om sex trappor upp dämpar en hel del.",
  light="Bostaden ligger <b>högst upp i huset, våning 6 av 6, med hiss</b>, och har en stor "
       "privat terrass. Mäklaren beskriver ett läge utan insyn med utsikt över takåsarna, en "
       "härlig vindskänsla och en luftig atmosfär, med sociala ytor i öppen planlösning och ett "
       "loft nåbart via trappa. Planritningen visar fönster åt två håll och takfönster över "
       "sällskapsytan, kök och badrum, och sikten över takåsarna är just det öppna landskap ert "
       "ljuskriterium frågar efter. Det enda som drar ned är att "
       "underlaget inte anger väderstreck; kontrollera terrassens läge vid visning.",
  light_rating="Mycket god",
  light_short="Högst upp med hiss, stor privat terrass, fri sikt över takåsarna utan insyn",
  condition="Exklusiv vindsvåning med fina materialval och öppen planlösning. De sociala ytorna "
        "bjuder in till umgänge, och köket samspelar med den öppna och luftiga känslan. "
        "Sovrummet beskrivs som rofyllt och luftigt. Badrummet är stilrent och funktionellt med "
        "<b>badkar, tvättmaskin och torktumlare</b>. Via trappan nås ett loft med plats för "
        "kontor eller gästrum. Bostaden är inflyttningsklar.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 27 september 2026 till "
     "10 100 000 kr, 12,3 % över utgångspriset på 8 995 000 kr – 174 100 kr/kvm. Annonsen "
     "står i den sparade listan, men bostaden går inte att buda på och står nedtonad på sin "
     "plats i rangordningen. Slutpriset är nu en datapunkt vid Medborgarplatsen och en av de "
     "observationer modellen prövas emot. Riskerna nedan står kvar som de skrevs – de gällde "
     "bostaden och gäller den fortfarande, men de är nu köparens och inte era."),
    ("Det är en bostadsförening, inte en bostadsrättsförening", "Kritisk", "Föreningen heter "
     "Bf Höken n:o 20 <b>u.p.a.</b> – utan personlig ansvarighet – och är en bostadsförening av "
     "äldre snitt med 26 medlemmar och 14 delägare. Årsredovisningen talar om andelsyta, inte "
     "bostadsrättsyta. Det innebär att bostadsrättslagens skyddsregler inte gäller fullt ut, "
     "att flera banker begränsar eller vägrar belåning, och att andrahandsuthyrning, "
     "ombyggnad och överlåtelse styrs av stadgarna snarare än av lag. <b>Kontrollera med er "
     "bank innan bud</b> – det påverkar både lånelöftet och belåningsgraden, och därmed hur "
     "mycket av er ram som faktiskt är tillgänglig här."),
    ("Hela lånestocken ligger rörligt på ett år", "Hög", "Under 2025 lades lånen om på ett år "
     "med rörlig ränta, Stibor plus 0,8 %. Snitträntan blev 2,82 % och räntekänsligheten är "
     "5,27 %. Konstruktionen är billig i dag och helt oskyddad i morgon: en uppgång i Stibor "
     "slår igenom direkt och utan fördröjning. Skulden i sig är låg (2 347 kr/kvm) och "
     "resultatet starkt (+1,08 Mkr), så bärkraften finns – men riskspridningen saknas."),
    ("Två tredjedelar av intäkterna kommer från lokaler", "Hög", "Årsavgifterna står för bara "
     "33,9 % av rörelseintäkterna – <b>lägst i urvalet efter Riddargatan 54</b>. Sex lokaler "
     "och en bostadslokal bär resten. Det är förklaringen till den låga avgiften på 446 kr/kvm "
     "och år, men det gör föreningen beroende av Götgatans butiksmarknad. Kontrollera "
     "kontraktens löptid och vakansgrad."),
    ("Vattenskada på Götgatan 69, vänster", "Medel", "Årsredovisningen anger att föreningen "
     "under 2025 haft en större vattenskada på just Götgatan 69, vänster. Fråga vilken "
     "lägenhet som berördes, om skadan är åtgärdad och vad den kostade."),
    ("58 kvm boarea och 2,5 rum", "Medel", "Urvalets näst minsta boarea. Loftet ger en "
     "arbetsplats men räknas inte som rum, och någon biarea redovisas inte. Det blir ett "
     "sovrum plus "
     "sällskapsdel plus loft – funktionellt för två, men trångt om behovet växer."),
    ("Götgatan är en genomfartsgata", "Låg", "Adressen ligger vid Medborgarplatsen på en av "
     "Södermalms mest trafikerade gator. Sex trappor upp dämpar mycket, och terrassen ligger "
     "sannolikt mot gården – men kontrollera ljudnivån vid visning."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "<b>Högst upp i huset med en stor privat terrass</b>, takfönster och fri sikt över "
    "takåsarna – ljus från himlen och från två håll.",
    "Låg avgift: 446 kr/kvm och år, 2 937 kr/mån för 58 kvm.",
    "Låg skuld (2 347 kr/kvm), sparande 378 kr/kvm och ett resultat på +1,08 Mkr.",
    "De dyra posterna är gjorda: stambyte 2009 och 2014, nya hissar 2019, tak 2016, fasad mot "
    "gatan 2020 och samtliga fönster renoverade 2023.",
    "Energiklass D – bättre än flertalet sekelskifteshus i urvalet.",
    "Oförändrade årsavgifter beslutade för 2026.",
    "Badrum med badkar, tvättmaskin och torktumlare; loft för kontor eller gästrum.",
  ],
  price_reason="<b>Bostaden såldes den 27 september 2026 för 10 100 000 kr, 12,3 % över "
             "utgångspriset</b> – 174 100 kr/kvm, och går inte att buda på. Modellens "
             "bedömning redovisas i avsnittet om sålda objekt och är räknad utan bostadens egen "
             "affär i poolen; resonemanget nedan bortser från utfallet. "
             "Utgångspriset motsvarade 155 100 kr/kvm boarea, en nivå som förutsätter att "
             "terrassen och våningsplanet betalas fullt ut. Medborgarplatsen är en tät delmarknad och "
             "prisbilden vilar på ett rimligt underlag. Det som talar upp är kombinationen "
             "översta våningen, hiss och en stor privat terrass – tillsammans med en avgift på "
             "2 937 kr/mån och en förening med låg skuld och starkt resultat. Det som talar ned "
             "är två saker modellen inte ser: att föreningen är en bostadsförening u.p.a., "
             "vilket kan begränsa er belåning, och att hela lånestocken ligger rörligt på ett "
             "år. Därtill 58 kvm boarea och ett trafikerat gatuläge.",
  renovation="Ingen. Kök, badrum och ytskikt är gjorda med fina materialval och bostaden är "
             "inflyttningsklar. Föreningens post 2026 är byte av fjärrvärmeväxlare. Den "
             "viktigaste åtgärden före bud är inte hantverksmässig utan finansiell: stäm av "
             "med banken vad en bostadsförening u.p.a. betyder för ert lånelöfte.",
 ),
 dict(
  slug="teknologgatan7c", added_on="2026-09-17", active=False, left_list_on="2026-10-08",
  name="Teknologgatan 7C",
  district="Vasastan, Stockholm",
  heading="2,5 rok, 81 kvm, takvåning i etage 3 tr",
  agent="Skeppsholmen Sotheby's International Realty",
  url_booli="https://www.booli.se/bostad/765546",
  url_agency="https://www.skeppsholmen.se/objekt/teknologgatan-7c-vasastan/",
  asking_price=10950000, living_area=81, secondary_area=0, rooms="2,5", fee=6008, running_costs=833,
  fee_note=" + 246 kr/mån för tv och bredband",
  floor="3 av 3 (takvåning i etage)", lift="Nej",
  balcony="Ja, balkong samt terrass om ca 7 kvm mot lugn innergård",
  build_year="1886",
  energy="F – 167 kWh/kvm/år primärenergital (deklaration 2019-05-09)",
  association="Brf Hoppet Astraea", org_number="702000-9028",
  land="Äganderätt – föreningen äger marken", owns_land=True,
  association_size="33 bostadsrättslägenheter om totalt 1 891 kvm. 46 medlemmar. Ekonomisk "
                   "förvaltning Nabo. Tvättstuga i gårdshuset, källarförråd, barnvagnsrum och "
                   "lugn innergård. Underhållsplanen upprättades och uppdaterades 2024 och "
                   "sträcker sig till 2073.",
  accounts_year="2025",
  forening=dict(sparande_kvm=133, skuld_kvm=2750, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "2 750 kr"),
    ("Soliditet", "89 %"),
    ("Sparande / kvm totalyta", "133 kr"),
    ("Yttre fond", "2,15 Mkr"),
    ("Årsavgift / kvm bostadsrättsyta", "838 kr"),
    ("Räntekänslighet", "3,28 %"),
    ("Genomsnittlig skuldränta", "3,13 %"),
    ("Fastighetslån totalt", "5,20 Mkr"),
    ("Årets resultat", "−157 220 kr"),
    ("Årsavgifternas andel av intäkter", "100,0 %"),
  ],
  maintenance_done="<b>Stambyte av samtliga va- och avloppsstammar i kök och bad 2005</b>, med "
                  "renovering av samtliga badrum och nytt fläktstyrt ventilationssystem. Ny "
                  "fjärrvärmecentral 2007, ommålad tvättstuga med nya maskiner 2010, uppförande "
                  "av 19 balkonger mot innergården 2011, fönsterrenovering och ommålning av "
                  "trapphus 2013, ommålning av sophus och renovering av entrédörrar i gathuset "
                  "2014, ombyggnad av vinden i höger gårdshus till två mindre lägenheter 2016, "
                  "renovering och målning av gatufasaden 2017, automatiska dörrstängare 2018, "
                  "byte av takfläktar 2021, samtliga maskiner i tvättstugan utbytta 2024.",
  maintenance_plan="Takmålning, renovering av vissa fönster och stamspolning planeras under 2026. "
                 "Underhållsplanen upprättades 2024 och löper till 2073. Årsavgifterna "
                 "justerades +3 % 2025-07-01 på grund av ökade taxebundna kostnader.",
  view="Balkongen och terrassen vetter mot en lugn innergård som mäklaren beskriver som en "
         "oas bland Vasastans livfulla kvarter. Bostaden ligger mellan Tegnérlunden, "
         "Observatorielunden och Vasaparken, och promenadstråk finns vid Hagaparken och runt "
         "Karlbergskanalen. Utblicken är gårdens lugn snarare än en vy – grönskan finns i "
         "parkerna runt omkring, på några minuters avstånd åt tre håll.",
  light="En takvåning i två etage högst upp i huset, med <b>tre fönster i fil</b>, en fungerande "
       "öppen spis och god takhöjd – mäklaren talar om ett fantastiskt ljusinsläpp. Till det "
       "kommer både balkong och en terrass om cirka 7 kvm mot innergården, alltså två separata "
       "uteplatser. Det är en av urvalets starkaste ljus- och rymdkombinationer. Den enda "
       "verkliga invändningen är att <b>hiss saknas</b> och att bostaden nås via tre trappor "
       "plus intern trappa i etaget.",
  light_rating="Mycket god",
  light_short="Takvåning i etage, tre fönster i fil, öppen spis, balkong och terrass – men ingen hiss",
  condition="Härlig vindsetage med fantastiskt ljusinsläpp, balkong och terrass. Den fungerande "
        "öppna spisen tillsammans med takhöjden ger karaktär åt sällskapsytorna, och "
        "vardagsrummet är generöst nog för större middagsbjudningar. Mäklaren anger "
        "<b>visst renoveringsbehov</b> för den som vill sätta sin egen prägel – bostaden är "
        "alltså inte nyrenoverad. En särskild möjlighet finns: grannbostaden kan förvärvas i "
        "samma affär, vilket skulle ge en etagevåning om cirka 180 kvm med två balkonger och en "
        "terrass.",
  risks=[
    ("Ingen hiss till en takvåning i etage", "Hög", "Huset saknar hiss och bostaden ligger tre "
     "trappor upp, med ytterligare en intern trappa i etaget. I ett objekt som prissätts till "
     "135 200 kr/kvm är det en påtaglig brist, och den är svår att åtgärda i ett hus från 1886 "
     "med 33 lägenheter."),
    ("Stora kostnader för vattenskador som fortsätter in i 2026", "Hög", "Årsredovisningen anger "
     "uttryckligen att föreningen haft stora kostnader för vattenskador och att dessa <b>även "
     "kommer att belasta 2026 års verksamhet</b>. Resultatet för 2025 var −157 tkr och "
     "sparandet 133 kr/kvm. Fråga styrelsen vad skadorna avsåg, var de uppstod, vad "
     "återstående kostnad beräknas till och om försäkringen täckte."),
    ("Energiklass F", "Medel", "167 kWh/kvm och år i primärenergital mot ett nybyggnadskrav på "
     "85. Vissa fönster renoveras 2026 och taket målas, men i ett hus från 1886 med en "
     "takvåning högst upp är uppvärmningen en verklig post – driftkostnaden anges till "
     "833 kr/mån."),
    ("Hög avgift", "Medel", "838 kr/kvm och år, alltså 6 008 kr/mån för 81 kvm, plus 246 kr för "
     "tv och bredband. Det hör till urvalets högsta årsavgifter per kvadratmeter. I gengäld "
     "kommer <b>100 % av föreningens intäkter från årsavgifter</b> – ingen lokalexponering "
     "alls, vilket är ovanligt och betryggande."),
    ("Renoveringsbehov som inte är specificerat", "Medel", "Mäklaren anger 'visst "
     "renoveringsbehov' utan att precisera vad. Badrummen renoverades vid stambytet 2005, "
     "alltså för tjugo år sedan. Begär en rumsbeskrivning och bedöm kök och badrum på plats "
     "innan ni räknar på bud."),
    ("2,5 rum på 81 kvm", "Låg", "Bostaden ger ett till två sovrum enligt mäklaren. Ytan finns, "
     "men rumsindelningen är gles – det är sällskapsytorna som är generösa."),
  ],
  strengths=[
    "Föreningen äger marken.",
    "<b>Takvåning i etage högst upp</b> med tre fönster i fil, god takhöjd och fungerande öppen "
    "spis.",
    "Två uteplatser: balkong och en terrass om cirka 7 kvm mot lugn innergård.",
    "<b>100 % av föreningens intäkter kommer från årsavgifter</b> – ingen lokalexponering alls.",
    "Soliditet 89 %, låg skuld (2 750 kr/kvm) och en yttre fond på 2,15 Mkr.",
    "Stambyte av samtliga va- och avloppsstammar samt samtliga badrum 2005, med nytt "
    "ventilationssystem.",
    "Underhållsplan upprättad 2024 med horisont till 2073.",
    "Möjlighet att förvärva grannbostaden och bygga en etagevåning om cirka 180 kvm.",
    "Läge mellan Tegnérlunden, Observatorielunden och Vasaparken.",
  ],
  price_reason="Utgångspriset på 10 950 000 kr motsvarar 135 200 kr/kvm boarea, och bostaden "
             "ligger i budgivning. Tule är en väl underbyggd delmarknad. Det som talar upp är "
             "takvåningen i etage, tre fönster i fil, öppen spis, balkong <i>och</i> terrass, "
             "samt en förening utan lokalexponering och med 89 % soliditet. Det som talar ned "
             "är avsaknaden av hiss, energiklass F, en avgift på 838 kr/kvm och år, och "
             "vattenskador vars kostnad fortsätter in i 2026. Modellen prissätter hissen och "
             "epoken men inte vattenskadorna.",
  renovation="Mäklaren anger visst renoveringsbehov utan att precisera. Badrummet är från "
             "stambytet 2005 och närmar sig tjugo år; ett nytt badrum kostar 200–350 tkr. Köket "
             "är inte beskrivet – räkna med 250–450 tkr om det ska göras. Sammanlagt 0,3–0,8 "
             "Mkr beroende på ambition. Det är ett hus och ett objekt som lämpar sig väl för "
             "ett par som gärna renoverar, men kostnaden ska ligga bredvid budet och inte i det.",
 ),
 dict(
  slug="roslagsgatan37", added_on="2026-09-17", active=False, left_list_on="2026-10-08",
  name="Roslagsgatan 37",
  district="Vasastan, Stockholm",
  heading="3 rok, 75 + 7 kvm, vindsvåning 5 av 5",
  agent="Simon Crest",
  url_booli="https://www.booli.se/annons/5816081",
  url_agency="https://simoncrest.se/object/roslagsgatan-37/",
  asking_price=12795000, living_area=75, secondary_area=7, rooms="3", fee=5171, running_costs=None,
  floor="5 av 5", lift="Ja", balcony="Ja, stor terrass i sydvästläge",
  build_year="1899 (vinden inredd 2007)",
  energy="C – 65 kWh/kvm/år mot ett nybyggnadskrav på 80; markvärmepump och fjärrvärme "
         "(giltig till 2027-05-18)",
  association="Brf Hvilan", org_number="702000-9283",
  land="Äganderätt – föreningen äger fastigheterna Vilan 16 och Vilan 17", owns_land=True,
  association_size="57 bostadsrätter i två flerbostadshus om 4–5 våningar, samt 3 lokaler. Total "
                   "boyta 3 427 kvm och lokalyta 311 kvm. 74 medlemmar. Under året gjordes 9 "
                   "överlåtelser till ett snittpris av 129 041 kr/kvm. Gemensam tvättstuga samt "
                   "gemensamma gårds- och källarutrymmen. I avgiften ingår värme, vatten, tv och "
                   "bredband.",
  accounts_year="2025",
  forening=dict(sparande_kvm=0, skuld_kvm=7321, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "7 321 kr"),
    ("Soliditet (se risk nedan)", "61 %"),
    ("Sparande / kvm", "0 kr"),
    ("Räntekänslighet", "6 %"),
    ("Årsavgift / kvm bostadsrättsyta", "736 kr"),
    ("Skuld / kvm totalyta", "6 727 kr"),
    ("Årets resultat", "+11 167 kr"),
    ("Årsavgifternas andel av intäkter", "76 %"),
  ],
  maintenance_done="VA-stammar i kök bytta 1990–1993 i både gat- och gårdshus, VA-stammar i "
                  "badrum bytta 2004. <b>Hissar installerade och säkerhetsdörrar satta 2006–2007</b> "
                  "samtidigt som trappuppgångarna målades. Vinden byggdes 2007, och samma år "
                  "renoverades taket med värme installerad i tak och stuprör. Köksstammarna "
                  "spolades 2008. Fasaden renoverades 2017.",
  maintenance_plan="Inga beslutade större renoveringsprojekt i dagsläget (kontrollerat med "
                 "styrelsen 2026-09-14). Det innebär också att ingenting är budgeterat – se "
                 "risken om sparandet nedan.",
  view="Terrassen ligger i sydvästläge högst upp i huset, fri från insyn, med <b>utsikt mot "
         "grönskande Vanadislunden</b>. Det är en av urvalets bättre kombinationer av grön "
         "utblick och innerstadsläge: parken ligger i blickfånget snarare än runt hörnet. "
         "Roslagsgatan har restauranger, kaféer och butiker i kvarteret och goda "
         "kommunikationer.",
  light="Det här är ett av urvalets starkaste ljuslägen. Vindsvåning <b>högst upp, 5 av 5, med "
       "hiss</b>, med generös takhöjd, framtagna takbjälkar, takfönster och en eldstad. Den "
       "stora terrassen ligger i sydvästläge, alltså med eftermiddags- och kvällssol, fri från "
       "insyn och med Vanadislundens grönska i sikte. Öppen social planlösning där sällskapsrum, "
       "kök och terrass hänger ihop. Badrummet har fönster. Två bra sovrum med förvaring. "
       "Kombinationen översta våningen, hiss, sydvästterrass, takfönster och grön utblick är den "
       "mest kompletta i hela urvalet mot era två miljökriterier.",
  light_rating="Utmärkt",
  light_short="Högst upp med hiss, sydvästterrass, takfönster och Vanadislunden i blickfånget",
  condition="Fin och ljus vindsvåning med väl disponerad yta – total golvyta 82 kvm. Öppen social "
        "planlösning där sällskapsrum, ett trendsäkert kök och takterrassen bildar luftiga "
        "umgängesytor. Två bra sovrum med förvaring. Badrummet har fönster, dusch och badkar "
        "samt en egen liten tvättavdelning. Framtagen vindskaraktär med hissnande takhöjd, "
        "takbjälkar, takfönster och eldstad. Gott om förvaring. Bostaden är inflyttningsklar.",
  risks=[
    ("Soliditeten vilar på en uppskrivningsfond", "Hög", "Det egna kapitalet på 40,7 Mkr består "
     "av en <b>uppskrivningsfond om 50,4 Mkr</b> mot ett balanserat resultat på −18,8 Mkr. "
     "Soliditeten på 61 % är alltså en bokföringsmässig siffra som vilar på en uppskrivning av "
     "fastighetens värde, inte på upparbetat kapital. Det är lagligt och vanligt i äldre "
     "föreningar, men det betyder att soliditeten inte säger vad den ser ut att säga. Läs den "
     "tillsammans med skulden på 7 321 kr/kvm och sparandet på noll, inte i stället för dem."),
    ("Sparandet är noll två år i rad", "Hög", "0 kr/kvm 2025 och 0 kr 2024, mot 51 kr 2023 och "
     "91 kr 2022. Resultatet var +11 tkr på en omsättning om 3,3 Mkr – i praktiken nollresultat. "
     "Samtidigt anger styrelsen att inga större renoveringsprojekt är beslutade. Med fasaden "
     "renoverad 2017, hissar från 2006–2007 och tak från 2007 är det bara en tidsfråga innan "
     "något behöver göras, och det finns inget sparande att göra det med. Begär "
     "underhållsplanen."),
    ("Hög skuld per kvadratmeter", "Medel", "7 321 kr/kvm bostadsrättsyta. Sju av föreningarna "
     "i urvalet ligger över 7 000 kr/kvm, och den här är en av dem. Räntekänsligheten är 6 % "
     "och årsavgiften 736 kr/kvm och år. Skulden har minskat "
     "marginellt tre år i rad (7 409 → 7 379 → 7 350 → 7 321), alltså ungefär 30 kr/kvm per "
     "år – i praktiken ingen amortering alls."),
    ("Vinden är inredd 2007", "Medel", "Bostaden är en konverterad råvind från 2007. Sådana "
     "ombyggnader är normalt väl utförda men bär en egen riskprofil: tätskikt mot tak, "
     "isolering, ventilation och ljudisolering mot underliggande plan. Begär bygglov, "
     "slutbesked och eventuella besiktningsprotokoll, och titta särskilt efter fuktspår kring "
     "takfönster och terrassdörr."),
    ("Terrass högst upp på ett tak från 2007", "Låg", "Takterrasser är den vanligaste källan "
     "till vattenskador i den här typen av ombyggnad. Fråga vem som ansvarar för terrassens "
     "tätskikt – föreningen eller bostadsrättshavaren – och när det senast kontrollerades."),
  ],
  strengths=[
    "Föreningen äger marken (fastigheterna Vilan 16 och 17).",
    "<b>Vindsvåning högst upp med hiss ända upp</b> – och en stor terrass i sydvästläge med "
    "eftermiddags- och kvällssol.",
    "<b>Utsikt mot grönskande Vanadislunden</b>, fri från insyn – urvalets bästa kombination "
    "av grön utblick och innerstadsläge.",
    "<b>Urvalets bästa energiprestanda</b>: klass C med 65 kWh/kvm och år mot ett "
    "nybyggnadskrav på 80 – markvärmepump och fjärrvärme. (Deklarationen är upprättad före "
    "2017 års regler och anger specifik energianvändning, inte primärenergital.)",
    "Eldstad, framtagna takbjälkar, takfönster och generös takhöjd.",
    "82 kvm total golvyta med två bra sovrum och ett badrum med fönster, dusch, badkar och "
    "egen tvättavdelning.",
    "I avgiften ingår värme, vatten, tv och bredband.",
    "Stammar bytta 1990–1993 (kök) och 2004 (bad), hissar 2006–2007, tak 2007, fasad 2017.",
  ],
  price_reason="Utgångspriset 12 795 000 kr motsvarar 170 600 kr/kvm boarea. Sibirien är en väl underbyggd delmarknad, och "
             "föreningens egna överlåtelser under 2025 gick på i snitt 129 041 kr/kvm – en "
             "användbar hållpunkt vid sidan av modellen. Det som talar upp är i stort sett allt "
             "som rör bostaden: högst upp med hiss, sydvästterrass, takfönster, eldstad, grön "
             "utblick och urvalets bästa energiklass. Det som talar ned är föreningen: 7 321 "
             "kr/kvm i skuld, ett sparande på noll två år i rad, i praktiken ingen amortering, "
             "och en soliditet som vilar på en uppskrivningsfond om 50,4 Mkr.",
  renovation="Bostaden behöver ingenting – den är inflyttningsklar med kök, badrum och ytskikt "
             "i gott skick. Det som ska undersökas är inte skick utan konstruktion: vinden är "
             "inredd 2007 och terrassen ligger på taket. Begär bygglov, slutbesked och "
             "besiktningsprotokoll, och låt en besiktningsman titta på tätskikt och takfönster "
             "före bud. Föreningens sida har inget budgeterat underhåll alls, vilket är den "
             "verkliga öppna posten.",
 ),
 dict(
  slug="valhallavagen172", added_on="2026-09-17", active=False, left_list_on="2026-09-22",
  name="Valhallavägen 172",
  district="Östermalm, Stockholm",
  heading="3 rok, 65 kvm, våning 4 av 6",
  agent="Erik Olsson Fastighetsförmedling",
  url_booli="https://www.booli.se/bostad/782411",
  url_agency="https://www.erikolsson.se/homes/Lagenhet-3rum-Valhallavagen-172-Ostermalm-"
           "Stockholm-kommun-5999920",
  asking_price=9495000, living_area=65, secondary_area=0, rooms="3", fee=3290, running_costs=700,
  fee_note=" + 85 kr/mån obligatoriskt internet",
  floor="4 av 6", lift="Ja", balcony="Ja, balkong i högt läge mot grönska, insynsskyddad",
  build_year="1937",
  energy="E – 118 kWh/kvm/år primärenergital mot ett nybyggnadskrav på 75 (deklaration 2023-05-11)",
  association="Brf Valhallavägen 172", org_number="716419-8413",
  land="Äganderätt – föreningen köpte fastigheten 1996 och äger marken", owns_land=True,
  association_size="32 lägenheter varav 1 upplåten med hyresrätt, samt 2 hyresrättslokaler. "
                   "Total bostadsyta 1 375 kvm och lokalyta 129 kvm. 43 medlemmar. Gemensam "
                   "innergård, tvättstuga med tre tvättmaskiner, två torktumlare, torkskåp och "
                   "torkrum, soprum med källsortering och gemensamt cykelförråd. Föreningen "
                   "anordnar städdagar höst och vinter och har egen hemsida.",
  accounts_year="2025",
  forening=dict(sparande_kvm=29, skuld_kvm=1481, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 481 kr"),
    ("Soliditet", "96 %"),
    ("Sparande / kvm totalyta", "29 kr"),
    ("Årsavgift / kvm bostadsrättsyta", "583 kr"),
    ("Genomsnittlig skuldränta", "2,83 %"),
    ("Räntekänslighet", "2,54 %"),
    ("Fastighetslån totalt", "2,0 Mkr"),
    ("Årets resultat", "−134 662 kr"),
    ("Årsavgifternas andel av intäkter", "59,9 %"),
  ],
  maintenance_done="Elnätet uppdaterades 2015, vilket gör det möjligt att ersätta gasspisen med "
                  "induktionshäll. <b>Fasad och balkonger är nyrenoverade</b>; föreningen sålde "
                  "under 2025 den ena hyresrätten och använde intäkten till att amortera ned "
                  "den skuld som uppstod i samband med fasad- och balkongrenoveringen. Skulden "
                  "föll därmed från 2 662 till 1 481 kr/kvm på ett år. Bostaden själv är "
                  "nyrenoverad genomgående med moderna färgval och fiskbensparkett.",
  maintenance_plan="Inom en femårsperiod planeras renovering av balkonger, omputsning av fasader, "
                 "spolning av stammar, sotning av öppna spisar och målning av fönster. Inom tio "
                 "år planeras översyn av tak och stuprännor. Arbetet ska utföras en fasadsida i "
                 "taget. <b>Avgiften höjdes 8 % från den 1 juli</b>; den nya avgiften är den "
                 "som redovisas här.",
  view="Balkongen ligger i högt och insynsskyddat läge med vy mot grönska, och även sovrummet "
         "har stort fönsterparti. Adressen ligger invid Karlaplan med Djurgården och Gärdet "
         "inom kort promenad, och Valhallabageriet i grannhuset. Det är en grön utblick i en "
         "stadsdel där det inte är självklart – men det är gatans och gårdens grönska, inte en "
         "park eller ett vatten.",
  light="Våning 4 av 6 med hiss. Vardagsrummet har enligt mäklaren ett underbart ljusinsläpp från"
        " ett stort fönsterparti med glasdörr ut till balkongen, med vy mot grönska, och den "
        "halvöppna planlösningen mot köket – bruten av köksön – ger en luftig känsla. Generös "
        "takhöjd, ljusa väggar och fiskbensparkett förstärker intrycket. Sovrummet har stort "
        "fönsterparti. Balkongen beskrivs som insynsskyddad i högt läge. Planritningen visar att "
        "bostaden är genomgående, med fönster i båda gavlarna, och utblicken från balkongen går "
        "mot grönska och inte mot en fasad. Det som håller betyget under det högsta är att "
        "underlaget inte anger väderstreck.",
  light_rating="Mycket god",
  light_short="Våning 4 av 6 med hiss, stort fönsterparti och insynsskyddad balkong mot grönska",
  condition="Nyrenoverad genomgående med moderna färgval och fiskbensparkett. Hallen har mycket goda "
        "förvaringsmöjligheter i garderober och platsbyggda skåp, med golv i Ölands kalksten i "
        "original. Separat gäst-wc med toalett och handfat. Badrummet är i toppskick med "
        "duschhörn med vikbara glasdörrar, regndusch, kombinerad tvätt- och torkmaskin, "
        "handdukstork och förvaringsskåp. Köket är modernt och tidlöst med halvöppen planlösning "
        "mot vardagsrummet, beige luckor, spishäll inbyggd i köksön med ventilation, samt ugn, "
        "inbyggd kyl/frys och diskmaskin. Matplats i vardagsrummets förlängning – här finns "
        "enligt mäklaren möjlighet att låta bygga en öppen spis, vilket andra lägenheter i huset "
        "har. Sovrum med platsbyggd förvaring. <b>Bostaden är registrerad som 2 rok men nyttjas "
        "som 3 rok.</b>",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 20 september 2026 till "
     "9 800 000 kr, <b>3,2 % över utgångspriset</b> på 9 495 000 kr – 150 800 kr/kvm för en "
     "trea om 65 kvm med hiss och balkong. "
     "Bostaden går inte att buda på och ingår inte i rangordningen. Den står kvar i rapporten "
     "därför att slutpriset nu är en datapunkt i Lärkstaden och Karlaplan, alltså i de "
     "kvarter Danderydsgatan 28B och Valhallavägen 67 värderas mot, och därför att den är en "
     "av de observationer modellen prövas emot. Riskerna nedan står kvar som de skrevs – de "
     "gällde bostaden och gäller den fortfarande, men de är nu köparens och inte era."),
    ("Fem stora underhållsposter inom fem år", "Hög", "Föreningen anger att balkongrenovering, "
     "omputsning av fasader, stamspolning, sotning av öppna spisar och fönstermålning planeras "
     "inom en femårsperiod, och tak och stuprännor inom tio. Sparandet ligger på 29 kr/kvm och "
     "yttre fonden på 300 tkr. Skulden är visserligen mycket låg (1 481 kr/kvm), vilket ger "
     "gott om låneutrymme – men fem poster på fem år i en förening med 32 lägenheter kommer "
     "att synas antingen i avgiften eller i skulden. Begär underhållsplanen med kostnader."),
    ("Avgiften höjdes 8 % från 1 juli 2026", "Medel", "Höjningen är genomförd och ligger i "
     "avgiften ovan. Resultatet för 2025 var ändå −135 tkr. Årsavgiften på 583 kr/kvm och år är "
     "låg i urvalet, så det finns utrymme – men riktningen är uppåt och underhållsprogrammet "
     "är inte påbörjat."),
    ("Fyrtio procent av intäkterna kommer från lokaler och hyresrätt", "Medel", "Årsavgifterna "
     "står för 59,9 % av rörelseintäkterna. Föreningen har två kommersiella lokaler och en "
     "hyreslägenhet om 25 kvm; den andra hyresrätten såldes under 2025. Den tredje 'lokalen' är "
     "ett litet källarutrymme där Telia hyr plats för en kopplingsplint. Kontrollera "
     "kontraktens löptid."),
    ("65 kvm registrerade som 2 rok", "Medel", "Bostaden marknadsförs som 3 rok men är "
     "registrerad som 2 rum och kök. Bara fyra objekt i urvalet är mindre. Rumsindelningen "
     "fungerar i praktiken – gäst-wc, badrum, sovrum, matplats och vardagsrum – men formellt är "
     "det två rum, och det påverkar både värdering och framtida försäljning."),
    ("Självdrag och energiklass E", "Låg", "Ventilationen är självdrag och primärenergitalet "
     "118 kWh/kvm och år mot ett krav på 75. Fasaden är nyrenoverad, vilket hjälper, men "
     "fönstren ska målas inom fem år och är inte utbytta."),
    ("Varken överst eller näst överst", "Låg", "Våning 4 av 6. Balkongen ligger högt och "
     "insynsskyddat, men ni får inte det lägesvärde ni söker. Priset speglar det inte åt något "
     "håll: marknaden betalar inte för höjd i det här materialet."),
  ],
  strengths=[
    "Föreningen äger marken (köpte fastigheten 1996).",
    "<b>Urvalets lägsta skuld bland de belånade föreningarna: 1 481 kr/kvm</b> – bara "
    "Brf Borren 350 på Heleneborgsgatan 38 ligger lägre, och den är helt skuldfri. "
    "Soliditet 96 %.",
    "Låg avgift: 583 kr/kvm och år, 3 290 kr/mån för 65 kvm på Östermalm, inklusive värme, "
    "vatten, bredband och kabel-tv.",
    "Fasad och balkonger nyrenoverade, och renoveringsskulden nedbetald under 2025 genom "
    "försäljningen av en hyresrätt.",
    "Genomgående nyrenoverad bostad i toppskick: modernt kök med köksö, badrum med regndusch "
    "och tvättpelare, separat gäst-wc, fiskbensparkett och Ölands kalksten i hallen.",
    "Balkong i högt, insynsskyddat läge med vy mot grönska.",
    "Hiss, och möjlighet att låta bygga en öppen spis som andra lägenheter i huset har.",
    "Karlaplan, Djurgården och Gärdet inom kort promenad.",
  ],
  price_reason="Utgångspriset på 9 495 000 kr motsvarar 146 100 kr/kvm boarea, urvalets näst "
             "högsta, och bostaden ligger i budgivning. Karlaplan är en dyr delmarknad och "
             "jämförelseobjekten tas därifrån. Det som talar upp är att bostaden är genomgående "
             "nyrenoverad i toppskick, har hiss, balkong mot grönska, gäst-wc vid sidan av "
             "badrummet, och en förening med urvalets lägsta skuld bland de belånade och 96 % "
             "soliditet. Det som "
             "talar ned är storleken – 65 kvm formellt registrerade som 2 rok – att bostaden "
             "ligger på våning 4 av 6, och att fem stora underhållsposter ligger inom fem år "
             "med ett sparande på 29 kr/kvm att möta dem med.",
  renovation="Ingen. Kök, badrum, gäst-wc och samtliga ytskikt är nyrenoverade och i toppskick. "
             "Den enda uppsidan är att bygga den öppna spis mäklaren anger som möjlig – "
             "80–150 tkr inklusive skorsten och tillstånd. Föreningens poster ligger framför "
             "och är fler än bostadens: balkonger, fasad, stamspolning, sotning och "
             "fönstermålning inom fem år.",
 ),

 # ================================================================
 # Tillkomna med listuppdateringen 2026-09-18.
 # ================================================================

 dict(
  slug="sanktpaulsgatan18", added_on="2026-09-18",
  name="Sankt Paulsgatan 18",
  district="Södermalm (Mariatorget), Stockholm",
  heading="3 rok, 71 kvm, våning 5 av 6 – kommande, utan pris",
  agent="HusmanHagberg (Josefine Schöön)",
  url_booli="https://www.booli.se/bostad/575894",
  url_agency="https://www.husmanhagberg.se/objekt/sankt-paulsgatan-18-sodermalm-mariatorget/"
           "OBJ30479_2007467563/",
  asking_price=None, living_area=71, secondary_area=0, rooms="3", fee=3587, running_costs=1200,
  floor="5 av 6", lift="Ja", balcony="Nej – ingen balkong redovisad, och ingen syns på planritningen",
  build_year="1930",
  energy="E – 125 kWh/kvm/år (föreningens deklaration 2018-03-21, giltig till 2028-03-21)",
  association="Brf Magdalena 4", org_number="716417-8803",
  land="Äganderätt (fastigheten Magdalena 4, förvärvad av föreningen 2002)", owns_land=True,
  association_size="43 bostadsrätter (2 917 kvm), 5 bostadsrättslokaler och 1 hyreslokal "
                   "(tillsammans 1 342 kvm). Byggnadernas totalyta 4 259 kvm. 57 medlemmar vid "
                   "årsskiftet, två överlåtelser under 2025. Äkta förening. "
                   "Kvarteret Magdalena 4 har fasad mot både Sankt Paulsgatan och Bellmansgatan, och föreningens årsredovisning "
                   "namnger arbeten på båda sidor.",
  accounts_year="2025",
  forening=dict(sparande_kvm=57, skuld_kvm=1560, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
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
  maintenance_done="Fasadskador reparerade 2021. Ventilationsåtgärder efter OVK, målning av smide "
                  "på vädringsbalkonger och byte av äldre elcentraler 2022. Byte av "
                  "radiatorventiler 2022–2023 och magnetventiler 2023. Nya drivlinor till "
                  "hissarna och förbättrad taksäkerhet 2024. <b>Fasadrenovering av ljusschaktet "
                  "mot S:t Paulsgatan</b>, radonmätning, stamspolning och byte av kallvattenpump "
                  "2025. Uppvärmning via fjärrvärme, ventilationen är FTX.",
  maintenance_plan="Underhållsplan upprättad 2023, löper till 2072 och uppdaterades 2026. Enda "
                 "namngivna post är fasadrenovering mot Bellmansgatan 2027 – alltså den andra "
                 "sidan av samma kvarter. Årsredovisningen anger under händelser efter "
                 "räkenskapsårets slut att årsavgiften höjs med 6 % från 2026-05-01 och att ett "
                 "nytt lån om 500 000 kr tas upp 2026-03-16. Något stambyte finns varken i det "
                 "utförda underhållet eller i planen.",
  view="<b>En av urvalets två gröna innerstadsutblickar.</b> Bostaden ligger femte våningen rakt över "
         "Maria Magdalena kyrkas kyrkogård, och annonsens bilder visar trädkronorna som ett "
         "sammanhängande grönt tak under fönstren, med kyrkans gula torn och Södermalms takåsar "
         "bakom. Det är inte en glimt av grönska mellan husen utan en hel parkbild, och den är "
         "till skillnad från en utsikt över en gata skyddad av att det som ligger nedanför är "
         "kyrkomark. Mariatorget ligger runt hörnet, och Mariaberget, Monteliusvägen och Söder "
         "Mälarstrand nås på några minuters promenad.",
  light="Våning 5 av 6 med hiss i ett tjugotalshus. Annonsen framhåller "
        "'stora fönster med marmorbänkar, tidstypiska spanjoletter, välbevarade originaldörrar "
        "och generös takhöjd'. Planritningen visar fönster åt tre håll – vardagsrummet i hörnet "
        "med ett burspråksparti, sovrummen åt två andra – och det höga läget över kyrkogårdens "
        "trädkronor betyder att ingenting skymmer åt det hållet. Tre väderstreck innebär sol "
        "någon gång under dagen oavsett vilka de är. Två förbehåll, och båda beror på att "
        "annonsen är en 'Kommande'-publicering: byrån anger inte väderstreck, och det finns en "
        "våning ovanför. Kontrollera båda vid visning.",
  light_rating="Utmärkt",
  light_short="Fönster åt tre håll, rakt ut över kyrkogårdens trädkronor på våning 5 av 6",
  condition="Stilfullt och genomtänkt renoverad enligt annonsen, med fiskbensparkett, profilerade "
        "snickerier, originaldörrar och marmorfönsterbänkar. Bilderna visar ett vitt kök med "
        "marmorstänkskydd i öppen anslutning till sällskapsytan och <b>en murad öppen spis med "
        "eld i</b>. Badrummet är helkaklat i vitt med äldre kakel, dusch bakom draperi och "
        "kommod – det enda i bostaden som ser ut att ligga före sin tid att göras om. "
        "Planritningen visar hall, kök, vardagsrum, master bedroom, sovrum, klädkammare och "
        "badrum, alltså tre rum och kök utan att något behöver byggas.",
  risks=[
    ("Inget stambyte någonsin – i ett hus från 1929", "Kritisk", "Föreningens tyngsta post, och "
     "den gäller båda dess bostäder i den här rapporten. Varken det utförda underhållet "
     "2021–2025 eller underhållsplanens närmaste post nämner stambyte eller relining, och att "
     "föreningen stamspolade 2025 tyder på att stammarna är original. För 43 lägenheter och "
     "4 259 kvm totalyta ligger ett fullt stambyte i storleksordningen 25–40 Mkr. Begär "
     "stamspolningens filmningsprotokoll och styrelsens skriftliga besked om när stammarna "
     "bedöms behöva bytas – och begär bostadens eget andelstal, som avgör vad andelen blir."),
    ("Annonsen är en 'Kommande'-publicering utan pris och utan objektsbeskrivning", "Hög",
     "Byrån har lagt ut sju bilder, en planritning och en faktaruta – men inget utgångspris, "
     "ingen rumsbeskrivning, inga dokumentlänkar och ingen redovisning av vad som ingår i "
     "utrustningen. Booli listar bara hiss. Bilderna visar en öppen spis, men eftersom den inte "
     "är redovisad i annonsen ser <b>modellen den inte</b>, och prisbilden är därmed räknad som "
     "om bostaden saknade eldstad. Det drar åt ett håll: intervallet är om något för lågt, inte "
     "för högt. Bekräfta eldstadens status – eldningsbar, braskamin eller endast dekor – och "
     "sotningsprotokollet innan ni lägger bud."),
    ("Fasadrenovering 2027 utan synlig finansiering", "Hög", "Fasaden mot Bellmansgatan ska "
     "renoveras 2027. Sparandet är 57 kr/kvm totalyta, alltså cirka 243 tkr per år, och kassan "
     "på balansdagen var 54 tkr plus cirka 525 tkr på klientmedels- och sparkonto. Yttre fonden "
     "på 2,14 Mkr är bokföringsmässig, inte likvid. Projektet kommer att kräva nyupplåning eller "
     "avgiftshöjning – och föreningen har redan tagit båda: 6 % höjning från 2026-05-01 och ett "
     "nytt lån om 500 tkr i mars 2026. Att just <i>den här</i> bostadens fasad mot S:t "
     "Paulsgatan fick sitt ljusschakt renoverat 2025 ändrar ingenting: kostnaden bärs av "
     "föreningen gemensamt."),
    ("Föreningen amorterar inte", "Hög", "Årsredovisningen anger uttryckligen att skulden om fem "
     "år beräknas uppgå till 6 610 000 kr – samma belopp som i dag. Skulden är visserligen låg, "
     "men 2,5 Mkr av den villkorsändrades 2026-03-28 från 2,56 %, och återstående 4,11 Mkr "
     "ligger på 3,80 % till 2027-08-25. Snitträntan på 3,47 % kommer därmed att stiga, inte "
     "falla, om inte marknadsräntan går ned."),
    ("Soliditet 38 % och en ansamlad förlust på 10,4 Mkr", "Hög", "Det egna kapitalet är "
     "4,81 Mkr, varav insatser och upplåtelseavgifter 13,09 Mkr och yttre fond 2,14 Mkr – mot en "
     "ansamlad förlust på 10,42 Mkr. I en gammal förening som kostnadsfört underhåll i stället "
     "för att aktivera det är det delvis en bokföringseffekt, och taxeringsvärdet på 145,7 Mkr "
     "mot 11,7 Mkr bokfört visar att substansen finns. Men det innebär också att det inte finns "
     "någon bokförd buffert när fasaden och stammarna ska betalas."),
    ("Energiklass E och en deklaration som löper ut 2028", "Medel", "125 kWh/kvm och år mot "
     "kravet 85 för nybyggnation. Deklarationen är från 2018-03-21 och måste göras om senast "
     "2028-03-21. Värmekostnaden är 153 kr/kvm totalyta och år och steg från 626 tkr till "
     "654 tkr under 2025. Åtgärdsförslag har lämnats i deklarationen – begär dem och styrelsens "
     "ställningstagande."),
    ("Ingen balkong och ett badrum som ligger före i kön", "Medel", "Varken Booli, faktarutan "
     "eller planritningen redovisar balkong, och ingen syns på bilderna. Badrummet är helkaklat men äldre "
     "och det enda rum som ser ut att behöva göras om; en totalrenovering i egen regi med "
     "anlitad våtrumsentreprenör kostar 200–350 tkr."),
    ("Nio av tio kronor i årsavgift – men en tredjedel från lokalägare", "Medel", "Att 97,3 % av "
     "intäkterna är årsavgifter ser ut som en av urvalets renaste strukturer. Men av de 2,48 Mkr "
     "i årsavgifter kommer 772 tkr, alltså 31 %, från fem bostadsrättslokaler. En lokalinnehavare "
     "betalar avgift oavsett vakans, vilket är tryggare än en hyresgäst, men om en lokalägare "
     "hamnar på obestånd får föreningen bära avgiften tills lokalen är såld vidare."),
  ],
  strengths=[
    "Föreningen äger marken (fastigheten Magdalena 4, förvärvad 2002).",
    "<b>En grön innerstadsutblick, inte en glimt</b>: femte våningen rakt ut över Maria Magdalena "
    "kyrkas trädkronor, med kyrktornet och takåsarna bakom. Bara Roslagsgatan 37 med "
    "Vanadislunden har motsvarande parkbild i vyn inifrån tullarna.",
    "Näst översta våningen <b>med hiss</b> – kombinationen högt läge och hiss finns bara hos en "
    "handfull av objekten.",
    "Riktiga tre rum och kök på 71 kvm utan att något behöver byggas om.",
    "Låg avgift: 3 587 kr/mån (601 kr/kvm och år för upplåten bostadsrättsyta), plus 129 kr "
    "obligatoriskt bredbandstillägg.",
    "Mycket låg föreningsskuld: 1 560 kr/kvm upplåten bostadsrätt – lägst bland de redovisade – och räntekänslighet 2,59 %.",
    "Öppen spis synlig på annonsens bilder, fiskbensparkett, originaldörrar, spanjoletter och "
    "generös takhöjd.",
    "Mariatorget runt hörnet; Mariaberget, Monteliusvägen och Söder Mälarstrand inom några "
    "minuters promenad.",
  ],
  price_reason="Inget utgångspris är publicerat – annonsen är en 'Kommande'-publicering från den "
             "16 september. Mariatorget är rapportens mest väl underbyggda fina pool. Det som talar upp är utblicken över kyrkogårdens "
             "trädkronor, det höga läget med hiss, tre riktiga rum på 71 kvm, en mycket låg "
             "avgift och en förening bland urvalets lägst belånade – 1 560 kr/kvm, där bara de skuldfria föreningarna ligger under. Det som "
             "talar ned är föreningens öppna poster – stammarna och fasaden 2027 – att bostaden "
             "saknar balkong, och att badrummet är det enda rum som ser ut att ligga före i kön. "
             "Lägg därtill att modellen inte ser den öppna spisen, eftersom annonsen inte "
             "redovisar den.",
  renovation="Ingen kritisk renovering i bostaden. Köket är ombyggt och ytskikten fina. "
             "Badrummet är helkaklat men äldre och den enda tydliga posten: 200–350 tkr för en "
             "totalrenovering med anlitad våtrumsentreprenör, i egen regi i övrigt. Det verkliga "
             "renoveringsarbetet ligger hos föreningen och inte hos er – stammarna är original i "
             "ett hus från 1929, och fasaden mot Bellmansgatan står 2027.",
 ),

 dict(
  slug="kvarnholmsvagen126", added_on="2026-09-18", active=False, left_list_on="2026-10-16",
  name="Kvarnholmsvägen 126",
  district="Kvarnholmen, Nacka",
  heading="4 rok, 108 kvm, högst upp med söderbalkong över Svindersviken",
  agent="BOSTHLM Fastighetsmäklare (Sophia Andersson)",
  url_booli="https://www.booli.se/bostad/4545416",
  url_agency="https://www.bosthlm.se/objekt/1967839",
  asking_price=8495000, living_area=108, secondary_area=0, rooms="4", fee=6992, running_costs=780,
  floor="2 av 2", lift="Ja", balcony="Ja, stor balkong i direkt söderläge mot Svindersviken",
  build_year="2025 (JM-nyproduktion, inflyttning fjärde kvartalet 2024 till andra kvartalet 2025)",
  energy="Ej redovisad i annonsen. Byggnadsår 2025 med FTX-ventilation och treglasfönster – "
         "prestandan är sannolikt god, men den är inte styrkt och ska begäras före bud.",
  association="Brf Kvarnholmens Udde", org_number="769640-9627",
  land="Äganderätt – föreningen äger marken (friköpt)", owns_land=True,
  association_size="64 bostadsrätter om 6 726 kvm boarea, fördelade på fyra bostadshus om "
                   "4–9 våningar, samt en bostadsrättslokal (förskola) och två uthyrningslokaler. "
                   "Föreningen omfattar Södra Vägen 59–69, Kvarnholmsvägen 124 och 126. "
                   "Registrerad 2022-03-07. Äkta förening. Garage i gemensamhetsanläggning med "
                   "55 platser, varav 18 laddplatser.",
  accounts_year="2025",
  forening=dict(sparande_kvm=51, skuld_kvm=15641, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="105,2 Mkr hos Nordea i fyra lika stora lan om 26,3 Mkr pa 2,50-3,03 %, "
                    "villkorsandring 2026-2029; byggkrediten lostes 2025-10-29. Forsta "
                    "bokslutet, med ett halvt ars avgifter"),
  key_figures=[
    ("Fastighetslån totalt", "105,2 Mkr hos Nordea i fyra lån om 26,3 Mkr på 2,50–3,03 %, med "
     "villkorsändring ett lån per år 2026–2029 (årsredovisning 2025)"),
    ("Sparande / kvm totalyta", "51 kr enligt det första bokslutet"),
    ("Lån / kvm upplåten area", "15 641 kr"),
    ("Belåningsgrad mot anskaffningskostnad", "17 %"),
    ("Årsavgift / kvm BOA, år 1 enligt prognos", "900 kr (år 5: 1 072 kr)"),
    ("Årsavgift inkl. bredband exkl. varmvatten och el", "828 kr/kvm"),
    ("Driftskostnad / kvm", "429 kr"),
    ("Fondavsättning / kvm", "30 kr"),
    ("Amortering / kvm (snitt år 1–20)", "184 kr"),
    ("Kostnad enligt 50-årig underhållsplan / år", "150 kr/kvm"),
    ("Räntekänslighet (+1 %-enhet, enligt planens känslighetsanalys)", "+17 % på årsavgiften "
     "(beräknat av oss ur 900 → 1 056 kr/kvm)"),
    ("Antagen genomsnittsränta i planen", "4,60 % (aktuell nivå 2024-04-22: 4,11 %)"),
    ("Anskaffningskostnad", "602,1 Mkr"),
  ],
  maintenance_done="Ingenting – byggnaderna är uppförda 2024–2025 som totalentreprenad av JM AB "
                  "och är inom garantitiden. Hisservice och hissbesiktning betalas av "
                  "entreprenören under garantitiden.",
  maintenance_plan="50-årig underhållsplan upprättad av Aareon och bilagd den ekonomiska planen. "
                 "Inga planerade renoveringar och inga planerade avgiftsförändringar utöver "
                 "planens egen prognos – och den är i sig beskedet: <b>årsavgifterna beräknas "
                 "öka med cirka 20 % mellan år 1 och år 5</b> (5,7 % per år från år 2 till år 4, "
                 "därefter 2 %).",
  view="Bostaden ligger högst upp i huskroppen vid Kvarnholmens solsäkra södra sida, och "
         "utblicken är vatten och skog i samma bild: Svindersviken rakt söderut med den "
         "skogsklädda sluttningen på andra sidan, och Stockholms inlopp åt det andra hållet. "
         "Annonsens bilder visar trädkronor och vatten från fönstren i samtliga rum och en "
         "kryssningsfartygsprofil bakom skogsbrynet. <b>Detta är urvalets mest utpräglade "
         "naturutblick</b> – ingen annan bostad i listan har både vattenkontakt och skog i "
         "blickfånget. En ny småbåtshamn planeras i Svindersviken, och en 2,2 km strandpromenad "
         "ska löpa runt hela halvön.",
  light="Högst upp i huset (2 av 2 i den här huskroppen) med hiss hela vägen ned till garage och "
       "förråd. Stor balkong i <b>direkt söderläge</b>, öppen planlösning mellan kök och "
       "vardagsrum, och stora fönsterpartier i samtliga rum. Nyproduktion 2025 med "
       "treglasfönster och FTX innebär också att fönstren är stora utan att vara kalla. "
       "Baksidan av ett söderläge högst upp med stora glasytor är sommarvärme: fråga efter "
       "solavskärmning och hur temperaturen varit under sommaren 2026, den första efter "
       "inflyttning.",
  light_rating="Utmärkt",
  light_short="Högst upp med hiss, söderbalkong, vatten och skog från samtliga rum",
  condition="Nyproduktion 2025 i mycket gott skick. Kök från Vedum med sandbeige luckor och stor "
        "köksö, vitvaror från Electrolux med dubbla kyl- och frysenheter, helintegrerad "
        "diskmaskin, varmluftsugn i högskåp och induktionshäll med integrerad fläkt. Två "
        "helkaklade badrum med komfortvärme, båda med dusch bakom vikbara glasväggar; i det ena "
        "finns tvättmaskin och torktumlare. Genomgående ekparkett och målade väggar. Tre "
        "sovrum i dag, och planlösningen kan enkelt göras om till en femma med fyra sovrum utan "
        "att de sociala ytorna krymper – byrån visar en alternativ planritning.",
  risks=[
    ("Hög föreningsskuld per kvadratmeter", "Kritisk", "105,2 Mkr fördelat "
     "på 6 726 kvm ger <b>15 641 kr/kvm</b> – högst bland de redovisade, "
     "och drygt dubbelt så mycket som i de äldre innerstadsföreningarna. "
     "Belåningsgraden mot "
     "anskaffningskostnaden är visserligen låga 17 %, men det "
     "är insatserna – alltså det ni betalar i köpeskilling – som gjort den siffran låg, och "
     "belåningsgraden säger ingenting om vad skulden kostar per kvadratmeter att bära. "
     "Konsekvensen står i planens egen känslighetsanalys: en räntenivå 1 procentenhet över "
     "antagandet höjer årsavgiften från 900 till 1 056 kr/kvm, alltså <b>omkring 17 %</b> – "
     "i nivå med Mjölnarvägen 4B:s 17 %, medan de äldre "
     "innerstadsföreningarna ligger på 2,5–6 %. Det här är den "
     "enskilt viktigaste siffran om objektet, och den följer med bostaden i trettio år."),
    ("Avgiftshöjningen är redan inlagd i planen", "Hög", "Den ekonomiska planen räknar med "
     "5,7 % höjning per år från år 2 till år 4 och 2 % därefter – <b>cirka 20 % sammanlagt "
     "mellan år 1 och år 5</b>. På dagens 6 992 kr/mån innebär det ungefär 1 400 kr/mån mer i "
     "avgift vid 2029, med oförändrad ränta. Detta är alltså inte ett riskscenario utan "
     "föreningens eget huvudspår, och det är sannolikt skälet till att avgiften i dag ser "
     "hanterbar ut. Begär styrelsens senaste budget och stäm av mot planens år 2."),
    ("JM:s räntegaranti trappas av och tar slut", "Hög", "JM AB ersätter föreningen för "
     "räntekostnader över 3,5–3,7 % under respektive låns <i>första</i> bindningstid, som är "
     "1–4 år, och garantin är begränsad till 1 procentenhet per lån och år. I planens prognos är "
     "garantin värd 1 052 tkr år 1, 783 tkr år 2, 518 tkr år 3, 257 tkr år 4 och <b>noll år 5</b>. "
     "Det är en kostnadspost på drygt en miljon kronor per år som försvinner under fyra år, och "
     "den är en del av förklaringen till den inlagda avgiftshöjningen ovan. Kontrollera vilka "
     "bindningstider som faktiskt placerades och när den sista garantin upphör."),
    ("Fondavsättningen är en femtedel av underhållsbehovet", "Hög", "Planen sätter av 30 kr/kvm "
     "och år till underhållsfonden, medan den 50-åriga underhållsplanen anger ett behov om "
     "<b>150 kr/kvm och år</b>. Skillnaden ska enligt planen täckas av amortering – 184 kr/kvm i "
     "snitt över tjugo år – vilket fungerar så länge amorteringen faktiskt sker och räntan inte "
     "äter upp utrymmet. Ett nybyggt hus har få underhållsbehov de första femton åren, så "
     "problemet är inte akut; det är att marginalen är byggd på att allt går enligt plan."),
    ("Det första bokslutet täcker ett halvt år", "Medel", "Årsredovisningen 2025 bekräftar "
     "lånen om 105,2 Mkr och visar hur de placerades: fyra lån om 26,3 Mkr hos Nordea på "
     "2,50–3,03 %, med villkorsändring ett per år från oktober 2026 till oktober 2029. Det "
     "sprider ränterisken och ligger under planens antagna 4,60 %, så JM:s räntegaranti har "
     "inte behövt lösas ut. Men föreningen avräknades mot JM först den 31 december 2025, så "
     "bokslutet säger ännu ingenting om ett helt års drift. Begär styrelsens budget för 2026."),
    ("Nyproduktionens egna poster", "Medel", "Garantibesiktning sker normalt två år efter "
     "slutbesiktning och det är då fel ska anmälas – ta reda på datumet och vad som anmälts. "
     "JM garanterar enligt entreprenadkontraktet att köpa de bostadsrätter som inte upplåtits på "
     "avräkningsdagen, vilket skyddar föreningen, men säg inget om hur många lägenheter som ägs "
     "av JM i dag. Fråga också om förskolan – en bostadsrättslokal upplåten till "
     "förskoleverksamhet ger stabil avgift, men också trafik och ljud på gården."),
    ("Ingen energideklaration i annonsen", "Låg", "Ett hus från 2025 ska uppfylla dagens "
     "nybyggnadskrav och har FTX samt treglasfönster, så prestandan är med all sannolikhet den "
     "bästa i urvalet. Men den är inte redovisad, och det ska den vara. Begär deklarationen."),
    ("Nacka, inte Stockholm – och Kvarnholmen är ännu inte färdigbyggt", "Låg", "Buss till "
     "Slussen på cirka 10 minuter och pendelbåt till Nybroplan; det är goda men inte "
     "innerstadsmässiga kommunikationer. Inflyttningen på halvön pågår till och med 2025 och "
     "delar av närcentrum är fortfarande under utveckling, så räkna med byggarbete i omgivningen "
     "under några år till."),
  ],
  strengths=[
    "Föreningen äger marken (friköpt).",
    "<b>Urvalets mest utpräglade naturutblick</b>: Svindersviken och den skogsklädda sluttningen "
    "rakt söderut, Stockholms inlopp åt andra hållet, vattenkontakt från samtliga rum.",
    "<b>Högst upp i huset med hiss</b>, och hiss hela vägen ned till garage och förråd.",
    "Stor balkong i direkt söderläge.",
    "Fyra rum och kök på 108 kvm – största boarea bland de redovisade – och "
    "planlösningen kan göras om till "
    "en femma med fyra sovrum utan att de sociala ytorna krymper.",
    "Två helkaklade badrum med komfortvärme, tvättmaskin och torktumlare i bostaden.",
    "Byggår 2025: ingenting behöver göras, och stammar, tak, fasad, fönster och ventilation "
    "ligger decennier bort. FTX-ventilation och treglasfönster.",
    "Fastighetsavgiften för bostäder är noll i femton år efter fastställt värdeår.",
    "Individuell mätning av varmvatten och hushållsel – ni betalar för det ni förbrukar.",
  ],
  price_reason="Utgångspriset 8 495 000 kr motsvarar 78 657 kr/kvm. Kvarnholmen är en tunn men "
             "definierad fin pool och delas med Mjölnarvägen 26, så de två Nackaobjekten kan "
             "läsas mot varandra. Det som talar upp är bostaden själv: delad största boarea i urvalet, "
             "högst upp med hiss, söderbalkong, vatten och skog från samtliga rum, två badrum "
             "och ett hus där ingenting behöver göras på trettio år. Det som talar ned är "
             "uteslutande föreningen, och det gör det med besked: 15 641 kr/kvm i skuld, en "
             "räntekänslighet omkring 17 %, en inlagd avgiftshöjning om cirka 20 % till år 5 och "
             "en räntegaranti från JM som tar slut under tiden. Avgiften på 6 992 kr/mån är "
             "redan i dag urvalets näst högsta, och den är satt för att den ska stiga.",
  renovation="Ingen. Bostaden är två år gammal och i nyskick, och det finns inget att renovera – "
             "vilket också innebär att den uppsida ni normalt skapar med egen hand inte finns "
             "här. Det ni köper är färdigt. Den enda åtgärden värd att räkna på är "
             "solavskärmning mot söderfönstren, 30–80 tkr beroende på lösning.",
 ),

 dict(
  slug="hornsbergsstrand21", added_on="2026-09-18", active=False, left_list_on="2026-10-16",
  name="Hornsbergs Strand 21",
  district="Västra Kungsholmen (Hornsberg), Stockholm",
  heading="4 rok, 106 kvm, våning 2 – nyombildad förening på tomträtt",
  agent="Diplomat Fastighetsmäkleri (Johannah Adler)",
  url_booli="https://www.booli.se/bostad/4537360",
  url_agency="https://www.diplomatmakleri.se/listing/hornsbergs-strand-21-zkwnnw1o",
  asking_price=8200000, living_area=106, secondary_area=0, rooms="4", fee=7448, running_costs=None,
  floor="2 av 7–8", lift="Ja", balcony="Nej – ingen balkong redovisad i annonsen",
  build_year="2012",
  energy="E – primärenergital 109 kWh/kvm/år mot nybyggnadskravet 75; specifik energianvändning "
         "78 kWh/kvm/år. Deklaration 2025-09-22, giltig till 2035-09-22.",
  association="Brf Kungsholmsglädjen 14", org_number="769643-2660",
  land="<b>Tomträtt</b> – föreningen äger byggnaderna, Stockholms stad äger marken. Avgälden är "
       "2 536 000 kr/år och löper till 2030-01-01 med tioåriga avgäldsperioder.",
  owns_land=False,
  association_size="129 bostadslägenheter om 9 029 kvm samt en lokal om 25 kvm och 13 förråd för "
                   "uthyrning. Fastigheten Stockholm Glädjen 14 med adresserna Franzéngatan 10 "
                   "och Hornsbergs Strand 19–25: fyra sammanbyggda huskroppar om 7–8 våningar "
                   "förbundna med en högre byggnadsdel om 19 våningsplan, källarplan samt garage "
                   "i två plan med 73 platser. Föreningen bildades i samband med ombildning från "
                   "hyresrätt och tillträdde fastigheten i januari 2026.",
  accounts_year="—  (ekonomisk plan registrerad hos Bolagsverket 2025-11-24; någon årsredovisning finns "
        "inte ännu)",
  forening=dict(sparande_kvm=30, skuld_kvm=7960, namnare="bostadsrattsyta", kalla="ekonomisk_plan",
                anm="grundbelaning enligt den ekonomiska planen"),
  key_figures=[
    ("Grundbelåning totalt", "71,87 Mkr"),
    ("Grundbelåning / kvm BOA", "7 960 kr"),
    ("Ränta på grundbelåningen enligt bankoffert", "4,15 %"),
    ("Årsavgift / kvm BOA (nettoavgift)", "843 kr"),
    ("Driftskostnad / kvm", "500 kr"),
    ("Tomträttsavgäld / kvm", "281 kr (2 536 tkr/år)"),
    ("Kassaflöde från löpande drift / kvm", "30 kr"),
    ("Avsättning till underhållsfond / kvm", "30 kr (489 tkr/år)"),
    ("Amortering år 1–3", "0 kr (därefter 741 tkr/år enligt prognos)"),
    ("Räntekänslighet (+1 %-enhet, ur planens känslighetsanalys)", "+9,4 % på årsavgiften "
     "(beräknat av oss ur 7 613 → 8 331 tkr)"),
    ("Årets resultat enligt prognos, år 1", "−3,11 Mkr (varav avskrivning 3,60 Mkr)"),
    ("Fonderat underhållsbehov vid förvärvet", "10,6 Mkr (täcker besiktningsmannens tioårslista)"),
  ],
  maintenance_done="Huset är uppfört 2012 och har inte nått sin första underhållscykel. PCB "
                  "användes inte vid byggåret, asbest saknas, skyddsrum saknas. OVK och "
                  "radonmätning pågick när den ekonomiska planen upprättades och ska färdigställas "
                  "av fastighetsägaren.",
  maintenance_plan="Besiktningsmannens tioårslista summerar till 10,6 Mkr och är <b>fullt fonderad "
                 "redan vid förvärvet</b>: partiell fasadlagning och fogning 3,5 Mkr, byte av "
                 "ventilationsaggregat 4,0 Mkr, hissrenovering 2,0 Mkr, injustering av "
                 "ventilation 0,5 Mkr, utbyte av kylkomponenter 0,4 Mkr och ny undercentral för "
                 "varmvatten 0,2 Mkr. Därutöver avsätts 1,5 Mkr till en inre underhållsfond "
                 "(25 000 kr per bostad) för de hyresgäster som förvärvade sin lägenhet på "
                 "föreningens tillträdesdag.",
  view="Bostaden ligger två trappor upp i ett hus vars övriga kroppar reser sig 7–8 våningar "
         "och vars mittparti går till 19. Annonsens bilder visar fönster mot trädkronor och den "
         "grönska som växt upp längs Hornsbergs strandpromenad, med grannkvarterets fasader "
         "bakom. Det är en trevlig men inte fri utblick – ni ser grönt, inte vidsträckt. "
         "Kvarteret i sig är ett av stadens bättre vattenlägen: Ulvsundasjöns badbryggor, "
         "strandpromenaden och Kristinebergs strandpark ligger utanför porten, och kvällssolen "
         "över vattnet är områdets mest omtalade tillgång.",
  light="<b>Bostaden har fler våningar ovanför sig än något annat objekt i urvalet</b> – fem till sex, "
       "och därtill en byggnadsdel om nitton plan. Döbelnsgatan 87 och Danderydsgatan 28B "
       "ligger lägre räknat i trappsteg, men de ligger också nästan högst ned i låga hus; här "
       "är det avståndet upp till taket som är urvalets största. Bostaden är ljus i sig – stora fönsterpartier, ljusa ytskikt "
       "och rum som tål möblering – men den ligger under trädkronehöjd på en gata där husen "
       "står tätt, och byrån redovisar varken väderstreck eller balkong. Hiss finns. Lägenheter "
       "på Hornsbergs strand 21 har kylbafflar anslutna till ett gemensamt kylaggregat, vilket "
       "är ovanligt och en verklig fördel varma somrar.",
  light_rating="Måttlig",
  light_short="Våning 2 av 7–8, hiss, stora fönsterpartier mot grönska – men lågt i huset",
  condition="Nyrenoverad enligt annonsen. Stort kök med generösa arbetsytor, <b>köksö och vinkyl</b>, "
        "och plats för matbord; från köket nås bostadens egna förråd. Ljust och rymligt "
        "vardagsrum med plats för både soffgrupp och matsalsdel. Tre sovrum, varav ett "
        "master bedroom med garderober i hallens förlängning. Helkaklat badrum med tvättmaskin "
        "och torktumlare samt en separat gäst-wc. Bostaden bedöms kunna göras om till en femma.",
  risks=[
    ("Nettoskulden går inte att få fram – och planen visar varför det spelar roll", "Kritisk",
     "Mäklarens objektsbeskrivning anger under rubriken Nettoskuldsättning: <i>'Nettoskulden har "
     "ej gått att få fram'</i>. Den ekonomiska planen utgår från <b>100 % anslutningsgrad</b>, "
     "alltså att samtliga 129 lägenheter upplåts med bostadsrätt, och ger då en skuld om "
     "71,9 Mkr. Planens egen känslighetsanalys visar vad som händer annars: vid 90 % "
     "anslutningsgrad stiger skulden till <b>126,0 Mkr</b>, vid 80 % till 180,2 Mkr och vid 70 % "
     "till 234,3 Mkr – alltså från 7 960 kr/kvm till som mest omkring 26 000 kr/kvm. "
     "Skillnaden mellan bästa och sämsta redovisade utfall är större än hela köpeskillingen för "
     "den här bostaden. <b>Fråga styrelsen om den faktiska anslutningsgraden vid tillträdet i "
     "januari 2026 och begär lånespecifikationen.</b> Utan det svaret är föreningens ekonomi "
     "inte bedömd, bara skisserad."),
    ("Tomträtt med avgäldsomräkning 2030", "Hög", "Föreningen äger husen men inte marken. "
     "Avgälden är 2 536 000 kr per år, alltså 281 kr/kvm – en fast kostnad som motsvarar en "
     "tredjedel av hela årsavgiften. Den löper till 2030-01-01, och planen räknar med en ny "
     "avgäld om cirka <b>2 868 000 kr</b> därefter, som räknas upp successivt till 3 084 000 kr "
     "åren 2033–2040. Det är ungefär 37 kr/kvm mer och år från 2030, alltså drygt 4 % på "
     "årsavgiften, och det ligger redan i prognosens hopp mellan 2028 och 2029. Stockholms stads "
     "avgälder är politiskt bestämda och har historiskt stigit mer än inflationen."),
    ("Nybildad ombildningsförening utan historik", "Hög", "Föreningen tillträdde i januari 2026 "
     "och har varken årsredovisning, förvaltningsberättelse eller ett enda bokslut. Det finns "
     "alltså ingen verifierad siffra om den – bara en plan upprättad av styrelsen själv i "
     "fjärde kvartalet 2025 med bankoffert som räntekälla. En nybildad förening har dessutom en "
     "styrelse utan erfarenhet av just den här fastigheten, och de första årens beslut om "
     "amortering, avgiftsnivå och underhåll är ännu inte fattade."),
    ("Risken att föreningen blir skattemässigt oäkta", "Hög", "Planens avsnitt om särskilda "
     "förhållanden säger uttryckligen: <i>'I det fall verksamheten initialt ej uppgår till 60 % "
     "kan föreningen skattemässigt bli ett s.k. oäkta bostadsföretag. Den ekonomiska planen "
     "utgår från att föreningen blir skattemässigt äkta.'</i> En oäkta förening beskattas "
     "annorlunda, medlemmarna förmånsbeskattas för mellanskillnaden mellan marknadshyra och "
     "avgift, och uppskov med reavinst medges inte vid försäljning. Med 129 lägenheter, en "
     "kvarvarande lokal och osäker anslutningsgrad är det inte en teoretisk fråga. Den hänger "
     "ihop med risken ovan: ju fler hyresrätter som blir kvar, desto större andel "
     "hyresverksamhet. <b>Begär Skatteverkets besked eller föreningens egen beräkning.</b>"),
    ("Sparandet är 30 kr/kvm och amorteringen noll de första åren", "Hög", "Kassaflödet från "
     "löpande drift är 489 400 kr, alltså 30 kr/kvm, och det är också hela avsättningen till "
     "underhållsfonden. Amorteringen är noll år 1–3 och 741 tkr per år först från 2029. Att "
     "tioårsbehovet på 10,6 Mkr är fonderat vid förvärvet är en verklig styrka – men det är "
     "en engångspost. Därefter byggs bufferten på med 30 kr/kvm om året, och året därpå ska "
     "amorteringen ut ur samma kassaflöde."),
    ("Kredittiden är lika med räntebindningstiden", "Medel", "Planen anger att kredittiden är "
     "lika med räntebindningstiden med möjlighet till förlängning. Räntan i offerten är 4,15 %, "
     "vilket är högt jämfört med de 2,9–3,7 % som de etablerade föreningarna i urvalet betalar, "
     "och en nybildad förening utan historik förhandlar från sämre läge. Fråga vilka "
     "bindningstider som placerades och när den första villkorsändringsdagen infaller."),
    ("Våning 2 i ett hus om 7–8 våningar", "Medel", "Bostaden ligger lågt i ett tätbebyggt "
     "kvarter, saknar redovisad balkong och byrån anger inte väderstreck. Det är den tydligaste "
     "invändningen mot bostaden själv, och den är också en del av förklaringen till priset: "
     "77 358 kr/kvm är den lägsta kvadratmeterkostnaden bland de objekt som har ett publicerat "
     "utgångspris. Notera samtidigt att "
     "materialet inte betalar för höjd över plan två – se metodavsnittet – så det ni betalar "
     "extra för att komma högre upp är ett värde för er, inte ett marknadspris."),
    ("Priset ligger under den ekonomiska planens egen värdering", "Låg", "Lägenhet 63 om "
     "106 kvm bär enligt planens lägenhetsförteckning en insats om 5 644 800 kr och en "
     "upplåtelseavgift om 2 755 200 kr, tillsammans 8 400 000 kr, med en månadsavgift om "
     "7 448 kr – samma avgift som annonsen anger, vilket bekräftar att det är samma bostad. "
     "Utgångspriset 8 200 000 kr ligger alltså 200 tkr under planens egen värdering. Det är "
     "inte ett fynd i sig – en ekonomisk plans upplåtelseavgifter är en kalkyl och inte ett "
     "marknadsbud – men det säger något om säljarens brådska och är värt att ta med i "
     "budgivningen."),
  ],
  strengths=[
    "Fyra rum och kök på 106 kvm till <b>77 358 kr/kvm – lägsta kvadratmeterpriset bland de "
    "objekt som har ett publicerat utgångspris</b>.",
    "Hus från 2012: stammar, tak, fasad, fönster och ventilation ligger långt fram i tiden, och "
    "hela tioårsbehovet på 10,6 Mkr är fonderat redan vid förvärvet.",
    "Kylbafflar anslutna till fastighetens gemensamma kylaggregat – aktiv kyla sommartid, vilket "
    "ingen annan bostad i urvalet har.",
    "Nyrenoverat skick med köksö och vinkyl, tre sovrum, helkaklat badrum och separat gäst-wc.",
    "Hiss, garage i huset med lediga platser (2 400–2 800 kr/mån) och eget förråd invid köket.",
    "Individuell mätning av kall- och varmvatten samt hushållsel.",
    "Läget: Ulvsundasjöns badbryggor, Hornsbergs strandpromenad och Kristinebergs strandpark "
    "utanför porten, tunnelbana inom några minuter och Lindhagens galleria i kvarteret.",
    "Grundbelåningen är i planens huvudscenario måttliga 7 960 kr/kvm.",
  ],
  price_reason="Utgångspriset 8 200 000 kr är satt som accepterat pris och motsvarar "
             "77 358 kr/kvm, lägst bland de objekt som har ett publicerat utgångspris. Hornsberg är en väl "
             "underbyggd fin pool "
             "med modernt bestånd, så jämförelseobjekten liknar bostaden ovanligt väl i ålder, "
             "storlek och standard. Det som talar upp är ytan, skicket, ett hus från 2012 utan "
             "underhållsskuld och ett kvarter med stadens bästa strandpromenad. Det som talar "
             "ned är allt som rör upplåtelsen: tomträtt med omräkning 2030, en förening som är "
             "fyra månader gammal, en nettoskuld som mäklaren själv inte kunnat få fram, och en "
             "uttalad risk att föreningen blir skattemässigt oäkta. Modellen prissätter bostaden "
             "men inte affären – det som står i riskavsnittet ska vägas vid sidan av intervallet, "
             "inte i det. En sak till om underlaget: tre av jämförelseobjekten ligger i samma "
             "hus och väger därför fyra gånger så tungt som en vanlig rad. Det är normalt en "
             "styrka, men här ligger alla tre i månaderna direkt efter ombildningen i januari "
             "2026, när husets hela bestånd bytte ägare på en gång – en period som inte "
             "nödvändigtvis prissätter som en inarbetad marknad.",
  renovation="Ingen. Bostaden är nyrenoverad och huset är från 2012. Det finns heller ingen "
             "uppenbar uppsida att renovera fram – standarden är redan god och planlösningen "
             "fungerar. Det arbete som återstår är inte hantverk utan efterforskning: "
             "anslutningsgrad, lånespecifikation, skattestatus och avgäldsbesked.",
 ),

 dict(
  slug="sandelsgatan23a", added_on="2026-09-18", active=False, left_list_on="2026-09-23",
  name="Sandelsgatan 23A",
  district="Gärdet, Stockholm",
  heading="3 rok, 84 kvm, våning 3 av 4 – funkis av Sture Frölén, snart till salu",
  agent="Historiska Hem (Kajsa Svensson)",
  url_booli="https://www.booli.se/bostad/718968",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-gardet-sandelsgatan-23a-"
           "OBJ18440_2111020368/",
  asking_price=None, living_area=84, secondary_area=0, rooms="3", fee=3643, running_costs=833,
  floor="3 av 4", lift="Ja", balcony="Fransk balkong i burspråk (helglasade pardörrar)",
  build_year="1951 (värdeår 1952, arkitekt Sture Frölén; grönklassad av Stadsmuseet)",
  energy="F – primärenergital 174 kWh/kvm/år mot nybyggnadskravet 85; specifik energianvändning "
         "167 kWh/kvm/år. Fjärrvärme. Deklaration giltig till 2029-05-24. (Klassen är beräknad "
         "av oss ur förhållandet till nybyggnadskravet; deklarationens sammanfattning anger "
         "talen men inte bokstaven.)",
  association="Brf Ryttmästaren 12", org_number="769600-0871",
  land="Äganderätt – föreningen äger fastigheten Stockholm Ryttmästaren 12, förvärvad 2001",
  owns_land=True,
  association_size="30 bostadsrätter och 1 hyreslägenhet om totalt 2 971 kvm, samt 11 lokaler om "
                   "568 kvm. Byggnadernas totalyta 3 648 kvm. Registrerad 1993-12-17, äkta "
                   "förening. 50 medlemmar, fyra överlåtelser under 2025. Medlem i Ryttmästarens "
                   "samfällighetsförening med 15 % andel (lekplats med utrustning och belysning).",
  accounts_year="2025",
  forening=dict(sparande_kvm=315, skuld_kvm=3291, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten bostadsrätt", "3 291 kr (2023: 3 467, 2022: 3 652)"),
    ("Skuldsättning / kvm totalyta", "2 591 kr"),
    ("Soliditet", "80 % (2024: 80 %, 2023: 79 %)"),
    ("Sparande / kvm totalyta", "315 kr* (2024: 106 kr, 2023: 196 kr)"),
    ("Räntekänslighet", "6,13 %"),
    ("Årsavgift / kvm upplåten bostadsrätt", "537 kr (oförändrad sedan 2023)"),
    ("Årsavgifternas andel av totala rörelseintäkter", "41,1 % (2024: 53,5 %)"),
    ("Genomsnittlig skuldränta", "3,46 % (2024: 3,28 %)"),
    ("Fastighetslån totalt", "9,45 Mkr (amorterat 0,5 Mkr efter årsskiftet)"),
    ("Resultat efter finansiella poster", "+177 tkr (2024: −527 tkr)"),
    ("Fond för yttre underhåll", "1,84 Mkr (2024: 1,22 Mkr)"),
    ("Likvida medel", "2,47 Mkr (2024: 1,59 Mkr)"),
    ("Taxeringsvärde", "165,6 Mkr"),
  ],
  maintenance_done="<b>Stambyte – vatten och avlopp – 2013–2014.</b> Vindslägenheter uppförda "
                  "2008–2009. Fönsterrenovering samt renovering och målning av samtliga fönster "
                  "och franska balkongräcken 2009. Fasadmålning och fasadrenovering samt ny "
                  "gesimsränna och ny takplåt 2009–2010. Elkraftssystem och tvättstuga 2013. "
                  "Stentrappa, brandsäkerhet och rökluckor samt byte av hissdörrar 2018. "
                  "Utvändig fönstermålning från 2018–2019. Återställande av skyddsrum 2020. "
                  "Hyresgästanpassning av lokal 2021. Entréer, målning och golvbehandling samt "
                  "matavfallsåtervinning 2021–2022. Hisskorgen i 23A renoverad 2024. Renovering "
                  "av stam för vindslägenhet 2025.",
  maintenance_plan="Underhållsplan upprättad och uppdaterad 2023, och den <b>sträcker sig bara "
                 "till 2030</b>. Planerat 2026: entréer utomhus samt återstående hisskorgar vid "
                 "behov; föreningen fortsätter renovera utemiljön kring entréerna med nya "
                 "cykellåsbås och stabiliserade markplattor. Inga avgiftshöjningar aviserade.",
  view="Huset ligger mellan Tessinparken och Kavallerikasernen, och kvarteret är ett av "
         "Stockholms mest sammanhållna funkisområden. Sällskapsdelen vetter mot gatan genom den "
         "franska balkongens helglasade pardörrar i burspråk, och bilderna visar trädkronor "
         "utanför fönstren. Båda sovrummen vetter mot <b>den lummiga gården bakom huset, som "
         "gränsar till en lekplats</b>. Tessinparken ligger strax intill, Ladugårdsgärdets "
         "grönytor, Lill-Jansskogen och Norra Djurgården inom promenadavstånd, och Karlaplan "
         "med tunnelbana och Fältöversten några hundra meter bort.",
  light="Våning 3 av 4 med hiss. Vardagsrummet och köket är sammanslagna till en generös "
       "sällskapsyta som enligt byrån 'badar i ljus', och den franska balkongens helglasade "
       "pardörrar går att slå upp på vid gavel sommartid. De två sovrummen ligger medvetet på "
       "den svalare gårdssidan – en planlösning som ger ljus där man är på dagen och lugn där "
       "man sover. Bostaden är genomgående, alltså med fönster åt två håll, vilket är det som "
       "avgör hur länge dagsljuset räcker över dagen. Den ligger dock inte högst upp, och "
       "burspråket i stället för en riktig balkong betyder att ni får ljuset men inte uteplatsen.",
  light_rating="Mycket god",
  light_short="Genomgående med fönster åt två håll, hiss, fransk balkong i burspråk",
  condition="Smakfullt renoverad med bevarade originaldetaljer: eldningsbar öppen spis, "
        "fiskbensparkett, innerdörrar och garderobsdörrar i original, och ett stengolv i "
        "entré- och innerhall som löper tröskelfritt. Köket har gedigna HTH-skåp, köksö med "
        "bänkskiva i terrazzosten, bred arbetsbänk i svart sten med underlimmad diskho och "
        "infälld extra bred spishäll, integrerad diskmaskin och rostfria vitvaror. Badrummet "
        "expanderades och totalrenoverades för cirka fyra år sedan – duschhörna med infällbara "
        "glasdörrar, handfat i bred stenbänk, kombinerad tvättmaskin och torktumlare och "
        "golvvärme – och kompletteras av en gästtoalett vid entrén. Tre inbyggda "
        "originalgarderober i det stora sovrummet plus två till, och två originalgarderober i "
        "den inre hallen. Skicket beskrivs som mycket gott; det är bara att flytta in.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 21 september 2026 till "
     "11 965 000 kr – 142 400 kr/kvm för en trea om 84 kvm med hiss och öppen spis. Något "
     "utgångspris publicerades aldrig, så det finns inget budutfall att mäta mot, bara "
     "priset. Bostaden står kvar i den sparade listan men går inte att buda på och ingår "
     "inte i rangordningen. Den står kvar i rapporten därför att slutpriset nu är en "
     "datapunkt i Nedre Gärdet, samma pool som Artillerigatan 85 värderas mot, och därför "
     "att den är en av de observationer modellen prövas emot. Riskerna nedan står kvar som "
     "de skrevs – de gällde bostaden och gäller den fortfarande, men de är nu köparens och "
     "inte era."),
    ("Fyra av tio kronor i intäkt kommer från årsavgifter – resten från lokaler", "Hög",
     "Årsavgifterna för bostäder är 1 494 tkr, medan hyresintäkterna från de elva lokalerna är "
     "1 150 tkr, garagen 83 tkr och förråden 37 tkr. Årsavgifternas andel av rörelseintäkterna "
     "är <b>41,1 %</b> – fjärde lägst i urvalet, efter Götgatan 69, Riddargatan 54 och "
     "Sankt Eriksgatan 74. Det förklarar den låga avgiften på 537 kr/kvm och "
     "år, som annars vore svår att förstå i en förening med 3 291 kr/kvm i skuld. Men det "
     "innebär också att lokalhyrorna bär en tredjedel av föreningens ekonomi: om de elva "
     "lokalerna om 568 kvm skulle halveras i intäkt motsvarar det teoretiskt en avgiftshöjning "
     "på omkring 38 %. Andelen steg dessutom inte av sig själv – den föll från 53,5 % till "
     "41,1 % mellan 2024 och 2025 därför att en momsåterbetalning blåste upp övriga intäkter. "
     "<b>Begär hyreskontraktens löptider och vakansläget.</b>"),
    ("Energiklass F – näst sämst i urvalet", "Medel", "Primärenergital "
     "174 kWh/kvm och år mot nybyggnadskravet 85, alltså drygt dubbelt – exakt samma tal som "
     "Artillerigatan 85, och sämre än allt utom Östgötagatan 19:s klass G. Energikostnaden är "
     "238 kr/kvm totalyta och år, varav värme 181 kr. Huset är grönklassat av Stadsmuseet, "
     "vilket begränsar vad som får göras utvändigt – tilläggsisolering av fasad är i praktiken "
     "utesluten, och fönsterbyte kräver varsamhet. Det som återstår är injustering, "
     "värmeåtervinning och styrning. Deklarationen löper till 2029-05-24; begär åtgärdsförslagen "
     "och styrelsens ställningstagande."),
    ("Sparandet 2025 är uppblåst av en engångspost", "Medel", "Sparandet redovisas som "
     "315 kr/kvm totalyta, vilket vore urvalets bästa. Föreningen skriver dock själv ut att "
     "siffran innehåller en återvunnen moms om 444 tkr efter konsultkostnader, till följd av "
     "Skatteverkets nya tolkning för bostadsfastigheter med kommersiella lokaler, och att "
     "jämförbarheten med tidigare år därmed påverkas. Underliggande nivå ligger snarare kring "
     "106–196 kr/kvm, vilket fortfarande är gott men inte exceptionellt. Att föreningen "
     "redovisar detta självmant är i sig ett gott tecken på styrelsens kvalitet."),
    ("Underhållsplanen tar slut 2030", "Medel", "Planen upprättades och uppdaterades 2023 och "
     "sträcker sig bara till 2030 – sex år framåt när den skrevs, fyra i dag. De övriga "
     "föreningarna i urvalet arbetar med planer på 30–50 år. En kort plan är inte fel i sig, men "
     "den säger ingenting om vad som händer efter 2030, och det är just den perioden ni kommer "
     "att bo här. Fasaden är från 2009–2010 och taket från samma omgång; med normala intervall "
     "ligger nästa fasadomgång i början av 2030-talet, utanför planens horisont. <b>Fråga när "
     "planen ska förlängas.</b>"),
    ("Läckage i en vindslägenhetsstam 2025", "Låg", "Föreningen hade under 2025 ett läckage i en "
     "av de stammar som hör till vindslägenheterna från 2008–2009. Skadan är åtgärdad och "
     "merparten av kostnaden på cirka 250 tkr täcktes av försäkringen. Det är hanterat, men det "
     "är också en påminnelse om att de inredda vindarna har egna installationer utanför "
     "stambytet 2013–2014. Fråga om övriga vindsstammar kontrollerats."),
    ("Villkorsändringar 2027 på två tredjedelar av lånestocken", "Låg", "Av de 9,45 Mkr ligger "
     "4,54 Mkr på 3,44 % till 2027-06-30 och 2,41 Mkr på 3,69 % till 2027-03-30; den kortaste "
     "delen om 2,5 Mkr villkorsändrades 2026-01-02 från 2,94 %. Snitträntan på 3,46 % är alltså "
     "på väg upp, inte ned, om inte marknadsräntan faller. Beloppen är dock små: "
     "räntekänsligheten på 6,13 % är hanterbar och skulden har sjunkit tre år i rad."),
    ("Fransk balkong, inte balkong – och inte högst upp", "Låg", "Burspråkets helglasade "
     "pardörrar ger ljus och luft men ingen uteplats, och bostaden ligger våning 3 av 4. Huset "
     "är grönklassat, vilket gör en tillbyggd balkong osannolik. Mot era kriterier är det här "
     "objektets tydligaste begränsning – ljuset finns, höjden och uterummet gör det inte."),
  ],
  strengths=[
    "Föreningen äger marken (Stockholm Ryttmästaren 12, förvärvad 2001).",
    "<b>Stambyte klart 2013–2014</b>, fasad och tak 2009–2010, fönster 2009 och 2019, hissdörrar "
    "2018 – de dyra posterna ligger bakom, inte framför.",
    "<b>En ovanligt trygg balansräkning</b>: soliditet 80 %, skuld 3 291 kr/kvm upplåten "
    "bostadsrätt som sjunkit tre år i rad, likvida medel 2,47 Mkr och ett resultat som vände "
    "till +177 tkr. Det är inte urvalets lägsta skuld – nio föreningar ligger under – men det "
    "är en av få där stambytet redan är gjort och betalt.",
    "Mycket låg avgift: 3 643 kr/mån för 84 kvm (537 kr/kvm och år), oförändrad sedan 2023, "
    "plus 165 kr obligatoriskt bredbandstillägg.",
    "<b>Eldningsbar öppen spis</b>, fiskbensparkett, originaldörrar och originalgarderober.",
    "Badrummet utbyggt och totalrenoverat för cirka fyra år sedan, med golvvärme och "
    "kombimaskin – plus en separat gästtoalett vid entrén.",
    "Genomgående planlösning: sällskapsytan mot gatan i ljus, båda sovrummen mot den lummiga "
    "gården i lugn.",
    "Tessinparken runt hörnet och Ladugårdsgärdet, Lill-Jansskogen och Norra Djurgården inom "
    "promenadavstånd; Karlaplan med tunnelbana några hundra meter bort.",
    "Grönklassat hus av Sture Frölén, uppfört 1950–51 och i huvudsak bevarat i ursprungligt "
    "utförande.",
    "Övernattningsrum att boka gratis, tvättstuga, cykelförråd och barnvagnsförråd.",
  ],
  price_reason="Inget utgångspris är publicerat – objektet ligger 'snart till salu' sedan den "
             "17 september. Nedre Gärdet är en väl underbyggd fin pool som delas med "
             "Artillerigatan 85, så de två Gärdetobjekten kan läsas mot varandra. Det som talar "
             "upp är föreningen: stambyte gjort och betalt, 80 % soliditet, en måttlig skuld som sjunkit "
             "tre år i rad, en avgift "
             "som stått stilla i tre år och en styrelse som självmant skriver ut när ett "
             "nyckeltal är uppblåst av en engångspost. Därtill bostaden – genomgående, "
             "nyrenoverat badrum, eldningsbar öppen spis, hiss, och tre rum på 84 kvm i ett "
             "grönklassat Frölén-hus vid Tessinparken. Det som talar ned är energiklass F i ett "
             "hus där fasaden inte får isoleras, ett lokalberoende som bär nästan 60 % av "
             "intäkterna, och att bostaden varken ligger högst upp eller har en riktig balkong.",
  renovation="Ingen. Badrummet är renoverat för fyra år sedan, köket är gediget och nyligen "
             "gjort, ytskikten är genomgående fina och det finns en extra gästtoalett. Det här "
             "är det mest inflyttningsklara objektet i urvalet tillsammans med Roslagsgatan 37, "
             "och därmed också det som ger minst utrymme för den uppsida ni normalt skapar "
             "själva. Föreningens enda öppna post av storlek är energiprestandan, och den går "
             "inte att renovera bort i ett grönklassat hus.",
 ),
 # -- arrived with the list reading of 2026-09-19. Five properties entered the
 # saved list between 18 and 19 September; all were published on 2026-09-18.
 dict(
  slug="roslagsgatan32", added_on="2026-09-19", active=False, left_list_on="2026-09-28",
  name="Roslagsgatan 32",
  district="Vasastan, Stockholm",
  heading="2,5 rok, 69 kvm, hörnvåning 4 av 4",
  agent="Eklund Stockholm New York",
  url_booli="https://www.booli.se/annons/6274789",
  url_agency="https://www.esny.se/objekt/roslagsgatan-32-2/",
  asking_price=9490000, living_area=69, secondary_area=0, rooms="2,5", fee=2409, running_costs=292,
  floor="4 av 4", lift="Ja – men hissen är under byggnation och beräknas klar hösten 2026",
  balcony="Ja, mot lugn innergård i morgon- och förmiddagssol",
  build_year="1884 (årsredovisningen anger 1883)",
  energy="E – 109 kWh/kvm/år mot ett nybyggnadskrav på 74; fjärrvärme (deklarationen från "
         "2021-11-05, giltig till 2031-11-05). Klassbokstaven står inte i sammanfattningen "
         "utan är beräknad av oss ur förhållandet mellan primärenergitalet och kravet.",
  association="Bf Rosengården u.p.a.", org_number="702001-8136",
  land="Äganderätt – föreningen köpte fastigheten Väduren 7 den 29 september 1917 och äger "
       "marken (tomtareal 837 kvm)", owns_land=True,
  association_size="31 lägenheter (1 634,5 kvm) + 5 hyresrättslokaler (291 kvm) och ett förråd, "
                   "totalyta 1 925,5 kvm. Adresserna är Roslagsgatan 32 och Frejgatan 21. "
                   "48 medlemmar, 1 överlåtelse under 2025. Bostaden bär andelen 3,89 %. "
                   "Tvättstuga med två maskiner, torktumlare, torkskåp och mangel i källaren, "
                   "barnvagns- och cykelförvaring, cykelrum på gården och möteslokal i källaren. "
                   "I avgiften ingår värme, vatten, bredband, kabel-tv och <b>hushållsel</b>.",
  accounts_year="2025",
  forening=dict(sparande_kvm=12, skuld_kvm=6593, namnare="bostadsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsyta", "6 593 kr (2024: 9 032 kr)"),
    ("Räntebärande skuld totalt", "10,8 Mkr (2024: 14,8 Mkr)"),
    ("Soliditet (se risk nedan)", "3,0 %"),
    ("Sparande / kvm totalyta", "12 kr (2024: -146 kr)"),
    ("Räntekänslighet", "14,6 % (2024: 19,9 %)"),
    ("Årsavgift / kvm bostadsyta", "453 kr"),
    ("Genomsnittlig skuldränta", "2,62 % (Handelsbanken, 2,53–2,71 %)"),
    ("Årets resultat", "+461 898 kr (2024: -524 463 kr)"),
    ("Årsavgifternas andel av intäkter", "28,9 %"),
    ("Taxeringsvärde", "81,5 Mkr mot 14,6 Mkr i bokfört värde"),
  ],
  maintenance_done="Fasadrenovering och byte till 3-glasfönster 1986. Samtliga V/A-stammar i kök "
                  "och badrum bytta 1995, samtidigt som elstigarna byttes och trappuppgångarna "
                  "renoverades. Målning av tak 2001, utvändig fönstermålning 2009, renovering "
                  "och målning av husets sockel samt stamspolning 2010, renovering av tvättstugan "
                  "med nya maskiner 2011, ommålning av taket mot Frejgatan 2014, spolning av "
                  "avloppsstammarna 2016 och <b>balkongbygge 2021</b>.",
  maintenance_plan="<b>Vindsomvandlingen pågår just nu</b> och omfattar takomläggning samt "
                 "byggnation av hiss och renovering av trapphus. Enligt både mäklaren och "
                 "årsredovisningen ska den vara klar före utgången av 2026. Projektet är "
                 "finansierat av vindsförsäljningen: 6,3 Mkr står som inbetalning vind i "
                 "balansräkningen per 2025-12-31, och föreningen amorterade 4,0 Mkr under året. "
                 "Därutöver finns en aktuell underhållsplan.",
  view="Hörnläget högst upp ger fri sikt ut över kvarterets tak och fasader från de fem "
         "fönstren i fil, och balkongen vetter in mot den lugna innergården i morgon- och "
         "förmiddagssol. <b>Men utblicken är stadens, inte naturens.</b> Mäklaren skriver "
         "'grönskande innergård'; på annonsens egen balkongbild syns en sluten gård av gula "
         "och röda fasader, tak och skorstenar, och några krukväxter på balkongräcket – ingen "
         "trädkrona. Vi redovisar det som stadsutblick i gott ljus, inte som grön utsikt. "
         "Grönskan finns i stället på gångavstånd: Vanadislunden ett par kvarter bort, "
         "Hagaparken och Lill-Jansskogen längre men gångbart. Det här är urvalets tydligaste "
         "fall där annonsordet och bilden säger olika saker – gå ut på balkongen vid visningen "
         "innan ni värderar utsikten.",
  light="<b>Översta våningen, 4 av 4, i hörnläge</b> – och hörnläget är hela poängen: "
       "sällskapsytan har <b>fem stora fönster i fil</b> mot gatan och i vinkel, vilket ger "
       "ljus från mer än ett väderstreck över dagen. Sovrummet vetter åt andra hållet, mot "
       "gården, med utgång till balkongen och morgonsol. Takhöjden är sekelskiftets, fönstren "
       "högresta, och tornrummet som i dag används som vardagsrum har fönster i vinkeln. "
       "Ingenting skymmer ovanifrån eftersom huset tar slut här. Annonsbilderna bekräftar "
       "ljuset: fönstren står i fil genom två rum i fil och kastar ljus ända in i nästa rum. "
       "Två saker att kontrollera på plats: exakt vilka väderstreck de fem fönstren vetter mot "
       "– annonsen säger att de ligger mot gatan samt i vinkel, men inte åt vilket håll – och "
       "hur mycket ljus balkongsidan faktiskt får, eftersom <b>byggnadsställningarna för "
       "vinds- och takprojektet står uppe på gårdsfasaden</b> och syns på annonsens egen "
       "balkongbild.",
  light_rating="Mycket god",
  light_short="Översta våningen i hörnläge, fem fönster i fil, balkong mot tyst gård",
  condition="Genomgående smakfullt renoverad sekelskiftesbostad. Plankgolv i original i hallen, "
        "säkerhetsdörr, bevarade stuckaturer, speglar och högresta fönster. Kök med generös "
        "matplats, köksö och platsbyggd bokhylla; bänkskiva, stänkskydd och köksö i kalksten "
        "(Jura Grey), all maskinell utrustning inklusive diskmaskin. Badrum i gott skick utfört "
        "i microcement med dusch, wc, tvättställ och golvvärme. Tvättmaskin installerad i "
        "sovrummet, platsbyggd garderob. Rymligt förråd. Planlösningen går att disponera som "
        "3 rok.",
  risks=[
    ("Bostadsförening med andelsrätt – inte bostadsrätt", "Hög",
     "Bf Rosengården är en <b>bostadsförening u.p.a.</b>, en äldre associationsform från tiden "
     "före 1930 års bostadsrättslag, och upplåtelseformen är <b>andel i bostadsförening</b> och "
     "inte bostadsrätt. Föreningen är visserligen ett äkta privatbostadsföretag, så "
     "skattemässigt är den likställd med en bostadsrättsförening, och u.p.a. betyder att "
     "medlemmarna saknar personligt ansvar för föreningens skulder. Men bostadsrättslagens "
     "skyddsregler gäller inte automatiskt utan ersätts av stadgarna, och framför allt: alla "
     "banker belånar inte andelsrätter på samma villkor som bostadsrätter, en del inte alls. "
     "<b>Kontrollera med er bank innan ni budar</b> – den frågan måste vara besvarad före "
     "visningen, inte efter. Samma sak gäller nästa köpare, vilket gör andrahandsmarknaden "
     "tunnare."),
    ("Lokalhyrorna är större än årsavgifterna", "Hög",
     "Fem hyresrättslokaler drar in 950 159 kr mot medlemmarnas 740 492 kr i årsavgifter – "
     "årsavgifterna utgör bara 28,9 % av de totala rörelseintäkterna. Det är förklaringen till "
     "den mycket låga avgiften, och det är också risken: står lokalerna tomma eller faller "
     "hyrorna måste avgiften höjas. En halvering av lokalintäkterna motsvarar teoretiskt en "
     "avgiftshöjning på drygt 60 %. Begär hyreskontraktens löptider och vilka hyresgästerna är."),
    ("Hissen finns ännu inte", "Medel",
     "Annonsen anger hiss, men i klartext: <b>hissen håller på att byggas</b> och beräknas klar "
     "under hösten 2026. Fram till dess är det fyra trappor till fots till översta våningen. "
     "Prisbilden i modellen vilar på jämförelseobjekt med hiss, och bostaden värderas alltså "
     "som om hissen fanns – se även risken om egenskaperna nedan. Blir projektet försenat är "
     "det den bostaden ni äger under tiden. Begär entreprenadkontraktets tidplan och vad som "
     "gäller vid försening."),
    ("Vindsprojektet har redan haft avtalstvist", "Medel",
     "Styrelsen skriver rakt ut att året präglats av meningsskiljaktigheter kring avtalsfrågor "
     "med totalentreprenören, att det krävde en extrastämma, och att frågorna kunde avslutas "
     "först i slutet av 2025. Tak, hiss och trapphus hänger alla på att projektet går i mål. "
     "6,3 Mkr står som inbetalning vind i balansräkningen och är ännu inte intäktsförd. Går "
     "projektet i stå är det föreningen som sitter med ett halvfärdigt tak. Begär "
     "styrelseprotokoll och den senaste lägesrapporten."),
    ("Soliditeten på 3 % ser sämre ut än den är", "Medel",
     "Tre procents soliditet låter alarmerande, men fastigheten är bokförd till 14,6 Mkr medan "
     "taxeringsvärdet ensamt är 81,5 Mkr – föreningen köpte huset 1917 för 386 000 kr och har "
     "aldrig skrivit upp det. Mot ett rimligt marknadsvärde är den verkliga belåningsgraden "
     "omkring tio procent. Läs i stället skulden per kvadratmeter (6 593 kr), som ligger i "
     "urvalets lägre halva och dessutom föll från 9 032 kr under året. Nyckeltalet är "
     "med här för att det annars ser ut som en varningssignal i tabellen; det ska läsas, "
     "inte bortses från, men det mäter bokföring och inte betalningsförmåga."),
    ("Sparandet är tunt och 6 Mkr förfaller inom ett år", "Medel",
     "Sparandet är 12 kr/kvm – knappt över noll, om än en förbättring från -146 kr. Av lånen "
     "förfaller 6,0 Mkr till omsättning inom tolv månader. Räntorna är i dag låga (2,53–2,71 % "
     "hos Handelsbanken) och styrelsen räknar med förlängning, men räntekänsligheten är "
     "14,6 %: varje procentenhet motsvarar knappt 15 % av årsavgifterna. Årets resultat är "
     "dessutom positivt delvis tack vare en momsåterbetalning på 795 tkr, som är en engångspost."),
    ("Boarean är omtvistad mellan mätbevis och förening", "Låg",
     "Mäklaren anger 69 kvm enligt mätbevis men noterar att <b>föreningen har lägenheten "
     "registrerad som 66 kvm</b>. Tre kvadratmeter är 4 % av ytan och därmed inte försumbara i "
     "en prisbedömning per kvadratmeter. Modellen räknar på 69 kvm eftersom mätbeviset är den "
     "färskare och mer specifika uppgiften, men skillnaden bör lyftas med mäklaren."),
    ("Två av bostadens tre redovisade egenskaper är löften, inte fakta", "Medel",
     "Modellens utrustningsterm läser bostadens egenskaper ur annonssidan, som anger "
     "<b>hiss, balkong och eldstad</b>. Balkongen finns. De andra två gör det inte, ännu: "
     "hissen håller på att byggas, och om eldstaden säger mäklarens egen text bara att det "
     "från tornrummet <b>finns möjlighet att installera</b> eldstad eller kakelugn – vilket "
     "inte är samma sak som en eldstad. Bostaden jämförs alltså mot sålda objekt som "
     "faktiskt har hiss och eldstad, och prisbedömningen är därmed <b>något för hög sett "
     "till vad som finns på plats i dag</b>. Den är däremot rimlig sett till vad bostaden är "
     "när takprojektet är klart. Det är skillnaden mellan de två som är risken, och den "
     "bärs av tidplanen. Vill ni ha eldstaden, kontrollera att skorstensstocken är brukbar "
     "och att föreningen tillåter installationen – annars är det en kostnad och inte en "
     "egenskap."),
    ("Radon är inte mätt och OVK bara delvis utförd", "Låg",
     "Energideklarationen från 2021 anger radonmätning Inte utförd och ventilationskontroll "
     "Delvis utförd. Årsredovisningen visar visserligen en kostnad för radonmätning under 2025, "
     "så något har gjorts sedan dess – begär resultatet, och det senaste OVK-protokollet."),
  ],
  strengths=[
    "Föreningen äger marken – fastigheten Väduren 7, köpt 1917.",
    "<b>Översta våningen i hörnläge med fem fönster i fil</b> – ljus från flera väderstreck och "
    "ingen granne ovanför.",
    "Balkong mot lugn innergård med morgon- och förmiddagssol, medan ljuset kommer från "
    "gatusidan – tyst sovrum och ljus sällskapsyta i samma bostad. (Utblicken är stadens och "
    "inte grön, trots annonsens ordval; se avsnittet om utsikten.)",
    "<b>Den billigaste bostaden i urvalet att bo i.</b> Avgiften är 419 kr/kvm och år, näst "
    "lägst efter Sankt Eriksgatan 74 – men den är den enda i urvalet där <b>hushållselen ingår</b>, "
    "vid sidan av värme, vatten, bredband och kabel-tv. Utöver avgiften är driftkostnaden "
    "1 560 kr om året, alltså försäkringen. Räknat på vad boendet faktiskt kostar per månad "
    "är ingen annan billigare. (Föreningens egen nyckeltalssiffra, 453 kr/kvm, avser hela "
    "bostadsytan och inte den här lägenheten.)",
    "Skulden föll från 9 032 till 6 593 kr/kvm under 2025: föreningen amorterade 4,0 Mkr med "
    "pengar från vindsförsäljningen, och resultatet vände från -524 tkr till +462 tkr.",
    "<b>Tak, hiss och trapphus görs nu och betalas av vindsförsäljningen</b>, inte av en "
    "avgiftshöjning eller ett uttag. De två dyraste posterna i ett hus från 1884 är därmed på "
    "väg att vara avklarade.",
    "Stammar bytta 1995 i både kök och badrum, spolade 2010 och 2016; elstigare 1995; fasad och "
    "3-glasfönster 1986; balkonger 2021.",
    "Smakfullt renoverad genomgående – microcementbadrum med golvvärme, kalkstenskök med köksö, "
    "bevarade stuckaturer och plankgolv i original. Inget måste göras.",
    "Tvättmaskin i lägenheten, rymligt förråd, och planlösningen går att disponera som 3 rok.",
  ],
  price_reason="Utgångspriset motsvarar 137 500 kr/kvm, vilket är i överkant för Sibirien men "
             "inte orimligt för en genomrenoverad hörnbostad högst upp. Det som talar upp är "
             "bostaden själv: översta våningen, hörnläget med fem fönster i fil, balkongen mot "
             "den tysta gården, det höga skicket och en avgift som med hushållselen inräknad "
             "gör bostaden till urvalets billigaste att bo i. Det som talar ned är tre saker "
             "som alla rör osäkerhet snarare "
             "än brist: hissen är inte byggd ännu, upplåtelseformen är andelsrätt i en "
             "bostadsförening och inte bostadsrätt – vilket smalnar av köparkretsen och därmed "
             "också kan pressa priset vid en framtida försäljning – och föreningens intäkter "
             "vilar till drygt hälften på fem lokalhyresgäster. Boolis egen värdering ligger "
             "under utgångspriset, vilket är ovanligt och talar för att utgångspriset är satt "
             "mot bostadens skick snarare än mot delmarknadens nivå. Sibirien är en väl "
             "underbyggd delmarknad med Döbelnsgatan 87 och Roslagsgatan 37 i samma pool.",
  renovation="Ingenting måste göras – bostaden är inflyttningsklar med kök, badrum och ytskikt i "
             "gott skick. Den uppenbara uppsidan är eldstaden i tornrummet: mäklaren anger att "
             "den går att installera, och en kakelugn eller braskamin kostar 80–150 tkr inklusive "
             "besiktning av skorstensstocken, förutsatt att stocken är brukbar och att föreningen "
             "godkänner. Det som ska undersökas före bud är inte skick utan två avtalsfrågor: "
             "bankens inställning till andelsrätt, och entreprenadens tidplan för hissen.",
 ),

 dict(
  slug="nybodaringen89", added_on="2026-09-19", active=False, left_list_on="2026-10-16",
  name="Nybodaringen 89",
  district="Nybodahöjden (Liljeholmen), Stockholm",
  heading="5 rok, 124 kvm, våning 4 av 4 – etage med terrass, på tomträtt",
  agent="Bjurfors Liljeholmen/Hägersten (Gabriella Gomez)",
  url_booli="https://www.booli.se/annons/6259941",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/nybodahojden-liljeholmen/nybodaringen-89/",
  asking_price=9995000, living_area=124, secondary_area=0, rooms="5", fee=7937, running_costs=2226,
  floor="4 av 4", lift="Ja",
  balcony="Ja – stor terrass på det övre planet med eftermiddags- och kvällssol",
  build_year="1998",
  energy="E – primärenergital 118 kWh/kvm/år mot nybyggnadskravet 85 (specifik energianvändning "
         "115). Deklaration 2019-02-13, giltig till 2029-02-13.",
  association="Brf Söderutsikt", org_number="769602-1471",
  land="<b>Tomträtt</b> – Stockholms stad äger marken. Årsredovisningen 2025 säger rakt ut att "
       "\"avtalet skrivs om under 2027\". Avgälden kostade 198 600 kr 2025 mot 148 950 kr 2024, "
       "en höjning på 33 % i ett enda steg, och mäklaren uppger att föreningens försök till "
       "nedsättning inte lett till någon ändring.",
  owns_land=False,
  association_size="4 flerbostadshus med 24 lägenheter om totalt 2 536 kvm bostadsarea, "
                   "Nybodaringen 89–95, fastigheten Stockholm Nybodahemmet 17. Inga lokaler. "
                   "Föreningen har 14,6 % i samfälligheten Nybodahemmet GA1, GA2 och GA2:2, som "
                   "förvaltar vägar, parkering, sophantering, lekplatser och grönytor.",
  accounts_year="2025",
  forening=dict(sparande_kvm=275, skuld_kvm=5988, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 988 kr"),
    ("Soliditet", "59,3 %"),
    ("Sparande / kvm totalyta", "275 kr"),
    ("Räntekänslighet", "7,95 %"),
    ("Årsavgift / kvm bostadsrättsyta", "753 kr (948 kr inklusive pålägg)"),
    ("Genomsnittlig skuldränta", "3,14 %"),
    ("Fastighetslån totalt", "15,2 Mkr"),
    ("Årsavgifternas andel av intäkter", "100,0 %"),
  ],
  maintenance_done="Området uppfördes till bomässan 1998 och var först i Stockholm att tillämpa "
                  "stadens riktlinjer för ekologiskt och energieffektivt byggande. Under 2025: "
                  "stamspolning, byte av alla värmemätare och elmätarbatterier, tätning av "
                  "skorstenar och takgenomföringar, tätningsmassor på uteplatser.",
  maintenance_plan="Underhållsplan 2014–2074, uppdaterad 2025. För 2026 planeras underhåll av "
                 "plåttak på just Nybodaringen 89 på grund av färgsläpp; det finansieras med "
                 "sparade medel. Avgiften höjdes 3,0 % 2025 och 2 % från januari 2026, och "
                 "styrelsen uppger att ingen ytterligare justering är aktuell under 2026.",
  view="Högst upp i ett fyravåningshus på Nybodahöjden, med fri sikt söderut över Årstaskogen "
         "och vidare mot Södermalms siluett. Annonsen beskriver läget som utan insyn, och "
         "husets placering på höjden gör det troligt – men det är just ett annonspåstående och "
         "ska kontrolleras på plats.",
  light="<b>Fönster i tre väderstreck</b> i en etagevåning högst upp i huset. Vardagsrummet på "
       "entréplanet har fönsterparti söderut, köket två fönster, och det övre planet nås av "
       "eftermiddags- och kvällssol via terrassen. Kombinationen översta våningen, tre "
       "väderstreck och ett läge på en höjd utan skymmande bebyggelse är den bästa "
       "ljussituationen i urvalet utanför innerstaden. Att huset bara är fyra våningar högt och "
       "står fritt gör att ingen granne skymmer.",
  light_rating="Utmärkt",
  light_short="Översta våningen, fönster i tre väderstreck, terrass mot kvällssol",
  condition="Arkitektritad etagevåning i två plan med <b>två helkaklade badrum – ett per våning</b>, "
        "båda med golvvärme, det ena med badkar och det andra med dusch och tvättdel "
        "(tvättmaskin och torktumlare från 2024). Kök med kyl och frys i fullhöjd, diskmaskin, "
        "induktionshäll, ugn och fläkt. Platsbyggd garderob längs en hel vägg på övre planet, "
        "walk-in-closet i anslutning till ett av sovrummen. Trappa i trä mellan planen. "
        "Källarförråd på drygt tio kvm med ytterligare cirka sex kvm biyta.",
  risks=[
    ("Tomträttsavtalet skrivs om 2027", "Kritisk", "Föreningen äger inte marken, och "
     "årsredovisningen slår fast att avtalet skrivs om under 2027 – inom ett år från köpet. "
     "Avgälden har redan höjts från 148 950 kr till 198 600 kr, 33 % på ett år, och mäklaren "
     "uppger att föreningens försök till nedsättning inte gav något. Avgälden motsvarar i dag "
     "8,3 % av föreningens samtliga intäkter. En omförhandling som följer markvärdena i "
     "Liljeholmen kan lyfta posten rejält, och den bärs uteslutande av årsavgifterna eftersom "
     "föreningen inte har en enda lokal att fördela den på."),
    ("Räntekänsligheten är urvalets högsta bland de skuldsatta föreningarna", "Hög",
     "7,95 % – så mycket måste årsavgiften höjas för att bibehålla sparandet om skuldräntan "
     "stiger en procentenhet. Skulden är 5 988 kr/kvm och den genomsnittliga skuldräntan bara "
     "3,14 %, vilket betyder att den låga räntan är inlåst i avtal som förfaller. "
     "Räntekänsligheten och tomträtten pekar åt samma håll och kan slå samtidigt."),
    ("Resultatet är negativt fyra år i rad", "Medel", "−54 tkr 2025, −188 tkr 2024, −253 tkr "
     "2023, −301 tkr 2022. Sparandet är samtidigt positivt och stigande (275 kr/kvm mot 71 kr "
     "2022), så bilden är inte akut: underskottet är i huvudsak avskrivningar på ett hus från "
     "1998. Men marginalen till att behöva höja avgiften är tunn när två stora poster – "
     "avgälden och räntan – båda ska omförhandlas."),
    ("Avgiften är urvalets högsta i kronor", "Medel", "7 937 kr/mån, och till det kommer "
     "obligatoriska tillägg för individuell förbrukning av el, värme, vatten och en fast "
     "driftsdel. Årsavgiften inklusive pålägg är 948 kr/kvm och år mot grundavgiftens 753. Den "
     "som jämför månadsavgifter rakt av jämför inte samma sak här."),
    ("Läget är ett av urvalets två i Söderort", "Låg", "Nybodahöjden är varken innerstad "
     "eller etablerad närförort i prisbildningen, och modellen värderar bostaden mot "
     "Årstaberg – en delmarknad med helt annan prisnivå än innerstaden. Den andra "
     "söderortsbostaden, Förmansvägen 21 vid Liljeholmskajen, värderas mot sin egen pool. "
     "Jämförelsen är väl underbyggd "
     "(157 affärer inom fönstret), men den säger ingenting om hur bostaden står sig mot de "
     "innerstadsobjekt ni väger den mot i övrigt."),
  ],
  strengths=[
    "<b>124 kvm – urvalets största bostad</b>, med fem rum och plats för tre till fem sovrum "
    "enligt alternativ planlösning.",
    "Etage i två plan med egen trappa: den enda bostaden i urvalet där sällskapsytor och "
    "sovdel ligger på var sitt våningsplan.",
    "<b>Två helkaklade badrum med golvvärme</b>, ett per plan, plus egen tvättdel med maskiner "
    "från 2024.",
    "Stor terrass i eftermiddags- och kvällssol, direkt från det övre planet.",
    "Fönster i tre väderstreck och översta våningen i ett hus som står högt och fritt.",
    "Hus från 1998: stammar, tak, fasad och ventilation har inte nått sin första stora "
    "underhållscykel, och 2026 års enda planerade åtgärd betalas med sparade medel.",
    "Föreningen har inga lokaler – intäktsbasen är 100 % årsavgifter och alltså helt "
    "okänslig för vakanser.",
    "Gångavstånd till tunnelbana, tvärbana, pendeltåg och buss, och till Årstaskogen.",
  ],
  price_reason="Utgångspriset 9 995 000 kr motsvarar 80 605 kr/kvm boarea – det lägsta i urvalet. "
             "Det ska läsas mot delmarknaden och inte mot de andra objekten: Årstaberg handlas "
             "på en helt annan nivå än innerstaden, och det är den nivån modellen jämför mot. "
             "Det som talar upp är storleken, etageplanen, terrassen, de två badrummen och ett "
             "hus från 1998 utan uppskjutet underhåll. Det som talar ned är tomträtten som "
             "skrivs om 2027, den höga räntekänsligheten och den höga avgiften. Modellen ser "
             "area, våning, hiss och byggår men inte tomträtten – markrisken ligger utanför "
             "intervallet och ska vägas vid sidan av det.",
  renovation="Ingen. Bostaden är i gott skick, huset är från 1998 och de två badrummen och "
             "tvättutrustningen är nyare än så. Den kostnad som kan komma är inte "
             "renoveringen utan avgälden: skulle den nya tomträttsavgiften landa dubbelt så "
             "högt som i dag motsvarar det ungefär 650 kr/mån extra på just denna lägenhets "
             "andel.",
 ),
 dict(
  slug="kungsgatan86", added_on="2026-09-19", active=False, left_list_on="2026-10-08",
  name="Kungsgatan 86",
  district="Östra Kungsholmen, Stockholm",
  heading="4 rok, 97 kvm, våning 2 av 5 – sekelskifte med kakelugn och balkong",
  agent="Widerlöv & Co (Erik Lundkvist)",
  url_booli="https://www.booli.se/bostad/646169",
  url_agency="https://widerlov.se/bostader/kungsgatan-86/",
  asking_price=None, living_area=97, secondary_area=0, rooms="4", fee=5449, running_costs=750,
  floor="2 av 5", lift="Ja", balcony="Ja – i västerläge, enligt annonsen med kvällssol",
  build_year="1888 (energideklarationen anger nybyggnadsår 1888, årsredovisningen \"omkring 1890\")",
  energy="F – primärenergital 187 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 177). Fjärrvärme, radonmätning och OVK utförda, åtgärdsförslag "
         "lämnade. Deklarationen är från 2019-06-27 och giltig till 2029-06-27. "
         "Klassbokstaven är beräknad av oss ur förhållandet mellan primärenergitalet och "
         "kravet.",
  association="Brf Härolden 32", org_number="716422-7121",
  land="<b>TOMTRÄTT</b> – fastigheten Härolden 32 är upplåten med tomträtt till föreningen "
       "sedan 1993, med upplåtelse från 1994-03-01. Ny upplåtelse påbörjas 2054-03-01 och "
       "uppsägningstiden därefter är 40 år. Avgälden var 164 000 kr/år till 2024-02-28; det nya "
       "tioårsavtalet från 2024-03-01 trappar upp den: 253 600 kr år 1, 282 300, 311 100, "
       "339 800 och därefter 368 500 kr/år år 5–10.",
  owns_land=False,
  association_size="19 bostadsrätter och 1 hyreslokal (kontor, 77 kvm, avtal t.o.m. 2026-08-31) "
                   "i ett gathus och ett gårdshus om vardera fyra våningar, byggda omkring 1890. "
                   "Totalytan är 1 210 kvm enligt taxeringsbeskedet, varav 1 130 kvm "
                   "bostadsrättsyta. Lägenhetsfördelningen är tio ettor, tre tvåor, en 2,5:a, "
                   "två treor och tre fyror – <b>bostaden är alltså en av husets tre största</b>. "
                   "Gathusets vind är inredd till bostad (2010) och gårdshuset har en "
                   "förrådsvind. Innergård med grillplats, tvättstuga och barnvagnsrum i "
                   "gathuset; inga garage- eller parkeringsplatser. 29 medlemmar vid utgången av "
                   "2023 och en överlåtelse under året.",
  accounts_year="2023 – den senaste publicerade",
  forening=dict(sparande_kvm=40, skuld_kvm=0, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld", "0 kr – skuldfri sedan 2022, bekräftat i årsredovisningen 2023"),
    ("Räntekänslighet", "0 %"),
    ("Soliditet", "96 % (2022: 97 %)"),
    ("Sparande / kvm totalyta", "40 kr (2022: 168 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "659 kr enligt årsredovisningen 2023; 674 kr beräknat "
                                        "ur dagens månadsavgift"),
    ("Årsavgifternas andel av intäkter", "76 %"),
    ("Årets resultat", "−567 tkr (2022: −81 tkr, 2021: −420 tkr)"),
    ("Energikostnad / kvm totalyta", "262 kr (2022: 237 kr)"),
    ("Tomträttsavgäld", "164 000 kr/år t.o.m. feb 2024, därefter 253 600 stigande till "
                        "368 500 kr/år"),
    ("Stambyte", "1994–95, i samband med en genomgripande renovering"),
  ],
  maintenance_done="<b>Årsredovisningen för 2023 är läst</b>, och den bekräftar annonsens "
                  "uppgift och daterar resten: en genomgripande renovering 1994–95 med "
                  "<b>stambyte, kök- och badrumsrenoveringar, moderniserad elinstallation och "
                  "ombyggd ventilation till mekanisk frånluft</b>. Därefter vindsombyggnad i "
                  "gathuset 2010, utvändig målning av lägenhets- och balkongfönster 2012, två "
                  "automatiska portar 2013, ny hissmekanik och moderniserad hisskorg 2014, byte "
                  "av värmecentral 2016, OVK 2017, ny underhållsplan och radonmätning 2018, "
                  "ombildning och försäljning av den sista hyreslägenheten 2018, balkongbyggen i "
                  "gårdshuset 2019 och energideklaration samma år.",
  maintenance_plan="Föreningen har en aktuell underhållsplan och styrelsen uppger att den "
                 "arbetar efter den; själva planen är inte publicerad, och årsredovisningen "
                 "namnger ingen kommande post. Den tunga kända kostnaden ligger i stället i "
                 "tomträttsavgälden, som enligt avtalet trappas upp varje år till 2029.",
  view="Ej redovisad i annonsen. Bostaden ligger två trappor upp vid Kungsholmstorg och "
         "Rådhuset; balkongen vetter åt väster.",
  light="Annonsen framhåller <b>takhöjd om cirka 3,41 meter</b> i vardagsrum och master bedroom, "
       "stora fönsterpartier och en genomgående planlösning – tillsammans de tre egenskaper "
       "som betyder mest för ljuset i en sekelskiftesvåning. Men våning 2 av 5 i "
       "innerstadskvarter betyder att gatuhusets motstående fasad skymmer en del av himlen, och "
       "annonsen redovisar varken väderstreck för de enskilda rummen eller gårdens djup. "
       "Balkongen ligger i väster med kvällssol. Bedömningen är därför gjord på takhöjd och "
       "planlösning, inte på en redovisad ljussituation, och ska kontrolleras på visning.",
  light_rating="God",
  light_short="Takhöjd 3,41 m och genomgående plan, men bara våning 2 av 5",
  condition="Bevarad sekelskiftesvåning med <b>fungerande kakelugn</b>, pardörrar och stuckaturer. "
        "Tre sovrum, ett rymligt vardagsrum och ett kök. Elen är Plejd-styrd och badrummet har "
        "kombinerad tvättmaskin och torktumlare. Annonsen beskriver inte köket eller badrummets "
        "ålder, och det finns inga rumsvisa uppgifter att gå på.",
  risks=[
    ("Tomträtt – uppfyller inte ert grundkrav", "Kritisk", "<b>Föreningen äger inte "
     "marken.</b> Annonsen och Boolis föreningssida säger ingenting om den, men "
     "årsredovisningen för 2023, ur mäklarens dokumentvalv, gör det: fastigheten "
     "Härolden 32 är <b>upplåten med tomträtt sedan 1993</b>. Avgälden var 164 000 kr/år fram "
     "till februari 2024. Det nya tioårsavtalet trappar upp den till 253 600 kr år ett och "
     "368 500 kr från år fem – <b>en höjning på 125 % i en förening vars hela "
     "nettoomsättning är 961 tkr</b>. Höjningen är redan beslutad och avtalad; den är inte en "
     "risk utan ett faktum som ännu inte slagit igenom i avgiften."),
    ("Den skuldfria balansräkningen är verifierad – men den är från 2023", "Hög", "Annonsens "
     "påstående stämmer: föreningen är skuldfri sedan 2022, soliditeten är 96 % och "
     "räntekänsligheten noll. Men <b>den senaste publicerade årsredovisningen avser 2023</b>, "
     "alltså två år gammal, och redan den visade ett resultat på −567 tkr och ett sparande som "
     "fallit från 168 till 40 kr/kvm. Sedan dess har avgälden stigit med 90 tkr om året utan "
     "att vi vet vad som hänt med avgiften. Begär årsredovisningen för 2025."),
    ("Energiklass F", "Medel", "187 kWh/kvm och år mot ett nybyggnadskrav på 85 – urvalets "
     "näst sämsta efter Östgötagatan 19. Energikostnaden är 262 kr/kvm totalyta, urvalets "
     "högsta. Deklarationen är från 2019, giltig till 2029, och har lämnat åtgärdsförslag."),
    ("Stammarna är från 1994–95 i ett hus från 1888", "Medel", "Nu bekräftat av "
     "årsredovisningen, inte bara av säljtexten: stambyte, elmodernisering och ny ventilation "
     "gjordes i den genomgripande renoveringen 1994–95. Trettio år är ungefär mitt i en normal "
     "livslängd, så posten är varken avklarad eller nära förestående. Föreningen har en "
     "underhållsplan men den är inte publicerad."),
    ("Nitton lägenheter, varav tio ettor", "Låg", "Föreningen är liten, och tio av nitton "
     "lägenheter är ettor. Det gör medlemskretsen rörligare och betalningsförmågan i snitt "
     "lägre än i ett hus med stora lägenheter, vilket spelar roll den dag avgälden ska bäras "
     "eller ett större underhåll finansieras."),
  ],
  strengths=[
    "<b>97 kvm med fyra rum och tre sovrum</b> utan att något behöver byggas om.",
    "Takhöjd om cirka 3,41 meter i vardagsrum och master bedroom – den högsta redovisade "
    "takhöjden i urvalet.",
    "Fungerande kakelugn, pardörrar och stuckaturer bevarade.",
    "Balkong i västerläge med kvällssol, och hiss trots att huset är från 1880-talet.",
    "Låg avgift för ytan: 5 449 kr/mån för 97 kvm är 674 kr/kvm och år.",
    "<b>Föreningen är skuldfri</b> – bekräftat i årsredovisningen 2023, med 96 % soliditet och "
    "noll räntekänslighet. Det är urvalets starkaste balansräkning, och den har full "
    "lånekapacitet kvar att möta avgäldshöjningen med.",
  ],
  price_reason="Inget utgångspris är publicerat; annonsen ligger som kommande försäljning och "
             "hänvisar till mäklaren. Bedömningen görs därför helt ur slutpriser i Östra "
             "Kungsholmen, en tät delmarknad kring Pipersgatan, Scheelegatan och Kungsholms "
             "Kyrkoplan. Det som talar upp är ytan, de tre sovrummen, takhöjden, balkongen, "
             "hissen och en skuldfri förening. Det som talar ned är våning 2 av 5, energiklass "
             "F och framför allt <b>tomträtten</b>: avgälden är avtalad att stiga från 164 000 "
             "till 368 500 kr om året till 2029, i en förening som omsätter 961 tkr. Modellen "
             "ser varken markupplåtelsen eller energiklassen – båda hör hemma vid sidan av "
             "intervallet, och tomträtten är dessutom skälet till att bostaden inte rangordnas "
             "bland dem ni kan buda på.",
  renovation="Går inte att bedöma. Annonsen redovisar varken köksålder eller badrumsålder och "
             "har inga rumsvisa uppgifter. Att bostaden beskrivs som karaktärsfull och "
             "samtidigt bekväm antyder att den är beboelig som den är, men det är en tolkning "
             "av säljtext och ingen besiktning.",
 ),
 dict(
  slug="bravallagatan9b", added_on="2026-09-19", active=False, left_list_on="2026-09-28",
  name="Bråvallagatan 9B",
  district="Birkastan (Rörstrand), Stockholm",
  heading="2 rok, 63 kvm, våning 5 av 6 – kakelugn, balkong och fiskbensparkett",
  agent="Bergets Ro Fastighetsförmedling (Ronni Mleczkovicz)",
  url_booli="https://www.booli.se/annons/6273305",
  url_agency="https://www.bergetsro.se/houses/bravallagatan-9b-2/",
  asking_price=8995000, living_area=63, secondary_area=0, rooms="2", fee=3399, running_costs=641,
  floor="5 av 6", lift="Ja", balcony="Ja – obligatoriskt tillägg 50 kr/mån",
  build_year="1927",
  energy="E – primärenergital 127 kWh/kvm/år, energiprestanda 120. Deklaration 2020-03-31, "
         "fastigheten Stengodset 3.",
  association="Brf Majolica", org_number="769605-5164",
  land="Äganderätt", owns_land=True,
  association_size="53 bostadsrätter om totalt 2 456 kvm och 1 bostadsrättslokal om 144 kvm; "
                   "byggnadernas totalyta 2 600 kvm. Fastigheten Stengodset 3, Bråvallagatan "
                   "9A–9B. 77 medlemmar vid årsskiftet, 13 överlåtelser under 2025.",
  accounts_year="2025",
  forening=dict(sparande_kvm=148, skuld_kvm=2232, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "2 232 kr"),
    ("Soliditet", "88 %"),
    ("Sparande / kvm totalyta", "148 kr"),
    ("Räntekänslighet", "2,99 %"),
    ("Årsavgift / kvm bostadsrättsyta", "745 kr"),
    ("Genomsnittlig skuldränta", "4,11 %"),
    ("Yttre fond", "3,4 Mkr"),
    ("Årsavgifternas andel av intäkter", "95,5 %"),
  ],
  maintenance_done="<b>El- och rörstambyte 1996.</b> Därefter: fönsterrenovering 2003, nya "
                  "balkonger 2006, fjärrvärmecentral 2007, målning yttertak 2009 och 2013, "
                  "kungsbalkonger 2010–2011, trapphus 2012 och 2016, stamspolning 2013, 2019 "
                  "och 2023, fastighetsnät med fiber 2015, grindar i portalen och "
                  "fönsterrenovering med energiglas 2017, OVK och dränering av grundens baksida "
                  "2019, komplettering av yttertak och såpatvätt av marmorgolv 2020, ledlampor "
                  "2022 och 2024, byte av hisslinor i båda hissarna 2024, rörelsesensorer i "
                  "trapphusen 2025.",
  maintenance_plan="Underhållsplan upprättad 2017, sträcker sig till 2045, uppdaterad 2025. "
                 "Planerat 2025–2026: OVK. Planerat 2026: ny entreport, högtryckstvätt av tak, "
                 "renovering av vädringsbalkongernas ytskick, uppfräschning av hissarna och "
                 "sophuset – enbart poster i löpande storlek. Styrelsen uppger i mejl "
                 "2026-09-09 att inga avgiftsändringar är planerade.",
  view="Högt upp i huset, femte våningen av sex, på en lugn gata i Rörstrand mellan "
         "Sankt Eriksplan och Karlbergsvägen. Annonsen redovisar inte utsikten i ord men "
         "framhåller ljusinsläpp från två håll.",
  light="<b>Ljusinsläpp från två håll</b> på femte våningen av sex – bostaden ligger högt nog att"
        " motstående fasad inte skymmer, och hörnläget ger fönster åt mer än ett väderstreck. Men"
        " det fönstren ser är gatan och grannhusens fasader, inte ett öppet landskap, och "
        "annonsen anger inte vilka väderstreck – skillnaden mellan söder/väster och norr/öster är"
        " stor. Balkongen finns men dess läge är inte redovisat. Kontrollera på visning.",
  light_rating="God",
  light_short="Våning 5 av 6, fönster åt två håll, balkong",
  condition="Genomgående <b>fiskbensparkett</b> och en fungerande kakelugn i en tvåa från 1927. "
        "Annonsens bilder visar en genomförd renovering av hög standard som säljtexten inte "
        "sätter årtal på: nytt kök med vitt kakel, träbänkskiva och inbyggd ugn, platsbyggd "
        "bokvägg i vardagsrummet, ett grönkaklat duschrum och ett badrum i salviegrönt med "
        "dubbla bågnischer. Balkongen är möblerad med utsikt över Vasastans tak. Arean är "
        "bekräftad genom mätbevis, vilket inte är självklart – flera objekt i urvalet vilar "
        "på förvaltarens uppgift.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 23 september 2026 till "
     "9 700 000 kr, 7,8 % över utgångspriset på 8 995 000 kr – 154 000 kr/kvm. Bostaden går "
     "inte att buda på och står nedtonad på sin plats i rangordningen. Slutpriset är nu en datapunkt i Birkastan och en av de "
     "observationer modellen prövas emot. Riskerna nedan står kvar som de skrevs – de gällde "
     "bostaden och gäller den fortfarande, men de är nu köparens och inte era."),
    ("Priset per kvadratmeter är urvalets tredje högsta", "Hög", "8 995 000 kr för 63 kvm är "
     "142 778 kr/kvm. Det är mer än Östgötagatan 19 (128 125) och Heleneborgsgatan 38 "
     "(120 000) och nära Riddargatan 54 på Nedre Östermalm, som är urvalets dyraste "
     "delmarknad. Birkastan är det inte. Utgångspriset förutsätter alltså att kakelugnen, "
     "fiskbensparketten och läget högt i huset bär en premie som slutpriserna i kvarteret "
     "ska få visa om den finns."),
    ("Två rum på 63 kvm", "Medel", "Bostaden har generös yta per rum men bara två rum. För "
     "den som behöver ett arbetsrum eller ett gästrum finns ingen redovisad möjlighet att "
     "dela av, och annonsen visar ingen alternativ planlösning."),
    ("Stammarna är från 1996 och spolas vart fjärde år", "Låg", "Ett el- och rörstambyte 1996 "
     "är gjort men trettio år gammalt. Att föreningen spolat stammarna 2013, 2019 och 2023 är "
     "normalt underhåll och inte ett varningstecken, men posten kommer tillbaka någon gång "
     "inom innehavstiden. Med soliditet 88 % och en skuld på 2 232 kr/kvm har föreningen gott "
     "om utrymme att låna till den."),
    ("Resultatet är negativt", "Låg", "−261 tkr 2025, och negativt även 2022–2024. Justerat "
     "för avskrivningar om 603 tkr var kassaflödet däremot +342 tkr, och föreningen "
     "extraamorterade 1,5 Mkr under året – en skuldminskning på 19 %. Underskottet är "
     "redovisningsteknik, inte likviditetsbrist."),
  ],
  strengths=[
    "<b>Soliditet 88 % och en skuld på bara 2 232 kr/kvm</b> – bland de starkaste "
    "balansräkningarna i urvalet, och skulden minskade 19 % under 2025 genom extraamortering.",
    "Räntekänslighet 2,99 %: en procentenhet högre skuldränta kräver en avgiftshöjning på tre "
    "procent för att sparandet ska bibehållas.",
    "El- och rörstambyte utfört 1996 – den tunga posten är gjord, till skillnad från flera "
    "andra sekelskifteshus i urvalet.",
    "Låg avgift: 3 399 kr/mån, 745 kr/kvm och år.",
    "Fungerande kakelugn, genomgående fiskbensparkett och balkong.",
    "Femte våningen av sex med hiss, och ljus från två håll.",
    "<b>Arean är bekräftad genom mätbevis</b> och inte bara enligt förvaltarens uppgift.",
    "Kök och två våtrum är utbytta och håller hög standard – ingenting behöver göras.",
    "Fönsterrenovering med energiglas 2017 och nya hisslinor 2024 – underhållet är löpande "
    "och dokumenterat år för år.",
  ],
  price_reason="<b>Bostaden såldes den 23 september 2026 för 9 700 000 kr, 7,8 % över "
             "utgångspriset</b> – 154 000 kr/kvm, och går inte att buda på. "
             "Modellens bedömning redovisas i avsnittet om sålda objekt och är räknad utan "
             "bostadens egen affär i poolen; resonemanget nedan bortser från utfallet. "
             "Utgångspriset 8 995 000 kr motsvarar 142 778 kr/kvm boarea, urvalets tredje "
             "högsta kvadratmeterpris, och det ska läsas mot Birkastan och inte mot Östermalm. "
             "Det som talar upp är föreningen – soliditet 88 %, skuld 2 232 kr/kvm, "
             "räntekänslighet 2,99 % och ett stambyte som redan är gjort – tillsammans med "
             "läget högt i huset, kakelugnen och den mätbevisade arean. Det som talar ned är "
             "att det bara är två rum och att kvadratmeterpriset förutsätter en premie som "
             "kvarterets egna slutpriser får avgöra om den finns.",
  renovation="Ingen. Kök och våtrum är utbytta och håller genomgående hög standard på "
             "bilderna, och ytskikten är nya. Annonsen sätter inget årtal på arbetet, så be om "
             "det – och om våtrumsintyg – före budgivning; ett kvitto på fackmässigt utfört "
             "badrum är värt att se när priset per kvadratmeter ligger där det gör. Det finns "
             "ingen uppenbar uppsida att renovera fram här: det är redan gjort, och det är "
             "inbakat i utgångspriset.",
 ),
 dict(
  slug="skanegatan95", added_on="2026-09-19", active=False, left_list_on="2026-10-08",
  name="Skånegatan 95",
  district="SoFo (Södermalm), Stockholm",
  heading="3 rok, 82 kvm, våning 5 av 5 – totalrenoverad, garage i huset",
  agent="Törnblom – Farouq Fastighetsmäkleri (T|F Agency)",
  url_booli="https://www.booli.se/annons/6274142",
  url_agency="https://tfagency.com/bostader/obj18933_2131536913/",
  # Annonsen rattades 2026-09-22: 83,5 -> 82 kvm och 5 300 -> 5 243 kr i avgift.
  asking_price=None, living_area=82, secondary_area=0, rooms="3", fee=5243, running_costs=None,
  floor="5 av 5", lift="Ja",
  balcony="Ja – i söderläge, med infravärme, elstyrd markis och tillstånd för elgrill",
  build_year="1968",
  energy="E – primärenergital 148 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme. "
         "Radonmätning och OVK är utförda och åtgärdsförslag har lämnats. Deklarationen "
         "är giltig till 2029-05-13.",
  association="Brf Keders", org_number="702002-7640",
  land="Äganderätt – föreningen äger fastigheten Stockholm Keders 20, förvärvad 1967. "
       "Bekräftat i årsredovisningen för 2025, som mäklaren publicerade 2026-09-22.",
  owns_land=True,
  association_size="47 bostadsrätter om 3 754 kvm, 2 kontorslokaler samt garage med 51 "
                   "platser och bilvårdsavdelning; lokalytan är 2 326 kvm och byggnadernas "
                   "totalyta 6 080 kvm, fördelade på två bostadshus vid Bondegatan 60–62 "
                   "och Skånegatan 93–95. Hobbyrum och övernattningsrum finns. Ekonomisk "
                   "förvaltare är Nabo. En extra stämma den 9 september 2025 antog nya "
                   "stadgar och nya andelstal.",
  accounts_year="2025",
  # Bokslutet for 2025 lades upp av maklaren 2026-09-22 och ersatte annonsens
  # obekraftade 2 462 kr/kvm totalyta. Talet stamde -- 14 655 697 kr pa 6 080 kvm
  # totalyta ar 2 410 kr -- men namnaren ar nu foreningens egen bostadsrattsyta,
  # vilket ar det matt ovriga objekt raknas pa.
  forening=dict(skuld_kvm=3904, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "3 904 kr"),
    ("Räntebärande skuld / kvm totalyta", "2 410 kr"),
    ("Räntebärande skuld totalt", "14,66 Mkr (fyra SBAB-lån, 2,67–4,18 %)"),
    ("Skuld om fem år (föreningens egen prognos)", "13,16 Mkr"),
    ("Årsavgift / kvm bostadsrättsyta", "767 kr (beräknad ur månadsavgiften)"),
    ("Energiprestanda", "148 kWh/kvm/år, klass E"),
  ],
  maintenance_done="<b>Komplett stambyte med badrumsrenovering 2007–2008</b>, efter att "
                  "spill- och dagvattenledningarna i källarplanet renoverats 2006. Därefter: "
                  "nytt ventilationssystem med värmeåtervinning 2010, ny värmecentral och "
                  "totalrenoverade hissar 2013–2014, passersystem 2015, bredband 1000 Mbit/s "
                  "2018–2019, laddstationer för elbil och ny belysning i gemensamma utrymmen "
                  "2020, dagvattenpumpar och brandlarm 2021, slipning och oljning av "
                  "entrépartier 2023.",
  maintenance_plan="Underhållsplanen upprättades 2021, sträcker sig till 2070 och "
                 "uppdaterades 2025. De närmaste posterna är daterade: källargolv och "
                 "pelare 2026, källarplan 2 och ny vikport till garaget 2027, <b>rivning av "
                 "innergårdens bjälklag med nytt tätskikt och ny markbeläggning 2028</b>, "
                 "byte av balkongernas fönsterpartier, trapphusmålning och dörröppnare 2029, "
                 "målning av takplåten och byte av ventilationsstyrning 2030.",
  view="<b>Panoramautsikt från översta våningen</b> över Sofia kyrka, de äldre husen i Vita "
         "Bergen, Avicii Arena, Hammarby Sjöstad och vidare mot Nytorget. Det är den mest "
         "utförligt beskrivna utsikten i urvalet, och den är rimlig: "
         "bostaden ligger högst upp i ett hus från 1968 vid Vitabergsparkens kant, där "
         "omgivande bebyggelse är lägre.",
  light="Översta våningen, femte av fem, med <b>balkong i söderläge</b> och panoramautsikt. "
       "Ingenting skymmer. De två sovrummen vetter mot en lugn innergård, vilket ger tyst "
       "sovrumssida men svagare ljus där än i de rum som delar utsikten. Kombinationen högst "
       "upp, söderbalkong och fri sikt är en av urvalets bästa ljussituationer.",
  light_rating="Utmärkt",
  light_short="Högst upp, söderbalkong, fri panoramautsikt över Vita Bergen",
  condition="<b>Totalrenoverad 2021.</b> Kök från Ballingslöv med granitbänkskiva, vinkyl, ugn och "
        "kombinerad ugn med mikro, vitvaror från NEFF och Siemens. Badrum från Ballingslöv med "
        "elburen golvvärme; tvättmaskin och torktumlare från 2022. Golv i ektiljor i långa och "
        "breda plankor, platsbyggda garderober och bokhylla, walk-in-closet med automatisk "
        "belysning, Plejd-styrd belysning och ett stort vindsförråd. Balkongen har infravärme "
        "och elstyrd markis.",
  risks=[
    ("Innergårdens bjälklag rivs 2028", "Medel", "Underhållsplanen daterar posten: rivning av "
     "innergårdens bjälklag med nytt tätskikt och ny markbeläggning 2028, följt av byte av "
     "balkongernas fönsterpartier 2029 och målning av takplåten 2030. Ett bjälklagsbyte över "
     "ett garage är den dyraste posten i planen, och den ligger fyra år bort i en förening "
     "vars lån enligt egen prognos bara sjunker från 14,66 till 13,16 Mkr på fem år. "
     "<b>Begär underhållsplanens kostnadsbedömning för 2028.</b> Att posten är daterad och "
     "planerad är samtidigt det som skiljer den från en gissning – föreningen vet vad som "
     "kommer."),
    ("Energiklass E", "Medel", "148 kWh/kvm och år mot ett nybyggnadskrav på 85. Radonmätning "
     "och OVK är utförda och åtgärdsförslag har lämnats; vilka de är framgår inte av "
     "sammanfattningen. Ventilationen med värmeåtervinning är från 2010 och byts enligt "
     "planen 2030."),
    ("Garaget kostar 1 600 kr/mån och är inte en tillgång ni kan välja bort", "Låg", "Garaget "
     "framhålls som ett mervärde och är det för den bilburne. Men det är en hyra och inte en "
     "del av bostadsrätten, och för den som inte har bil är det en kostnadspost som inte "
     "gäller. Det påverkar inte värdet av bostaden men bör inte räknas in i det."),
    ("Lokalerna är nästan lika stora som bostäderna", "Låg", "2 326 kvm lokalyta mot "
     "3 754 kvm bostadsrättsyta, varav garaget med 51 platser är den stora posten. Det ger "
     "intäkter vid sidan av årsavgifterna, men det binder också föreningen vid en "
     "garageanläggning som återkommer i underhållsplanen tre år av fem."),
  ],
  strengths=[
    "<b>Totalrenoverad 2021</b> med kök och badrum från Ballingslöv, ekgolv och nyare vitvaror "
    "– ingenting behöver göras.",
    "<b>Stambytet är gjort 2007–2008</b>, komplett och tillsammans med badrumsrenovering. Den "
    "tunga posten i ett hus från 1968 ligger bakom föreningen och inte framför den – och den "
    "hotar därmed inte badrummet från 2021.",
    "Måttligt belånad förening: 3 904 kr/kvm bostadsrättsyta, fyra SBAB-lån och en amortering "
    "som enligt föreningens egen prognos tar skulden till 13,16 Mkr på fem år.",
    "Högst upp i huset med panoramautsikt över Sofia kyrka, Vita Bergen och Hammarby Sjöstad.",
    "<b>Balkong i söderläge</b> med infravärme och elstyrd markis, och elgrill tillåten.",
    "Garage i huset för 1 600 kr/mån, nått direkt med hissen, med tvätt- och däckservice.",
    "Två sovrum mot lugn innergård – tyst sovrumssida.",
    "Läget mitt i SoFo med Nytorget och Vitabergsparken runt hörnet.",
    "Stort vindsförråd utöver lägenhetsytan.",
  ],
  price_reason="Inget utgångspris är publicerat – annonsen ligger som 'Soon to be'. Bedömningen "
             "görs därför helt ur slutpriser i SoFo, en tät delmarknad kring Ringvägen, "
             "Kocksgatan, Bondegatan och Södermannagatan med 205 affärer inom tidsfönstret. "
             "Det som talar upp är att bostaden är totalrenoverad 2021, ligger högst upp med "
             "söderbalkong och fri utsikt, har garage i huset – och att föreningen sedan "
             "2026-09-22 är läst och inte gissad: stambytet är gjort 2007–2008, marken är "
             "föreningens, skulden är 3 904 kr/kvm och underhållsplanen sträcker sig till "
             "2070. Det som talar ned är energiklass E och innergårdens bjälklag, som enligt "
             "planen rivs och läggs om 2028.",
  renovation="Ingen i bostaden; den är totalrenoverad 2021 och standarden är genomgående hög. "
             "Frågan om stammarna i ett hus från 1968 var bytta besvaras av föreningens "
             "bokslut: <b>komplett stambyte med "
             "badrumsrenovering 2007–2008</b>. Det tar bort den enda post som kunde ha rivit "
             "upp badrummet från 2021. Kvar utifrån står underhållsplanens egna poster, med "
             "innergårdens bjälklag 2028 som den tyngsta; begär dess kostnadsbedömning.",
 ),
 dict(
  slug="amarantergrand1", added_on="2026-09-19", active=False, left_list_on="2026-10-11",
  name="Amarantergränd 1",
  district="Östra Kungsholmen (Rådhuset), Stockholm",
  heading="3,5 rok, 77 kvm, våning 4 av 4 – vid Piperska muren, utan balkong",
  agent="Länsförsäkringar Fastighetsförmedling Kungsholmen (Joel Cogne)",
  url_booli="https://www.booli.se/annons/6272583",
  url_agency="https://www.lansfast.se/till-salu/bostadsratt/stockholms/stockholm/stockholm/amarantergrand-1/obj5px7kdk2jfqtkl54be/",
  asking_price=None, living_area=77, secondary_area=0, rooms="3,5", fee=4988, running_costs=None,
  floor="4 av 4", lift="Ja",
  balcony="Nej – och stämmans balkongbeslut undantar uttryckligen den översta våningen",
  build_year="1926–1927",
  energy="F – primärenergital 156 kWh/kvm/år mot nybyggnadskravet 84 (specifik "
         "energianvändning 152). Deklaration 2020-02-21, giltig till 2030-02-21.",
  association="Brf Päronet 3", org_number="716416-4001",
  land="Äganderätt – föreningen köpte fastigheten 1977 och äger marken.", owns_land=True,
  association_size="28 bostadsrättslägenheter och 4 hyreslokaler i en fastighet vid Piperska "
                   "muren och Rådhuset, färdigställd 1927. 45 medlemmar; fem överlåtelser "
                   "under 2025 mot tre året innan.",
  accounts_year="2025",
  forening=dict(sparande_kvm=198, skuld_kvm=5504, namnare="bostadsrattsyta", kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 504 kr"),
    ("Räntebärande skuld / kvm totalyta", "4 821 kr"),
    ("Sparande / kvm totalyta", "198 kr"),
    ("Räntekänslighet", "9 %"),
    ("Årsavgift / kvm bostadsrättsyta", "597 kr"),
    ("Årsavgifternas andel av intäkter", "57 %"),
    ("Eget kapital", "5,3 Mkr (varav uppskrivningsfond 8,8 Mkr; ansamlad förlust −5,6 Mkr)"),
    ("Årets resultat", "+259 tkr"),
  ],
  maintenance_done="Stammarna byttes successivt 1991–1998, och de delar av avloppssystemet som "
                  "då lämnades byttes 2015 efter källaröversvämningar. Fjärrvärmecentral och "
                  "elcentral 2017, målning av plåttak 2018, samtliga äldre vatteninstallationer "
                  "i källarplanet 2019, radonsanering 2020, <b>fasad- och fönsterrenovering "
                  "2021</b>, innergården 2022, översvämningsskydd med pumpstation och "
                  "backventil 2024. Under 2025: <b>nya hissar för cirka 1,5 Mkr</b>, "
                  "relining av tre stammar för cirka 1,9 Mkr, sotning av eldstäder, "
                  "ljuddämpning kring restaurangens fläkt och sanering mot skadedjur.",
  maintenance_plan="Föreningen har en underhållsplan. Den dominerande posten är "
                 "stamrenoveringen: <b>10–12 stammar återstår till en beräknad total "
                 "investering om 6–7 Mkr</b>, i en takt om cirka tre per år. Under 2025 togs "
                 "nya lån om 2,7 Mkr för hissbytet och stamrenoveringens första etapp. "
                 "Stämman beslutade 13 november att tillåta balkongbyggnation mot gården i de "
                 "19 lägenheter som har fönster åt gården, bekostad av de medlemmar som väljer "
                 "att bygga – <b>men beslutet undantar uttryckligen den översta våningen</b>.",
  view="Fjärde och översta våningen i ett hus från 1927 vid Piperska muren. <b>Annonsens "
         "enda publicerade bild är utsikten</b>: Piperska murens barockträdgård sedd ovanifrån, "
         "med klippta buxbomsparterrer, stora lövträd och fontäner. Att mäklaren valt den som "
         "objektets enda bild talar för att det är vad fönstren vetter mot, men annonsen säger "
         "det inte i ord och det finns ingen interiörbild att kontrollera mot. Bostaden har "
         "varken balkong eller uteplats att se utsikten ifrån.",
  light="Översta våningen av fyra, vilket betyder att ingenting skymmer ovanifrån och att "
       "takfönster förekommer i huset – stämmoprotokollet nämner att de översta lägenheterna "
       "har fönster på taket. Utblicken över Piperska murens trädgård är öppen och grön, och "
       "en trädgård på andra sidan gatan betyder också att ingen motstående fasad står nära. "
       "Annonsen redovisar däremot varken väderstreck eller rumsvis ljussituation och har inte "
       "en enda interiörbild, så bedömningen vilar på våningsplanet och den enda utomhusbilden. "
       "<b>Bostaden saknar balkong</b>, och till skillnad från de nitton lägenheterna mot "
       "gården kan den inte få en: stämmans beslut undantar den översta våningen. Det som i "
       "andra objekt är en öppen möjlighet är här stängd.",
  light_rating="God",
  light_short="Översta våningen av fyra, utblick över Piperska murens trädgård – men ingen balkong",
  condition="Annonsen beskriver inte bostadens skick rumsvis och redovisar varken köks- eller "
        "badrumsålder. Arean 77 kvm är bekräftad genom mätbevis. Andelen i föreningen är "
        "3,6788 %. I avgiften ingår värme, vatten samt bredband 1000/1000 Mbit/s och TV via "
        "Telia.",
  risks=[
    ("Avgiften har höjts 15 % + 15 % på ett halvår", "Kritisk", "Årsavgiften höjdes 15 % från "
     "1 juli 2025 och ytterligare 15 procent från årsskiftet 2025/26 – sammantaget omkring "
     "32 % på sex månader. Dagens 4 988 kr/mån är alltså resultatet av höjningarna och inte "
     "utgångsläget inför dem. Styrelsen anger själv att skälet är ökade kostnader och "
     "nödvändiga investeringar, och att syftet är att begränsa framtida upplåning. Det är en "
     "ärlig hållning, men det säger också att avgiftsvägen redan är använd."),
    ("10–12 stammar återstår för 6–7 Mkr", "Kritisk", "Föreningen renoverade tre stammar 2025 "
     "för 1,9 Mkr och konstaterar att arbetet visade behov av fortsatta åtgärder. Kvar står "
     "10–12 stammar till en beräknad total investering om 6–7 Mkr, i takt om ungefär tre per "
     "år – alltså tre till fyra år till. Fördelat på 28 lägenheter är det i storleksordningen "
     "230 000 kr per lägenhet, och det ska bäras av avgifter och lån i en förening som redan "
     "höjt 32 %."),
    ("Räntekänslighet 9 % – urvalets högsta", "Hög", "En procentenhets högre skuldränta kräver "
     "en avgiftshöjning på nio procent för att kassaflödet ska bibehållas. Skulden är 5 504 "
     "kr/kvm bostadsrättsyta och steg från 4 286 kr under 2025 när de nya lånen om 2,7 Mkr "
     "togs upp. Skuldsättningen går alltså uppåt samtidigt som stamprogrammet ska "
     "finansieras."),
    ("43 procent av intäkterna kommer från fyra lokaler", "Hög", "Årsavgifterna täcker bara "
     "57 % av föreningens rörelseintäkter; resten är hyror från de fyra lokalerna, varav en "
     "restaurang. Det förklarar varför årsavgiften per kvm (597 kr) är låg trots den svaga "
     "balansräkningen. Faller lokalhyrorna bort måste de ersättas av avgifter, och på den här "
     "intäktsfördelningen motsvarar en halvering av lokalintäkterna teoretiskt en "
     "avgiftshöjning på omkring 38 %. Restaurangen har dessutom redan orsakat kostnader: "
     "fettavskiljare, ljuddämpning av fläkten och källaröversvämningar."),
    ("Ingen balkong – och möjligheten är uttryckligen stängd", "Medel", "Bostaden saknar "
     "balkong. Stämman beslutade i november att möjliggöra balkonger mot gården, men beslutet "
     "gäller de 19 lägenheter som har fönster mot gården och undantar uttryckligen våningarna "
     "högst upp. Bostaden ligger på våning 4 av 4. Till skillnad från övriga objekt utan "
     "balkong finns här alltså ingen framtida uppsida att hoppas på."),
    ("Energiklass F", "Medel", "156 kWh/kvm och år mot ett nybyggnadskrav på 84. Fasad och fönster renoverades visserligen "
     "2021, men deklarationen från 2020 är den senaste och fångar inte det."),
    ("Det egna kapitalet bärs av en uppskrivning", "Medel", "Eget kapital är 5,3 Mkr, men det "
     "innehåller en uppskrivningsfond på 8,8 Mkr – varav 3,0 Mkr skrevs upp under 2025 som "
     "markvärde – mot en ansamlad förlust på 5,6 Mkr. En uppskrivning är ett "
     "bokföringsbeslut och inte pengar; den förbättrar soliditeten på papperet utan att göra "
     "föreningen en krona starkare."),
  ],
  strengths=[
    "<b>3,5 rum på 77 kvm</b> med mätbevisad area, i ett sekelskifteshus vid Piperska muren – "
    "ett av Kungsholmens lugnaste och mest efterfrågade lägen.",
    "Översta våningen av fyra, med hiss.",
    "Föreningen äger marken och har gjort det sedan 1977.",
    "<b>Fasad- och fönsterrenovering är avklarad 2021</b>, liksom fjärrvärmecentral 2017, "
    "vatteninstallationer 2019 och innergården 2022 – huskroppen är omhändertagen.",
    "Nya hissar 2025 för 1,5 Mkr: den posten återkommer inte på decennier.",
    "Översvämningsskydd med pumpstation och backventil installerat 2024, efter att källaren "
    "tidigare tagit skada.",
    "Bredband 1000/1000 Mbit/s och TV ingår i avgiften, utan kostnadsökning.",
    "Låg årsavgift per kvm (597 kr) – men den vilar på lokalhyrorna, se riskerna.",
  ],
  price_reason="Inget utgångspris är publicerat – objektet ligger som kommande försäljning med "
             "visning 20 september. Bedömningen görs helt ur slutpriser i Östra Kungsholmen. "
             "Det som talar upp är läget vid Piperska muren, 3,5 rum på mätbevisade 77 kvm, "
             "översta våningen och ett hus vars fasad, fönster, hissar och "
             "vatteninstallationer är omhändertagna. Det som talar ned är föreningen: "
             "räntekänslighet 9 %, stigande skuld, 6–7 Mkr stamrenovering kvar, 43 % av "
             "intäkterna från lokaler och två avgiftshöjningar om 15 % redan tagna. Modellen "
             "ser läge, yta, våning och hiss – den ser varken avsaknaden av balkong eller "
             "föreningens läge, och båda hör hemma vid sidan av intervallet.",
  renovation="Bostadens eget skick är inte redovisat, så renoveringsbehovet går inte att "
             "prissätta. Den kostnad som däremot är känd ligger i föreningen: 6–7 Mkr "
             "återstående stamrenovering fördelat på 28 lägenheter är i storleksordningen "
             "230 000 kr per lägenhet, och den betalas via avgift eller lån oavsett vad ni "
             "gör med bostaden. Räkna med den, och räkna inte med en balkong.",
 ),

 # -- tillkomna med listlasningen 20 september 2026
 dict(
  slug="norrastationsgatan62b", added_on="2026-09-20",
  name="Norra Stationsgatan 62B",
  district="Hagastaden (Vasastan), Stockholm",
  heading="4 rok, 83,5 kvm, våning 6 av 8 – nyproduktion 2022 i Hagastaden",
  agent="Bronze Fastighetsförmedling (Marianna Maatouk)",
  url_booli="https://www.booli.se/bostad/4388859",
  url_agency="https://bronzefast.se/bostader/lagenhet-norra-stationsgatan-62b-stockholm-2/",
  asking_price=None, living_area=83.5, secondary_area=0, rooms="4", fee=5179, running_costs=375,
  floor="6 av 8", lift="Ja",
  balcony="Ja – mot innergård, enligt annonsen med fint solläge",
  build_year="2022 (värdeåret är 2023)",
  energy="C – energideklaration genomförd 2022-11-08. Vare sig annonsen eller Booli anger "
         "primärenergitalet, så klassbokstaven är det enda som går att kontrollera.",
  association="Brf Haga Venue", org_number="769639-2096",
  land="Äganderätt – föreningen äger fastigheten Proteinet 4, förvärvad 2021.", owns_land=True,
  association_size="115 bostadsrätter om 7 725 kvm och 3 lokaler om 323 kvm, plus ett garage om "
                   "1 016 kvm med 47 platser varav 15 med elbilsladdning. Totalytan är "
                   "9 064 kvm. 188 medlemmar vid årets slut och <b>20 överlåtelser under "
                   "2025</b> i ett hus med 115 lägenheter. Husen är projekterade och uppförda "
                   "enligt miljökonceptet Svanen.",
  accounts_year="2025",
  forening=dict(sparande_kvm=118, skuld_kvm=16946, namnare="bostadsrattsyta", andel_skuld_kr=1420000, kalla="arsredovisning",
                anm="andelen ur arsredovisningens egen uppgift om bostadens del av skulden"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "16 946 kr (2024: 17 063 kr)"),
    ("Räntebärande skuld totalt", "130,9 Mkr (2024: 131,8 Mkr)"),
    ("Bostadens andel av föreningens skuld", "cirka 1,42 Mkr"),
    ("Soliditet", "84 %"),
    ("Sparande / kvm totalyta", "118 kr (2024: 218 kr)"),
    ("Räntekänslighet", "19,5 %"),
    ("Genomsnittlig skuldränta", "3,26 % (2024: 3,06 %)"),
    ("Årsavgift / kvm bostadsrättsyta", "867 kr"),
    ("Årsavgifternas andel av intäkter", "72 %"),
    ("Årets resultat", "−5,64 Mkr (2024: +474 tkr)"),
    ("Kassa och kortfristig placering", "2,25 Mkr (2024: 7,15 Mkr)"),
  ],
  maintenance_done="Huset är färdigställt 2022 och inflyttat 2023, så det finns ingen "
                  "underhållshistorik att läsa. <b>Tvåårsbesiktningen genomfördes under "
                  "2025</b> och de åtgärder den identifierade ska enligt styrelsen utföras "
                  "under 2026 enligt upprättad åtgärdsplan. Vad besiktningen fann framgår inte "
                  "av årsredovisningen.",
  maintenance_plan="<b>Föreningen har ingen aktuell underhållsplan</b> – det står uttryckligen i "
                 "årsredovisningen under Teknisk status. För ett hus från 2022 är det "
                 "begripligt men inte betydelselöst: sparandet på 118 kr/kvm totalyta sätts då "
                 "mot ett behov som ingen har räknat på.",
  view="Våning 6 av 8 i ett kvarter från 2022 i Hagastaden. Balkongen vetter in mot gården, och "
         "gården är husets bästa argument: en planterad innergård med växthus, grillplatser och "
         "sittbänkar, och utanför kvarteret ligger Norra Stationsparken med Café Volta i "
         "bottenvåningen. <b>Annonsen beskriver ingen utsikt</b> och redovisar inte vad "
         "fönstren vetter mot åt gatusidan; av de publicerade bilderna är ingen tagen inifrån "
         "bostaden.",
  light="Sjätte våningen av åtta, alltså högt men inte högst, med balkong mot innergård i vad "
       "annonsen kallar fint solläge. Gården är stor och öppen och kvarteret nybyggt, så "
       "ljuset in mot gården är bättre än ordet innergård brukar antyda. Väderstreck anges "
       "inte, och eftersom det inte finns en enda interiörbild går rumsvis ljus inte att "
       "bedöma. Vardagsrum och kök ligger i ett enda öppet rum i hörnläge enligt planritningen, "
       "vilket talar för fönster åt två håll.",
  light_rating="God",
  light_short="Våning 6 av 8, balkong mot stor planterad innergård – väderstreck ej angivet",
  condition="<b>Nyproduktion från 2022</b>, i praktiken oanvänt skick. Genomgående parkett i "
        "alla rum, tre sovrum, <b>två badrum</b> varav ett med tvättmaskin och torktumlare, "
        "klädkammare och garderober, och vardagsrum i öppen planlösning mot köket. Treglas"
        "fönster, fjärrvärme. I avgiften ingår värme och vatten; el och varmvatten debiteras "
        "efter faktisk förbrukning och bredband/tv tillkommer med 132 kr/mån.",
  risks=[
    ("Föreningens skuld är 16 946 kr/kvm – urvalets i särklass högsta", "Kritisk", "Det är tre "
     "till fem gånger vad de äldre innerstadsföreningarna i urvalet bär, och det är den "
     "avgörande uppgiften om objektet. På 83,5 kvm motsvarar det <b>omkring 1,42 Mkr i skuld "
     "som följer med bostaden</b> utöver köpeskillingen. Den syns inte i priset och inte i "
     "avgiften så länge räntan är låg, men den finns där, och den är skälet till att "
     "nyproduktion i Hagastaden inte är prisad som den ser ut att vara."),
    ("Två tredjedelar av lånen villkorsändras i december 2026", "Hög", "Av 130,9 Mkr "
     "villkorsändras 44,2 Mkr till 2,21 % den 22 december 2026 och 42,4 Mkr till 3,60 % den "
     "16 december 2026 – tillsammans 86,7 Mkr, alltså 66 % av skulden, inom femton månader. "
     "Räntekänsligheten är 19,5 %: en procentenhet högre snittränta kräver en avgiftshöjning "
     "på nästan en femtedel för att kassaflödet ska bibehållas. Den lånedel som i dag löper "
     "på 2,21 % ligger under dagens marknadsränta och ska med stor sannolikhet upp."),
    ("Årets resultat är −5,6 Mkr och kassan har krympt från 7,2 till 2,3 Mkr", "Hög", "Den "
     "stora förlustposten är avskrivningar på 6,7 Mkr, som inte är ett utflöde av pengar, och "
     "styrelsen skriver riktigt att resultatet därför inte är hela bilden. Men kassaflödet är "
     "också tunt: rörelseintäkterna 9,3 Mkr räcker till drift 3,4 Mkr och räntor 4,3 Mkr med "
     "drygt en Mkr över, och amorteringen tog 0,9 Mkr av dem. Likvida medel är 1,25 Mkr plus "
     "1,0 Mkr i en räntefond. Det är en förening utan buffert för en överraskning."),
    ("Ingen underhållsplan, och tvåårsbesiktningens åtgärder är inte redovisade", "Medel",
     "Årsredovisningen säger rakt ut att det inte finns någon aktuell underhållsplan. "
     "Tvåårsbesiktningen 2025 identifierade åtgärder som ska utföras under 2026, men varken "
     "vilka eller vad de kostar framgår. <b>Begär besiktningsprotokollet och åtgärdsplanen "
     "innan ni budar</b> – i ett hus från 2022 är det den enda handling som säger något om "
     "byggkvaliteten."),
    ("28 procent av intäkterna kommer inte från årsavgifter, och en lokal står tom", "Medel",
     "Föreningen har tre lokaler och ett garage, och årsavgifterna täcker 72 % av "
     "rörelseintäkterna. Inflyttningen av Brillo Pizza AB har skjutits till 2026, vilket "
     "betyder att en av lokalerna inte bär sin intäkt under tiden. Garaget hyrs ut via ett "
     "delägt bolag tillsammans med grannföreningen Haga Boulevard."),
    ("Amorteringen är i praktiken obefintlig", "Låg", "Skulden gick från 131,8 till 130,9 Mkr "
     "under 2025, och föreningen beräknar själv skulden till 126,4 Mkr om fem år. I den takten "
     "tar det ett sekel att amortera ned belåningen till vad de äldre föreningarna i urvalet "
     "bär i dag. Det är inte ovanligt för nyproduktion, men det betyder att skulden per kvm är "
     "ett tillstånd och inte ett övergångsläge."),
  ],
  strengths=[
    "<b>4 rok om 83,5 kvm</b> med tre separata sovrum, och en av få bostäder i urvalet där "
    "ingenting behöver göras. Bland urvalets fyror är den den minsta och den enda i "
    "innerstaden som är nybyggd.",
    "<b>Två badrum</b>, varav ett med tvättmaskin och torktumlare i bostaden.",
    "Nyproduktion 2022 med treglasfönster och <b>energiklass C</b>, byggd enligt Svanen, och klassen är satt mot ett nybyggnadskrav från 2022.",
    "Balkong mot en stor planterad innergård med växthus och grillplatser, och Norra "
    "Stationsparken utanför porten.",
    "Hiss, och garage i huset med elbilsladdning.",
    "Föreningen äger marken.",
    "Avgiften 5 179 kr inkluderar värme och vatten; 62 kr/kvm och månad är inte högt för "
    "nyproduktion.",
  ],
  price_reason="Inget utgångspris är publicerat – objektet ligger som kommande försäljning. "
             "Bedömningen görs därför helt ur slutpriser i kvarteret. Det som talar upp är "
             "skicket: nyproduktion 2022, fyra rum, två badrum, tvätt i bostaden och "
             "energiklass C är egenskaper som i det övriga urvalet kostar renoveringspengar "
             "att uppnå. Det som talar ned är föreningen, och det talar ned tungt: 16 946 "
             "kr/kvm i skuld är cirka 1,42 Mkr som följer med bostaden, och 66 % av lånen "
             "sätts om i december 2026. <b>Modellen ser byggåret men inte skulden</b> – "
             "föreningens belåning ingår inte i värderingsmodellens termer, och den hör "
             "därför hemma vid sidan av intervallet och inte i det.",
  renovation="Ingenting i bostaden. Den kostnad som är känd ligger i föreningen: bostadens andel "
             "av skulden är omkring 1,42 Mkr, och en procentenhet högre ränta på den delen är "
             "i storleksordningen 1 200 kr i månaden i höjd avgift. Räkna avgiften som "
             "5 179 kr i dag och som märkbart högre efter december 2026, och begär "
             "besiktningsprotokollet från tvåårsbesiktningen innan ni budar.",
 ),
 dict(
  slug="hagagatan14", added_on="2026-09-20", active=False, left_list_on="2026-10-11",
  name="Hagagatan 14",
  district="Vasastan (Odenplan), Stockholm",
  heading="3 rok, 81 kvm, våning 1 av 5 – sekelskifte med eldstad, balkong och hiss",
  agent="Innerstadsspecialisten (Andreas Helgoson)",
  url_booli="https://www.booli.se/bostad/312825",
  url_agency="https://innerstadsspecialisten.se/bostad/lagenhet/hagagatan-14-15-tr-stockholm-obj5pwjjbc2nhtb58mwb5",
  asking_price=10995000, living_area=81, secondary_area=0, rooms="3", fee=3711, running_costs=None,
  floor="1 av 5", lift="Ja – hiss finns i gathuset, där bostaden ligger",
  balcony="Ja – stor möblerbar balkong mot innergården, med morgon- och förmiddagssol",
  build_year="1905 (värdeåret är 1963)",
  energy="F – primärenergital 162 kWh/kvm/år mot nybyggnadskravet 85 (specifik energianvändning "
         "158). Fjärrvärme. Deklarationen är giltig till 2029-09-06, radonmätning och OVK är "
         "utförda och åtgärdsförslag har lämnats.",
  association="BF Eken nr 2 u.p.a.", org_number="702000-4292",
  land="Äganderätt – föreningen förvärvade fastigheten Nejlikan 7 år 1909 och äger marken.",
  owns_land=True,
  association_size="23 lägenheter om 1 638 kvm och 2 hyreslokaler om 230 kvm, totalyta "
                   "1 868 kvm, fördelade på gathus och gårdshus med adresserna Hagagatan 14 "
                   "och 14A. Hissen sitter i gathuset. I lokalerna verkar Antroposofiska "
                   "sällskapets Stockholmskrets och ed.art. 31 medlemmar vid årets slut och "
                   "3 överlåtelser under 2025. Bostaden bär andelen 4,93975 % och två förråd. "
                   "Ekonomisk förvaltare är SBC; föreningen har en egen hemsida, bfeken2.se.",
  accounts_year="2025",
  forening=dict(sparande_kvm=135, skuld_kvm=3440, namnare="bostadsyta", andel_skuld_kr=217653, kalla="arsredovisning",
                anm="andelen ur andelstalet och inte ur ytan - foreningen ar en bostadsforening"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsyta", "3 440 kr (2024: 3 459 kr)"),
    ("Räntebärande skuld totalt", "5,64 Mkr"),
    ("Bostadens andel av föreningens skuld", "217 653 kr"),
    ("Sparande / kvm totalyta", "135 kr (2024: 27 kr)"),
    ("Räntekänslighet", "6,1 % (2024: 6,3 %)"),
    ("Genomsnittlig skuldränta", "1,96 % (2024: 2,66 %)"),
    ("Årsavgift / kvm bostadsyta", "566 kr"),
    ("Årsavgifternas andel av intäkter", "68 %"),
    ("Energikostnad / kvm totalyta", "254 kr (varav värme 184 kr)"),
    ("Årets resultat", "+61 tkr (2024: −128 tkr)"),
    ("Fond för yttre underhåll", "1,28 Mkr"),
    ("Soliditet", "8 % – se risken nedan"),
  ],
  maintenance_done="Huset är från 1905 och har ett värdeår på 1963. <b>El- och VA-stammar samt "
                  "ventilation byttes 1990–91</b> i både gathus och gårdshus, i samband med att "
                  "fasader, trapphus, fönster och tak renoverades och hissen installerades i "
                  "gathuset; källarens stammar byttes redan 1985. Därefter: värmeväxlare för "
                  "fjärrvärme 2007, fönstermålning 2009 och 2017, takmålning 2010 och 2019, "
                  "dekorationsmålning i huvudtrapphuset 2019, taksäkerhetsutrustning och "
                  "reparation av spillvattenrör 2021, våtrumsbesiktning i samtliga lägenheter "
                  "2022 och 2025, samtliga radiatorventiler 2023, fasadlagning 2024, och under "
                  "2025 <b>stamspolning med filmning av avloppsrören</b> samt nytt datanät i "
                  "samband med Telias gruppavtal.",
  maintenance_plan="Underhållsplanen upprättades 2007, sträcker sig till 2030 och uppdaterades "
                 "2025. Under 2026 står OVK-besiktning, utvändig fönstermålning – som pågår – "
                 "underhållsmålning i trapphus och planering för källsortering i huset. "
                 "Styrelsen uppger att finansiering finns för dessa åtgärder, och mäklaren "
                 "anger att inga avgiftsändringar är beslutade (kontrollerat med styrelsen "
                 "2026-09-17).",
  view="Bostaden ligger 1,5 trappa upp i gathuset vid Hagagatan, med sällskapsrummets fönster mot "
         "gatan och de motstående husens fasader som utblick. <b>Det är inte en utsiktsbostad</b>, "
         "och annonsen gör inte heller anspråk på det. Kvaliteten ligger åt andra hållet: "
         "balkongen mot den slutna innergården, en av de lugnare gårdarna i kvarteren kring "
         "Odenplan, med Vasaparken och Observatorielunden inom ett par minuters promenad.",
  light="Genomgående planlösning med fönster åt både gata och gård, generös takhöjd och höga "
       "fönster med djupa nischer – på bilderna står solen in i sällskapsrummet över den "
       "motstående taknocken. Det är ändå <b>våning 1 av 5</b>, en och en halv trappa upp, "
       "och det sätter taket för hur ljus bostaden kan bli: gatan är smal och fasaden mitt "
       "emot står nära. Balkongen mot gården har morgon- och förmiddagssol enligt annonsen, "
       "vilket stämmer med att gårdssidan vetter österut. Modellen ser våningsplanet och "
       "drar inget avdrag ovanför gatuplan – att plan ett ändå är sämre än plan fyra är en "
       "sådan sak som ligger utanför intervallet.",
  light_rating="Måttlig",
  light_short="Genomgående med balkong i morgonsol, men bara 1,5 trappa upp mot smal gata",
  condition="<b>Välbevarat sekelskifte.</b> Fiskbensparkett, takstuckatur, dekorativa väggfält, "
        "höga golvsocklar, speglade pardörrar mellan rummen och en <b>fungerande eldstad</b> "
        "i sällskapsrummet. <b>Badrummet är renoverat 2025</b> i ljus färgsättning med "
        "naturstensgolv, dusch och takdusch, wc, handfat och spegelskåp. Köket har matplats "
        "men annonsen anger inte dess ålder – den uppgiften saknas. Till bostaden hör en "
        "klädkammare och två förråd. Telias gruppavtal ger bredband 1000/1000 Mbit/s mot ett "
        "obligatoriskt tillägg om 219 kr/mån.",
  risks=[
    ("Det är en bostadsförening från 1909, inte en bostadsrättsförening", "Hög", "Upplåtelse"
     "formen är <b>andel i bostadsförening</b> – BF Eken nr 2 u.p.a., registrerad 1909 – och "
     "inte bostadsrätt. Skatterättsligt är det likvärdigt: föreningen är ett privatbostads"
     "företag och alltså äkta. Praktiskt är det inte likvärdigt. Bostadsrättslagens regelverk "
     "gäller inte fullt ut, och alla banker belånar inte en andel i bostadsförening på samma "
     "villkor som en bostadsrätt; några kräver lägre belåningsgrad eller avstår. "
     "<b>Kontrollera med er bank innan ni budar</b> – det här är den enda bostaden i urvalet "
     "där finansieringen kan vara en fråga i sig, och svaret måste vara klart före budgivning."),
    ("Stammarna är från 1990–91 och närmar sig sin livslängd", "Hög", "El- och VA-stammarna "
     "byttes 1990–91 och är alltså trettiofem år gamla. Föreningen har gjort det som ska "
     "göras under tiden – spolning och filmning av avloppsrören 2025, reparation av "
     "avloppsledningar i källaren 2023 – men filmning konstaterar skick och förlänger inte "
     "livslängden. Ett stambyte i ett hus med 23 lägenheter är i storleksordningen 8–15 Mkr, "
     "mot en befintlig skuld på 5,6 Mkr och en yttre fond på 1,28 Mkr. Den posten finns inte "
     "i underhållsplanen fram till 2030, och det är just därför den är värd att fråga om."),
    ("Energiklass F", "Medel", "162 kWh/kvm och år mot ett nybyggnadskrav på 85 – i "
     "urvalets svagare skikt, men inte i botten: Östgötagatan 19 ligger på G. "
     "Värmekostnaden är 184 kr/kvm totalyta, den högsta posten i "
     "föreningens drift. Deklarationen är från 2019 och har lämnat åtgärdsförslag; vilka de "
     "är framgår inte av sammanfattningen."),
    ("Våning 1 av 5 mot gata", "Medel", "En och en halv trappa upp mot Hagagatan betyder "
     "insyn från gatan, gatuljud och begränsad utblick i sällskapsrummet. Balkongen och "
     "sovrummen ligger mot gården och är skyddade. Marknaden i underlaget betalar inget för "
     "höjd ovanför gatuplan, så modellen gör ingen skillnad på plan 1 och plan 4 – men ni gör "
     "det, och för er är det här objektets svagaste punkt."),
    ("Soliditeten är 8 procent", "Låg", "Det ser illa ut och betyder nästan ingenting här. "
     "Fastigheten köptes 1909 och står kvar till ett bokfört värde från den tiden, medan "
     "taxeringsvärdet är 79,9 Mkr mot en skuld på 5,6 Mkr. Soliditet är ett mått på bokförda "
     "tal, och i en förening som äger sitt hus sedan 1909 mäter det bokföringen och inte "
     "styrkan. Skuld per kvadratmeter är det tal som säger något, och det är 3 440 kr."),
    ("Kökets ålder är inte redovisad", "Låg", "Badrummet är renoverat 2025 och det står i "
     "annonsen. Om köket sägs bara att det har matplats. I ett sekelskifteshem där allt annat "
     "är omsorgsfullt beskrivet är tystnaden om köket värd en fråga på visningen."),
  ],
  strengths=[
    "<b>Lågt belånad förening</b> – 3 440 kr/kvm, 5,6 Mkr totalt, och bostadens andel av "
    "skulden är 217 653 kr. Det är motsatsen till Norra Stationsgatan 62B.",
    "<b>Låg avgift</b>: 3 711 kr för 81 kvm, 566 kr/kvm och år, med värme och vatten inkluderat.",
    "Föreningen gick med vinst 2025 och sparandet steg från 27 till 135 kr/kvm.",
    "<b>Fungerande eldstad</b>, fiskbensparkett, stuckatur och speglade pardörrar – "
    "sekelskiftet är bevarat och inte rekonstruerat.",
    "<b>Badrummet är renoverat 2025</b> – den tunga posten i en gammal lägenhet är gjord.",
    "Stor möblerbar balkong mot en lugn innergård, med morgon- och förmiddagssol.",
    "Hiss i gathuset, klädkammare och två förråd.",
    "Föreningen äger marken sedan 1909, och genomsnittsräntan är 1,96 % – urvalets lägsta.",
    "Odenplan, Vasaparken och Observatorielunden inom några minuters promenad.",
  ],
  price_reason="Utgångspriset 10 995 000 kr motsvarar 135 700 kr/kvm, och Boolis egen värdering "
             "ligger på 10 800 000 kr. Det som talar upp är bostaden och föreningen "
             "tillsammans: 81 kvm genomgående sekelskifte med eldstad, hiss, balkong och "
             "nyrenoverat badrum, i en förening med 3 440 kr/kvm i skuld, 1,96 % snittränta "
             "och överskott. Det som talar ned är våning 1 av 5 mot en smal gata, energiklass "
             "F och stammar från 1990–91. Utöver detta står två frågor som inte är "
             "prisfrågor utan villkorsfrågor: att upplåtelseformen är andel i bostadsförening, "
             "och vad er bank säger om det.",
  renovation="Bostaden behöver ingenting akut – badrummet är gjort 2025 och ytskikten är "
             "välbevarade. Köket är den okända posten; en modernisering i den här "
             "prisklassen ligger på 300–500 tkr och är ren uppsida, inte ett krav. Den "
             "kostnad som kan komma utifrån är föreningens: ett stambyte i ett 23-lägenheters "
             "hus från 1905, med stammar från 1990–91, är i storleksordningen 8–15 Mkr att "
             "fördela, alltså grovt 350–650 tkr per lägenhet. Den ligger inte i "
             "underhållsplanen och den är inte nära förestående, men den är den enda stora "
             "posten som återstår i huset.",
 ),
 dict(
  slug="vastmannagatan22", added_on="2026-09-20", active=False, left_list_on="2026-09-29",
  name="Västmannagatan 22",
  district="Vasastan (Tegnérlunden), Stockholm",
  heading="3 rok, 78 kvm, våning 0,5 av 5 – sekelskifte med kakelugn och egen uteplats",
  agent="SkandiaMäklarna Vasastan (Joakim Andersson)",
  url_booli="https://www.booli.se/annons/6275166",
  url_agency="https://www.skandiamaklarna.se/hitta-hem/bostadsratt/stockholm/vasastan/127208115/",
  asking_price=None, living_area=78, secondary_area=0, rooms="3", fee=4161, running_costs=1134,
  floor="0,5 av 5", lift="Ja",
  balcony="Nej – men egen uteplats mot innergården, från sovrum 1",
  build_year="1898 (värdeåret är 1959)",
  energy="D – primärenergital 99 kWh/kvm/år mot nybyggnadskravet 75 (specifik energianvändning "
         "135). Fjärrvärme, radonmätning och OVK utförda, deklarationen giltig till "
         "2033-04-05. Klassbokstaven står inte i sammanfattningen utan är beräknad av oss ur "
         "förhållandet mellan primärenergitalet och kravet.",
  association="Brf Facklan", org_number="702000-5299",
  land="Äganderätt – föreningen äger fastigheten Facklan 11, förvärvad 1925. Föreningen i sin "
       "nuvarande form registrerades 1995.", owns_land=True,
  association_size="<b>11 bostadsrätter om totalt 916 kvm och inte en enda lokal</b> – "
                   "totalytan är densamma som bostadsrättsytan. 20 medlemmar och "
                   "2 överlåtelser under 2025. Gemensam innergård med cykelförråd, tvättstuga "
                   "och källarförråd; till bostaden hör två av dem. Ekonomisk förvaltning "
                   "genom SBC. I årsavgiften ingår värme, vatten, bredband och kabel-tv, men "
                   "inte hushållsel.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-108, skuld_kvm=4071, namnare="bostadsrattsyta", andel_skuld_kr=318000, kalla="arsredovisning",
                anm="andelen ur arsredovisningens egen uppgift om bostadens del av skulden"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 071 kr – oförändrat sedan 2022"),
    ("Räntebärande skuld totalt", "3,73 Mkr"),
    ("Bostadens andel av föreningens skuld", "cirka 318 tkr"),
    ("Sparande / kvm totalyta", "−108 kr (2024: −105 kr)"),
    ("Räntekänslighet", "6,6 %"),
    ("Genomsnittlig skuldränta", "3,18 % (2024: 2,65 %)"),
    ("Årsavgift / kvm bostadsrättsyta", "617 kr"),
    ("Årsavgifternas andel av intäkter", "99 %"),
    ("Energikostnad / kvm totalyta", "268 kr (varav värme 190 kr)"),
    ("Årets resultat", "−138,7 tkr – fjärde förluståret i rad"),
    ("Kassa", "614 tkr"),
    ("Fond för yttre underhåll", "545 tkr"),
  ],
  maintenance_done="Huset är från 1898 med värdeår 1959. <b>Rörstambyte 1997–98</b> och "
                  "<b>elstambyte 2007</b> med nya elcentraler i varje lägenhet. Fasad mot gatan "
                  "och port 2011, gårdsfasad omputsad 2004 och lagad 2020, tak omlagt i två "
                  "etapper (1985 och 2010) i samband med vindsinredningar, fjärrvärme"
                  "anläggning 2003, nya balkonger till två lägenheter 2006, hissrenovering med "
                  "ny hissmaskin 2010–11, trapphusrenovering med säkerhetsdörrar och "
                  "fastighetsboxar 2016–17, <b>samtliga fönster renoverade 2023–24</b> och ny "
                  "tvättmaskin 2025. <b>Stamspolning med filmning gjordes 2014</b>, och då "
                  "bedömdes stammarna ha 10–15 år kvar – det vill säga fram till någon gång "
                  "mellan 2024 och 2029.",
  maintenance_plan="Underhållsplanen upprättades 2016, sträcker sig till 2033 och uppdaterades "
                 "2023. Det enda som står upptaget för 2026 är eventuell målning och lagning "
                 "av takets södra del och skorstenen i sydöstra hörnet, med en översyn av "
                 "takfoten. <b>Styrelsen skriver samtidigt att årsavgifterna kommer att behöva "
                 "höjas under 2026 med i vart fall 10 %</b> för att möta kostnadsökningarna "
                 "för värme, vatten och räntor.",
  view="En halvtrappa upp mot Västmannagatan, vad mäklaren kallar ett högt läge över gatan – "
         "alltså tillräckligt högt för att slippa insyn från trottoaren, men inte mer. "
         "Utblicken går mot de motstående sekelskiftesfasaderna. Kvaliteten ligger på gårdssidan: "
         "<b>en egen uteplats</b> mot den gemensamma innergården, vilket är ovanligt på den här "
         "höjden och det enda uterum bostaden har.",
  light="Bostaden ligger på plan 0,5 av 5, och det är objektets svaga punkt: ju lägre i huset, "
       "desto mindre ljus når in mellan sekelskiftesfasaderna. Mot det står tre saker som drar "
       "åt andra hållet – <b>takhöjd om cirka 3,20 meter</b>, stora fönster med bågformade "
       "överstycken, och en genomtänkt planlösning där vardagsrum och kök ligger mot gatan och "
       "de två sovrummen mot gården. Annonsen redovisar inte väderstreck och har inga "
       "interiörbilder publicerade ännu, bara fasaden och planritningen, så bedömningen vilar "
       "på planlösningen och på våningsplanet. Modellen drar avdrag först i gatuplan, och "
       "0,5 räknas inte dit – men halvtrappan är närmare gatuplan än plan ett.",
  light_rating="Måttlig",
  light_short="Halvtrappa upp, hög takhöjd och stora fönster – men lägst i huset av urvalets treor",
  condition="Annonsen beskriver bostaden som mycket fint renoverad, men <b>utan att ange när</b> "
        "och utan en enda interiörbild: det som är publicerat är fasaden och planritningen. "
        "Av texten framgår 3,20 m takhöjd, stuckatur, originalgolv i furu, speglade pardörrar, "
        "en ståtlig kakelugn och ett väl tilltaget kök med matplats för tio till tolv. "
        "Planritningen visar <b>ett enda badrum</b> med tvättmaskin i en garderob i hallen, två "
        "sovrum och uteplats från sovrum 1. Arean är 78 kvm enligt mätning men <b>76 kvm "
        "enligt lägenhetsregistret</b>.",
  risks=[
    ("Styrelsen har aviserat en avgiftshöjning på minst 10 procent under 2026", "Kritisk",
     "Det står i årsredovisningen för 2025, under Upplysning vid förlust: årsavgifterna "
     "kommer att behöva höjas under 2026 med i vart fall 10 % för att möta kostnads"
     "ökningarna för värme, vatten och räntor. Mäklarens text kallar föreningen stabil och "
     "välskött med bra ekonomi och låg belåning, och det första och det sista är sant – men "
     "höjningen står inte i annonsen. <b>4 161 kr/mån i dag blir minst 4 580 kr</b>, och det "
     "är styrelsens egen undre gräns."),
    ("Sparandet är negativt fjärde året i rad", "Hög", "−108 kr/kvm totalyta 2025, −105 kr "
     "2024, +11 kr 2023 och −27 kr 2022. Resultatet efter finansiella poster har varit "
     "negativt alla fyra åren: −139, −189, −161 och −132 tkr. En förening som inte sparar "
     "betalar framtida underhåll med lån eller med höjda avgifter, och det är precis vad "
     "styrelsen nu säger att den tänker göra. Yttre fonden är 545 tkr."),
    ("Elva lägenheter, inga lokaler – allt bärs av årsavgiften", "Hög", "99 % av "
     "rörelseintäkterna är årsavgifter. Det finns inga lokalhyror att falla tillbaka på och "
     "bara elva lägenheter att fördela en oförutsedd kostnad över. Nettoomsättningen är "
     "570 tkr om året; en post på ett par hundra tusen är i den här föreningen inte en "
     "budgetavvikelse utan en avgiftshöjning. Det motsatta gäller också: skulden är liten, "
     "och elva hushåll fattar beslut snabbare än hundra."),
    ("Stammarnas bedömda livslängd löper ut nu", "Medel", "Rörstambytet gjordes 1997–98. Vid "
     "stamspolningen med filmning 2014 bedömdes stammarna ha 10–15 år kvar, alltså till "
     "någonstans mellan 2024 och 2029. Vi står i 2026, och underhållsplanen fram till 2033 "
     "tar inte upp något stambyte. <b>Be om en färsk filmning</b> – den frågan är värd mer än "
     "allt annat ni kan fråga om den här föreningen, och den är billig att få svar på."),
    ("Ingen amortering, och hela lånet sätts om i december 2026", "Medel", "Skulden är "
     "3 729 000 kr och har varit exakt densamma sedan 2022; föreningen räknar själv med att "
     "den är exakt densamma om fem år. Lånen lades under 2025 om från SEB till SBAB och "
     "löper på 2,63 % med villkorsändring 2026-12-17 – allihop samma dag. Beloppet är litet "
     "och belåningen låg, så utslaget är hanterbart; men snitträntan steg redan från 2,65 % "
     "till 3,18 % under 2025, och det är en del av varför avgiften ska höjas."),
    ("Driftkostnaden är 1 134 kr i månaden utöver avgiften", "Medel", "Booli anger 1 134 "
     "kr/mån, vilket är urvalets högsta. Hushållsel ingår inte i årsavgiften i den här "
     "föreningen – värme, vatten, bredband och kabel-tv gör det. Räkna alltså med omkring "
     "5 300 kr/mån i löpande boendekostnad före räntor, och med mer efter avgiftshöjningen."),
    ("Arean skiljer mellan mätning och lägenhetsregister", "Låg", "78 kvm enligt mätning, "
     "76 kvm enligt lägenhetsregistret. Mätningen är den uppgift som normalt gäller vid "
     "försäljning och den mäklaren marknadsför, men skillnaden är 2 kvm och den påverkar "
     "priset per kvadratmeter med ett par tusen kronor. Modellen räknar på 78."),
    ("Inga interiörbilder är publicerade", "Låg", "Skicket är beskrivet i säljtext och "
     "planritning men inte visat. Det är en 'snart till salu'-publicering och bilderna kommer "
     "sannolikt före visning, men <b>som underlaget ser ut i dag går det inte att kontrollera "
     "påståendet om mycket fint renoverat skick</b>."),
  ],
  strengths=[
    "<b>Takhöjd om cirka 3,20 meter</b> och stora fönster med bågformade överstycken – det "
    "mesta av vad 1898 kan ge.",
    "<b>Egen uteplats</b> mot innergården, ovanligt för en lägenhet en halvtrappa upp.",
    "Ståtlig kakelugn, originalgolv i furu, stuckatur och speglade pardörrar.",
    "<b>Lågt belånad förening</b>: 4 071 kr/kvm, 3,73 Mkr totalt, och marken är föreningens.",
    "Väl tilltaget kök med matplats för tio till tolv personer.",
    "Hiss, två källarförråd, och värme, vatten, bredband och kabel-tv i avgiften.",
    "<b>Energiklass D</b> – ovanligt bra för ett hus från 1898, och fönstren renoverades "
    "2023–24.",
    "Fastighetens tunga poster är gjorda: rörstammar 1997–98, elstammar 2007, fönster "
    "2023–24, hiss 2010–11, trapphus 2016–17.",
  ],
  price_reason="Inget utgångspris är publicerat – objektet ligger som kommande försäljning. "
             "Bedömningen görs därför helt ur slutpriser i kvarteret. Det som talar upp är "
             "sekelskiftesvärdena: 3,20 m takhöjd, kakelugn, originaldetaljer, ett stort kök "
             "och en egen uteplats, i en förening som äger sin mark och bär 4 071 kr/kvm i "
             "skuld. Det som talar ned är två ting som båda står i årsredovisningen och inte i "
             "annonsen: <b>en aviserad avgiftshöjning på minst 10 %</b> och fyra raka år med "
             "negativt sparande. Till det kommer våningsplanet – en halvtrappa upp är lägst av "
             "urvalets treor i innerstaden, och marknaden prissätter det inte men ni gör det.",
  renovation="Skicket beskrivs som mycket fint renoverat men är inte visat och inte daterat, så "
             "ett renoveringsbehov går inte att prissätta förrän bilder eller en "
             "objektsbeskrivning finns. Planritningen visar ett enda badrum på 78 kvm och tre "
             "rum, vilket är normalt för årgången men värt att väga in. Den kostnad som "
             "däremot är känd kommer utifrån: avgiften höjs med minst 10 % under 2026, vilket "
             "är omkring 420 kr i månaden, och stammarnas bedömda livslängd löper ut i år. "
             "Begär en färsk filmning av avloppsstammarna innan ni budar.",
 ),
 # -- tillkomna med listlasningen 22 september 2026
 dict(
  slug="fleminggatan105", added_on="2026-09-22",
  name="Fleminggatan 105",
  district="Kungsholmen (Fridhemsplan), Stockholm",
  heading="3 rok, 91 kvm, våning 4 av 5 – hörnlägenhet med tre kakelugnar",
  agent="SkandiaMäklarna",
  url_booli="https://www.booli.se/annons/6278517",
  url_agency="https://www.skandiamaklarna.se/hitta-hem/bostadsratt/stockholm/"
             "kungsholmen-fridhemsplan/125209389/",
  asking_price=None, living_area=91, secondary_area=0, rooms="3", fee=5449, running_costs=650,
  floor="4 av 5", lift="Ja", balcony="Nej – bostaden saknar balkong",
  build_year="1910 (annonsen skriver sekelskiftesfastighet från 1909)",
  energy="F – primärenergital 166 kWh/kvm/år mot nybyggnadskravet 79. Fjärrvärme. "
         "Deklarationen är giltig till 2028-12-29.",
  association="Brf Herden 5", org_number="769603-9788",
  land="<b>Tomträtt.</b> Föreningen innehar marken med tomträtt. Avgäldsperioden gick ut "
       "2024-12-31 och det nya avtalet löper 2025-01-01 till 2035-01-01, med en avgäld som "
       "trappas upp till 1 658 900 kr per år fram till 2029.",
  owns_land=False,
  association_size="92 lägenheter, varav 5 hyresrätter, samt 10 lokaler om 615 kvm, på "
                   "Fleminggatan 105–111 och Arbetargatan 29. Bostadsrättsyta 4 572 kvm, "
                   "totalyta 5 409 kvm. Föreningen bildades 1999 och förvärvade fastigheten "
                   "2010. 118 medlemmar vid 2024 års slut och 12 överlåtelser under året.",
  accounts_year="2024",
  forening=dict(sparande_kvm=158, skuld_kvm=6610, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="arsredovisningen redovisar ingen nettoskuld; bruttomattet galler"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "6 610 kr (2023: 6 669 kr)"),
    ("Räntebärande skuld totalt", "30,22 Mkr (Stadshypotek, tre lån)"),
    ("Soliditet", "80 %"),
    ("Sparande / kvm totalyta", "158 kr"),
    ("Räntekänslighet", "9,4 % (2023: 10,4 %)"),
    ("Årsavgift / kvm bostadsrättsyta", "700 kr"),
    ("Årsavgifternas andel av intäkter", "55,9 %"),
    ("Årets resultat 2024", "−952 529 kr"),
    ("Taxeringsvärde", "174,8 Mkr"),
    ("Tomträttsavgäld från 2029", "1 658 900 kr/år"),
  ],
  maintenance_done="V/A-stammar och elstigare byttes 2005. Därefter: tak 2013, åtta "
                  "vindslägenheter byggda ur råvind 2012–2013, balkonger byggda 2014, "
                  "innergården 2014, fönsterrenovering 2015, fiber, tvättmaskiner och "
                  "stamspolning 2018, OVK 2019, utredning av rökgångar och ventilation 2021, "
                  "stamspolning 2022, byte av värmecentral 2024, OVK och målning av "
                  "vädringsbalkonger 2025.",
  maintenance_plan="Underhållsplanen uppdaterades 2021, sträcker sig till 2031 och beskriver "
                 "fastigheten som i gott skick; nästa uppdatering sker 2026. Inga större "
                 "renoveringar utöver löpande underhåll planeras de närmaste fem åren. "
                 "Avgiftsfrågan kommer i stället utifrån: mäklaren anger att den omförhandlade "
                 "tomträttsavgälden uppskattningsvis kräver <b>5 % avgiftshöjning per år under "
                 "en femårsperiod</b>.",
  view="Hörnläget Fleminggatan/Arbetargatan, fyra trappor upp i ett femvåningshus. Annonsen "
         "beskriver fri utsikt över takåsarna från vardagsrummet och att hörnet vetter mot den "
         "lugnare delen av gatorna. Fleminggatan är i övrigt en genomfartsgata och "
         "Västermalmsgallerian ligger runt hörnet – det är ett centralt läge och inte ett "
         "stillsamt.",
  light="Hörnrum med fönster i två väderstreck, stora fönsterpartier och generös takhöjd, näst "
       "högst upp i huset. Annonsen framhåller ljusinsläppet, och planlösningen med "
       "sällskapsrummet i hörnet talar för den. Väderstrecken framgår inte av annonsen och "
       "bör kontrolleras på visningen – hörnläge säger att det finns fönster åt två håll, "
       "inte vilka.",
  light_rating="God",
  light_short="Hörnrum med fönster i två väderstreck, våning 4 av 5, hög takhöjd",
  condition="<b>Renoveringsbehov i hela bostaden.</b> Mäklaren skriver rakt ut att lägenheten "
        "har ett visst behov av renovering men är välskött. Det som finns kvar är "
        "sekelskiftet: tre dekorativa kakelugnar (en i vardagsrummet och en i vardera "
        "sovrummet), speglade dörrar, fina snickerier, trägolv i original och generös "
        "takhöjd. Köket har serveringsskåp och plats för stor matplats. Badrummet är "
        "helkaklat med badkar, utan uppgift om ålder. Ett källarförråd ingår. Kakelugnarna "
        "anges som dekorativa, alltså inte eldningsbara – Booli listar ändå eldstad, och "
        "vilket som gäller är en fråga till mäklaren.",
  risks=[
    ("Föreningen äger inte marken", "Kritisk", "Brf Herden 5 innehar marken med <b>tomträtt</b>, "
     "och det är en annan sak än de övriga objektens äganderätt. Avgäldsperioden omförhandlades "
     "från 2025 och avgälden trappas upp till 1 658 900 kr per år till 2029. Mäklaren "
     "uppskattar att det kräver 5 % avgiftshöjning per år i fem år – på dagens 5 449 kr "
     "blir det drygt 6 950 kr i månaden 2030, utan att någonting annat har hänt. Avgälden "
     "omförhandlas dessutom igen 2035. Task.md räknar bara föreningar som äger marken som "
     "aktuella, och bostaden redovisas därför kort och utan rangordning på meriter."),
    ("Renoveringsbehov i hela bostaden, utan prislapp", "Hög", "Annonsen säger att lägenheten "
     "har ett visst behov av renovering och beskriver varken kökets eller badrummets ålder. "
     "I en 91 kvm stor sekelskiftesbostad är det skillnaden mellan ytskikt och stambyte i "
     "egen regi, alltså mellan ett par hundra tusen och en miljon. Det är inte en post "
     "modellen kan prissätta, och det är den första frågan att ställa."),
    ("Energiklass F", "Medel", "166 kWh/kvm och år mot ett nybyggnadskrav på 79 – dubbelt "
     "upp. Föreningen bytte värmecentral 2024, vilket hjälper, men fönstren renoverades "
     "2015 och huset är från 1910."),
    ("Ingen balkong", "Medel", "Bostaden saknar balkong. Föreningen byggde balkonger 2014, "
     "men den här lägenheten fick ingen, och vädringsbalkongerna som målades 2025 är "
     "något annat. Bland urvalets treor är det ovanligt."),
    ("Föreningen gick 952 tkr back 2024", "Låg", "Underskottet förklaras av planerade "
     "kostnader för byte av fjärrvärmecentral och oväntade hissreparationer, och sparandet "
     "var ändå positivt (158 kr/kvm). Soliditeten är 80 % och lokalhyrorna svarar för "
     "44 % av intäkterna."),
  ],
  strengths=[
    "Stor trea om 91 kvm – näst störst bland urvalets treor.",
    "<b>Tre kakelugnar</b>, speglade dörrar, originalgolv och generös takhöjd i en "
    "hörnlägenhet fyra trappor upp.",
    "Fönster i två väderstreck och fri sikt över takåsarna från vardagsrummet.",
    "Stammarna är bytta 2005 och taket lagt 2013 – de tunga posterna i huset är gjorda.",
    "Fridhemsplans tunnelbana runt hörnet, med både blå och grön linje.",
    "Föreningens tio lokaler om 615 kvm ger hyresintäkter vid sidan av årsavgifterna.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i Övre Kungsholmen, samma pool som Alströmergatan 35 värderas mot. Det som talar upp är "
             "ytan, hörnläget, takhöjden och de tre kakelugnarna. Det som talar ned är tre "
             "saker som var för sig är hanterbara och tillsammans inte är det: ett "
             "odefinierat renoveringsbehov, energiklass F och avsaknaden av balkong. "
             "Tomträtten är inte en prisfråga i modellen utan en villkorsfråga – den "
             "flyttar bostaden ur rangordningen.",
  renovation="Renoveringsbehovet är annonsens eget ord och saknar omfattning. Räkna med att "
             "kök och badrum är de två posterna; i den här storleken och prisklassen ligger "
             "ett kök på 300–500 tkr och ett badrum på 200–350 tkr. Begär badrummets "
             "ålder och kökets ålder innan ni bildar er en uppfattning. Den kostnad som "
             "däremot är känd kommer utifrån och är löpande: tomträttsavgälden, som enligt "
             "mäklaren kräver omkring 5 % avgiftshöjning per år till 2030.",
 ),

 dict(
  slug="valhallavagen67", added_on="2026-09-22",
  name="Valhallavägen 67",
  district="Östermalm (Valhallavägen), Stockholm",
  heading="3 rok, 76 kvm, våning 4 av 5 – sydvästbalkong och öppen spis",
  agent="Notar (Jonas Hintze)",
  url_booli="https://www.booli.se/bostad/782693",
  url_agency="https://www.notar.se/kopa-bostad/objekt/OBJ5PZJFQN2GS3XRZ38BW",
  asking_price=9795000, living_area=76, secondary_area=0, rooms="3", fee=3986, running_costs=None,
  floor="4 av 5", lift="Ja", balcony="Ja – sydvästvänd, i anslutning till vardagsrummet",
  build_year="1934",
  energy="G – energiprestanda 130 kWh/kvm/år mot nybyggnadskravet 51 (deklarations-id 771541). "
         "Fjärrvärme. <b>Den svagaste energiklassen bland de redovisade.</b>",
  association="Brf Roslagsbanan 11", org_number="769604-1370",
  land="Äganderätt – föreningen äger marken.", owns_land=True,
  association_size="30 bostadsrätter om 1 550 kvm och inga hyresrätter. Bostaden bär "
                   "andelstalet 5,163 % och lägenhetsnummer 1402.",
  accounts_year="2025",
  forening=dict(sparande_kvm=176, skuld_kvm=5374, namnare="bostadsrattsyta", kalla="arsredovisning",
                anm="8,33 Mkr hos Nordea Hypotek, varav 4,33 Mkr med villkorsandring under 2026, "
                    "mot 0,91 Mkr i kassan. Bokslutet anger ingen nettoskuld; maklarens "
                    "indirekta nettoskuld 382 590 kr star i nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 374 kr (2024: 5 664 kr)"),
    ("Räntebärande skuld totalt", "8,33 Mkr hos Nordea Hypotek på 2,45–4,45 %; 4,33 Mkr "
     "villkorsändras under 2026 och 4,0 Mkr i maj 2027"),
    ("Bostadens indirekta nettoskuld", "382 590 kr enligt mäklaren"),
    ("Kassa", "0,91 Mkr"),
    ("Soliditet", "67 %"),
    ("Räntekänslighet", "9 %"),
    ("Sparande / kvm totalyta", "176 kr (2024: 137 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "598 kr – oförändrad sedan 2024"),
    ("Årsavgifternas andel av intäkter", "49 % – tre lokaler bär resten"),
    ("Resultat", "+61 tkr; 450 tkr amorterat"),
    ("Andelstal", "5,163 % (årsavgiftsandel 5,16 %)"),
    ("Energiprestanda", "130 kWh/kvm/år, klass G"),
    ("Månadsavgift", "3 986 kr – värme, vatten, TV och bredband ingår"),
  ],
  maintenance_done="Rörstammar och elstammar byttes 2004, taket lades om 2008, fasaden mot "
                  "Valhallavägen renoverades 2009 och fönstren 2019. Därtill ny värmecentral "
                  "2008, bullerskydd mot Roslagsbanan 2013 och stamspolning 2013 och 2022.",
  maintenance_plan="Föreningen har en aktuell underhållsplan, men bokslutet redovisar inga "
                 "planerade åtgärder. Styrelsen omförhandlar lånet som förföll i maj 2026 med "
                 "målet att sänka räntan.",
  view="Fjärde våningen mot Valhallavägen, i den norra änden av Östermalm där gatan öppnar sig "
         "mot Gärdet och Norra Djurgården. Annonsen talar om fri utsikt. Valhallavägen är en "
         "bred infartsled, och det är den avvägningen läget bjuder: ljus och öppenhet mot "
         "trafik.",
  light="Generösa fönsterpartier i vardagsrummet med naturligt flöde ut till den <b>sydvästvända "
       "balkongen</b> – eftermiddags- och kvällssol. Fjärde våningen av fem, med hiss. Annonsen "
       "beskriver bostaden som ljus, och väderstrecket stöder påståendet.",
  light_rating="Mycket god",
  light_short="Sydvästbalkong med kvällssol, våning 4 av 5, stora fönsterpartier",
  condition="Välplanerad trea med öppen spis i vardagsrummet, kök med köksö i halvöppen "
        "planlösning, badrum med tvättmaskin och torktumlare, och klädkammare i hallen. "
        "Annonsen beskriver skicket som fräscht men daterar varken kök eller badrum.",
  risks=[
    ("Energiklass G", "Hög", "130 kWh/kvm och år mot ett nybyggnadskrav på 51, alltså två och "
     "en halv gånger kravet. Det är den svagaste energiprestandan bland de "
     "redovisade. Fönstren renoverades 2019, så det som återstår är i första hand "
     "ventilationen och värmesystemet."),
    ("Hälften av lånen får ny ränta under 2026", "Medel", "4,33 av 8,33 Mkr, varav 2,63 Mkr "
     "på 4,45 % i maj, som styrelsen omförhandlar för att sänka räntan. Räntekänsligheten "
     "är 9 %."),
    ("Lokalerna bär halva intäkterna", "Medel", "Årsavgifterna är 49 % av föreningens "
     "intäkter; tre lokaler står för resten. Det är skälet till den låga avgiften, och en "
     "tom lokal märks i den."),
    ("Valhallavägen är en trafikled", "Medel", "Bred infartsgata med kollektivtrafik. Fjärde "
     "våningen dämpar, och balkongen ligger mot sydväst, men bullret bör kontrolleras på "
     "visningen – särskilt vilka rum som vetter mot gatan."),
  ],
  strengths=[
    "<b>Låg avgift</b>: 3 986 kr för 76 kvm, med värme, vatten, TV och bredband inkluderat.",
    "<b>Lågt belånad förening</b> – 5 374 kr/kvm i en liten förening om 30 bostäder som "
    "äger marken, och som amorterar.",
    "Stammar, tak, fasad och fönster är gjorda 2004–2019.",
    "Sydvästvänd balkong med eftermiddags- och kvällssol, i anslutning till vardagsrummet.",
    "Öppen spis och hiss, fjärde våningen av fem.",
    "Nära Gärdet, Lill-Jansskogen och Stadion.",
  ],
  price_reason="Utgångspriset är 9 795 000 kr. Bedömningen görs ur slutpriser i Lärkstaden, "
             "kvarteren väster om Valhallavägen. Det som talar upp är "
             "avgiften, den låga föreningsskulden, sydvästbalkongen och våningsplanet. Det "
             "som talar ned är energiklass G och trafiken på Valhallavägen.",
  renovation="Skicket är beskrivet i säljtext men inte daterat, så något renoveringsbehov "
             "går inte att prissätta. Energiklass G i ett hus från 1934 med fönstren gjorda "
             "2019 pekar på ventilationen, och den är föreningens och inte er.",
 ),

 dict(
  slug="upplandsgatan62", added_on="2026-09-22", active=False, left_list_on="2026-10-01",
  name="Upplandsgatan 62",
  district="Vasastan (Odenplan), Stockholm",
  heading="3 rok, 79 kvm, våning 4 av 5 – kakelugn och två balkonger i skilda väderstreck",
  agent="Residence Christie's International Real Estate (Magnus Jernbeck)",
  url_booli="https://www.booli.se/bostad/780094",
  url_agency="https://rc.se/bostader/upplandsgatan-62/",
  asking_price=11900000, living_area=79, secondary_area=0, rooms="3", fee=5682,
  running_costs=467,
  floor="4 av 5", lift="Ja",
  balcony="Ja – två balkonger i olika väderstreck, den ena från större sovrummet",
  build_year="1906 (energideklarationen anger nybyggnadsår 1907, värdeåret är 1929)",
  energy="D – primärenergital 94 kWh/kvm/år mot nybyggnadskravet 75 (specifik "
         "energianvändning 127). Fjärrvärme. Radonmätning och OVK är <b>inte</b> utförda; "
         "åtgärdsförslag har lämnats. Deklarationen är giltig till 2030-09-30. "
         "<b>Urvalets bästa energiklass bland sekelskifteshusen.</b>",
  association="Brf Hansa No. 1 i Stockholm", org_number="702000-8418",
  land="Äganderätt – föreningen äger fastigheten Trumpetaren 28, förvärvad 1921.",
  owns_land=True,
  association_size="16 bostadsrätter om 1 028 kvm och 4 lokaler om 73 kvm, totalyta "
                   "1 216 kvm. 29 medlemmar vid 2025 års slut och 2 överlåtelser under "
                   "året. Ekonomisk förvaltare är Conzignus Hem och Fastighet AB.",
  accounts_year="2025",
  forening=dict(skuld_kvm=9661, namnare="bostadsrattsyta", kalla="arsredovisning",
                anm="maklaren anger bostadens indirekta nettoskuld till 780 204 kr, "
                    "vilket ar samma niva - foreningen har ingen kassa att tala om"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "9 661 kr"),
    ("Räntebärande skuld totalt", "9,93 Mkr (Stadshypotek, tre lån, 2,62–3,22 %)"),
    ("Bostadens indirekta nettoskuld", "780 204 kr (mäklaren, ur bokslutet för 2025)"),
    ("Soliditet", "53 %"),
    ("Taxeringsvärde", "53,1 Mkr"),
    ("Årsavgift / kvm bostadsrättsyta", "807 kr"),
    ("Fond för yttre underhåll", "895 744 kr"),
    ("Skuld om fem år (föreningens egen prognos)", "9,64 Mkr"),
    ("Energiprestanda", "94 kWh/kvm/år, klass D"),
  ],
  maintenance_done="<b>Stammarna renoverades 2015</b> och hissen byggdes om samma år. "
                  "2018 gjordes fasad, balkonger och fönster. Det är de tunga posterna, "
                  "och de ligger tio år tillbaka i ett hus från 1906.",
  maintenance_plan="Underhållsplanen upprättades 2016 och sträcker sig fram till 2065. "
                 "Årsredovisningen för 2025 anger att <b>inga avgiftshöjningar eller större "
                 "reparationer är planerade under 2026</b>.",
  view="Fjärde våningen av fem vid Upplandsgatans norra del, ett kvarter från Odenplan. "
         "Annonsen beskriver högt läge och stora fönsterpartier men gör inget anspråk på "
         "utsikt. Kvaliteten ligger i de två balkongerna åt skilda håll – de ger sol under "
         "olika delar av dagen, vilket är ovanligt i ett sekelskifteshus.",
  light="Generösa sällskapsytor med stora fönsterpartier, djupa fönsternischer, takrosett och hög"
        " takhöjd, fyra trappor upp. <b>Två balkonger i olika väderstreck</b> gör att bostaden "
        "har sol både förmiddag och eftermiddag. Men båda ser in mot fasader: den stora över en "
        "planterad men sluten innergård, den lilla mot Upplandsgatan och husen mitt emot. Ljuset "
        "är gott, utsikten är inte öppen. Vilka väderstrecken är framgår inte av annonsen och bör"
        " kontrolleras på visningen.",
  light_rating="God",
  light_short="Våning 4 av 5, två balkonger åt skilda håll, stora fönsterpartier",
  condition="<b>Smakfullt renoverad och genomgående i mycket gott skick</b>, enligt mäklaren. "
        "Kakelugn som blickfång, fiskbensparkett, takrosett, djupa fönsternischer och höga "
        "golvsocklar. Köket är stilrent och sammanhållet med förvaring som tar vara på "
        "takhöjden, generösa arbetsytor och plats för stort matbord; <b>tvättpelare i "
        "kökets inbyggda förvaring</b>. Badrummet är kaklat och rymmer dusch, wc och "
        "badkar. Två sovrum, varav det större har direkt anslutning till en av balkongerna.",
  risks=[
    ("Högst belånad av urvalets sekelskiftesföreningar", "Hög", "9 661 kr/kvm bostadsrättsyta "
     "är påtagligt över materialets median, och bostadens egen andel är 780 204 kr. "
     "Föreningen är liten – 16 bostadsrätter och 1 028 kvm – så det finns få att fördela en "
     "framtida kostnad på. Räntan på lånen ligger på 2,62–3,22 % och föreningen prognosticerar "
     "att skulden står stilla på 9,6 Mkr om fem år, alltså knappt någon amortering."),
    ("Liten förening med fyra lokaler", "Medel", "16 bostadsrätter betyder att varje enskild "
     "post – ett hisshaveri, en fasadskada – slår igenom med en sextondel på varje medlem. "
     "Fyra lokaler om 73 kvm ger visst intäktstillskott men är för små för att bära en "
     "smäll. Läs stämmoprotokollen och fråga hur styrelsen ser på amorteringstakten."),
    ("Varken radonmätning eller OVK är utförd", "Medel", "Energideklarationen från 2020 anger "
     "att radonmätning inte är utförd och att ventilationskontrollen inte är utförd. OVK är "
     "lagstadgad för flerbostadshus. Det är inte i sig ett fel på bostaden, men det är två "
     "kontroller som föreningen är skyldig att göra och inte har gjort, och åtgärdsförslag "
     "har lämnats utan att vi vet vilka."),
    ("Utgångspriset ligger över modellens median", "Medel", "11 900 000 kr motsvarar "
     "150 600 kr/kvm. Boolis egen värdering ligger på 13 300 000 kr, alltså högre, men "
     "Boolis värdering är en maskinskattning utan kännedom om föreningen. "
     "Se prisbedömningen nedan för var modellen landar."),
  ],
  strengths=[
    "<b>Energiklass D</b> – klart bäst av urvalets sekelskifteshus, som annars ligger på E–G.",
    "<b>Stammarna är bytta 2015</b> och fasad, fönster och balkonger gjorda 2018. Den tunga "
    "posten i ett hus från 1906 är avklarad.",
    "Två balkonger i skilda väderstreck – sol både förmiddag och eftermiddag.",
    "Genomgående renoverad och i mycket gott skick: kakelugn, fiskbensparkett, takrosett.",
    "Tvättpelare i lägenheten, inbyggd i kökets förvaring.",
    "Ett kvarter från Odenplan, med pendeltåg och tunnelbana.",
    "Föreningen äger marken och planerar inga avgiftshöjningar under 2026.",
  ],
  price_reason="Utgångspriset 11 900 000 kr motsvarar 150 600 kr/kvm, vilket är högt även för "
             "kvarteren norr om Odenplan; Boolis egen värdering ligger ändå högre, på "
             "13 300 000 kr. Bedömningen görs mot slutpriser i Hagamalm, samma pool som "
             "Hagagatan 14 och Västmannagatan 22 värderas mot. Det som talar upp är "
             "ovanligt mycket: energiklass D, stammar från 2015, två balkonger, "
             "genomgående renoverat skick och våning 4 av 5. Det som talar ned är "
             "föreningen – 9 661 kr/kvm i skuld i en förening om sexton bostäder, utan "
             "amortering att tala om – och att varken radon eller OVK är kontrollerat.",
  renovation="Bostaden behöver ingenting. Skicket beskrivs som genomgående mycket gott och "
             "köket och badrummet är båda i bruksskick. Den kostnad som kan komma är "
             "föreningens, och den ligger inte i underhållet – som är gjort – utan i "
             "skulden: 9,93 Mkr på sexton lägenheter, med en prognos som säger att den "
             "står kvar om fem år. Det är en ränterisk och inte ett renoveringsbehov.",
 ),

 dict(
  slug="tulegatan32a", added_on="2026-09-22",
  name="Tulegatan 32A",
  district="Vasastan (Sibirien), Stockholm",
  heading="2 rok, 59 kvm, våning 2 – kakelugn, balkong i högt läge och hiss",
  agent="Innerstadsspecialisten (Henric Mattsson)",
  url_booli="https://www.booli.se/bostad/775404",
  url_agency="https://innerstadsspecialisten.se/bostad/lagenhet/"
             "tulegatan-32a-2tr-stockholm-obj5pzhbjr2nhtg349dbr",
  asking_price=None, living_area=59, secondary_area=0, rooms="2", fee=3814, running_costs=350,
  floor="2", lift="Ja", balcony="Ja – rymlig balkong med utgång från köket",
  build_year="1903 (värdeåret är 1929)",
  energy="E – primärenergital 138 kWh/kvm/år mot nybyggnadskravet 85 (deklarations-id "
         "968605, giltig till 2029-07-05).",
  association="BF Trygg u.p.a.", org_number="702002-3912",
  land="Äganderätt – föreningen äger fastigheten Baggen 11, förvärvad 1906.", owns_land=True,
  association_size="32 bostadsrätter om 1 822 kvm och 1 lokal om 10 kvm, totalyta 1 823 kvm. "
                   "51 medlemmar vid 2023 års slut och 1 överlåtelse under året. "
                   "Ekonomisk förvaltare är Nabo AB.",
  accounts_year="2023",
  forening=dict(skuld_kvm=4621, namnare="bostadsrattsyta", kalla="arsredovisning",
                anm="arsredovisningen ar fran 2023, hamtad ur Boolis foreningssida"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 621 kr (2023-12-31)"),
    ("Räntebärande skuld totalt", "8,42 Mkr (SEB, tre lån, 3,19–4,68 %)"),
    ("Soliditet", "31 %"),
    ("Föreningens prognos för skulden om fem år", "8,42 Mkr – ingen amortering"),
    ("Energiprestanda", "138 kWh/kvm/år, klass E"),
    ("Månadsavgift", "3 814 kr"),
  ],
  maintenance_done="Årsredovisningen för 2023 nämner fönsterrenovering och en godkänd OVK, "
                  "men daterar inte stam, fasad eller tak. <b>Vi vet alltså inte</b> när de "
                  "gjordes, och underhållstermen i modellen utesluter bostaden i stället för "
                  "att gissa ur byggåret.",
  maintenance_plan="Ingen underhållsplan är läst. Mäklarsidan är en kommande försäljning "
                 "utan objektsbeskrivning och utan dokumentvalv; årsredovisningen är hämtad "
                 "från Boolis föreningssida och avser 2023.",
  view="Två trappor upp vid Tulegatans norra del, i Sibirien. Annonsen beskriver balkongen som "
         "belägen i högt läge, vilket i ett hus från 1903 med souterrängvåning kan stämma "
         "trots våningsplanet. Ingen utsikt utlovas.",
  light="Det luftiga sällskapsrummet har höga fönster och beskrivs som bostadens mittpunkt. "
       "Köket har direkt utgång till balkongen. Våning 2 sätter ändå taket: Tulegatan är en "
       "vanlig innerstadsgata med hus mitt emot, och två trappor upp betyder både insyn och "
       "begränsad utblick. Väderstreck framgår inte.",
  light_rating="God",
  light_short="Höga fönster och balkong från köket, men bara två trappor upp",
  condition="Annonsen beskriver vackra trägolv, sekelskiftesdetaljer och en kakelugn i "
        "sällskapsrummet. Köket anges ha god förvaring och bra arbetsytor, sovrummet "
        "platsbyggd förvaring. Ingen objektsbeskrivning finns ännu – det är en kommande "
        "försäljning – så åldern på kök och badrum är okänd. Booli listar hiss, balkong "
        "och eldstad.",
  risks=[
    ("Upplåtelseformen är andel i bostadsförening", "Hög", "BF Trygg <b>u.p.a.</b> är en "
     "bostadsförening och inte en bostadsrättsförening. Skatterättsligt är den äkta – ett "
     "privatbostadsföretag – och Booli redovisar den som en äkta bostadsrättsförening. "
     "Praktiskt är det inte samma sak: bostadsrättslagen gäller inte fullt ut, och alla "
     "banker belånar inte en andel i bostadsförening på samma villkor. Detsamma gäller "
     "Hagagatan 14 i det här urvalet. <b>Kontrollera med er bank innan ni budar.</b>"),
    ("Soliditet 31 % och ingen amortering", "Medel", "4 621 kr/kvm är i sig en måttlig "
     "skuld, men föreningens egen prognos säger att den står kvar på 8,42 Mkr om fem år, "
     "alltså att ingenting amorteras, och räntorna på de tre SEB-lånen ligger på "
     "3,19–4,68 %. I en förening om 32 lägenheter är det hanterbart men inte gratis."),
    ("Underhållet är odaterat", "Medel", "Bokslutet för 2023 nämner fönsterrenovering och "
     "OVK men inte när stammarna, fasaden eller taket senast gjordes i ett hus från 1903. "
     "Det är den dyraste okända posten, och den ska besvaras med en underhållsplan och "
     "inte med ett antagande."),
    ("Underlaget är två år gammalt", "Medel", "Mäklaren har ännu inte publicerat vare sig "
     "objektsbeskrivning eller dokumentvalv, och årsredovisningen vi läst avser 2023. "
     "<b>Begär bokslutet för 2025.</b>"),
    ("Våning 2 mot gata", "Låg", "Två trappor upp mot Tulegatan betyder insyn och "
     "gatuljud. Modellen prissätter ingen höjd ovanför gatuplan, men för er är skillnaden "
     "mot en fjärde våning verklig."),
  ],
  strengths=[
    "<b>Låg avgift</b>: 3 814 kr för 59 kvm.",
    "Kakelugn, vackra trägolv och bevarade sekelskiftesdetaljer anno 1903.",
    "Rymlig balkong med utgång direkt från köket.",
    "Hiss i ett hus från 1903 – inte självklart i årgången.",
    "Måttligt belånad förening (4 621 kr/kvm) som äger sin fastighet sedan 1906.",
    "Sibirien, med Odenplan och Vasaparken inom gångavstånd.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i Sibirien, samma pool som Roslagsgatan 37 och Döbelnsgatan 87 värderas mot, och en pool där "
             "Tulegatan har egna affärer. Det som talar upp är avgiften, balkongen, hissen "
             "och kakelugnen. Det som talar ned är våningsplanet, energiklass E och att "
             "både skicket och underhållet är obeskrivna. Till det kommer en villkorsfråga "
             "som inte är en prisfråga: att upplåtelseformen är andel i bostadsförening.",
  renovation="Skicket är beskrivet i säljtext och inte i en objektsbeskrivning, så ett "
             "renoveringsbehov går inte att prissätta ännu. En tvåa om 59 kvm med kök och "
             "badrum av okänd ålder bör budgeteras försiktigt: räkna med 150–250 tkr för "
             "ett badrum och 200–350 tkr för ett kök om de visar sig vara från förra "
             "vändan. Den okända posten utifrån är föreningens underhåll, som inte är "
             "daterat i bokslutet för 2023.",
 ),

 dict(
  slug="sandhamnsgatan75c", added_on="2026-09-22", active=False, left_list_on="2026-10-08",
  name="Sandhamnsgatan 75C",
  district="Gärdet (Övre Gärdet), Stockholm",
  heading="3 rok, 86 kvm, våning 8 av 9 – terrass mot Gärdet och balkong",
  agent="Bergets Ro Fastighetsförmedling (Emilia Aspelin)",
  url_booli="https://www.booli.se/bostad/4096670",
  url_agency="https://www.bergetsro.se/houses/sandhamnsgatan-75c-6/",
  asking_price=None, living_area=86, secondary_area=0, rooms="3", fee=7359, running_costs=None,
  floor="8 av 9", lift="Ja", balcony="Ja – terrass mot Gärdet samt balkong",
  build_year="2018 (Oscar Properties)",
  energy="E – primärenergital 126 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 110). Fjärrvärme. OVK utförd, radonmätning ej utförd. "
         "Deklarationen är giltig till 2030-06-12.",
  association="Brf Stettin 7", org_number="769629-5869",
  land="Äganderätt – föreningen innehar fastigheten Stockholm Stettin 7 med äganderätt.",
  owns_land=True,
  association_size="169 bostadsrätter med en bostadsarea om cirka 13 139 kvm, 1 förskola "
                   "upplåten med bostadsrätt och 8 lokaler upplåtna med hyresrätt, på "
                   "Sandhamnsgatan 75–83 och 75A–G. Föreningen registrerades 2015 och huset "
                   "färdigställdes 2018. Tre gemensamma takterrasser, barnvagnsrum i varje "
                   "trapphus, garage med ett femtiotal laddstolpar.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-57, skuld_kvm=22486, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="urvalets hogsta skuld per kvm efter Norra Stationsgatan 62B"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "22 486 kr (2024: 22 596 kr)"),
    ("Räntebärande skuld totalt", "307,0 Mkr"),
    ("Soliditet", "77 %"),
    ("Räntekänslighet", "22 % (2024: 24 %)"),
    ("Sparande / kvm", "−57 kr (2024: +43 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "1 022 kr (2024: 945 kr)"),
    ("Årets resultat 2025", "−25,8 Mkr (huvudsakligen avskrivningar)"),
    ("Andel av årsavgift", "0,60106 %"),
    ("Avgiftshöjning", "cirka 10 % från 2026-08-01"),
    ("Energiprestanda", "126 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Huset är från 2018 och de fyra tunga posterna ligger per definition "
                  "långt fram. Det som gjorts är i stället efterarbete på nyproduktionen: "
                  "garantibyte av fönster 2022, elektrifiering av garaget och ett femtiotal "
                  "laddstolpar 2022, femårsbesiktning mot Oscar Properties 2023–2024, "
                  "slipning och oljning av fönsterpartier samt byte av skadade fönster "
                  "2025, åtgärdat fönsterläckage, OVK och hissunderhåll 2025.",
  maintenance_plan="<b>Någon långsiktig underhållsplan finns inte.</b> Årsredovisningen för "
                 "2025 skriver rakt ut att en femtioårig underhållsplan inte har upprättats "
                 "och att reparationer och underhåll sker löpande. Mäklaren anger att inga "
                 "renoveringar är planerade (kontrollerat 2026-09-07) och att avgiften höjdes "
                 "med cirka 10 % från 2026-08-01, med nästa eventuella höjning beslutad i "
                 "höstens budgetarbete.",
  view="Åttonde våningen av nio, med terrass mot Gärdet. Det är urvalets högsta våningsplan "
         "och den friaste utblicken: Gärdets öppna fält i söder och öster. Huset ligger i "
         "Norra Djurgårdsstadens kant, där bebyggelsen slutar och fältet börjar.",
  light="<b>Urvalets bästa ljusläge på papperet</b> – våning 8 av 9 i ett hus från 2018 med "
       "stora fönster, terrass mot Gärdet och dessutom en balkong. Ingenting skymmer åt "
       "fältsidan. Nyproduktionens fönsterareor är genomgående större än sekelskiftets, och "
       "här finns inget motstående hus som tar ljuset.",
  light_rating="Utmärkt",
  light_short="Våning 8 av 9, terrass mot Gärdets öppna fält, inget som skymmer",
  condition="Nyproduktion från 2018 med mätbevis på ytan. Någon utförlig objektsbeskrivning "
        "finns ännu inte – det är en kommande försäljning – men materialbeskrivningen "
        "ligger i mäklarens valv. Föreningen har tvättmaskin i varje lägenhet och förråd "
        "till varje bostad. Huset har fjärrvärme och ett gemensamt upphandlat elavtal med "
        "mätning per hushåll, debiterat i efterskott på avin.",
  risks=[
    ("Föreningens skuld är 22 486 kr per kvadratmeter", "Kritisk", "Det är urvalets "
     "högsta och nära sju gånger materialets median. "
     "Räntebärande skuld är 307 Mkr på 13 139 kvm bostadsarea. <b>Räntekänsligheten är "
     "22 %</b>: stiger snitträntan med en procentenhet behöver årsavgifterna höjas med "
     "22 % för att bevara kassaflödet. Avgiften höjdes redan med cirka 10 % från "
     "2026-08-01, och sparandet är negativt (−57 kr/kvm). Modellens föreningsavdrag slår "
     "i taket för den här bostaden."),
    ("Byggherren Oscar Properties är i konkurs", "Hög", "Föreningen har av konkursförvaltaren "
     "förvärvat regressrätter mot underleverantörer och har framställt krav mot två "
     "underentreprenörer – de som byggt <b>badrum</b> och <b>takbeläggning</b>. Det betyder "
     "att föreningen självt bedömer att det finns fel i två av de dyraste delarna av huset, "
     "att motparten som skulle svarat för dem inte finns kvar, och att utgången hänger på "
     "processer mot underentreprenörer. Femårsbesiktningen genomfördes 2023–2024; begär "
     "besiktningsutlåtandet och styrelsens bedömning av kravens värde."),
    ("Ingen underhållsplan finns", "Hög", "Årsredovisningen anger att någon långsiktig "
     "underhållsplan inte har upprättats. I ett hus från 2018 är det mindre akut än i ett "
     "från 1903, men det betyder att föreningen inte har räknat på vad som kommer och när, "
     "i en förening som redan bär 307 Mkr i skuld och ett negativt sparande."),
    ("Uppvärmningssystemet är ännu inte driftsatt", "Medel", "Årsredovisningen skriver att "
     "färdigställande och driftsättning av husets avancerade automatiska uppvärmningssystem "
     "pågår – sju år efter att huset stod färdigt. Energiklass E i en byggnad från 2018 är "
     "svagt, och de två uppgifterna hör sannolikt ihop."),
    ("Avgiften är hög", "Medel", "7 359 kr i månaden för 86 kvm är 1 027 kr per kvadratmeter och år – bland de högsta i urvalet. Den speglar skulden och "
     "har redan höjts en gång under 2026."),
  ],
  strengths=[
    "<b>Våning 8 av 9 med terrass mot Gärdet</b> – urvalets högsta läge och friaste utblick.",
    "Nyproduktion från 2018: inget stambyte, ingen fasad och inget tak inom överskådlig tid.",
    "Tvättmaskin i lägenheten och eget förråd.",
    "Balkong utöver terrassen.",
    "Garage med ett femtiotal laddstolpar och tre gemensamma takterrasser.",
    "Föreningen äger marken och soliditeten är 77 %.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i Övre Gärdet, en tät pool där "
             "Sandhamnsgatan har tio egna affärer. Det som talar upp är läget i huset: "
             "åttonde våningen, terrass mot fältet, nyproduktion utan underhållsskuld. Det "
             "som talar ned är föreningen, och det gör den med besked – 22 486 kr/kvm i "
             "skuld, 22 % räntekänslighet, negativt sparande, en avgift som redan höjts "
             "10 % under året och en byggherre i konkurs med öppna krav om badrum och tak. "
             "Föreningsavdraget slår i modellens tak, vilket betyder att avdraget i "
             "verkligheten kan vara större än det modellen får lov att dra.",
  renovation="Bostaden är sju år gammal och behöver ingenting. Hela risken ligger i "
             "föreningen, och den är av två slag: skulden, som är löpande och redan "
             "avspeglas i avgiften, och byggfelen, som är okända till omfattning. "
             "Femårsbesiktningen mot Oscar Properties gjordes 2023–2024 och föreningen "
             "driver krav mot dem som byggt badrum och takbeläggning. Begär "
             "besiktningsutlåtandet, kravens storlek och styrelsens bedömning av vad som "
             "händer om kraven inte vinner framgång – det är den enda posten i det här "
             "objektet som kan bli stor.",
 ),

 dict(
  slug="formansvagen21", added_on="2026-09-23",
  name="Förmansvägen 21",
  district="Liljeholmen (Liljeholmskajen), Stockholm",
  heading="3 rok, 87 kvm, våning 6 av 6 – hörnläge och söderbalkong högst upp",
  agent="Tradition (Kevin Crispien)",
  url_booli="https://www.booli.se/bostad/308684",
  url_agency="https://tradition.se/bostad/lagenhet/formansvagen-21-stockholm-obj5psq2382gwg8883gbh",
  asking_price=None, living_area=87, secondary_area=0, rooms="3", fee=3863, running_costs=None,
  fee_note=" + 100 kr/mån obligatoriskt bredband",
  floor="6 av 6", lift="Ja",
  balcony="Ja – lång söderbalkong utan något ovanför, samt fransk balkong i köket",
  build_year="2004",
  energy="D – primärenergital 111 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 103). Fjärrvärme, FTX-ventilation. OVK utförd; åtgärdsförslag "
         "lämnade för injustering och styrning av värme och ventilation. Deklarationen är "
         "giltig till 2030-03-17.",
  association="Brf Byggledaren 1 (HSB)", org_number="769616-6763",
  land="Äganderätt – föreningen äger fastigheten Byggledaren 1 med mark, förvärvad från "
       "Svenska Bostäder 2010.",
  owns_land=True,
  association_size="Sex sammanbyggda hus om 4–8 våningar. Årsredovisningen anger 120 "
                   "bostadsrätter om 9 984 kvm, 16 hyresrätter om 749 kvm (tolv av dem "
                   "blockuthyrda som gruppboende), 3 lokaler om 820 kvm och 82 garageplatser; "
                   "mäklaren räknar i stället 120 lägenheter varav 16 hyresrätter. "
                   "Föreningen registrerades 2007. Bostaden bär andelen 0,907 %.",
  accounts_year="2025",
  forening=dict(sparande_kvm=359, skuld_kvm=5559, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="bruttoskuld 55,5 Mkr pa 9 984 kvm bostadsrattsyta; likvida medel "
                    "5,49 Mkr ger en nettoskuld pa cirka 5 010 kr/kvm, men "
                    "arsredovisningen anger inte nettot och bruttot star darfor kvar"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 559 kr (2024: 5 960 kr)"),
    ("Räntebärande skuld totalt", "55,5 Mkr (Stadshypotek, tre lån; 4,0 Mkr amorterat 2025)"),
    ("Soliditet", "84 %"),
    ("Räntekänslighet", "10 % (2024: 11 %)"),
    ("Sparande / kvm", "359 kr (2024: 323 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "552 kr (oförändrad sedan 2024)"),
    ("Årsavgifternas andel av intäkterna", "48 % – resten är hyror från lokaler, garage och "
     "hyresrätter"),
    ("Genomsnittsränta", "2,94 % vid årsskiftet"),
    ("Avgiftshöjning", "ingen 2025 och ingen beslutad för 2026"),
    ("Energiprestanda", "111 kWh/kvm/år, klass D"),
  ],
  maintenance_done="Huset är från 2004 och ingen av de fyra tunga posterna har nått sin "
                  "första cykel. Det som gjorts är löpande: rättning av de delar av taket som "
                  "hade felaktig konstruktion 2014–2015, omfogning av fasaden 2022, byte av "
                  "undercentral 2024 och en successiv renovering av avloppsledningarna i "
                  "garage- och källarplan sedan 2019. OVK är gjord 2019–2020 och 2025.",
  maintenance_plan="Underhållsplanen är nyupphandlad 2023 med startår 2024. För 2026 "
                 "planeras rensning av ventilationskanaler och ny OVK, stamspolning, fortsatt "
                 "utbyte av avloppsrör i källaren, renovering av garagerampen och digitala "
                 "porttelefoner. Föreningen avsatte 2,97 Mkr till underhållsfonden 2025, som "
                 "därmed står på 10,2 Mkr. Färg som släppt längs sockeln mot gården är noterad "
                 "för utredning.",
  view="Sjätte och översta våningen i hörnet av kvarteret vid Liljeholmskajen. Balkongen och "
       "hörnrummets fönster ser ut över en skogsklädd bergsknalle och kvarterets gröna "
       "innergård, och mot andra hållet över Liljeholmens nya bebyggelse. Mälaren och "
       "Årstavikens strandpromenad ligger ett kvarter bort.",
  light="<b>Högst upp i hörnläge</b>: fönster åt flera väderstreck, en lång balkong i söderläge "
       "som ingen bostad ligger ovanför, och en fransk balkong som ger köket ljus från ett "
       "tredje håll. Stora fönsterpartier i sällskapsytan. Det är precis den kombination er "
       "kravlista beskriver – sista våningen, mycket ljus och grönska i blickfånget.",
  light_rating="Utmärkt",
  light_short="Högst upp i hörnläge, söderbalkong utan något ovanför, fönster åt flera håll",
  condition="Välhållen och inflyttningsklar enligt annonsen och bilderna. Kök med köksö, "
        "ugn, spishäll, diskmaskin och fullstor kyl och frys i öppen planlösning mot "
        "vardagsrummet. Helkaklat badrum med dusch, vägghängd wc och egen tvättmaskin och "
        "torktumlare. Platsbyggda garderober och en rymlig klädkammare där avlopp redan är "
        "framdraget, så att den med föreningens godkännande kan bli en extra wc. "
        "Källarförråd hör till.",
  risks=[
    ("Registrerad som två rum och kök", "Medel", "Annonsen säljer en trea, men byråns "
     "faktaruta anger <b>2 rok enligt föreningens information</b>. Det andra sovrummet är "
     "alltså tillkommet efter att föreningen registrerade lägenheten. Det spelar ingen roll "
     "för boendet men väl för andrahandsvärdet och för vad en köpare tar över: fråga om "
     "ombyggnaden är godkänd av styrelsen och om väggen är anmäld."),
    ("En fjärdedel av lånen läggs om nu", "Låg", "16 Mkr av 55,5 Mkr hade konverteringsdag "
     "2026-09-30 till 3,90 %. Det är urvalets vanliga läge och här snarast en fördel – lånet "
     "var föreningens dyraste och läggs om i en lägre räntemiljö – men räntekänsligheten är "
     "10 %, så en procentenhet på hela lånestocken motsvarar en tiondel av avgiften."),
    ("Energiklass D och en lokal som sägs upp", "Låg", "111 kWh/kvm och år mot 85 för "
     "nybyggnadskravet. Deklarationen föreslår injustering och styrning av värme och "
     "ventilation, inga stora ingrepp. Efter räkenskapsårets slut har förskolan sagt upp sin "
     "lokal. Lokalhyrorna är 3,1 Mkr av föreningens 11,0 Mkr i intäkter; en vakans märks, "
     "men bär inte upp ekonomin."),
    ("Stor förening i nyproduktionsmiljö", "Låg", "Sex sammanbyggda hus och över hundra lägenheter i "
     "Liljeholmskajens täta 2000-talsbebyggelse. Det är en annan boendemiljö än "
     "innerstadens sekelskifte – med garage under gården och gemensam innergård i stället för "
     "stenstadens kvarter – och det är den miljön priset jämförs mot."),
  ],
  strengths=[
    "<b>Översta våningen i hörnläge</b>, med söderbalkong som ingen bostad ligger ovanför.",
    "<b>Stark förening</b>: 5 559 kr/kvm i skuld och sjunkande, 4,0 Mkr amorterat 2025, "
    "10 % räntekänslighet, sparande 359 kr/kvm och ingen avgiftshöjning 2025 eller 2026.",
    "<b>Låg avgift</b>: 3 863 kr för 87 kvm, med värme, vatten och kabel-tv.",
    "Föreningen äger marken och har breda intäkter – lokaler, garage och hyresrätter står "
    "för mer än hälften.",
    "Grönska i blickfånget från både balkong och hörnrum.",
    "Tvättmaskin och torktumlare i badrummet; förberett för en extra wc.",
    "Ett kvarter till Mälaren och Årstavikens strandpromenad, gångavstånd till Liljeholmens "
    "tunnelbana och tvärbana.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i Liljeholmskajens delmarknad, som handlas "
             "på en annan nivå än innerstaden. Det som talar upp är läget i huset – översta "
             "våningen, hörnet, söderbalkongen – och en förening som är starkare än "
             "urvalets typiska: låg skuld, stigande sparande och ingen aviserad höjning. Det "
             "som talar ned är att rumsantalet i föreningens register är två, och att huset "
             "är en av flera likartade nyproduktioner i området, så att utbudet är större än "
             "för en sekelskiftesvåning.",
  renovation="Ingen. Bostaden är i gott skick och huset från 2004 har ingen av de tunga "
             "posterna framför sig inom överskådlig tid. Den enda åtgärd som är värd att räkna "
             "på är den valfria: en extra wc i klädkammaren, där avloppet redan är framdraget, "
             "efter styrelsens godkännande.",
 ),

 dict(
  slug="pipersgatan16", added_on="2026-09-23", active=False, left_list_on="2026-09-29",
  name="Pipersgatan 16",
  district="Kungsholmen (Kungsklippan), Stockholm",
  heading="3 rok, 74 kvm, etage på våning 9 av 9 med terrass om 25 kvm",
  agent="Tradition (Jan Borild)",
  url_booli="https://www.booli.se/annons/5688042",
  url_agency="https://tradition.se/bostad/lagenhet/pipersgatan-16-9-av-9-tr-stockholm-"
             "obj18480_2139706506",
  asking_price=8600000, living_area=74, secondary_area=7, rooms="3", fee=9010, running_costs=550,
  fee_note=" + 40 kr/mån obligatoriskt bredband; hushållselen debiteras i efterskott med avgiften",
  floor="9 av 9 (etage)", lift="Ja – två hissar till våningsplanet",
  balcony="Ja – terrass om cirka 25 kvm i väster på det övre planet, varav 7 kvm inglasade "
          "och mätta som biarea, och balkong med förmiddagssol från sovrummet",
  build_year="1934",
  energy="G – primärenergital 217 kWh/kvm/år mot nybyggnadskravet 84 (specifik "
         "energianvändning 211). Fjärrvärme, tvåglasfönster. Radonmätning och OVK utförda; "
         "åtgärdsförslag lämnade. Deklarationen avser Diamanten 20 och är giltig till "
         "2030-08-05.",
  association="Brf Kungsklippan i Stockholm", org_number="702001-2253",
  land="Äganderätt – föreningen äger sina tolv fastigheter i kvarteren Bolinders, Diamanten "
       "och Stadsarkivet, förvärvade 1934–1936.",
  owns_land=True,
  association_size="Tolv flerbostadshus från 1934–1938 med 40 410 kvm bostadsrättsyta i "
                   "1031 bostadsrätter, och 47 lokaler om 4 124 kvm. Sveriges näst största "
                   "bostadsrättsförening. Bostaden bär andelen 0,17177 %.",
  accounts_year="2025",
  forening=dict(sparande_kvm=740, skuld_kvm=5573, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="bruttoskuld 225,2 Mkr pa 40 410 kvm bostadsrattsyta; likvida medel "
                    "10,5 Mkr ger en nettoskuld pa cirka 5 310 kr/kvm, men "
                    "arsredovisningen anger inte nettot och bruttot star darfor kvar. "
                    "Sparandet ar arsredovisningens 986 kr/kvm totalyta minus den "
                    "engangsaterbetalning av moms om 10,97 Mkr (246 kr/kvm) som ligger i "
                    "arets resultat -- den kommer inte igen"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 573 kr (2024: 4 873 kr, 2023: 4 504 kr)"),
    ("Räntebärande skuld totalt", "225,2 Mkr (Handelsbanken; 28 Mkr nyupptaget 2025 för "
     "stambytet)"),
    ("Indirekt nettoskuld för bostaden", "350 360 kr enligt mäklaren, räknat på andelstalet"),
    ("Soliditet", "34 %"),
    ("Räntekänslighet", "3,66 % (2024: 3,39 %)"),
    ("Sparande / kvm totalyta", "986 kr, varav 246 kr är en engångsåterbetalning av moms – "
     "740 kr utan den"),
    ("Årsavgift / kvm bostadsrättsyta", "1 529 kr (2024: 1 342 kr) – el, värme, vatten, "
     "bredband och kabel-tv ingår"),
    ("Årsavgifternas andel av intäkterna", "77,4 %"),
    ("Genomsnittsränta", "1,91 %; första villkorsändring 2027-09-30"),
    ("Avgiftshöjning", "13 % 2025 och 7 % 2026 – den senare ingår i annonsens avgift"),
    ("Energiprestanda", "217 kWh/kvm/år, klass G"),
  ],
  maintenance_done="Pipersgatan 16–18 var första etappen i föreningens stambyte och "
                  "stamrenoverades 2019–2020; badrummen gjordes då om i sin helhet. Hissarna i "
                  "huset renoverades 2022, trapphuset 2025, och fönsterpartierna lackades samma "
                  "år. Samtliga fastigheter fasadrenoverades 2008–2013. Fönster och "
                  "balkongdörrar byttes 1994, elsystemet moderniserades 1998–2001, och tak och "
                  "terrasser reparerades 2000–2002 och besiktades 2022. Radonmätning 2023, OVK "
                  "2025.",
  maintenance_plan="Underhållsplanen är upprättad 2017, sträcker sig till 2076 och uppdaterades "
                 "2025. Stambytet fortsätter i föreningens övriga hus: Kungsklippan 12–22 "
                 "2025–2027, Kungsbro Strand 17 och 19 2026–2027, 21 2027–2028 och 25 2028, "
                 "med entreprenörer för etapp 5 och 6 upphandlade. Det finansieras till "
                 "övervägande del med nya lån, och styrelsen skriver att den inte kan säga hur "
                 "stora lånen blir eller hur mycket avgiften påverkas. För 2026 planeras "
                 "därutöver plåtarbeten, trapphuset på Kungsholmsgatan och byte av "
                 "värmeväxlare i tre undercentraler.",
  view="Nionde och översta våningen i Kungsklippans höga funkishus. Från terrassen och "
       "balkongen ser man i alla väderstreck över Kungsholmens och Norrmalms takåsar mot "
       "city, och rakt ned på Rådhuset med dess tornhuv och den anlagda trädgården framför. "
       "Grönskan i vyn är den trädgården och enstaka trädkronor; resten är stad.",
  light="<b>Högst upp i etage</b>, i ett hus som når över kvarteret runt omkring: fönster och "
        "utgångar åt flera väderstreck, en terrass om cirka 25 kvm i väster med kvällssol och "
        "en balkong med förmiddagssol från sovrummet. Ingenting skymmer – det är urvalets "
        "mest ohindrade ljusinsläpp tillsammans med de andra vindsvåningarna.",
  light_rating="Utmärkt",
  light_short="Översta våningen i etage, västerterrass om 25 kvm och östbalkong, fri vy åt alla håll",
  condition="Välhållen och inflyttningsklar. Badrummet är stambytt 2019–2020 och helkaklat, "
            "med dusch, wc, kommod, tvättpelare, spotlights och golvvärme. Vardagsrum i delvis "
            "öppen planlösning mot köket, sovrum med garderober och utgång till balkongen. En "
            "invändig trappa leder till övre planet med ett stort rum, i dag sovrum, och "
            "utgången till terrassen. Källarförråd.",
  risks=[
    ("Bostaden är såld", "Kritisk", "Affären avslutades den 28 september 2026 till "
     "8 850 000 kr, 2,9 % över utgångspriset på 8 600 000 kr – 119 600 kr/kvm. Annonsen står i "
     "den sparade listan, men bostaden går inte att buda på och står nedtonad på sin plats i "
     "rangordningen. Slutpriset är nu en datapunkt i Östra Kungsholmen, samma pool som "
     "Kungsgatan 86 och Amarantergränd 1 värderas mot, och en av de observationer modellen "
     "prövas emot. Riskerna nedan står kvar som de skrevs – de gällde bostaden och gäller den "
     "fortfarande, men de är nu köparens och inte era."),
    ("Urvalets högsta avgift per kvadratmeter, och den stiger", "Hög", "9 010 kr i månaden "
     "för 74 kvm – 1 529 kr per kvm och år, efter höjningar om 13 % 2025 och 7 % 2026. En "
     "del av förklaringen är att el, värme, vatten, bredband och kabel-tv ingår, men bara en "
     "del: avgiften är ändå den som bär bostadens boendekostnad. Styrelsen skriver att "
     "kassaflödet efter investeringar är negativt så länge stambytet pågår, och nästa "
     "avgiftsbeslut fattas i november."),
    ("Ni betalar grannhusens stambyte", "Medel", "Ert hus var första etappen och är klart "
     "sedan 2020, men föreningen har elva hus till och programmet pågår till åtminstone "
     "2028. Skulden steg från 197 till 225 Mkr under 2025 – från 4 873 till 5 573 kr/kvm – "
     "och stambytet ska finansieras till övervägande del med nya lån. Styrelsen säger själv "
     "att den inte kan bedöma hur stora lånen blir. Räntekänsligheten är låg, 3,66 %, "
     "därför att avgiften är hög; det är skuldens riktning och inte dess nivå som är "
     "frågan."),
    ("Energiklass G", "Medel", "217 kWh/kvm och år mot 84 för nybyggnadskravet – skalans "
     "lägsta klass. Tvåglasfönster från 1994 i ett hus som når över alla grannar och tar "
     "vind från alla håll. Värmen ingår i avgiften, så det märks där och inte på en egen "
     "räkning."),
    ("Ett år med engångsintäkt", "Låg", "Årets resultat om 30,9 Mkr och sparandet om 986 kr "
     "per kvm bär en återbetalning av moms om 10,97 Mkr för åren 2017–2025. Den kommer inte "
     "igen; utan den är sparandet cirka 740 kr per kvm, vilket fortfarande är högt."),
    ("Sveriges näst största bostadsrättsförening", "Låg", "1031 lägenheter och 1354 "
     "medlemmar. Det ger breda axlar – en vakant lokal eller ett oväntat takbyte slås ut på "
     "40 000 kvm – men en enskild medlem har litet inflytande, och avgiftsbesluten styrs av "
     "ett program som omfattar tolv hus och inte bara ert."),
  ],
  strengths=[
    "<b>Högst upp i etage</b> med terrass om 25 kvm i väster och balkong i öster – fri utsikt "
    "åt alla håll över Kungsholmens tak och Rådhuset.",
    "<b>Huset är stambytt 2019–2020</b>, hissarna renoverade 2022 och trapphuset 2025; badrummet "
    "är nytt från stambytet.",
    "Föreningen äger marken och har låg snittränta, 1,91 %, med de första villkorsändringarna "
    "hösten 2027.",
    "Lågt utgångspris per kvm för läget: 116 200 kr.",
    "Centrala Kungsholmen, ett par kvarter från Rådhusets och Fridhemsplans tunnelbana och från "
    "Kungsholms strand.",
  ],
  price_reason="<b>Bostaden såldes den 28 september 2026 för 8 850 000 kr, 2,9 % över "
             "utgångspriset</b> – 119 600 kr/kvm, och går inte att buda på. Modellens "
             "bedömning redovisas i avsnittet om sålda objekt och är räknad utan bostadens egen "
             "affär i poolen; resonemanget nedan bortser från utfallet. "
             "Utgångspriset om 8,6 Mkr motsvarar 116 200 kr/kvm, lågt för Kungsholmen och "
             "för en etage högst upp med terrass. Det som talar upp är just läget i huset – "
             "översta våningen, terrass och utsikt åt alla håll – och ett stambytt hus. Det "
             "som talar ned är avgiften: 9 010 kr i månaden sänker vad en köpare kan betala "
             "för själva bostaden, och föreningens skuld stiger så länge stambytet i de "
             "övriga husen pågår.",
  renovation="Ingen. Badrummet är nytt från stambytet 2019–2020 och bostaden är "
             "inflyttningsklar. Köket fungerar som det är.",
 ),

 # -- tillkomna med listlasningen 24 september 2026
 dict(
  slug="fabrikorvagen20", added_on="2026-09-24", active=False, left_list_on="2026-09-29",
  name="Fabrikörvägen 20",
  district="Nacka Strand (Sicklaön), Nacka",
  heading="4 rok (disponeras som 3), 106 kvm, våning 5 av 7 – sjöutsikt över Stockholms inlopp",
  agent="Svensk Fastighetsförmedling (Christopher Storm)",
  url_booli="https://www.booli.se/annons/6281149",
  url_agency="https://www.svenskfast.se/bostadsratt/stockholm/nacka/nacka-strand/sicklaon/"
             "nacka-strand/fabrikorvagen/470258/",
  asking_price=None, living_area=106, secondary_area=0, rooms="4", fee=6381, running_costs=170,
  fee_note=" – värme, vatten, tv, telefoni och fiber ingår; driftkostnaden är hushållsel",
  floor="5 av 7", lift="Ja – hissarna moderniserade 2025",
  balcony="Ja – stor balkong från matplatsen, mot vattnet",
  build_year="2000 (första inflyttning april 2000)",
  energy="E – primärenergital 129 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 125). Fjärrvärme. OVK utförd, radonmätning inte utförd vid "
         "deklarationen; åtgärdsförslag lämnade. Deklarationen omfattar föreningens fyra hus "
         "och är giltig till 2030-02-13.",
  association="Brf Gustafshög 1, Nacka Strand", org_number="769604-6999",
  land="Äganderätt – föreningen äger fastigheten Nacka Sicklaön 369:38.",
  owns_land=True,
  association_size="67 bostadsrätter om 6 656 kvm i fyra hus på Fabrikörvägen 12–20, med "
                   "första inflyttning i april 2000. Inga lokaler och inga hyresrätter utöver "
                   "förråd. Föreningen har 6,9 % av gemensamhetsanläggningen Torggaraget, som "
                   "ger den 68 garageplatser.",
  accounts_year="2025",
  forening=dict(sparande_kvm=177, skuld_kvm=5589, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="bruttoskuld 37,2 Mkr pa 6 656 kvm bostadsrattsyta; likvida medel "
                    "2,36 Mkr ger en nettoskuld pa cirka 5 234 kr/kvm, men "
                    "arsredovisningen anger inte nettot och bruttot star darfor kvar"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 589 kr (oförändrad sedan 2024; 5 586 kr "
     "2022–2023)"),
    ("Räntebärande skuld totalt", "37,2 Mkr (Stadshypotek 12,0 Mkr, Swedbank 25,2 Mkr); "
     "5,6 Mkr amorterat sedan 2014, inget under 2024–2025"),
    ("Soliditet", "76 %"),
    ("Räntekänslighet", "7,8 % (2024: 7,9 %)"),
    ("Sparande / kvm", "177 kr (2024: 165 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "720 kr (oförändrad sedan 2024; 655 kr 2023)"),
    ("Årsavgifternas andel av intäkterna", "89 % – resten är garage och förråd"),
    ("Genomsnittsränta", "cirka 2,6 % vid årsskiftet (beräknad av oss ur not 7); lånen "
     "löper på 1,20–4,34 %"),
    ("Avgiftshöjning", "ingen planerad för 2026"),
    ("Energiprestanda", "129 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Husen är från 2000 och ingen av de fyra tunga posterna har nått sin "
                  "första cykel. Hissarna i samtliga fyra hus moderniserades 2025 av Kone – "
                  "frekvensstyrning, styrdatorer, dörrstyrning och nödtelefoner – och samtliga "
                  "stammar spolades samma år. Spolning är underhåll och inte ett stambyte.",
  maintenance_plan="Föreningen har en underhållsplan som uppdateras årligen, men "
                 "årsredovisningen redovisar inte dess innehåll. Fonden för yttre underhåll "
                 "stod på 3,48 Mkr vid årsskiftet, med en årlig avsättning om 75 000 kr. "
                 "Mäklarens enda uppgift om kommande underhåll gäller hissarna, som nu är "
                 "gjorda.",
  view="Femte våningen av sju i sluttningen ovanför Nacka Strands kaj. Från köket, matplatsen "
       "och balkongen ser man ut över Stockholms inlopp – farleden, Waxholmsbåtarna och den "
       "skogklädda stranden på andra sidan – med tallar i förgrunden. Vardagsrummets långa "
       "fönstervägg vetter mot grönska och har ingen insyn. Nyckelvikens naturreservat ligger "
       "tio minuters promenad bort.",
  light="<b>Fönster åt tre håll</b> på femte våningen av sju: kök och matplats mot vattnet, "
        "vardagsrummets fönstervägg mot tallar och grönska, och sovrummen åt ett tredje håll med "
        "ett vinklat hörnfönster. Framför fönstren ligger vatten och trädkronor, inte en fasad, "
        "och bilderna visar solfläckar långt in i vardagsrummet. Det som håller betyget under "
        "toppen är läget i huset – två våningar ligger ovanför – och att vattnet vid Nacka "
        "Strand ligger åt norr; byrån anger inga väderstreck och planritningen saknar nordpil.",
  light_rating="Mycket god",
  light_short="Våning 5 av 7, fönster åt tre håll mot vatten och tallar – sjösidan åt norr",
  condition="Välhållen, med ljusa ytskikt och ekparkett. Bostaden har varit en fyra och "
            "disponeras i dag som en stor trea, med vardagsrum och matplats i ett; en alternativ "
            "planlösning med tre sovrum finns ritad. Kök med gott om skåp, diskmaskin och ugn och "
            "mikro i högskåp, och matplats vid fönstret mot balkongen. Två badrum: det ena från "
            "hallen med badkar, wc och kommod, det andra från det stora sovrummet med dusch och "
            "wc. Kök och badrum ser på bilderna ut att vara av husets ursprungliga standard. "
            "Förråd i källaren.",
  risks=[
    ("Kommunens planer för Berget och Fabrikörvägen", "Medel", "Nacka kommun arbetar med en "
     "detaljplan för Berget och med en ombyggnad av själva Fabrikörvägen; granskningen av "
     "detaljplanen är flyttad till fjärde kvartalet 2026. Mäklaren uppmanar köpare att kontakta "
     "kommunen. Förtätning i sluttningen kan påverka både utsikt och byggtrafik under flera år – "
     "fråga vad planen tillåter framför just nummer 20."),
    ("Lågt sparande och en liten underhållsfond", "Medel", "Sparandet är 177 kr/kvm och fonden "
     "för yttre underhåll 3,48 Mkr, med en avsättning om 75 000 kr om året. Husen är 26 år och "
     "har inte gjort någon av de fyra tunga posterna; fasad, fönster och tak närmar sig sina "
     "första cykler under de kommande femton åren, och underhållsplanens innehåll redovisas "
     "inte. Begär planen."),
    ("Skulden amorteras inte", "Låg", "Lånen har legat still på 37,2 Mkr sedan 2024. "
     "Räntekänsligheten är 7,8 %, och 14,6 Mkr av lånen får nya villkor under 2026 – det "
     "dyraste, 6,3 Mkr till 4,34 %, i slutet av september och alltså i en lägre räntemiljö än "
     "när det lades."),
    ("Utanför tullarna, utan spårtrafik ännu", "Låg", "Buss till Slussen på omkring tio "
     "minuter och Sjövägen över vattnet. Den blå linjens Nackagren är planerad till 2030. Priset "
     "jämförs mot Nacka Strands egen delmarknad och inte mot innerstaden."),
    ("Energiklass E", "Låg", "129 kWh/kvm och år mot 85 för nybyggnadskravet. Värmen ingår i "
     "avgiften, så det märks där och inte på en egen räkning."),
  ],
  strengths=[
    "<b>Sjöutsikt över Stockholms inlopp</b> från kök, matplats och en stor balkong, med tallar "
    "i förgrunden och ingen insyn.",
    "<b>Fyra rum på 106 kvm med två badrum</b> – i dag en rymlig trea som kan bli en fyra igen.",
    "Föreningen äger sin mark, har räntekänslighet 7,8 % och planerar ingen avgiftshöjning för "
    "2026.",
    "Avgiften inkluderar värme, vatten, tv, telefoni och fiber.",
    "Hissarna moderniserade 2025, garageplats i Torggaraget.",
    "Nacka Strands kaj, Nyckelvikens naturreservat och båten till stan på promenadavstånd.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i Nacka Strands delmarknad, som handlas på en "
             "annan nivå än innerstaden. Det som talar upp är sjöutsikten, ytan och de två "
             "badrummen, och en förening som äger sin mark. Det som talar ned är "
             "kök och badrum av husets ursprungliga standard, en skuld över materialets median "
             "som inte amorteras, ett läge utan spårtrafik förrän 2030, och kommunens "
             "förtätningsplaner i sluttningen.",
  renovation="Ingen nödvändig. Kök och badrum fungerar men ser ut att vara husets ursprungliga "
             "från 2000; ett nytt kök är den åtgärd som lyfter bostaden mest. Att återskapa det "
             "fjärde rummet är en vägg i vardagsrummet.",
 ),

 dict(
  slug="ekedalsgatan10", added_on="2026-09-24", active=False, left_list_on="2026-10-01",
  name="Ekedalsgatan 10",
  district="Kungsholmen (Stadshagen), Stockholm",
  heading="3 rok, 74 kvm, våning 7 av 16 – nyproduktion med tillträde 2027",
  agent="Diplomat Fastighetsmäkleri",
  url_booli="https://www.booli.se/annons/6281045",
  url_agency="https://www.diplomatmakleri.se/ekedalsterrassen",
  asking_price=8150000, fast_pris=True, living_area=74, secondary_area=0, rooms="3", fee=4813,
  running_costs=None,
  fee_note=" – preliminär, ur byggherrens prislista 2026-08-18",
  floor="7 av 16", lift="Ja",
  balcony="Ja – indragen hörnbalkong om 6 kvm med glasräcke",
  build_year="2026 (nyproduktion; byggstart tredje kvartalet 2024, tillträde från andra "
             "kvartalet 2027)",
  energy="Ingen energideklaration – huset är inte färdigställt.",
  association="Brf Ekedalsterrassen", org_number="Ej redovisat",
  land="<b>Ej redovisat</b> – varken prospekt, bofaktablad, prislista, stadgar eller mäklarens "
       "sida anger om föreningen äger marken eller innehar den med tomträtt. Grundkravet räknas "
       "därför inte som uppfyllt förrän det är besvarat.",
  owns_land=False,
  association_size="77 bostadsrätter om 4 653 kvm i ett punkthus om 16–17 våningar, med "
                   "garage och källarförråd. Byggherre är Gillöga.",
  accounts_year="— (nyproduktion; varken ekonomisk plan eller kostnadskalkyl är publicerad)",
  forening=dict(skuld_kvm=None, kalla="annons",
                anm="prospektet sager bara att foreningen far en lag skuldsattning; nagon "
                    "kostnadskalkyl eller ekonomisk plan ar inte publicerad"),
  key_figures=[
    ("Insats (fast pris)", "8 150 000 kr – 110 135 kr/kvm"),
    ("Månadsavgift enligt prislistan", "4 813 kr – 780 kr per kvm och år"),
    ("Föreningens skuld", "ej publicerad; prospektet anger ”låg skuldsättning”"),
    ("Bostadsrätter", "77 om 4 653 kvm"),
    ("Tillträde", "från andra kvartalet 2027"),
  ],
  maintenance_done="Huset är under uppförande.",
  maintenance_plan="Ingen underhållsplan är publicerad; en nybildad förening upprättar sin "
                 "plan efter färdigställandet. Inga tunga poster är aktuella på decennier – det "
                 "som kommer först är garantibesiktningen.",
  view="Sjunde våningen i ett nytt punkthus om sexton våningar ovanför Lindhagen. Hörnet vetter "
       "åt sydväst och sydost enligt planritningens nordpil. Byggherrens visualiseringar visar "
       "utsikt över Stadshagens och Lindhagens kontors- och bostadskvarter och spårområdet, med "
       "stadens siluett längre bort och en skogklädd bergsknalle intill huset. Alla bilder är "
       "visualiseringar – ingen är tagen ur bostaden.",
  light="<b>Hörnläge åt söder</b>: kök och vardagsrum längs en fönstervägg i sydväst, båda "
        "sovrummen mot sydost och en indragen hörnbalkong med glasräcke i det södra hörnet. "
        "Sjunde våningen ligger i höjd med grannkvarterens kontorstak, så utblicken är öppen men "
        "inte fri åt alla håll. Bedömningen vilar på planritningen och visualiseringar, "
        "eftersom huset inte är byggt.",
  light_rating="Mycket god",
  light_short="Hörnläge åt sydväst och sydost på våning 7 av 16 – bedömt ur ritning och "
              "visualiseringar",
  condition="Nyproduktion. Standardutförandet för plan 1–11: ekgolv, kök från Marbodal med "
            "vitvaror från Miele i öppen planlösning mot vardagsrummet, helkaklat badrum med "
            "dusch, wc och kombimaskin, och två sovrum varav det ena är ritat som arbetsrum. "
            "Förråd i källaren. Materialbeskrivningen är preliminär.",
  risks=[
    ("Föreningens ekonomi är okänd", "Hög", "Varken ekonomisk plan eller kostnadskalkyl är "
     "publicerad; prospektet säger bara att föreningen får <i>'en låg skuldsättning'</i>. "
     "Avgiften i prislistan är byggherrens kalkyl och inte ett beslut av en förening med "
     "historik. Begär kostnadskalkylen och fråga om grundbelåningen per kvm, vilken ränta "
     "kalkylen räknar med och hur länge den är bunden."),
    ("Markens upplåtelse är inte redovisad", "Hög", "Inget av dokumenten säger om föreningen "
     "äger marken eller innehar den med tomträtt, och det är ert grundkrav. Det ska vara "
     "besvarat innan ett förhandsavtal skrivs."),
    ("Fast pris och förhandsavtal – ingen budgivning", "Medel", "Bostaden säljs till fast "
     "insats från säljstarten den 27 september 2026, efter förhandsavtal. Tillträdet ligger "
     "mer än ett halvår bort, och under tiden bär ni marknadsrisken och kostnaden för ert "
     "nuvarande boende."),
    ("Nyproduktionspåslaget", "Medel", "Insatsen är 110 135 kr/kvm. Nyproduktion säljs ofta "
     "med ett påslag som andrahandsmarknaden inte betalar tillbaka, och modellen värderar "
     "bostaden just som ett andrahandsköp i kvarteret."),
    ("Nybildad förening", "Medel", "De första årens beslut om avgift, amortering och underhåll "
     "fattas av en styrelse utan historik, och garantibesiktningen två år efter färdigställandet "
     "är tillfället att få byggfel åtgärdade på byggherrens bekostnad."),
  ],
  strengths=[
    "Nyproduktion: inget underhåll framför föreningen på decennier.",
    "Hörnläge åt söder på sjunde våningen, med hörnbalkong och fönster i två väderstreck.",
    "Gemensam takterrass med utsikt över Riddarfjärden och Mälaren.",
    "Avgift 4 813 kr för 74 kvm enligt prislistan.",
    "Nära Hornsbergs strand, Lindhagensplan och tunnelbanan vid Stadshagen och Fridhemsplan.",
  ],
  price_reason="Insatsen 8 150 000 kr är satt av byggherren och motsvarar 110 135 kr/kvm. "
             "Modellen värderar bostaden mot slutpriser i sitt kvarter, som ett andrahandsköp, "
             "och det är den jämförelsen som behövs: vad bostaden sannolikt är värd när den står "
             "färdig. Det som talar upp är nyskicket, hörnläget åt söder och höjden. Det som "
             "talar ned är att föreningens ekonomi och markens upplåtelse inte är redovisade, "
             "och att nyproduktion ofta säljs med ett påslag mot det andrahandsmarknaden sedan "
             "betalar.",
  renovation="Ingen. Bostaden är nyproduktion.",
 ),

 # -- tillkommen med listlasningen 24 september 2026, senare samma dag
 dict(
  slug="argangsgatan1", added_on="2026-09-24", active=False, left_list_on="2026-10-08",
  name="Årgångsgatan 1",
  district="Liljeholmskajen (Hägersten-Liljeholmen), Stockholm",
  heading="4 rok, 108 kvm, våning 17 av 23 – frontläge mot Årstaviken med inglasad balkong",
  agent="Svenska Mäklarhuset (Kristoffer Pettersson)",
  url_booli="https://www.booli.se/bostad/4042456",
  url_agency="https://svenskamaklarhuset.se/objekt/obj5pdw8dh2kw4d9p9jb5-argangsgatan-1-17-tr-"
             "liljeholmskajen/",
  asking_price=11495000, living_area=108, secondary_area=0, rooms="4", fee=6673,
  running_costs=879,
  fee_note=" – värme och kallvatten ingår; el och varmvatten debiteras efter mätning på "
           "avin, och Telias tv och bredband tillkommer med 150 kr/mån",
  floor="17 av 23", lift="Ja",
  balcony="Ja – inglasad balkong längs hela framsidan, mot Årstaviken",
  build_year="2016 (värdeår; JM, energideklarationen anger nybyggnadsår 2014)",
  energy="D – primärenergital 101 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 90). Fjärrvärme, FTX-ventilation och solceller på låghusets tak. "
         "OVK utförd, radonmätning inte utförd; inga åtgärdsförslag. Giltig till 2029-06-16.",
  association="Brf Kajen 5, Liljeholmskajen", org_number="769621-9224",
  land="Äganderätt – föreningen äger fastigheten Lagringen 1.",
  owns_land=True,
  association_size="193 bostadsrätter om 15 679 kvm och två lokaler om 317 kvm, i ett höghus om "
                   "24 våningar och en lågdel kring en gemensam gård. Äkta förening, "
                   "registrerad 2013. Garaget i bergrummet ägs av Parkando och hyrs utan kö.",
  accounts_year="2025",
  forening=dict(sparande_kvm=285, skuld_kvm=8751, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="bruttoskuld 137,2 Mkr pa 15 679 kvm bostadsrattsyta; likvida medel "
                    "7,6 Mkr ger en nettoskuld pa cirka 8 266 kr/kvm, men arsredovisningen "
                    "anger inte nettot -- maklarens 837 548 kr per lagenhet ar forvaltarens "
                    "uppgift -- och bruttot star darfor kvar. Sparandet ar raknat pa totalytan"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 751 kr (2024: 8 980 kr; 2022: 9 376 kr)"),
    ("Räntebärande skuld totalt", "137,2 Mkr hos Stadshypotek i fyra lån; 3,6 Mkr amorterat "
     "under 2025, och föreningen räknar med 121,7 Mkr om fem år"),
    ("Soliditet", "87 %"),
    ("Räntekänslighet", "9,63 % (2024: 9,92 %)"),
    ("Sparande / kvm totalyta", "285 kr (2024: 218 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "908 kr (oförändrad sedan 2024; sänkt 3 % "
     "2025-01-01 och oförändrad för 2026)"),
    ("Årsavgifternas andel av intäkterna", "74,7 % – resten är lokalhyror, "
     "vidaredebiterad el och vatten, och bredband"),
    ("Genomsnittsränta", "3,39 % vid årsskiftet; lånen löper på 2,59–4,08 %"),
    ("Fond för yttre underhåll", "18,5 Mkr, med en avsättning om 3,6 Mkr om året"),
    ("Avgiftshöjning", "ingen – avgifterna lämnas oförändrade för 2026"),
    ("Energiprestanda", "101 kWh/kvm/år, klass D"),
  ],
  maintenance_done="Huset är från 2016 och ingen av de fyra tunga posterna har nått sin "
                  "första cykel. Det som gjorts är löpande: OVK, sprinkler- och "
                  "brandskyddsbesiktningar, spolning av stammar och värmeväxlare 2024, nytt "
                  "trädäck på gården och ommålning av trä på de oinglasade balkongerna 2025, "
                  "solceller på låghusets tak 2022.",
  maintenance_plan="Underhållsplanen upprättades 2019, uppdaterades 2021 och sträcker sig till "
                 "2069. Det som ligger för 2026 är småposter – entrédörren på Årgångsgatan 1, "
                 "klinker i trapphus, målning av ståldörrar, OVK och trädgårdsarbete. Fonden "
                 "för yttre underhåll är 18,5 Mkr och föreningen avsätter 3,6 Mkr om året.",
  view="Frontläge på sjuttonde våningen i höghuset vid kajkanten. Från balkongen och vardagsrummet "
       "ser man rakt ut över Årstaviken mot Tantolunden och Södermalms siluett, och från "
       "köket och vardagsrummets sidofönster Årstabroarna, den skogklädda Årsta holme och "
       "Årstaskogens strand. Nedanför ligger kajpromenaden, badbryggorna och båtlivet. "
       "Sovrummen på långsidan ser delvis in mot grannkvarterets höghus.",
  light="<b>Fönster åt två håll</b> på sjuttonde våningen: framsidan rakt ut över Årstaviken "
        "genom en inglasad balkong i hela lägenhetens bredd, och långsidan med stora fönster i "
        "vinkel från vardagsrum och kök mot Årstabroarna och vattnet. Framför de sociala "
        "rummen ligger öppet vatten och ingenting annat. Det som håller betyget under toppen "
        "är att balkongen har morgonsol – framsidan vetter alltså åt öster och inte åt söder – "
        "att den djupa, inglasade balkongen skuggar vardagsrummets framsida, och att sovrummen "
        "på långsidan ser mot grannhöghuset. Planritningen saknar nordpil.",
  light_rating="Mycket god",
  light_short="Våning 17 av 23, fönster åt två håll, öppet vatten framför – framsidan åt öster",
  condition="Välhållen och i husets ursprungliga, genomgående standard från 2016: "
            "ekparkett, vita släta köksluckor med vitvaror från Siemens – två kyl/frys, "
            "induktionshäll, inbyggd ugn och mikro – och en matplats för sex till åtta vid "
            "fönstret mot vattnet. Tre sovrum längs en korridor med gott om garderober och en "
            "klädkammare. Två helkaklade badrum: det större med tvättmaskin och torktumlare, det "
            "mindre med dusch och wc. Säkerhetsdörr, källarförråd.",
  risks=[
    ("Skulden är över materialets median", "Medel", "8 751 kr/kvm i bruttoskuld, men den "
     "sjunker – 9 376 kr 2022 – och föreningen amorterar 3,6 Mkr om året mot 121,7 Mkr om fem "
     "år. Räntekänsligheten är 9,63 %: en procentenhet högre snittränta kräver nästan en "
     "tiondel högre avgift."),
    ("Ett lån om 34,0 Mkr fick nya villkor i mars 2026", "Låg", "Det dyraste lånet, 4,08 %, "
     "villkorsändrades 2026-03-30 i en lägre räntemiljö än när det lades; nästa förfaller "
     "2027. Fråga vilken ränta det fick."),
    ("Fastighetsavgiften kommer 2031", "Låg", "Föreningen är befriad från kommunal "
     "fastighetsavgift de första femton åren från värdeåret 2016. Därefter tillkommer den – "
     "en känd post, men en som inte syns i dagens avgift."),
    ("El och varmvatten ingår inte i avgiften", "Låg", "De mäts per lägenhet och debiteras på "
     "avin; mäklaren anger 6 000 kr om året i el för två personer. Tillsammans med Telias "
     "obligatoriska 150 kr/mån är den verkliga månadskostnaden högre än annonsens avgift."),
    ("Stor förening i ett höghus", "Låg", "193 lägenheter och ett höghus om 24 våningar med "
     "sprinkler, räddningshiss och FTX. Kostnaden för tekniken delas på många, men den är "
     "också mer än i ett lågt hus – och en stor förening är långsam att ändra."),
  ],
  strengths=[
    "<b>Frontläge över Årstaviken på sjuttonde våningen</b> – Tantolunden, Södermalm och "
    "Årstabroarna, med ingenting framför.",
    "<b>Inglasad balkong i hela lägenhetens bredd</b>, med infravärme, el och belysning: ett "
    "extra rum större delen av året.",
    "Fyra rum på 108 kvm med två badrum och tre riktiga sovrum.",
    "Föreningen äger sin mark, amorterar 3,6 Mkr om året, har en underhållsfond om 18,5 Mkr och "
    "sänkte avgiften 2025.",
    "Huset är från 2016: inga tunga underhållsposter på decennier.",
    "Tunnelbana, tvärbana och pendeltåg vid Liljeholmen; badbrygga och kajpromenad nedanför "
    "huset.",
  ],
  price_reason="Utgångspriset 11 495 000 kr motsvarar 106 400 kr/kvm och ligger strax under "
             "ramen. Det som talar upp är höjden och utsikten över Årstaviken, ytan med tre "
             "sovrum och två badrum, och ett hus från 2016 utan underhåll framför sig. Det som "
             "talar ned är en förening med skuld över materialets median och en avgift som inte "
             "täcker el och varmvatten, att framsidan vetter åt öster, och att Liljeholmskajen "
             "prissätts som en egen delmarknad utanför tullarna och inte som innerstaden.",
  renovation="Ingen. Kök och badrum är husets ursprungliga från 2016 och i gott skick.",
 ),

 # -- tillkomna med listlasningen 25 september 2026
 dict(
  slug="lillavasterbron10", added_on="2026-09-25", active=False, left_list_on="2026-10-08",
  name="Lilla Västerbron 10",
  district="Kungsholmen (Marieberg), Stockholm",
  heading="4 rok, 96 kvm, våning 7 av 7 – högst upp vid Rålambshovsparken, med stor "
          "västerbalkong",
  agent="Alicia Edelman (Vendela Lundmark)",
  url_booli="https://www.booli.se/bostad/3987722",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/lilla-vasterbron-10-stockholm-"
             "obj5pdwfkx2l8ntnrqdbj",
  asking_price=9995000, living_area=96, secondary_area=0, rooms="4", fee=5415,
  running_costs=792,
  fee_note=" – värme och vatten ingår; hushållselen mäts per lägenhet och debiteras på "
           "avin, och Tele2:s tv och bredband tillkommer med 131 kr/mån",
  floor="7 av 7", lift="Ja",
  balcony="Ja – stor balkong i västläge från köket, mot innergården",
  build_year="2009",
  energy="D – primärenergital 90 kWh/kvm/år mot nybyggnadskravet 75 (specifik "
         "energianvändning 106). Fjärrvärme och frånluftsventilation. Varken OVK eller "
         "radonmätning var utförd vid deklarationen; åtgärdsförslag lämnade. Giltig till "
         "2031-06-17.",
  association="Brf Snöflingan 2, Kungsholmen", org_number="769615-2474",
  land="Äganderätt – föreningen äger fastigheten Snöflingan 4.",
  owns_land=True,
  association_size="77 bostadsrätter om 5 682 kvm och en lokal om 73 kvm i ett hus om sju "
                   "våningar, färdigställt 2009. Äkta förening, registrerad 2006. Garage om 49 "
                   "platser, gemensamhetslokal och gästlägenhet delas med grannföreningarna "
                   "Snöflingan 1 och 3 i gemensamhetsanläggningar.",
  accounts_year="2025",
  forening=dict(sparande_kvm=139, skuld_kvm=8518, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="bruttoskuld 48,4 Mkr pa 5 682 kvm bostadsrattsyta; kassa, "
                    "transaktions- och rantekonto om 2,33 Mkr ger en nettoskuld pa cirka "
                    "8 108 kr/kvm, men arsredovisningen anger inte nettot -- maklarens "
                    "754 279 kr ar en andelsberakning -- och bruttot star darfor kvar"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 518 kr (2024: 8 694 kr; 2022: 9 011 kr)"),
    ("Räntebärande skuld totalt", "48,4 Mkr i fyra lån hos Swedbank och Handelsbanken; "
     "1,0 Mkr amorterat under 2025, och föreningen räknar med 44,4 Mkr om fem år"),
    ("Soliditet", "82 %"),
    ("Räntekänslighet", "9,85 % (2024: 10,44 %)"),
    ("Sparande / kvm totalyta", "139 kr (2024: 115 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "865 kr (2024: 833 kr)"),
    ("Årsavgifternas andel av intäkterna", "75,5 %"),
    ("Genomsnittsränta", "3,05 % vid årsskiftet; lånen löper på 2,57–3,40 %"),
    ("Fond för yttre underhåll", "2,0 Mkr"),
    ("Avgiftshöjning", "ingen planerad för 2026"),
    ("Energiprestanda", "90 kWh/kvm/år, klass D"),
  ],
  maintenance_done="Huset är från 2009 och ingen av de fyra tunga posterna har nått sin "
                  "första cykel. Det som gjorts är löpande: samtliga hissar renoverade och "
                  "varmvattentillförseln genomgången 2024, nya avvattningssystem på taken "
                  "2023–2024, ventilationsaggregat i garaget och laddstationer.",
  maintenance_plan="Underhållsplanen upprättades 2012, uppdaterades 2025 och sträcker sig "
                 "till 2059. Mäklaren har kontrollerat med föreningen att inga större "
                 "arbeten är planerade under 2026 – det enda är ett nytt torkskåp. Fonden för "
                 "yttre underhåll är 2,0 Mkr.",
  view="Sjunde och översta våningen på Kungsholmens västspets. Vardagsrummet och det tredje "
       "sovrummet vetter mot grannhusen i kvarteret, och mellan dem öppnar sig "
       "Rålambshovsparkens trädkronor mot Riddarfjärden, Västerbron och Högalidskyrkans "
       "tornpar på Södermalm. Köket, de två andra sovrummen och balkongen ser ut över "
       "grannhusens lägre tak mot hotellet vid Lilla Västerbron och Essingeleden.",
  light="<b>Genomgående och högst upp</b>: vardagsrummets fönsterband och det tredje "
        "sovrummet åt ena hållet, kök, två sovrum och en stor balkong åt väster åt det andra, "
        "och ingen våning ovanför. Det som håller betyget under toppen är vad som står framför "
        "vardagsrummet – grannkvarterets hus, med parken och vattnet i en glipa mellan dem – "
        "och att balkongsidan ser ut över grannhusens tak mot ett hotell. Båda sidorna ligger "
        "högre än det som står framför dem, så himlen är öppen, och balkongen har kvällssol.",
  light_rating="Mycket god",
  light_short="Översta våningen, genomgående – grannhus framför, parken och vattnet i en "
              "glipa, balkong åt väster",
  condition="Välhållen och i husets ursprungliga standard från 2009: kök med träluckor, mörk "
            "kaklad väggpanel och fullständig maskinell utrustning, och matplats vid fönstret "
            "mot balkongen. Tre sovrum, varav det största med garderobsvägg bakom speglade "
            "skjutdörrar, och en klädkammare. Helkaklat badrum med badkar, dusch, tvättmaskin "
            "och torktumlare, och en separat gäst-wc.",
  risks=[
    ("Skulden är över materialets median", "Medel", "8 518 kr/kvm i bruttoskuld, men den "
     "sjunker långsamt – 9 011 kr 2022 – och föreningen räknar med 44,4 Mkr om fem år. "
     "Räntekänsligheten är 9,85 %: en procentenhet högre snittränta kräver en knapp tiondel "
     "högre avgift."),
    ("Ett lån om 11,5 Mkr fick nya villkor i februari 2026", "Låg", "Det var bundet till "
     "2,68 % och villkorsändrades 2026-02-25; övriga tre löper till 2027–2028. Fråga vilken "
     "ränta det fick."),
    ("Litet sparande och en liten fond", "Låg", "Sparandet är 139 kr/kvm och fonden för "
     "yttre underhåll 2,0 Mkr. Huset är 17 år och de tunga posterna ligger decennier bort, "
     "men det är de åren fonden ska byggas upp."),
    ("Gemensamhetsanläggningar med grannar och ett hotell", "Låg", "Garage, gård, "
     "undercentral och gemensamhetslokal ägs i fem anläggningar tillsammans med "
     "Snöflingan 1 och 3 och hotellfastigheten intill. Kostnaderna fördelas efter andelstal, "
     "och besluten fattas inte av föreningen ensam."),
    ("Förlust efter bytet till K3", "Låg", "Resultatet var −1,9 Mkr, i huvudsak högre "
     "avskrivningar sedan föreningen gick över till K3. Det är bokföring och inte kassaflöde, "
     "och styrelsen planerar ingen avgiftshöjning."),
  ],
  strengths=[
    "<b>Översta våningen, genomgående</b>, med Rålambshovsparken, Riddarfjärden och "
    "Västerbron mellan grannhusen från vardagsrummet.",
    "<b>Stor balkong i västläge</b> direkt från köket, med kvällssol.",
    "Fyra rum på 96 kvm med tre sovrum, badrum och gäst-wc.",
    "Föreningen äger sin mark, amorterar och planerar ingen avgiftshöjning för 2026.",
    "Huset är från 2009: inga tunga underhållsposter på decennier.",
    "Rålambshovsparken, Smedsuddsbadet och Norr Mälarstrand nedanför huset.",
  ],
  price_reason="Utgångspriset 9 995 000 kr motsvarar 104 100 kr/kvm. Det som talar upp är "
             "läget högst upp nära parken och vattnet, tre sovrum och gäst-wc, och ett hus "
             "från 2009 utan tunga underhållsposter framför sig. Det som talar ned är en "
             "förening med skuld över materialets median och en avgift som inte täcker el, "
             "tv och bredband, och ett kök och badrum i husets ursprungliga standard.",
  renovation="Ingen nödvändig. Kök och badrum är husets ursprungliga från 2009 och i gott "
             "skick.",
 ),

 dict(
  slug="skoldgatan5", added_on="2026-09-25", active=False, left_list_on="2026-10-16",
  name="Sköldgatan 5",
  district="Södermalm (Zinkensdamm), Stockholm",
  heading="3 rok, 78 kvm, våning 5 av 7 – inglasad söderbalkong, nära Tantolunden",
  agent="HusmanHagberg (Jerry Johnsson)",
  url_booli="https://www.booli.se/bostad/709503",
  url_agency="https://www.husmanhagberg.se/objekt/skoldgatan-5-sodermalm-zinkensdamm/"
             "OBJ5PZ4SQS3DVKZ7XFQB1/",
  asking_price=7495000, living_area=78, secondary_area=0, rooms="3", fee=4153,
  running_costs=None,
  fee_note=" – värme, vatten, bostadsrättstillägg, bredband och tv ingår; hushållselen mäts "
           "per lägenhet och debiteras på avin",
  floor="5 av 7", lift="Ja",
  balcony="Ja – inglasad balkong i söderläge från vardagsrummet, mot gården",
  build_year="1990",
  energy="B enligt deklarationen 2024-05-28 (mäklarens faktaruta och årsredovisningen); den "
         "publicerade deklarationen är den tidigare, giltig till 2028-01-04, med 49 kWh/kvm/år "
         "mot kravet 50. Bergvärme sedan 2013 med solceller på taket, FTX-ventilation. OVK och "
         "radonmätning utförda.",
  association="Brf Svärdet 6, Södermalm", org_number="769604-0927",
  land="Äganderätt – föreningen äger fastigheten Svärdet 6.",
  owns_land=True,
  association_size="107 bostadsrätter om 8 208 kvm, 14 hyresrätter om 990 kvm och två lokaler "
                   "i ett kvarter om sju våningar från 1990 på Sköldgatan 1–5 och Ringvägen "
                   "41–43. Äkta förening, som köpte fastigheten av Stockholmshem 2009.",
  accounts_year="2024",
  forening=dict(sparande_kvm=0, skuld_kvm=3533, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="arsredovisningen 2024, den senaste som gatt att ladda ned: 29,0 Mkr pa "
                    "8 208 kvm bostadsrattsyta. Maklarens utdrag ur 2025 ars bokslut ger "
                    "samma skuld och 3 533 kr/kvm, och sparandet 22 kr/kvm; kassan 3,80 Mkr "
                    "(2025: 4,35 Mkr) ger en nettoskuld pa cirka 3 000 kr/kvm, men bokslutet "
                    "anger inte nettot och bruttot star darfor kvar"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "3 533 kr (2023: 4 980 kr) – oförändrad "
     "2025 enligt mäklarens utdrag ur bokslutet"),
    ("Räntebärande skuld totalt", "29,0 Mkr hos Stadshypotek i tre lån; 11 Mkr amorterat "
     "hösten 2024 efter försäljningen av två hyreslägenheter"),
    ("Soliditet", "89 %"),
    ("Räntekänslighet", "6 % (2023: 8 %)"),
    ("Sparande / kvm totalyta", "0 kr 2024 (2023: 61 kr); 22 kr 2025 enligt mäklaren"),
    ("Årsavgift / kvm bostadsrättsyta", "600 kr 2024; 641 kr 2025 enligt mäklaren"),
    ("Genomsnittsränta", "2,56 % vid årsskiftet 2024; lånen löpte på 0,65–3,89 %"),
    ("Fond för yttre underhåll", "1,4 Mkr"),
    ("Avgiftshöjning", "6 % från 2026, som ligger i annonsens avgift, och därefter 2 % om "
     "året enligt styrelsens beslut"),
    ("Energiprestanda", "klass B (deklarationen 2024)"),
  ],
  maintenance_done="Tak och fasad är gjorda: samtliga takpannor byttes och alla fasader "
                  "lagades och målades om 2019, samma år som solpanelerna kom upp. "
                  "Bergvärmecentralen byggdes 2013, samtliga hissar renoverades 2021–2023, "
                  "balkonger och loftgångar 2015 och tvättstugan 2015 och 2023. Stammarna är "
                  "husets ursprungliga från 1990 och spolades 2016 och 2021; spolning är "
                  "underhåll och inte ett stambyte. Energiglas sattes in 2014, men fönstren är "
                  "husets ursprungliga.",
  maintenance_plan="Enligt mäklaren, som kontrollerat med styrelsen i april 2026, ligger ett "
                 "stambyte preliminärt 2035, men föreningen diskuterar relining för att skjuta "
                 "det framåt; först spolas och filmas stammarna. Efter konditionsbesiktningen "
                 "2024 reviderades underhållsplanen och ett par större åtgärder sköts fem år "
                 "framåt. För 2026: nytt elskåp, ny ackumulatortank, skyddsrumsdörr och VVS.",
  view="Femte våningen av sju i ett kvarter från 1990 mellan Ringvägen och Sköldgatan. "
       "Vardagsrummet, det större sovrummet och den inglasade balkongen ser ut över den "
       "planterade innergården och kvarterets egna hus, med himmel över taken. Köket och "
       "matplatsen ser över trädkronorna i parkstråket mot Ringvägen och Södermalms hus bortom. "
       "Tantolunden ligger några minuter bort.",
  light="<b>Genomgående</b> på femte våningen av sju: vardagsrum, sovrum och en inglasad "
        "balkong åt söder mot gården, kök och matplats åt det motsatta hållet över "
        "trädkronor. Bilderna visar sol långt in i vardagsrummet. Det som håller betyget nere "
        "är vad som står framför de sociala rummen – gårdens egna fasader, sju våningar höga, "
        "på en gårds avstånd – och att inglasningen tar en del av vardagsrummets ljus. Den "
        "öppna sidan är köket.",
  light_rating="God",
  light_short="Våning 5 av 7, genomgående – söder mot gårdens fasader, köket över trädkronor",
  condition="Renoverad och i gott skick: kök med vita, högblanka luckor, granitbänkskiva och "
            "glasstänkskydd, och en stor matplats vid fönstret. Badrummet är helkaklat i mörkt "
            "grått, med dusch bakom glasvägg, dubbla handfat, tvättmaskin och torktumlare. "
            "Ljusa golv genomgående och två sovrum; planlösningen rymmer ett tredje sovrum "
            "genom en vägg i vardagsrummet, och det finns ritat.",
  risks=[
    ("Sparandet är i praktiken noll", "Medel", "0 kr/kvm 2024 och 22 kr/kvm 2025 enligt "
     "mäklarens utdrag, med en underhållsfond om 1,4 Mkr. Styrelsen höjde avgiften 6 % till "
     "2026 och har beslutat om 2 % om året därefter för att bygga sparande – och säger själv "
     "att en större höjning kan komma på tal."),
    ("Stammarna är från 1990", "Medel", "Ett stambyte ligger preliminärt 2035, men "
     "föreningen utreder relining för att skjuta det framåt. Relining är billigare och "
     "kortare än ett stambyte men förlänger rörens liv och inte badrummens."),
    ("Hela skulden får ny ränta inom ett år", "Låg", "Alla tre lånen, 29,0 Mkr, "
     "villkorsändrades under 2025. Skulden är låg och räntekänsligheten 6 %, så även en stor "
     "räntehöjning märks lite i avgiften."),
    ("Årsredovisningen 2025 gick inte att ladda ned", "Låg", "Mäklarens valv har den, men "
     "länken kräver inloggning hos Vitec. Siffrorna för 2025 kommer ur mäklarens utdrag och "
     "stämmer med 2024 års bokslut där de går att jämföra. Begär bokslutet."),
    ("Ringvägen", "Låg", "Kvarteret ligger vid Ringvägen, som är hårt trafikerad. Bostaden har "
     "sina sociala rum mot gården, men köket vetter utåt – lyssna på visningen."),
  ],
  strengths=[
    "<b>Inglasad söderbalkong</b> från vardagsrummet – ett extra rum större delen av året.",
    "Renoverat kök och badrum; en trea som enkelt blir en fyra.",
    "<b>Låg skuld</b>, 3 533 kr/kvm, och föreningen äger sin mark, med bergvärme och "
    "solceller.",
    "Tak och fasad gjorda 2019, hissarna 2021–2023.",
    "Tantolunden och Årstaviken några minuter bort, tunnelbana vid Zinkensdamm.",
  ],
  price_reason="Utgångspriset är 7 495 000 kr. Bedömningen görs ur slutpriser i kvarteren "
             "kring Zinkensdamm. Det som "
             "talar upp är en renoverad bostad högt upp med en inglasad söderbalkong, och en "
             "förening med låg skuld som äger sin mark. Det som talar ned är ett sparande som i "
             "praktiken är noll, stammar från 1990 med ett byte eller en relining framför sig, "
             "och att vardagsrummet ser mot gårdens fasader och inte mot parken.",
  renovation="Ingen. Köket och badrummet är renoverade och i gott skick. Ett tredje sovrum "
             "är en vägg i vardagsrummet.",
 ),

 dict(
  slug="badstrandsvagen26", added_on="2026-09-25",
  name="Badstrandsvägen 26",
  district="Stora Essingen, Stockholm",
  heading="3 rok i två plan, 87 + 6 kvm, våning 3 av 3 – etage med öppen spis och utsikt mot "
          "Äppelviken",
  agent="Historiska Hem (Hanna Tairi)",
  url_booli="https://www.booli.se/annons/6282874",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-stora-essingen-"
             "badstrandsvagen-26-OBJ18440_2059222863/",
  asking_price=None, living_area=87, secondary_area=6, rooms="3", fee=4731,
  running_costs=1100,
  fee_note=" – värme, vatten, kabel-tv och bredband ingår; driftkostnaden är hushållsel, "
           "försäkring och gas till spisen",
  floor="3 av 3 (etage – det övre planet under takstolarna)", lift="Nej",
  balcony="Nej – trappans vädringsbalkonger är gemensamma; föreningen har en stor trädgård "
          "med pergola",
  build_year="1931 (Carl Åkerblad; nybyggnadsår 1929 och värdeår 1930 enligt "
             "årsredovisningen). Övre planet färdigställt omkring 2024",
  energy="E – primärenergital 117 kWh/kvm/år mot nybyggnadskravet 75 (specifik "
         "energianvändning 158). Fjärrvärme. OVK och radonmätning utförda; åtgärdsförslag "
         "lämnade. Giltig till 2031-04-12.",
  association="Brf Klädstrecket 24, Stora Essingen", org_number="769614-4075",
  land="Äganderätt – föreningen äger fastigheten Klädstrecket 24.",
  owns_land=True,
  association_size="84 bostadsrätter om 5 293 kvm, en hyresrätt och sju lokaler om 261 kvm, i "
                   "ett grönmärkt hus från 1930–31 som upptar halva kvarteret. Ombildad 2011. "
                   "Takvåningar byggdes på vinden 2021 och tio lägenheter i souterrängen 2018.",
  accounts_year="2025",
  forening=dict(sparande_kvm=85, skuld_kvm=0, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="skuldfri vid bokslutet, med 4,18 Mkr i kassan. Styrelsen planerar att "
                    "i slutet av forsta kvartalet 2026 ta upp ett mindre lan for delar av "
                    "fonsterrenoveringen och gardsbjalklaget; beloppet ar inte angivet och "
                    "raknas darfor inte"),
  key_figures=[
    ("Räntebärande skuld", "ingen vid bokslutet 2025-12-31; ett mindre lån för fönster och "
     "gårdsbjälklag planeras till slutet av första kvartalet 2026, belopp ej angivet"),
    ("Kassa och bank", "4,18 Mkr (2024: 5,66 Mkr)"),
    ("Soliditet", "97 %"),
    ("Räntekänslighet", "0 % – inga lån"),
    ("Sparande / kvm totalyta", "85 kr (2024: 69 kr; 2023: 171 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "644 kr (2024: 621 kr)"),
    ("Årsavgifternas andel av intäkterna", "74,2 %"),
    ("Resultat", "−4,7 Mkr 2025, i huvudsak balkongrenoveringen, som tagits ur "
     "underhållsfonden"),
    ("Fond för yttre underhåll", "5,7 Mkr före årets ianspråktagande om 4,8 Mkr"),
    ("Avgiftshöjning", "4 % från 2025 och 3 % från 2026, båda i annonsens avgift"),
    ("Energiprestanda", "117 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Taket lades om 2022–2023 och samtliga balkonger renoverades 2025–2026. "
                  "Stammarna byttes 1995 och souterrängplanet totalombyggdes med nya stammar "
                  "2018; alla stammar spolades 2025–2026. Fönstren renoverades utvändigt 2015, "
                  "och fasaden renoverades senast 1985 enligt mäklarens förteckning. Tvättstuga "
                  "2011, el 2015 och 2018.",
  maintenance_plan="Underhållsplanen upprättades 2023 och sträcker sig till 2071. För 2026 "
                 "ligger renovering av fönster och entréportar, byte av gårdsbjälklaget ovanför "
                 "kolkällaren och garaget, lagning av infällda balkonger och OVK. Prognosen "
                 "2027–2035 tar upp avloppsrören i bottenplattan, fjärrvärmecentralen, "
                 "värmeledningar och radiatorer 2030, stamspolning 2032 och en fasadställning "
                 "2035.",
  view="Översta våningen i ett hus från 1931 högt upp på Stora Essingen. Från vardagsrummets "
       "två spröjsade västerfönster och takfönstren på övervåningen ser man ut över takåsar mot "
       "Äppelviken, Västerleds kyrktorn och de skogklädda stränderna i Bromma. Oxhålsbadet och "
       "strandpromenaden ligger ett par minuters gång bort.",
  light="<b>Västerljus och takfönster</b>: vardagsrummet har två stora spröjsade fönster i "
        "väster, köket ett eget fönster, och övervåningens två sovrum två takfönster vardera. "
        "Framför fönstren ligger takåsar och vatten, inte en fasad, och ingen våning ovanför. "
        "Det som håller betyget under toppen är att huset är lågt – tre våningar – så att "
        "utsikten går över grannhusens tak och inte över dem, att fönsterytan på "
        "entréplanet är måttlig i ett hus från 1930-talet, och att sovrummens ljus kommer "
        "uppifrån och inte ut.",
  light_rating="Mycket god",
  light_short="Översta våningen, fönster i väster över takåsar mot Äppelviken och takfönster "
              "på övervåningen",
  condition="I gott skick. Entréplanet har bevarad fiskbensparkett, spegeldörrar och spröjsade "
            "originalfönster; köket har ekfanerade luckor, bänkskivor i valchromat, gasspis "
            "från Smeg och en köksö på hjul, och vardagsrummet en öppen spis som går att elda "
            "i. Övervåningen är byggd för omkring två år sedan efter arkitektritning, med en "
            "ektrappa, två sovrum under öppna takbjälkar och ett duschrum. Badrummet på "
            "entréplanet är nyare, med golvvärme och tvättmaskin; duschrummet på "
            "övervåningen har målad våtrumsmatta på golvet.",
  risks=[
    ("Ett lån är på väg", "Medel", "Föreningen är skuldfri vid bokslutet men planerar att i "
     "slutet av första kvartalet 2026 ta upp ett mindre lån för fönsterrenoveringen och "
     "gårdsbjälklaget. Beloppet är inte angivet. Fråga hur stort det blev och till vilken "
     "ränta."),
    ("Ett tungt underhållsår till", "Medel", "Balkongerna tog 4,7 Mkr ur underhållsfonden "
     "2025, och 2026 väntar fönster, entréportar och gårdsbjälklag. Sparandet är 85 kr/kvm; "
     "avgiften höjdes 4 % 2025 och 3 % 2026, och fler höjningar är sannolika."),
    ("Ingen egen balkong och ingen hiss", "Låg", "Trappans vädringsbalkonger är gemensamma, och "
     "bostaden ligger på tredje våningen utan hiss. Uterummet är föreningens trädgård."),
    ("Energiklass E", "Låg", "117 kWh/kvm och år mot 75 för nybyggnadskravet – ett "
     "grönmärkt hus från 1930-talet med originalfönster. Värmen ingår i avgiften."),
    ("Övervåningens bygglov och sotarintyg", "Låg", "Övervåningen byggdes för omkring två år "
     "sedan på husets vind. Begär bygglov, slutbesked och föreningens godkännande, och sotarens "
     "intyg för den öppna spisen."),
  ],
  strengths=[
    "<b>Öppen spis</b> i vardagsrummet som går att elda i.",
    "<b>Översta våningen med utsikt över takåsar mot Äppelviken</b>, västerljus och takfönster.",
    "Etage i ett grönmärkt hus av Carl Åkerblad, med bevarade originaldetaljer.",
    "<b>Skuldfri förening</b> som äger sin mark, med nytt tak och nyrenoverade balkonger.",
    "Oxhålsbadet, strandpromenaden och föreningens stora trädgård med pergola.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser på Essingeöarna. Det som talar upp är läget "
             "högst upp med utsikt mot vattnet, den öppna spisen, en nyligen byggd övervåning "
             "och en skuldfri förening som äger sin mark. Det som talar ned är att bostaden "
             "saknar egen balkong och hiss, att övervåningen ligger under snedtak, och att "
             "föreningen går in i ännu ett tungt underhållsår med ett nytt lån.",
  renovation="Ingen. Bostaden är i gott skick och övervåningen nybyggd.",
 ),

 # -- tillkomna med listlasningen 28 september 2026
 dict(
  slug="riddargatan28b", added_on="2026-09-28", active=False, left_list_on="2026-10-08",
  name="Riddargatan 28B",
  district="Östermalm (Nedre Östermalm), Stockholm",
  heading="3 rok, 85 kvm, en halvtrappa upp i gårdshus – kakelugn i bruk och egen uteplats, "
          "invid Strandvägen",
  agent="Behrer & Partners (Veronica Andersson)",
  url_booli="https://www.booli.se/annons/6286588",
  url_agency="https://www.behrer.se/objekt/riddargatan-28b/",
  asking_price=11995000, living_area=85, secondary_area=0, rooms="3", fee=4818,
  running_costs=None,
  fee_note=" – värme och vatten ingår",
  floor="0,5 (gårdshus)", lift="Föreningen har hissar; bostaden ligger en halvtrappa upp",
  balcony="Nej – egen uteplats på gården, upplåten med nyttjanderätt",
  build_year="1905–1907",
  energy="E – primärenergital 104 kWh/kvm/år mot nybyggnadskravet 74 (specifik "
         "energianvändning 140). Fjärrvärme. OVK och radonmätning utförda; inga "
         "åtgärdsförslag. Giltig till 2033-06-28.",
  association="Brf Arméhästen, Östermalm", org_number="716419-3703",
  land="Äganderätt – föreningen äger fastigheten Kyrkogården 10.",
  owns_land=True,
  association_size="19 bostadsrätter om 1 811 kvm och tre lokaler om 146 kvm – restaurang, "
                   "kontor och en mobilmast – i två hus om 1–5 våningar från 1905–1907, samt "
                   "åtta garageplatser. Äkta förening, registrerad 1985.",
  accounts_year="2025",
  forening=dict(sparande_kvm=110, skuld_kvm=8835, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="16,0 Mkr hos Danske Bank pa 1 811 kvm bostadsrattsyta; 10 Mkr av dem "
                    "lopte pa 1,26 % till 2026-03-31 och redovisas som kortfristiga"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 835 kr (oförändrad sedan 2023; 2022: "
     "8 173 kr)"),
    ("Räntebärande skuld totalt", "16,0 Mkr hos Danske Bank: 10,0 Mkr på 1,26 % med "
     "ränteändring 2026-03-31 och 6,0 Mkr på 2,59 % till 2027-04-30"),
    ("Soliditet", "45,8 %"),
    ("Räntekänslighet", "12,5 %"),
    ("Sparande / kvm", "110 kr (2024: 291 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "709 kr (2024: 704 kr)"),
    ("Årsavgifternas andel av intäkterna", "57 %"),
    ("Resultat", "−782 tkr (2024: −492 tkr)"),
    ("Fond för yttre underhåll", "1,18 Mkr"),
    ("Avgiftshöjning", "ingen redovisad i bokslutet"),
    ("Energiprestanda", "104 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Taket på gatuhuset lades om 2023 och en del av gårdshusets avloppsstam "
                  "byttes eller relinades 2024. Föreningen byter stammar partiellt, i samband "
                  "med medlemmarnas renoveringar, och bokslutet redovisar inget samlat "
                  "stambyte. Portarna byttes 2020, hissarna är utbytta och trapphuset målades "
                  "2025. En fördjupad elbesiktning gjordes 2025, och en vattenskada från ett "
                  "bristfälligt avloppsrör åtgärdades samma år.",
  maintenance_plan="En 50-årig underhållsplan upprättades av förvaltaren 2025 och uppdateras "
                 "årligen. Bokslutet namnger inga större projekt; styrelsen diskuterar i "
                 "stället att sälja vinden och garageplatser till medlemmarna för att möta "
                 "högre räntekostnader när lånen läggs om.",
  view="Gårdshuset på Riddargatan 28, ett kvarter från Strandvägen. Båda sidorna vetter mot "
       "innergårdar: sällskapsrummet och det ena sovrummet mot den bakre gården, köket och det "
       "andra sovrummet mot den inre, där uteplatsen ligger mellan husväggarna. Framför "
       "fönstren står gårdens fasader, och det gröna är krukväxterna på uteplatsen.",
  light="<b>Genomgående men på gårdsplan</b>: bostaden ligger en halvtrappa upp i gårdshuset, "
        "med fönster åt två gårdar och ett djupt fönster i sällskapsrummet. Framför alla "
        "fönster står gårdens fasader på nära håll, och bilderna från uteplatsen visar "
        "putsade väggar på tre sidor.",
  light_rating="Mindre god",
  light_short="En halvtrappa upp i gårdshus – genomgående, men gårdsfasader på nära håll åt "
              "båda håll",
  condition="Välhållen med bevarade originaldetaljer: furutiljor, stuckatur och takrosett, en "
            "kakelugn i sällskapsrummet som eldas och två kakelugnar i sovrummen som inte är i "
            "bruk. Kök med furuluckor, gasspis och matplats för 4–6 vid fönstret. Badrummet är "
            "ljust kaklat med dusch och golvvärme men utan tvättmaskin. Klädkammaren i hallen "
            "har fönster och kan bli en gäst-wc.",
  risks=[
    ("Tio av sexton miljoner fick ny ränta i mars 2026", "Hög", "Det största lånet, 10 Mkr, "
     "löpte på 1,26 % till 2026-03-31, och räntekänsligheten är 12,5 %. Läggs det om ett par "
     "procentenheter högre kräver det ensamt en avgiftshöjning i storleksordningen tio "
     "procent. Styrelsen utreder att sälja vinden och garageplatser för att möta de högre "
     "kapitalkostnaderna. Fråga vilken ränta lånet fick och om avgiften ska höjas."),
    ("Skulden är över materialets median", "Medel", "8 835 kr/kvm, oförändrad i tre år – "
     "föreningen amorterar inte. Förlusten 2025 var 782 tkr och sparandet 110 kr/kvm, ned "
     "från 291."),
    ("Partiella stambyten", "Medel", "Föreningen byter stammar lägenhet för lägenhet i stället "
     "för i ett samlat projekt, och en vattenskada från ett bristfälligt avloppsrör inträffade "
     "2025. Den som bygger om badrummet bekostar sitt eget stamparti."),
    ("Ljuset", "Medel", "En halvtrappa upp i ett gårdshus med fasader på nära håll åt båda "
     "håll. Se bostaden en mulen dag."),
    ("Uteplatsen är upplåten med nyttjanderätt", "Låg", "Den hör inte till bostadsrättens yta "
     "utan är upplåten separat. Begär upplåtelseavtalet."),
  ],
  strengths=[
    "<b>Fungerande kakelugn</b> i sällskapsrummet, och två kakelugnar till i sovrummen.",
    "<b>Egen uteplats</b> på gården, skyddad och insynsfri.",
    "Ett kvarter från Strandvägen och Nybroviken, med Djurgården på promenadavstånd.",
    "Bevarade originaldetaljer: furutiljor, stuckatur och takrosett.",
    "Föreningen äger sin mark och har lokalintäkter om knappt en miljon om året.",
  ],
  price_reason="Utgångspriset 11 995 000 kr motsvarar 141 100 kr/kvm, i nivå med Nedre "
             "Östermalm, där Riddargatan har egna affärer i poolen. Det som talar upp är läget "
             "vid Strandvägen, kakelugnen i bruk, uteplatsen och originaldetaljerna. Det som "
             "talar ned är att bostaden ligger en halvtrappa upp i ett gårdshus med "
             "gårdsfasader åt båda håll, och en förening med skuld över medianen, ett litet "
             "sparande och ett stort lån som just fått ny ränta.",
  renovation="Ingen nödvändig. Köket och badrummet fungerar; ett nytt badrum kräver att "
             "stampartiet byts samtidigt.",
 ),

 dict(
  slug="tjarhovsgatan12", added_on="2026-09-28", active=False, left_list_on="2026-10-11",
  name="Tjärhovsgatan 12",
  district="Södermalm (Katarina), Stockholm",
  heading="4 rok, 85 + 6 kvm, våning 5 av 5 – vindsvåning med takterrass, balkong och öppen "
          "spis",
  agent="Alicia Edelman (Markus Olsson)",
  url_booli="https://www.booli.se/annons/6267017",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/tjarhovsgatan-12-van-55-stockholm-"
             "obj5plvw6j3hcm6h3dgb2",
  asking_price=12000000, living_area=85, secondary_area=6, rooms="4", fee=399,
  running_costs=600,
  fee_note=" – värme, vatten, kabel-tv och bredband ingår",
  floor="5 av 5", lift="Ja",
  balcony="Ja – takterrass om cirka 7 kvm i sydost mot gården från köket, och en balkong i "
          "norr mot gatan",
  build_year="1913",
  energy="E – primärenergital 111 kWh/kvm/år enligt deklarationen 2021-10-19 (mäklarens "
         "faktaruta; den publicerade deklarationen är inskannad). Fjärrvärme, frånluft.",
  association="HSB Brf Gråberget nr 215, Södermalm", org_number="716417-6302",
  land="Äganderätt – föreningen äger sin mark.",
  owns_land=True,
  association_size="11 bostadsrätter och två lokaler med hyresrätt i ett hus från 1913 om fem "
                   "våningar. Äkta förening, bildad 1981 och ansluten till HSB Stockholm – "
                   "köparen löser medlemskap i HSB.",
  accounts_year="2024/2025 (räkenskapsåret slutar 30 april)",
  forening=dict(sparande_kvm=227, skuld_kvm=2561, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="2,2 Mkr hos Stadshypotek i tva lan om 1,1 Mkr; rakenskapsaret "
                    "2024-05-01--2025-04-30. Arsavgifterna ar 5 % av intakterna -- "
                    "lokalhyrorna bar foreningen -- och rantekansligheten 46 % ar darfor en "
                    "procentsats av en mycket liten avgift"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "2 561 kr (per kvm totalyta 1 935 kr)"),
    ("Räntebärande skuld totalt", "2,2 Mkr hos Stadshypotek: 1,1 Mkr på 3,39 % med "
     "konvertering 2025-04-30 och 1,1 Mkr på 1,4 % till 2027-01-30"),
    ("Soliditet", "60 %"),
    ("Räntekänslighet", "46 % – av en årsavgift om 56 kr/kvm; en procentenhet högre ränta "
     "kostar föreningen 22 tkr om året"),
    ("Sparande / kvm", "227 kr (2023/24: 281 kr)"),
    ("Årsavgift / kvm", "56 kr (2020/21: 248 kr) – sänkt steg för steg"),
    ("Årsavgifternas andel av intäkterna", "5 %"),
    ("Resultat", "+125 tkr"),
    ("Avgiftshöjning", "ingen planerad enligt mäklaren"),
    ("Energiprestanda", "111 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Huset totalrenoverades 1983 med stambyte och nya elstigare. Fönstren "
                  "renoverades 2011 och byttes mot gatan till treglas, yttertaket målades 2012 "
                  "– mäklaren skriver omläggning 2013, bokslutet ommålning – fasaden "
                  "renoverades och målades 2020–2021 och hissen renoverades 2016. Stammarna "
                  "spolades och filmades 2024 och relinades 2025.",
  maintenance_plan="Bokslutets femårsplan tar upp en enda åtgärd, relining av alla stammar "
                 "2025, som mäklaren redovisar som utförd. Inga avgiftsjusteringar är "
                 "planerade.",
  view="Högst upp i ett sekelskifteshus från 1913 vid Tjärhovsgatan, mellan Medborgarplatsen "
       "och Katarina kyrka. Vardagsrummet och balkongen ser längs gatan och ut över Södermalms "
       "takåsar; köket och terrassen vetter mot gården, omgivna av grannhusens tak och öppen "
       "himmel. Grönskan är enstaka trädkronor mellan taken.",
  light="<b>Högst upp, fönster åt tre håll</b>: vardagsrum och sovrum mot gatan i norr, köket "
        "och terrassen i sydost mot gården, och ett hörnrum. Ingen våning ovanför och takåsar "
        "framför fönstren i alla riktningar; terrassen har sol från morgonen till mitt på "
        "eftermiddagen och balkongen kvällssol.",
  light_rating="Utmärkt",
  light_short="Vindsvåning högst upp, fönster åt tre håll över takåsarna, terrass i sydost "
              "och balkong mot gatan",
  condition="Välhållen: Marbodal-kök med induktionshäll, vinkyl och golvvärme, vardagsrum med "
            "öppen spis som har egen fläkt för utsug, och badrum med vitt kakel, mörk klinker, "
            "dusch bakom glasvägg och tvättmaskin. Tre sovrum, varav ett i ett nedre plan med "
            "synligt tegel och träbjälkar som nås via en trätrappa.",
  risks=[
    ("Föreningen lever på sina lokaler", "Medel", "Årsavgifterna står för 5 % av intäkterna; "
     "resten är hyror från två lokaler. Det är därför avgiften kan vara 399 kr/mån – och "
     "därför slår en tom lokal eller en sänkt hyra direkt mot avgiften. Hyran för "
     "lokalhyresgästerna sänktes med tio procent hösten 2024. Fråga om hyresavtalens "
     "löptider."),
    ("Räntekänsligheten ser hög ut men är liten i kronor", "Låg", "46 % betyder att en "
     "procentenhet högre ränta kräver 46 % högre årsavgift – men avgiften är 56 kr/kvm om "
     "året. För den här bostaden blir det knappt 200 kr i månaden."),
    ("Elva bostadsrätter", "Låg", "Få delar på det som lokalerna inte betalar. Fasad, fönster "
     "och stammar är gjorda, så de tunga posterna ligger långt fram."),
    ("Takets status", "Låg", "Bokslutet redovisar en ommålning av yttertaket 2012, mäklaren en "
     "omläggning 2013. Fråga vilket som stämmer."),
    ("Ett rum i ett nedre plan", "Låg", "Det tredje sovrummet nås via en trappa och har ett "
     "runt fönster. Kontrollera takhöjd och dagsljus på visningen."),
  ],
  strengths=[
    "<b>Högst upp med takterrass och balkong</b> – fönster åt tre håll över takåsarna.",
    "<b>Öppen spis</b> i vardagsrummet, med egen fläkt.",
    "<b>Månadsavgift 399 kr</b> inklusive värme, vatten, tv och bredband.",
    "Låg skuld, 2 561 kr/kvm, i en förening som äger sin mark.",
    "Fasad 2020–21, fönster 2011 och stammar relinade 2025.",
    "Fyra rum med tre sovrum, mellan Medborgarplatsen och Nytorget.",
  ],
  price_reason="Utgångspriset 12 000 000 kr motsvarar 141 200 kr/kvm boarea. Det som talar upp "
             "är läget högst upp med takterrass, balkong och öppen spis, tre sovrum och en "
             "avgift som är en bråkdel av områdets – den låga avgiften betalas i priset. Det "
             "som talar ned är att avgiften vilar på lokalhyror som kan ändras och att ett av "
             "sovrummen ligger i ett nedre plan.",
  renovation="Ingen. Kök och badrum är i gott skick.",
 ),

 dict(
  slug="tomtebogatan46", added_on="2026-09-28",
  name="Tomtebogatan 46",
  district="Vasastan (Birkastan), Stockholm",
  heading="3 rok, 86 kvm, våning 3 – sekelskiftestrea med balkong över takåsarna",
  agent="Erik Olsson Fastighetsförmedling",
  url_booli="https://www.booli.se/annons/6274380",
  url_agency="https://www.erikolsson.se/homes/Lagenhet-3rum-Tomtebogatan-46-Vasastan-"
             "Stockholm-kommun-6013136",
  asking_price=9995000, living_area=86, secondary_area=0, rooms="3", fee=6590,
  running_costs=750,
  fee_note=" – värme och vatten ingår; kabel-tv och bredband 234 kr och balkongavgift 66 kr i "
           "månaden tillkommer",
  floor="3", lift="Ja",
  balcony="Ja – balkong från sovrummet över takåsarna mot Norra Tornen",
  build_year="1908",
  energy="E – primärenergital 120 kWh/kvm/år enligt deklarationen 2019-04-17. Fjärrvärme.",
  association="Brf Trevnaden, Vasastan", org_number="702002-3847",
  land="Äganderätt – föreningen äger fastigheten Kadetten 23.",
  owns_land=True,
  association_size="27 bostadsrätter om 1 388 kvm och en lokal om 42 kvm i ett hus från 1908. "
                   "Bildad som bostadsförening 1920 och ombildad till bostadsrättsförening "
                   "1999; äkta förening.",
  accounts_year="2024 – årsredovisningen 2025 ligger i mäklarens valv bakom inloggning",
  forening=dict(sparande_kvm=184, skuld_kvm=6532, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="arsredovisningen 2024, den senaste som gatt att ladda ned (Boolis "
                    "foreningssida): 9,07 Mkr pa 1 388 kvm, allt redovisat som kortfristigt. "
                    "Maklarens indirekta nettoskuld for bostaden, 502 227 kr, ger cirka "
                    "5 840 kr/kvm och bygger pa 2025 ars bokslut"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "6 532 kr 2024 (2021: 7 128 kr)"),
    ("Räntebärande skuld totalt", "9,07 Mkr, hela skulden redovisad som kortfristig"),
    ("Kassa och bank", "0,60 Mkr"),
    ("Soliditet", "8 %"),
    ("Räntekänslighet", "7 %"),
    ("Sparande / kvm", "184 kr (2023: 164 kr; 2021: −256 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "988 kr 2024; sänkt 5 % från april 2025"),
    ("Årsavgifternas andel av intäkterna", "88 %"),
    ("Resultat", "−68 tkr"),
    ("Fond för yttre underhåll", "1,56 Mkr"),
    ("Avgiftshöjning", "ingen beslutad (kontrollerat 2026-09-16)"),
    ("Energiprestanda", "120 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Stammarna, elstigarna och fasaden gjordes under 1980-talet – bokslutet "
                  "anger 1980 – och stammarna spolades 2019. Taket gicks igenom 2007 (enligt "
                  "mäklaren renoverades det 2008), fönstren mot gården målades 2010 och "
                  "fönstren mot gatan fick nya bågar och dubbelglas 2014–2015. Balkonger mot "
                  "gården byggdes 2007, fjärrvärmecentralen byttes 2018 och gårdsbjälklaget "
                  "lades om 2021–2022.",
  maintenance_plan="Fönstren bättringsmålas; inga andra åtgärder är planerade (mäklaren, "
                 "kontrollerat 2026-09-16). Lokalen är uppsagd och föreningen planerar att "
                 "sälja ytan.",
  view="Tredje våningen i ett hus från 1908 i Birkastan, nära Rörstrandsgatan och Vasaparken. "
       "Vardagsrummet vetter mot gatan och husen tvärs över; från sovrummets balkong ser man "
       "över grannhusens tak mot Norra Tornen.",
  light="<b>Fönster åt två håll och en balkong över taken</b>: vardagsrummet har två höga "
        "fönster mot gatan, sovrummet balkongdörr och fönster åt ett annat håll, och köket "
        "ett burspråksfönster. Framför vardagsrummet står fasaderna tvärs över gatan; från "
        "balkongen är det öppet över takåsarna.",
  light_rating="God",
  light_short="Våning 3, fönster åt två håll – fasader framför vardagsrummet, takåsar från "
              "balkongen",
  condition="Renoverad: kök med mörka luckor, ljus bänk, induktionshäll och vinkyl, "
            "helkaklat badrum med badkar och tvättmaskin, fiskbensparkett, speglade dörrar och "
            "stuckatur. Master bedroom med walk-in closet. Bostaden är två rum enligt "
            "föreningen men disponeras som tre.",
  risks=[
    ("Stammarna är från 1980", "Hög", "Stambyte, elstigare och fasad gjordes kring 1980, och "
     "bokslutet redovisar ingen plan för någon av dem. Föreningen har gjort bara nödvändigt "
     "underhåll under flera år för att få ekonomin i balans, och soliditeten är 8 %."),
    ("Hela skulden är kortfristig", "Medel", "9,07 Mkr redovisas som kortfristiga och får ny "
     "ränta inom ett år. Räntekänsligheten är 7 %."),
    ("Bokslutet 2025 gick inte att ladda ned", "Låg", "Mäklarens valv har det bakom "
     "inloggning hos Vitec. Siffrorna ovan är från 2024; begär 2025 års bokslut."),
    ("Två rum enligt registret", "Låg", "Bostaden disponeras som tre rum. Kontrollera att "
     "väggen är godkänd av föreningen."),
  ],
  strengths=[
    "Balkong över takåsarna från sovrummet.",
    "Renoverat kök och badrum, fiskbensparkett och sekelskiftesdetaljer.",
    "Föreningen äger sin mark och sänkte avgiften 5 % 2025.",
    "Rörstrandsgatan, Vasaparken och Sankt Eriksplan runt hörnet.",
  ],
  price_reason="Utgångspriset 9 995 000 kr motsvarar 116 200 kr/kvm – bedömningen görs ur "
             "slutpriser i Birkastan, där Tomtebogatan har många egna affärer. Det som talar "
             "upp är ett renoverat sekelskifteshem med balkong över taken. Det som talar ned "
             "är en förening med stammar och fasad från 1980, 8 % soliditet och en skuld som "
             "helt får ny ränta inom ett år, och att bostaden saknar eldstad.",
  renovation="Ingen. Kök och badrum är renoverade.",
 ),

 dict(
  slug="folkungagatan81", added_on="2026-09-28",
  name="Folkungagatan 81",
  district="Södermalm (Katarina), Stockholm",
  heading="3 rok, 80 kvm, våning 1 av 5 – genomgående jugendtrea med stor balkong mot gården",
  agent="Tradition Mäkleri (Ioana Monciu Amores)",
  url_booli="https://www.booli.se/bostad/150017",
  url_agency="https://tradition.se/bostad/lagenhet/folkungagatan-81-stockholm-"
             "obj5pwnphr2shmqkzpsbz",
  asking_price=None, living_area=80, secondary_area=0, rooms="3", fee=2692,
  running_costs=407,
  fee_note=" – värme och vatten ingår; bredband tillkommer med 221 kr/mån",
  floor="1 av 5", lift="Ja",
  balcony="Ja – stor balkong mot gården från sovrummet",
  build_year="1906",
  energy="E – primärenergital 146 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 144). Fjärrvärme. Åtgärdsförslag lämnade. Giltig till 2029-05-14.",
  association="Brf Folke, Södermalm", org_number="702000-6016",
  land="Äganderätt – föreningen äger fastigheten Rudan Mindre 11.",
  owns_land=True,
  association_size="10 bostadsrätter om 836 kvm och två lokaler om 134 kvm i ett jugendhus "
                   "från 1906, samkomponerat med grannhuset på nummer 83. Äkta förening.",
  accounts_year="2025",
  forening=dict(sparande_kvm=93, skuld_kvm=4785, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="4,0 Mkr hos Swedbank i tre lan, samtliga med villkorsandring "
                    "januari-mars 2026; kassan var 1,03 Mkr enligt maklaren, men bokslutet "
                    "anger inte nettoskulden och bruttot star darfor kvar"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 785 kr (oförändrad sedan 2022)"),
    ("Räntebärande skuld totalt", "4,0 Mkr hos Swedbank i tre lån på 2,90–3,01 %, alla med "
     "ränteändring januari–mars 2026"),
    ("Soliditet", "71 % efter en uppskrivning av fastigheten 2024 (2023: 2 %)"),
    ("Räntekänslighet", "11 %"),
    ("Sparande / kvm", "93 kr (2024: 92 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "455 kr (2024: 482 kr)"),
    ("Årsavgifternas andel av intäkterna", "40 %"),
    ("Resultat", "−2,08 Mkr, i huvudsak avskrivningar efter bytet till K3"),
    ("Fond för yttre underhåll", "0,74 Mkr"),
    ("Avgiftshöjning", "2 % från 2026-01-01, som ligger i annonsens avgift"),
    ("Energiprestanda", "146 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Stambyte med nya elstammar 2006 och fasadrenovering 2008. Fönstren "
                  "renoverades 2018 och på nytt 2021–2023, trapphuset målades och en ny "
                  "vatten- och värmepump installerades 2025. Stammarna spolades 2024.",
  maintenance_plan="Inga större renoveringar är beslutade. Styrelsen diskuterar målning av "
                 "taket och en ny ytterdörr (mäklaren, kontrollerat med styrelsen "
                 "2026-09-24).",
  view="Första våningen av fem i ett jugendhus från 1906, genomgående. Vardagsrummet och det "
       "andra sovrummet vetter mot Folkungagatan i söder, med trädkronor och fri vy mot "
       "Folkungakyrkan; köket och det stora sovrummet mot en lugn gård med träd. Nytorget och "
       "Vitabergsparken ligger ett par kvarter bort.",
  light="<b>Genomgående med vardagsrummet i söder</b>: två höga fönster mot gatan och kyrkan, "
        "köket med tre fönster och sovrummet med balkong mot gården. Bilderna visar sol långt "
        "in i vardagsrummet. Det som håller betyget nere är våningen – första av fem, med "
        "gatans träd och hus i höjd med fönstren.",
  light_rating="God",
  light_short="Våning 1 av 5, genomgående – söder mot gatan och kyrkan, balkong mot gården",
  condition="Välhållen med bevarade detaljer: pardörrar, ett inre fönster mellan kök och hall "
            "och ett serveringsskåp. Köket har gasspis, diskmaskin och plats för ett stort "
            "matbord; badrummet är kaklat med dusch. Treglasfönster mot gatan. Varken kök eller "
            "badrum är daterade i annonsen.",
  risks=[
    ("Hela skulden får ny ränta på en gång", "Medel", "Alla tre lånen, 4,0 Mkr, "
     "villkorsändrades i januari–mars 2026. Skulden är måttlig och räntekänsligheten 11 %, "
     "men varje räntehöjning slår igenom samtidigt."),
    ("Tio lägenheter bär huset", "Medel", "Föreningen är liten, och lokalerna står för sextio "
     "procent av intäkterna. En tom lokal märks direkt i avgiften."),
    ("Litet sparande och en liten fond", "Låg", "93 kr/kvm och 0,74 Mkr i fonden. Stambytet "
     "är från 2006 och fasaden från 2008, men taket är odaterat och ska målas."),
    ("Första våningen mot Folkungagatan", "Låg", "Gatan är trafikerad. Treglasfönstren "
     "dämpar, men lyssna på visningen."),
    ("Kök och badrum är inte daterade", "Låg", "Annonsen beskriver dem men säger inte när de "
     "gjordes. Fråga säljarna."),
  ],
  strengths=[
    "<b>Genomgående med vardagsrummet i söder</b> och fri vy mot Folkungakyrkan.",
    "Stor balkong mot en lugn gård.",
    "<b>Låg avgift</b>, 2 692 kr/mån, i en förening som äger sin mark.",
    "Stambyte 2006, fasad 2008 och fönster renoverade 2018–2023.",
    "Nytorget, Vitabergsparken och SoFo runt hörnet.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i Katarina och Mosebacke, där Folkungagatan "
             "har många egna affärer. Det som talar upp är ett genomgående jugendhem med "
             "söderljus, en stor gårdsbalkong, låg avgift och ett gjort stambyte. Det som "
             "talar ned är första våningen mot en trafikerad gata, kök och badrum av okänd "
             "ålder och en liten förening vars lån alla fick ny ränta i vintras.",
  renovation="Okänd. Köket och badrummet är beskrivna men inte daterade.",
 ),

 dict(
  slug="renstiernasgata28", added_on="2026-09-28",
  name="Renstiernas gata 28",
  district="Södermalm (SoFo), Stockholm",
  heading="5 rok, 91 kvm, våning 5 av 5 – genomgående högst upp med utsikt mot Sofia kyrka",
  agent="Tradition Mäkleri",
  url_booli="https://www.booli.se/bostad/139216",
  url_agency="https://tradition.se/bostad/lagenhet/renstiernas-gata-28-stockholm-"
             "obj5ndz8kj2shmd5p6tba",
  asking_price=None, living_area=91, secondary_area=0, rooms="5", fee=3797,
  running_costs=595,
  fee_note=" – värme, vatten och bredband ingår",
  floor="5 av 5", lift="Ja",
  balcony="Nej – föreningen har en gemensam takterrass på Åsögatan 164",
  build_year="1884 (våningen inredd till bostad i början av 1950-talet)",
  energy="Primärenergital 98 kWh/kvm/år mot nybyggnadskravet 74 enligt deklarationen, som "
         "gäller till 2031-09-30; mäklaren anger 106 och klass E. Fjärrvärme, treglasfönster.",
  association="Brf Fenix, Södermalm", org_number="769607-9172",
  land="Äganderätt – föreningen äger fastigheten Bunge 9.",
  owns_land=True,
  association_size="106 bostadsrätter om 8 669 kvm och elva lokaler om 2 442 kvm – bland dem "
                   "en förskola och en vårdcentral – i två byggnader från 1884 och 1981 på "
                   "Åsögatan, Renstiernas gata och Bondegatan, med garage om 75 platser. Äkta "
                   "förening, bildad 2002, som köpte fastigheten 2003.",
  accounts_year="2025",
  forening=dict(sparande_kvm=290, skuld_kvm=9913, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="85,9 Mkr hos SEB pa 8 669 kvm bostadsrattsyta efter stambytet i den "
                    "nyare delen 2025. Maklaren uppger att 4 Mkr amorterats sedan bokslutet "
                    "och att lanen nu ar cirka 81,9 Mkr; bokslutets tal star kvar"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "9 913 kr (2024: 8 348 kr) – ökningen är "
     "stambytet 2025"),
    ("Räntebärande skuld totalt", "85,9 Mkr hos SEB i nio lån på 2,16–2,71 %; 56,4 Mkr får ny "
     "ränta under 2026. Cirka 81,9 Mkr efter amorteringar under 2026 enligt mäklaren"),
    ("Soliditet", "63 %"),
    ("Räntekänslighet", "19,7 %"),
    ("Sparande / kvm totalyta", "290 kr (2024: 367 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "508 kr"),
    ("Årsavgifternas andel av intäkterna", "31,7 %"),
    ("Resultat", "+2,78 Mkr, med 1,5 Mkr i återbetald moms"),
    ("Fond för yttre underhåll", "8,0 Mkr"),
    ("Avgiftshöjning", "ingen beslutad (kontrollerat 2026-09-22)"),
    ("Energiprestanda", "98 kWh/kvm/år enligt deklarationen"),
  ],
  maintenance_done="Stammarna i den gamla delen – Renstiernas gata 28 och Bondegatan 33 – "
                  "byttes 2005; stambytet i den nyare delen på Åsögatan 160–164 och "
                  "Bondegatan 31 gjordes 2025 för knappt 29,5 Mkr. Fasader och loftgångar "
                  "renoverades 2020, taket målades 2018, gården renoverades 2012 och 2019 och "
                  "den äldre fastighetens ytterdörrar 2022.",
  maintenance_plan="Underhållsplanen från 2024 sträcker sig till 2034. 2026: OVK, "
                 "kanalrensning och postboxar. 2027: hisskorgar och entréer i de nya delarna. "
                 "2027–2028: översyn av fönstren i de gamla delarna. Styrelsen har som mål att "
                 "betala av de elva miljoner stambytet ökade lånen med inom fyra–fem år.",
  view="Översta våningen i ett hus från 1880-talet i SoFo, genomgående. Vardagsrummet och det "
       "tredje sovrummet ser över takåsarna mot Sofia kyrkas torn; köket och det största "
       "sovrummet ser ut över en stor grönskande innergård med pergola och lekplats.",
  light="<b>Genomgående högst upp</b>: stora fönster mot gatan och takåsarna åt ena hållet, "
        "mot den stora gården åt det andra, och ingen våning ovanför. Framför fönstren ligger "
        "tak och gård och inte en fasad på nära håll. Det som håller betyget under toppen är "
        "att fönstren är vanliga fasadfönster, utan takfönster, och att bostaden saknar "
        "balkong.",
  light_rating="Mycket god",
  light_short="Översta våningen, genomgående – takåsar och Sofia kyrka åt ena hållet, stor "
              "gård åt det andra",
  condition="Välhållen: synliga furutiljor genomgående, kök med lindblomsgröna skåp upp till "
            "taket, bänkskiva i kalksten, induktionshäll och integrerad diskmaskin. Badrum med "
            "golvvärme, badkar och tvättmaskin, och en separat gästtoalett. Tre mindre sovrum "
            "och ett stort; bostaden är tre rum enligt registret men används som fem.",
  risks=[
    ("Skulden steg med stambytet", "Medel", "9 913 kr/kvm efter att stambytet i den nyare "
     "delen ökade lånen med knappt 11 Mkr. Styrelsen amorterar extra – enligt mäklaren 4 Mkr "
     "sedan bokslutet – och vill betala av ökningen på fyra–fem år, men det är ett mål och "
     "inte ett beslut."),
    ("Två tredjedelar av lånen får ny ränta under 2026", "Medel", "56,4 av 85,9 Mkr har "
     "villkorsändring inom tolv månader från bokslutet, och räntekänsligheten är 19,7 %."),
    ("Ingen balkong", "Medel", "Bostaden saknar egen balkong. Föreningen har en gemensam "
     "takterrass på Åsögatan 164, och gården är stor."),
    ("Lokalerna bär två tredjedelar av intäkterna", "Låg", "Förskola, vårdcentral och garage "
     "ger cirka 6,5 Mkr om året. Styrelsen omförhandlar avtal som ligger under marknad."),
    ("Tre rum enligt registret", "Låg", "Bostaden marknadsförs som fem rum men är registrerad "
     "som tre. Kontrollera att väggarna är godkända av föreningen."),
  ],
  strengths=[
    "<b>Översta våningen, genomgående</b>, med utsikt över takåsarna mot Sofia kyrka.",
    "Fem rum på 91 kvm – fyra sovrum.",
    "Stambytet i huset gjort 2005; fasad och loftgångar 2020.",
    "En stor, grön och barnvänlig innergård, och gemensam takterrass.",
    "SoFo och Nytorget utanför porten.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i SoFo, där Renstiernas gata har egna "
             "affärer. Det som talar upp är läget högst upp, genomgående, med fyra sovrum och "
             "ett gjort stambyte. Det som talar ned är att bostaden saknar balkong och "
             "eldstad, och en stor förening vars skuld steg med stambytet i den nyare delen.",
  renovation="Ingen. Köket och badrummet är i gott skick.",
 ),

 dict(
  slug="karlsviksgatan10", added_on="2026-09-28", active=False, left_list_on="2026-10-08",
  name="Karlsviksgatan 10",
  district="Kungsholmen (Nedre Kungsholmen), Stockholm",
  heading="2 rok, 63 kvm, våning 1,5 – två kakelugnar och hörnbalkong mot en lummig gård, i "
          "skuldfri förening",
  agent="Alicia Edelman",
  url_booli="https://www.booli.se/annons/6281333",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/karlsviksgatan-10-stockholm-"
             "obj5q2bpbx3hcm78fpgbd",
  asking_price=None, living_area=63, secondary_area=0, rooms="2", fee=3741,
  running_costs=533,
  fee_note=" – värme och vatten ingår; balkongunderhåll 80 kr, kabel-tv 70 kr och bredband "
           "69 kr i månaden tillkommer",
  floor="1,5", lift="Ja",
  balcony="Ja – hörnbalkong i söderläge mot gården, med trätrall, el och belysning",
  build_year="1913",
  energy="E – primärenergital 141 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 138). Fjärrvärme, frånluft och självdrag. Åtgärdsförslag lämnade. "
         "Giltig till 2029-03-21.",
  association="Brf Karlsvik 43, Kungsholmen", org_number="716419-4057",
  land="Äganderätt – föreningen äger fastigheten Karlsvik 43.",
  owns_land=True,
  association_size="45 bostadsrätter om 2 837 kvm och tre lokaler om 118 kvm i två hus från "
                   "1913, Karlsviksgatan 10 och S:t Eriksgatan 11. Äkta förening, registrerad "
                   "1985.",
  accounts_year="2025",
  forening=dict(sparande_kvm=259, skuld_kvm=0, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="skuldfri sedan 2023, med 2,1 Mkr i likvida medel"),
  key_figures=[
    ("Räntebärande skuld", "ingen sedan 2023 (2022: 282 kr/kvm)"),
    ("Likvida medel", "2,13 Mkr"),
    ("Soliditet", "97 %"),
    ("Räntekänslighet", "0 % – inga lån"),
    ("Sparande / kvm totalyta", "259 kr (2024: 239 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "769 kr (2024: 731 kr)"),
    ("Årsavgifternas andel av intäkterna", "85,2 %"),
    ("Resultat", "+372 tkr"),
    ("Avgiftshöjning", "6 % 2025; ingen planerad (kontrollerat med styrelsen 2026-09-22)"),
    ("Energiprestanda", "141 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Stammarna byttes under 1980-talet utom två, som byttes 2007. Elstammarna "
                  "byttes 1985 och fasaden renoverades 2003. Fönstren renoverades 1997 och "
                  "utvändigt 2009 och målades 2019. Taket renoverades 2000 och 2014–2015 och "
                  "plåttaket byttes 2021. Tvättstugan renoverades 2020 och gården 2024.",
  maintenance_plan="Föreningen följer en 50-årig underhållsplan som uppdateras årligen. "
                 "Ingenting större är beslutat; styrelsen ser över en uppfräschning av "
                 "trapphusen (kontrollerat 2026-09-22).",
  view="En och en halv trappa upp i ett hus från 1913 vid Karlsviksgatan, nära "
       "Rålambshovsparken och Norr Mälarstrand. Kök, vardagsrum och balkong vetter mot en "
       "stor, lummig innergård med höga lövträd; sovrummet med dubbla spröjsade fönster mot "
       "gatan.",
  light="<b>Söderbalkong och en gård med träd, men lågt i huset</b>: vardagsrummet har ett "
        "burspråk och helglasade dörrar ut mot balkongen, och sovrummet dubbla fönster åt andra "
        "hållet. Framför gårdssidan står fasaderna bakom trädkronorna, och balkongen har sol "
        "mellan ungefär tio och två på sommaren.",
  light_rating="Måttlig",
  light_short="Våning 1,5 – söderbalkong och burspråk mot en lummig gård, sovrummet mot gatan",
  condition="Välhållen med sekelskiftesdetaljer: boaseringar, takrosett, tre meter i takhöjd, "
            "trägolv och två kakelugnar. Köket i öppen planlösning mot vardagsrummet har "
            "ljusgrå luckor och bänkskivor i carraramarmor; badrummet är renoverat med "
            "golvvärme, vägghängd wc och tvättmaskin. Arean är uppmätt till 63 kvm mot "
            "föreningens 61.",
  risks=[
    ("Två rum", "Medel", "Ett sovrum och ett vardagsrum med kök i samma rum."),
    ("Lågt i huset", "Medel", "En och en halv trappa upp. Gården är grön men fasaderna står "
     "runt den, och sovrummet vetter mot gatan."),
    ("Stammarna är från 1980-talet", "Låg", "De flesta byttes under 1980-talet och de sista "
     "2007. Inget stambyte finns i planen, men posten kommer inom innehavstiden – och "
     "föreningen har inga lån och ett sparande om 259 kr/kvm att möta den med."),
    ("Kakelugnarnas skick", "Låg", "Begär sotarens intyg."),
  ],
  strengths=[
    "<b>Skuldfri förening</b> som äger sin mark, med 97 % soliditet.",
    "<b>Två kakelugnar</b>, en i vardagsrummet och en i sovrummet.",
    "Hörnbalkong i söderläge mot en lummig innergård.",
    "Renoverat badrum och kök med marmorbänkar.",
    "Rålambshovsparken och Norr Mälarstrand runt hörnet.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser på Nedre Kungsholmen, där Karlsviksgatan har "
             "egna affärer. Det som talar upp är en skuldfri förening som äger sin mark, två "
             "kakelugnar, en balkong mot en grön gård och ett renoverat badrum. Det som talar "
             "ned är att det bara är två rum och att bostaden ligger lågt i huset.",
  renovation="Ingen. Köket och badrummet är renoverade.",
 ),

 dict(
  slug="rorstrandsgatan22a", added_on="2026-09-28", active=False, left_list_on="2026-10-08",
  name="Rörstrandsgatan 22A",
  district="Vasastan (Birkastan), Stockholm",
  heading="2 rok, 61 kvm, våning 1 – två kakelugnar och söderbalkong mot en grön gård",
  agent="Alexander White (Viktor Moberg)",
  url_booli="https://www.booli.se/bostad/717751",
  url_agency="https://alexanderwhite.se/objekt/kommande-stockholm-vasastan-rorstrandsgatan-"
             "22a-obj5pwhq7l37xbrqvxbbm/",
  asking_price=None, living_area=61, secondary_area=0, rooms="2", fee=2137,
  running_costs=750,
  fee_note=" – värme, kallvatten, tv och bredband ingår",
  floor="1", lift="Ja",
  balcony="Ja – balkong i söderläge mot gården från vardagsrummet, sol cirka 9–17",
  build_year="1907 (värdeår 1930)",
  energy="E enligt Booli; den publicerade deklarationen är inskannad. Bergvärme sedan 2015.",
  association="Brf Ugnen 9, Vasastan", org_number="702002-9794",
  land="Äganderätt – föreningen äger fastigheten Ugnen 9.",
  owns_land=True,
  association_size="23 bostadsrätter om 2 132 kvm och tre lokaler om 281 kvm i gathus och "
                   "gårdshus från 1907. Äkta förening, registrerad 1974.",
  accounts_year="2025",
  forening=dict(sparande_kvm=296, skuld_kvm=3970, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="8,47 Mkr hos Stadshypotek i sex lan, knutna till Stibor med "
                    "tremanaders ranteforfall; 6,07 Mkr redovisas som kortfristiga"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "3 970 kr (2024: 3 877 kr; 2022: 7 449 kr)"),
    ("Räntebärande skuld totalt", "8,47 Mkr hos Stadshypotek på 2,58–2,71 %, knutna till "
     "Stibor med tremånaders ränteförfall; 6,07 Mkr redovisas som kortfristiga"),
    ("Soliditet", "71 %"),
    ("Räntekänslighet", "8,29 %"),
    ("Sparande / kvm totalyta", "296 kr (2024: 391 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "479 kr"),
    ("Årsavgifternas andel av intäkterna", "51,7 %"),
    ("Resultat", "−231 tkr, efter avskrivningar på fasadrenoveringen"),
    ("Fond för yttre underhåll", "2,8 Mkr"),
    ("Avgiftshöjning", "ingen beslutad"),
  ],
  maintenance_done="Stammarna relinades 2001 och vissa byttes 2019. Taket lades om och "
                  "skorstenarna renoverades 2023, samtliga fasader putsades om samma år med "
                  "tilläggsisolering av gavlarna, och fönster, karmar och balkongdörrar "
                  "renoverades 2022. Bergvärme installerades 2015, balkongerna är från 2002 och "
                  "hissarna moderniserades 2020 och 2024.",
  maintenance_plan="Underhållsplanen upprättades 2021 och sträcker sig till 2032. Trapphusen "
                 "ska renoveras 2026–2027; inget annat större är planerat.",
  view="Första våningen i ett hus från 1907 vid Rörstrandsgatans restaurangstråk, med lugnt "
       "gårdsläge åt båda hållen. Vardagsrummet och balkongen ser över en grönskande innergård "
       "mot gårdens fasader; sovrummet och köket vetter mot den andra gården.",
  light="<b>Söderbalkong, men lågt och mot gårdsfasader</b>: vardagsrummet har glasade "
        "dubbeldörrar till balkongen, som har sol från nio till fem, och bostaden har fönster "
        "åt två håll. Framför båda sidorna står gårdens fem–sexvåningsfasader.",
  light_rating="Måttlig",
  light_short="Våning 1, fönster åt två gårdar – söderbalkong med sol hela dagen, men "
              "gårdsfasader framför",
  condition="Välhållen med bevarade detaljer: speglade nischer, platsbyggd förvaring och "
            "serveringsskåp i original, trägolv och höga golvsocklar. Två kakelugnar, den i "
            "vardagsrummet i bruk. Klassiskt kök med vita speglade luckor och bevarat skafferi. "
            "Badrum och separat wc är renoverade i klassisk svartvit stil.",
  risks=[
    ("Räntan följer Stibor", "Medel", "Föreningen lade 2025 om lånen till Stibor med "
     "tremånaders ränteförfall. Skulden är måttlig, 3 970 kr/kvm, och räntekänsligheten "
     "8,29 %, men varje ändring i marknadsräntan slår igenom inom ett kvartal."),
    ("Två rum", "Medel", "Ett sovrum, och ingen redovisad möjlighet att dela av."),
    ("Lågt och mot gårdsfasader", "Medel", "En trappa upp, med gårdens höga fasader framför "
     "båda sidorna."),
    ("Lokalhyresgästerna", "Låg", "Två av tre lokalhyresgäster fick anstånd med betalningar "
     "under 2025; merparten var reglerad vid årsskiftet."),
  ],
  strengths=[
    "<b>Kakelugn i bruk</b> i vardagsrummet, och en till i sovrummet.",
    "Söderbalkong med sol från nio till fem, mot en grön och tyst gård.",
    "<b>Låg avgift</b>, 2 137 kr/mån med värme, vatten, tv och bredband.",
    "Tak, fasader och fönster gjorda 2022–2023; bergvärme sedan 2015.",
    "Rörstrandsgatan och Vasaparken utanför porten.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden är i skedet Snart till salu – så "
             "bedömningen görs helt ur slutpriser i Birkastan, där Rörstrandsgatan har många "
             "egna affärer. Det som talar upp är en kakelugn i bruk, söderbalkong, låg avgift "
             "och en förening som har gjort tak, fasad och fönster. Det som talar ned är att "
             "det bara är två rum, att bostaden ligger lågt mot gårdsfasader, och lån som "
             "följer marknadsräntan kvartal för kvartal.",
  renovation="Ingen. Badrum och wc är renoverade och köket fungerar.",
 ),

 dict(
  slug="surbrunnsgatan4", added_on="2026-09-28",
  name="Surbrunnsgatan 4",
  district="Vasastan/Östermalm (Surbrunnsgatan), Stockholm",
  heading="2,5 rok, 74 kvm, 4 tr – öppen spis och kungsbalkong i rakt söderläge",
  agent="Nestor Fastighetsmäkleri (Erik Bysell)",
  url_booli="https://www.booli.se/annons/6284010",
  url_agency="https://nestorfastighetsmakleri.se/objekt/surbrunnsgatan-4-nestor-"
             "fastighetsmakleri-sekelskiftestvaa-hogt-upp-med-oppen-spis-och-balkong/",
  asking_price=None, living_area=74, secondary_area=0, rooms="2,5", fee=6361,
  running_costs=None,
  fee_note=" – värme, vatten, tv och bredband ingår",
  floor="4 tr", lift="Ja",
  balcony="Ja – kungsbalkong längs fasaden mot gatan, i rakt söderläge",
  build_year="1897",
  energy="F – primärenergital 157 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 156). Fjärrvärme, självdrag. Åtgärdsförslag lämnade. Giltig till "
         "2029-06-05.",
  association="Brf Morkullan 22, Vasastan", org_number="716419-5625",
  land="Äganderätt – föreningen äger fastigheten Morkullan 22.",
  owns_land=True,
  association_size="22 bostadsrätter om 1 450 kvm och en lokal om 105 kvm i ett hus från 1897. "
                   "Äkta förening, registrerad 1986.",
  accounts_year="2025",
  forening=dict(sparande_kvm=317, skuld_kvm=4156, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="6,03 Mkr hos SEB, allt kortfristigt, med 110 tkr i kassan. For 2026 har "
                    "foreningen ett lanelofte om 8 Mkr och raknar med att anvanda 6,8 Mkr till "
                    "kallarrenovering och kokstammar; det lanet ar inte taget vid bokslutet och "
                    "star i underhallstabellen som ett planerat stambyte"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "4 156 kr vid bokslutet – före lånet om "
     "cirka 6,8 Mkr som tas 2026 för stambytet i köken"),
    ("Räntebärande skuld totalt", "6,03 Mkr hos SEB på 2,81–2,94 %, allt med villkorsändring "
     "under 2026; lånelöfte om 8 Mkr för 2026"),
    ("Kassa", "110 tkr"),
    ("Soliditet", "11,4 %"),
    ("Räntekänslighet", "4 %"),
    ("Sparande / kvm totalyta", "317 kr (2024: 24 kr; 2023: −107 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "982 kr (2024: 784 kr)"),
    ("Resultat", "+289 tkr"),
    ("Avgiftshöjning", "7 % 2025 och 12 % 2026, som ligger i annonsens avgift; ytterligare "
     "höjning under 2026 kan enligt bokslutet inte uteslutas"),
    ("Energiprestanda", "157 kWh/kvm/år, klass F"),
  ],
  maintenance_done="Badrumsstammarna byttes 1991–1995 och köksstammarna på gatusidan före "
                  "1987; elstammarna 1992. Fasaden putsades om 2010 och gårdsfasaderna "
                  "reparerades 2018 och 2020. Fönstren mot gården renoverades 2017–2018; mot "
                  "gatan är de inte daterade. Hissen renoverades 2014 och 2021 och "
                  "fjärrvärmecentralen byttes 2024.",
  maintenance_plan="Under 2026 renoveras källaren med alla tappvatten-, avlopps-, värme- och "
                 "elledningar, köksstammarna och tappvattnet byts i 21 lägenheter och lokalen, "
                 "tvättstugan renoveras och vissa fasadpartier lagas, med ett lån om cirka "
                 "6,8 Mkr. Därefter: dränering av gårdshuset och ny elservis 2027, ommålning av "
                 "yttertaket 2028.",
  view="Fjärde trappan i ett hus från 1897 på Surbrunnsgatan, i gränslandet mellan Vasastan "
       "och Östermalm. Alla fem fönstren och kungsbalkongen vetter mot gatan i söder: längs "
       "gatan syns sekelskiftesfasaderna och vid dess slut trädkronor.",
  light="<b>Söderläge med fem fönster i fil</b>, högt upp: vardagsrum, kök och sovrum ligger i "
        "en rad mot gatan, och balkongen löper längs fasaden. Bilderna visar sol långt in. Det "
        "som håller betyget nere är att bostaden bara har fönster åt ett håll och att gatans "
        "fasader står tvärs över.",
  light_rating="God",
  light_short="4 tr, fem fönster i fil mot söder och kungsbalkong – men fönster åt ett håll och "
              "fasader tvärs över",
  condition="Renoverad: kök med ljusa luckor, stenbänk och vinkyl i halvöppen planlösning mot "
            "vardagsrummet; badrum en suite, helkaklat med golvvärme, och en separat gäst-wc "
            "med tvättmaskin. Fungerande öppen spis i sovrummet, stuckatur, spanjoletter och "
            "trägolv. Arean är uppmätt till 74 kvm; den ekonomiska planen anger 69.",
  risks=[
    ("Ett stambyte och ett nytt lån 2026", "Hög", "Föreningen byter köksstammar i 21 "
     "lägenheter och renoverar källaren under 2026 med ett lån om cirka 6,8 Mkr. Skulden går "
     "från 4 156 till omkring 8 800 kr/kvm – över materialets median – och bokslutet säger att "
     "ytterligare avgiftshöjningar under 2026 inte kan uteslutas. Fråga vad lånet blev och "
     "vad budgeten 2027 säger."),
    ("Avgiften har redan höjts kraftigt", "Medel", "7 % 2025 och 12 % 2026, nära tjugo "
     "procent på två år."),
    ("Tunn kassa, låg soliditet", "Medel", "110 tkr i kassan och 11,4 % soliditet. Allt "
     "oförutsett lånas."),
    ("En tvist om förverkande", "Låg", "Föreningen har drivit ett mål om förverkande av en "
     "bostadsrätt och vunnit; verkställighet pågår. Juridiska kostnader var 152 tkr 2025."),
    ("Fönster åt ett håll", "Låg", "Allt ljus kommer från gatan i söder."),
  ],
  strengths=[
    "<b>Fungerande öppen spis</b> och <b>kungsbalkong i rakt söderläge</b>.",
    "Fem fönster i fil med spanjoletter, stuckatur och trägolv.",
    "Badrum en suite och separat gäst-wc.",
    "Föreningen äger sin mark, och efter 2026 är stammarna bytta i hela huset.",
    "Vanadislunden, Lill-Jansskogen och Humlegården på promenadavstånd.",
  ],
  price_reason="Inget utgångspris är publicerat, så bedömningen görs helt ur slutpriser i "
             "Sibirien, där Surbrunnsgatan har egna affärer. Det som talar upp är "
             "söderbalkongen, den öppna spisen, det renoverade köket och badrummet och läget "
             "högt upp. Det som talar ned är en förening mitt i ett stambyte som fördubblar "
             "skulden, en avgift som redan höjts nära tjugo procent på två år och fönster åt "
             "bara ett håll.",
  renovation="Ingen. Köket och badrummen är renoverade; stambytet i köken 2026 bekostas av "
             "föreningen.",
 ),

 dict(
  slug="folkungagatan102", added_on="2026-09-28", active=False, left_list_on="2026-10-08",
  name="Folkungagatan 102",
  district="Södermalm (SoFo), Stockholm",
  heading="3 rok, 77 kvm, våning 2 av 5 – två kakelugnar och söderbalkong över en lummig gård",
  agent="Tradition Mäkleri",
  url_booli="https://www.booli.se/annons/6284564",
  url_agency="https://tradition.se/bostad/lagenhet/folkungagatan-102-stockholm-"
             "obj5pwp3582shmqkzxwbw",
  asking_price=8950000, living_area=77, secondary_area=0, rooms="3", fee=2963,
  running_costs=600,
  fee_note=" – vatten och bredband ingår; värmen tillkommer obligatoriskt med 688 kr/mån",
  floor="2 av 5", lift="Ja",
  balcony="Ja – balkong i söderläge från köket, över gårdens körsbärsträd",
  build_year="1884 (värdeår 1980)",
  energy="F – primärenergital 178 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 170). Fjärrvärme. Åtgärdsförslag lämnade. Giltig till 2029-01-14.",
  association="Brf Båtsmannen Mindre 6, Södermalm", org_number="716417-6575",
  land="Äganderätt – föreningen äger fastigheten Båtsmannen Mindre 6.",
  owns_land=True,
  association_size="13 bostadsrätter om 1 163 kvm och två lokaler om 256 kvm, bland dem en "
                   "restaurang, i ett hus från 1884. Äkta förening, registrerad 1982.",
  accounts_year="2025",
  forening=dict(sparande_kvm=47, skuld_kvm=6958, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="8,09 Mkr hos SEB, hela skulden med rorlig ranta eller villkorsandring "
                    "under 2026; ett nytt lan om 450 tkr sedan bokslutet enligt maklaren. Eget "
                    "kapital ar negativt, -932 tkr"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "6 958 kr (2024: 7 001 kr); ett nytt lån om "
     "450 tkr sedan bokslutet"),
    ("Räntebärande skuld totalt", "8,09 Mkr hos SEB på 2,27–2,35 %, hela skulden med "
     "ränteändring inom tolv månader"),
    ("Eget kapital", "−932 tkr; soliditet 0 %"),
    ("Räntekänslighet", "12,31 %"),
    ("Sparande / kvm totalyta", "47 kr (2024: −24 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "565 kr"),
    ("Årsavgifternas andel av intäkterna", "51,1 %"),
    ("Resultat", "−111 tkr, efter bytet till K3"),
    ("Fond för yttre underhåll", "0,69 Mkr"),
    ("Avgiftshöjning", "ingen beslutad (kontrollerat 2026-09-08)"),
    ("Energiprestanda", "178 kWh/kvm/år, klass F"),
  ],
  maintenance_done="Rörstammar och elstammar byttes 1982 och har spolats sedan, senast 2025. "
                  "Plåttaket lades om på hela fastigheten 2019. Fasaden på gårdshusets baksida "
                  "renoverades och tilläggsisolerades 2013; fönstren målades mot gatan och "
                  "delvis mot gården 2020. Hissen fick nytt maskineri och ny korg 2021, och "
                  "värmesystemet moderniserades 2022.",
  maintenance_plan="Underhållsplanen sträcker sig till 2062 och uppdaterades 2024. 2026: "
                 "anpassning av soprummet och målning av fönstren mot gården. 2027–2029: "
                 "målning av balkonger och trapphus vid behov. Inget stambyte är planerat.",
  view="Andra våningen av fem i ett hus från 1884 på Folkungagatan, i SoFo. Köket och "
       "balkongen vetter mot en ovanligt lummig gård, där ett stort körsbärsträd står rakt "
       "framför balkongen; vardagsrummet vetter mot gatan.",
  light="<b>Söderbalkong i en grön gård, men lågt</b>: köket har tre fönster och en "
        "balkongdörr mot gården, vardagsrummet två höga fönster mot gatan. Framför balkongen "
        "står gårdens träd och gårdshusets fasader. Taken är sänkta, och bostaden ligger på "
        "andra våningen av fem.",
  light_rating="God",
  light_short="Våning 2 av 5, fönster åt gata och gård – söderbalkong under gårdens "
              "körsbärsträd",
  condition="Ett personligt hem som inte är nyrenoverat: kök med mörkgrå luckor och "
            "träbänkskiva, två fungerande kakelugnar och trägolv. Taken är sänkta – "
            "grannlägenheten har höjt sina med omkring 25 cm i vardagsrummet – och badrummet "
            "är inte beskrivet. Arean är uppmätt till 77 kvm mot registrets 74.",
  risks=[
    ("Stammarna är från 1982", "Hög", "Rör- och elstammar byttes när föreningen bildades och "
     "har bara spolats sedan. Något stambyte finns inte i planen, men cykeln är snart slut, "
     "och föreningen har 47 kr/kvm i sparande och 0,69 Mkr i fonden att möta det med."),
    ("Negativt eget kapital och hela skulden rörlig", "Medel", "Eget kapital är −932 tkr, och "
     "alla lån om 8,09 Mkr får ny ränta inom ett år. Räntekänsligheten är 12,31 %."),
    ("Värmen ligger utanför avgiften", "Medel", "688 kr/mån tillkommer obligatoriskt för "
     "värme, så boendekostnaden är 3 651 kr/mån och inte 2 963. Huset har energiklass F."),
    ("Sänkta tak", "Låg", "Vardagsrummet är omkring 25 cm lägre än grannens. Att höja taken är "
     "en möjlighet, inte en brist, men den kostar."),
    ("Badrummet är inte beskrivet", "Låg", "Annonsen säger ingenting om badrummets ålder "
     "eller skick."),
  ],
  strengths=[
    "<b>Två fungerande kakelugnar.</b>",
    "Söderbalkong från köket över en ovanligt lummig gård med körsbärsträd och pergola.",
    "Föreningen äger sin mark, med nytt tak 2019 och ny hiss 2021.",
    "Föreningslokal med bastu och gym.",
    "SoFo, Nytorget och Vita bergen runt hörnet.",
  ],
  price_reason="Utgångspriset 8 950 000 kr motsvarar 116 200 kr/kvm – lågt för SoFo. Det som "
             "talar upp är två kakelugnar i bruk, en söderbalkong i en grön gård och en låg "
             "avgift. Det som talar ned är en förening med stammar från 1982, negativt eget "
             "kapital och ett litet sparande, en värmekostnad utanför avgiften, sänkta tak och "
             "ett badrum som annonsen inte beskriver.",
  renovation="Okänd. Badrummet är inte beskrivet och köket inte daterat.",
 ),

 dict(
  slug="hokensgata8", added_on="2026-09-28", active=False, left_list_on="2026-10-11",
  name="Hökens gata 8",
  district="Södermalm (Mosebacke), Stockholm",
  heading="2 rok, 83 kvm, våning 3 av 3 – två kakelugnar och söderbalkong vid Mosebacke torg",
  agent="Hedda Moné (Valerie Petrova)",
  url_booli="https://www.booli.se/annons/6284842",
  url_agency="https://heddamone.se/objekt/hokens-gata-8-obj5psl6f32m7c4rtq8b9/",
  asking_price=11950000, living_area=83, secondary_area=0, rooms="2", fee=6576,
  running_costs=650,
  fee_note=" – värme, vatten, bredband och källarförråd ingår",
  floor="3 av 3", lift="Ej angiven – föreningen installerade en hiss 2005, men annonsen säger "
                       "inte om den går till bostadens trapphus",
  balcony="Ja – balkong i söderläge från köket, mot gården",
  build_year="1904 (Q-märkt; värdeår 1975)",
  energy="E – primärenergital 120 kWh/kvm/år mot nybyggnadskravet 75 (specifik "
         "energianvändning 109). Fjärrvärme. Åtgärdsförslag lämnade. Giltig till 2033-11-16.",
  association="Brf Hökens gata 8 i Stockholm", org_number="769603-5893",
  land="Äganderätt – föreningen äger fastigheten Fiskaren större 7.",
  owns_land=True,
  association_size="36 bostadsrätter om 2 499 kvm och tre lokaler om 231 kvm – restaurang, "
                   "kontor och en studio – i ett Q-märkt hus från 1904 med fyra trapphus och två "
                   "gårdsflyglar. Äkta förening, registrerad 1998.",
  accounts_year="2025",
  forening=dict(sparande_kvm=474, skuld_kvm=6812, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="17,0 Mkr hos Handelsbanken och Stadshypotek; 7,27 Mkr redovisas som "
                    "kortfristiga"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "6 812 kr (2022: 5 254 kr)"),
    ("Räntebärande skuld totalt", "17,0 Mkr i tretton lån på 2,63–2,90 %; 7,27 Mkr med "
     "villkorsändring under 2026, resten 2027–2029"),
    ("Soliditet", "30 %"),
    ("Räntekänslighet", "7,16 %"),
    ("Sparande / kvm totalyta", "474 kr (2024: 392 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "952 kr"),
    ("Årsavgifternas andel av intäkterna", "66,1 %"),
    ("Resultat", "+572 tkr (2023: −4,4 Mkr, lokalrenoveringen)"),
    ("Fond för yttre underhåll", "0,50 Mkr"),
    ("Avgiftshöjning", "ingen beslutad"),
    ("Energiprestanda", "120 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Avloppsstammarna byttes 1974 och elstammarna 2003–2005; enligt mäklaren "
                  "har omkring 95 % av stammarna därefter bytts lägenhet för lägenhet när "
                  "medlemmar renoverat. Fasaden putsades om 2004, taket lades om på A-huset "
                  "2004–2005 och på delar av B-huset 2017–2018, och hissen installerades 2005. "
                  "Balkongerna byggdes 2002–2004.",
  maintenance_plan="Underhållsplanen upprättades 2026 och sträcker sig till 2028. 2026: "
                 "fönsterrenovering i vindsvåningarna och fasadsockeln. 2027: "
                 "takförbättringar på gatuhuset. 2028: målning av trapphus, fasadförbättringar "
                 "mot gårdarna och fasad- och fönstermålning mot gatan. Något samlat stambyte "
                 "är inte planerat.",
  view="Högst upp i ett Q-märkt hus från 1904 intill Mosebacke torg. Vardagsrummet och "
       "sovrummet vetter mot Hökens gata och fasaderna tvärs över den smala gatan; köket och "
       "balkongen mot gården i söder. Takåsar och himmel står över grannhusen.",
  light="<b>Högst upp, fönster åt två håll</b>: vardagsrum och sovrum mot gatan, kök och "
        "balkong i söder mot gården, och ingen våning ovanför. Det som håller betyget nere är "
        "Hökens gata – smal, med fasaderna tvärs över nära fönstren – och att rummen mot gatan "
        "har ett fönster vardera.",
  light_rating="God",
  light_short="Översta våningen, genomgående – söderbalkong mot gården, men smal gata framför "
              "vardagsrummet",
  condition="Påkostat renoverad: kök med Gaggenau-vitvaror och gott om förvaring, ett vinrum "
            "bakom glas, badrum med dusch och tvättmaskin. Bevarade brädgolv, stuckatur, "
            "speglade nischer, pardörrar och två kakelugnar som båda är i bruk.",
  risks=[
    ("Stammarna byts lägenhet för lägenhet", "Medel", "Föreningen har inget samlat stambyte "
     "bakom sig efter 1974 och inget i planen; mäklaren uppger att omkring 95 % av stammarna "
     "bytts vid medlemmarnas renoveringar. Fråga vilka som återstår."),
    ("Skulden steg med lokalrenoveringen", "Medel", "6 812 kr/kvm, från 5 254 kr 2022, efter "
     "att föreningen byggde om lokalen till restaurang. Fonden är 0,5 Mkr, men sparandet är "
     "bland materialets högre."),
    ("Två rum på 83 kvm", "Medel", "Stora rum men bara ett sovrum."),
    ("Hissen", "Låg", "Föreningen installerade en hiss 2005, men varken Booli eller annonsen "
     "anger hiss för bostaden. Fråga om den går till trapphuset."),
  ],
  strengths=[
    "<b>Två fungerande kakelugnar</b> och bevarade originaldetaljer.",
    "<b>Söderbalkong</b> från köket, högst upp i huset.",
    "Påkostat kök med Gaggenau och ett vinrum.",
    "Föreningen äger sin mark och sparar 474 kr/kvm.",
    "Mosebacke torg, Södra Teatern och Slussen runt hörnet.",
  ],
  price_reason="Utgångspriset är 11 950 000 kr. Bedömningen görs ur slutpriser i Katarina och "
             "Mosebacke, där Hökens gata har egna affärer. Det som talar upp är läget vid Mosebacke högst upp, två kakelugnar i "
             "bruk, söderbalkongen och en påkostad renovering. Det som talar ned är att det "
             "bara är två rum, en hög avgift per kvadratmeter och en förening vars stammar byts "
             "bit för bit.",
  renovation="Ingen. Köket och badrummet är nyligen renoverade.",
 ),

 dict(
  slug="surbrunnsgatan16", added_on="2026-09-28", active=False, left_list_on="2026-09-29",
  name="Surbrunnsgatan 16",
  district="Vasastan (Surbrunnsgatan), Stockholm",
  heading="2 rok, 58 + 10 kvm, våning 6 av 6 – vindsvåning med takfönster, terrass och öppen "
          "spis",
  agent="Bergets Ro Fastighetsförmedling (Ronni Mleczkovicz)",
  url_booli="https://www.booli.se/annons/6284984",
  url_agency="https://www.bergetsro.se/houses/surbrunnsgatan-16/",
  asking_price=8995000, living_area=58, secondary_area=10, rooms="2", fee=2791,
  running_costs=576,
  fee_note=" – vatten, värme och kabel-tv ingår; bredband tillkommer med 231 kr/mån",
  floor="6 av 6", lift="Ja",
  balcony="Ja – terrass från köket, mot takåsarna",
  build_year="1907 (vinden inredd 2010–2011)",
  energy="D enligt mäklaren – primärenergital 116 kWh/kvm/år mot nybyggnadskravet 85 enligt "
         "deklarationen 2021. Fjärrvärme.",
  association="Brf Morkullan 2, Vasastan", org_number="769600-2083",
  land="Äganderätt – föreningen äger fastigheterna Birger Jarlsgatan 98 och Surbrunnsgatan 16.",
  owns_land=True,
  association_size="27 bostadsrätter om 2 474 kvm och nio lokaler om 689 kvm i två hus, Birger "
                   "Jarlsgatan 98 och Surbrunnsgatan 16. Fyra vindslägenheter byggdes "
                   "2010–2011. Äkta förening, registrerad 1994.",
  accounts_year="2025",
  forening=dict(sparande_kvm=239, skuld_kvm=6368, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="15,76 Mkr hos SEB i tva lan pa 2,32-2,34 %, bada med villkorsandring "
                    "juni-juli 2026"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "6 368 kr (2023: 7 177 kr)"),
    ("Räntebärande skuld totalt", "15,76 Mkr hos SEB i två lån på 2,32–2,34 %, båda med "
     "ränteändring juni–juli 2026"),
    ("Soliditet", "80 %"),
    ("Räntekänslighet", "10,16 %"),
    ("Sparande / kvm totalyta", "239 kr (2024: 261 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "627 kr (oförändrad sedan 2022)"),
    ("Årsavgifternas andel av intäkterna", "53,7 %"),
    ("Resultat", "+146 tkr"),
    ("Fond för yttre underhåll", "1,57 Mkr"),
    ("Avgiftshöjning", "ingen planerad enligt mäklaren – uppgiften är från styrelsen i "
     "november 2023"),
    ("Energiprestanda", "116 kWh/kvm/år"),
  ],
  maintenance_done="Nytt tak 2011, då vinden byggdes om till fyra lägenheter; hissmaskinerna "
                  "byttes samma år. Fönstren målades 2011 och gårdsfasaden 2012. Trapphusen "
                  "totalrenoverades 2019 med renoverade fönster och nya säkerhetsdörrar. "
                  "Stammarna spolades och filmades 2014, 2019 och 2023; 2023 byttes vissa "
                  "delar, och besiktningen visade enligt styrelsen att de var i godtagbart "
                  "skick.",
  maintenance_plan="Underhållsplanen upprättades 2009 och sträcker sig till 2030. Bokslutet "
                 "anger 500 tkr i planerat underhåll för 2026 utan att säga vad; mäklaren "
                 "uppger att inga stora renoveringar är planerade.",
  view="Översta våningen, i vindsvåningen som byggdes 2011 på ett hus från 1907 vid "
       "Surbrunnsgatan. Från terrassen och sovrummets fönster ser man över Vasastans och "
       "Östermalms takåsar mot kyrktorn och himmel; resten av ljuset kommer uppifrån.",
  light="<b>Takfönster och terrass högst upp</b>: sju takfönster över kök, vardagsrum och "
        "badrum, stora glasdörrar mot terrassen och ett fönster i sovrummet. Ingenting står "
        "framför. Det som håller betyget under toppen är att det mesta av ljuset kommer genom "
        "takfönster och inte fasadfönster, så utsikten finns på terrassen och inte i rummen.",
  light_rating="Mycket god",
  light_short="Vindsvåning högst upp, sju takfönster och terrass över takåsarna",
  condition="I mycket gott skick: Arclinea-kök med vinkyl och kombinerad ugn och mikro, öppen "
            "spis i vardagsrummet, badrum med platsbyggd badkars- och duschlösning under "
            "snedtaket och kombinerad tvättmaskin och torktumlare. Vattenburen golvvärme i "
            "alla rum och ett förvaringsloft.",
  risks=[
    ("Hela skulden fick ny ränta i somras", "Medel", "15,76 Mkr i två lån som "
     "villkorsändrades i juni och juli 2026. Snitträntan var 2,11 % vid årsskiftet och "
     "räntekänsligheten 10,16 %. Fråga vilken ränta lånen fick."),
    ("Stammarna är odaterade", "Medel", "Bokslutet och mäklaren redovisar spolning och "
     "filmning men inget stambyte. Fråga när stammarna senast byttes."),
    ("Två rum och snedtak", "Medel", "58 kvm boarea plus tio kvadratmeter biarea, och "
     "takfönster i stället för fönster i vardagsrummet. Mät möblerbar yta på visningen."),
    ("Mäklarens avgiftsbesked är gammalt", "Låg", "Uppgiften om att inga avgiftsändringar är "
     "planerade kommer från styrelsen i november 2023. Fråga igen."),
  ],
  strengths=[
    "<b>Öppen spis</b> och terrass högst upp över takåsarna.",
    "Sju takfönster: ljus ovanifrån i nästan alla rum.",
    "Arclinea-kök och golvvärme i alla rum.",
    "<b>Låg avgift</b>, 2 791 kr/mån, i en förening som äger sin mark med 80 % soliditet.",
    "Odenplan och Vanadislunden nära.",
  ],
  price_reason="Utgångspriset 8 995 000 kr motsvarar 155 100 kr/kvm boarea, eller 132 300 "
             "kr/kvm om biarean räknas med – bland urvalets högre. Det som talar upp är "
             "vindsvåningens läge högst upp med terrass och öppen spis, en nyare inredning och "
             "en låg avgift. Det som talar ned är att det bara är två rum under snedtak, att "
             "ljuset kommer genom takfönster snarare än utsikt, och en förening vars hela skuld "
             "fick ny ränta i somras.",
  renovation="Ingen. Bostaden är inredd 2011 och i mycket gott skick.",
 ),

 dict(
  slug="sjobjornsvagen12", added_on="2026-09-28", active=False, left_list_on="2026-10-11",
  name="Sjöbjörnsvägen 12",
  district="Gröndal, Stockholm",
  heading="4 rok, 102 kvm, våning 3 av 3 – etage högst upp i Stjärnhusen med öppen spis och "
          "utsikt över Mälaren",
  agent="Historiska Hem (Adam Smith)",
  url_booli="https://www.booli.se/annons/6284934",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-grondal-sjobjornsvagen-12-"
             "OBJ5PGF8492TJL8HVKRB6/",
  asking_price=9000000, living_area=102, secondary_area=0, rooms="4", fee=6443,
  running_costs=1203,
  fee_note=" – värme och vatten ingår; bredband tillkommer med 300 kr/mån",
  floor="3 av 3 (etage – det övre planet under nocken)", lift="Nej",
  balcony="Ja – balkong från vardagsrummet mot Mälaren, sol från middag till solnedgång",
  build_year="1945–1946 (Backström & Reinius; blåklassat och K-märkt)",
  energy="F – primärenergital 191 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 184). Fjärrvärme. Åtgärdsförslag lämnade. Giltig till 2029-04-02.",
  association="Brf Stjärnhusen Stockholm, Gröndal", org_number="769606-6930",
  land="Äganderätt – föreningen äger fastigheterna Akterspegeln 20 och 23.",
  owns_land=True,
  association_size="214 bostadsrätter om 12 963 kvm, åtta hyresrätter, 18 lokaler och tre "
                   "bostadsrättslokaler om 760 kvm i Stjärnhusen, uppförda 1944–1946 och "
                   "1958–1962 efter ritningar av Backström och Reinius. Äkta förening, "
                   "registrerad 2001, som köpte fastigheterna 2005.",
  accounts_year="2025",
  forening=dict(sparande_kvm=247, skuld_kvm=8208, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="104,5 Mkr hos Swedbank; 64,0 Mkr redovisas som kortfristiga. Maklaren "
                    "anger 11 Mkr i kassa och placeringar, men bokslutet anger inte "
                    "nettoskulden och bruttot star darfor kvar"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 208 kr (2022: 8 403 kr)"),
    ("Räntebärande skuld totalt", "104,5 Mkr hos Swedbank; 64,0 Mkr med villkorsändring under "
     "2026; 1 Mkr amorterat 2025"),
    ("Soliditet", "65 %"),
    ("Räntekänslighet", "9,32 %"),
    ("Sparande / kvm totalyta", "247 kr (2024: 226 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "880 kr (2024: 831 kr)"),
    ("Årsavgifternas andel av intäkterna", "78 %"),
    ("Resultat", "−576 tkr"),
    ("Fond för yttre underhåll", "14,4 Mkr"),
    ("Avgiftshöjning", "ingen planerad (mäklaren, september 2026)"),
    ("Energiprestanda", "191 kWh/kvm/år, klass F"),
  ],
  maintenance_done="Rör- och elstammar byttes 2001, och liggande stammar och avlopp "
                  "2018–2019. Yttertaket isolerades och lades om 2019, och fönstren "
                  "renoverades i fyra etapper 2022–2025. Fasaden putsades 1998 enligt "
                  "mäklaren, och ventilationen byggdes om 2007.",
  maintenance_plan="Underhållsplanen sträcker sig till 2045 och uppdaterades 2024. "
                 "Trapphusen renoveras 2027; i övrigt löpande renovering av liggande stammar i "
                 "källarplanet.",
  view="Högst upp i det Stjärnhus som ligger längst ut mot Mälaren, på en sluttande klippkant "
       "intill badbryggan. Från vardagsrummet och balkongen ser man över vattnet mot "
       "Essingeöarna, Kungsholmen, Långholmen och Reimersholme, med trädklädda stränder och "
       "båttrafiken nedanför. Sovrummen vetter mot vattnet respektive mot parken.",
  light="<b>Högst upp, fönster i tre väderstreck och öppet vatten</b>: vardagsrummet är öppet "
        "upp till nock med balkong mot Mälaren och sol från middag till solnedgång, och "
        "sovrummen har fönster åt sjön och parken. Ingenting står framför – huset ligger "
        "ytterst på klippan.",
  light_rating="Utmärkt",
  light_short="Översta våningen i Stjärnhusen, fönster i tre väderstreck, balkong över Mälaren",
  condition="Välhållen med skyddade originaldetaljer: murad öppen spis, grovputsade väggar, "
            "platsbyggda garderober, väggskåp i köket och en trätrappa mellan planen. Köket har "
            "Puustelli-skåp och granitbänk, badrummet nere är helkaklat med dusch och "
            "golvvärme, och övervåningen har en extra toalett med tvättmaskin och torktumlare. "
            "Nya ekparketter 2023–2024. Arean är uppmätt till 102 kvm mot föreningens 94.",
  risks=[
    ("Ingen hiss till tredje våningen", "Medel", "Huset har ingen hiss, och bostaden ligger "
     "högst upp i två plan."),
    ("Kulturskyddet styr renoveringar", "Medel", "Stjärnhusen är blåklassade och K-märkta, och "
     "skyddet omfattar planlösning, kök i original och ursprungliga detaljer. Större "
     "förändringar kräver styrelsens godkännande."),
    ("Skulden är över materialets median", "Medel", "8 208 kr/kvm, men föreningen har 14,4 Mkr "
     "i underhållsfonden och enligt mäklaren 11 Mkr i kassa och placeringar. 64 Mkr av lånen "
     "får ny ränta under 2026; räntekänsligheten är 9,32 %."),
    ("Energiklass F", "Låg", "191 kWh/kvm och år. Värmen ingår i avgiften."),
    ("Söderort, utanför tullarna", "Låg", "Gröndal prissätts som en egen delmarknad och inte "
     "som innerstaden. Hornstull nås på en kvart över bron."),
  ],
  strengths=[
    "<b>Utsikt över Mälaren</b> från balkong och vardagsrum, badbrygga intill huset.",
    "<b>Öppen spis</b>, murad i gult tegel, i ett vardagsrum öppet upp till nock.",
    "Fyra rum med tre sovrum, och toalett på båda planen.",
    "Backström och Reinius Stjärnhus, blåklassat.",
    "Föreningen äger sin mark, med 14,4 Mkr i fonden, nytt tak 2019 och renoverade fönster.",
  ],
  price_reason="Utgångspriset 9 000 000 kr motsvarar 88 200 kr/kvm – bedömningen görs ur "
             "slutpriser i Gröndal, en delmarknad i söderort med egen prisnivå. Det som talar "
             "upp är utsikten över Mälaren högst upp, den öppna spisen, fyra rum och ett "
             "Stjärnhus av Backström och Reinius. Det som talar ned är att huset saknar hiss, "
             "att kulturskyddet begränsar vad som får ändras, energiklass F och en förening "
             "med skuld över materialets median.",
  renovation="Ingen. Bostaden är i gott skick, och köket är skyddat.",
 ),

 dict(
  slug="hogbergsgatan67", added_on="2026-09-28", active=False, left_list_on="2026-10-01",
  name="Högbergsgatan 67",
  district="Södermalm (Maria), Stockholm",
  heading="4 rok, 99 + 42 kvm, våning 5 av 5 – etage med loft, öppen spis och söderbalkong "
          "över takåsarna",
  agent="Södermäklarna (Mikaela Bogestedt)",
  url_booli="https://www.booli.se/annons/6260538",
  url_agency="https://www.sodermaklarna.se/bostad/lagenhet/hogbergsgatan-67-stockholm-"
             "obj5ptkd5c2wqsmsr5xbc",
  asking_price=11500000, living_area=99, secondary_area=42, rooms="4", fee=1253,
  running_costs=999,
  fee_note=" – värme, vatten och tvättstuga ingår; bredband tillkommer med 105 kr/mån. "
           "Avgiften räknas upp med KPI varje år",
  floor="5 av 5 (etage över två plan och ett loft)", lift="Ja",
  balcony="Ja – balkong i rakt söderläge från matplatsen",
  build_year="1953 (Holger Bloms arkitektkontor)",
  energy="E – primärenergital 169 kWh/kvm/år mot nybyggnadskravet 95 (specifik "
         "energianvändning 166). Fjärrvärme, frånluftssystem. Giltig till 2030-02-13.",
  association="Brf Josephinagården, Södermalm", org_number="716411-7355",
  land="Äganderätt – föreningen äger fastigheten Dyskärret Större 17.",
  owns_land=True,
  association_size="34 bostadsrätter om 1 878 kvm, två hyreslägenheter om 97 kvm och en lokal "
                   "om 800 kvm, uthyrd till en skola, i ett hus om sex våningar med suterräng "
                   "från 1953, byggt som äldreboende. Äkta förening, bildad 1986, som köpte "
                   "fastigheten 2005.",
  accounts_year="2025",
  forening=dict(sparande_kvm=326, skuld_kvm=7106, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="13,34 Mkr hos Swedbank i tre lan pa 2,35-2,46 %, samtliga med "
                    "ranteandring januari-mars 2026. Arsavgifterna ar 10 % av intakterna -- "
                    "skolans lokalhyra bar foreningen -- och rantekansligheten 44 % ar darfor "
                    "en procentsats av en mycket liten avgift"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "7 106 kr (2022: 7 829 kr); 4 809 kr per kvm "
     "totalyta"),
    ("Räntebärande skuld totalt", "13,34 Mkr hos Swedbank i tre lån på 2,35–2,46 %, alla med "
     "ränteändring januari–mars 2026; 0,5 Mkr amorterat 2025"),
    ("Soliditet", "74 %"),
    ("Räntekänslighet", "44 % mot årsavgifterna, 5 % mot nettoomsättningen"),
    ("Sparande / kvm", "326 kr (2024: 310 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "162 kr (2024: 135 kr)"),
    ("Årsavgifternas andel av intäkterna", "10 %"),
    ("Resultat", "−71 tkr"),
    ("Fond för yttre underhåll", "7,6 Mkr"),
    ("Avgiftshöjning", "avgiften räknas upp med KPI från 2025"),
  ],
  maintenance_done="Stambytet gjordes 2009, samtidigt med nya elstammar och "
                  "fjärrvärmecentral. Fönstren renoverades 2011, 2020 och 2022, balkongerna "
                  "2017, hissen och trapphuset 2016, och fasaden lagades 2016. Taket är från "
                  "1986 enligt mäklaren.",
  maintenance_plan="Mäklaren anger investeringar om cirka 300 tkr för 2026 utöver löpande "
                 "underhåll, ännu inte beslutade. Bokslutet redovisar ingen plan för taket.",
  view="Högst upp i ett hus från 1953 mellan Mariatorget och Medborgarplatsen. Från "
       "matplatsens fönster och balkongen ser man i söder över Södermalms takåsar mot "
       "Skanskaskrapan och trädkronor i ett parkstråk; vardagsrummet har takfönster.",
  light="<b>Högst upp med söderbalkong och takfönster</b>: matplatsen har två stora fönster och "
        "balkongdörr i söder, vardagsrummet under snedtaket har takfönster och över fyra meter "
        "i takhöjd, och ett loft ovanpå. Framför söderfönstren ligger takåsar och öppen himmel.",
  light_rating="Utmärkt",
  light_short="Högst upp i etage, söderbalkong över takåsarna och takfönster i vardagsrummet",
  condition="Omsorgsfullt inredd med industriell karaktär: kök med ljusgröna luckor och "
            "stenbänk, vardagsrum med råputsade väggar, synliga bjälkar och öppen spis, "
            "sovrumsdel bakom en industriglasvägg med walk-in closet. Två badrum – det nedre med "
            "dusch, det övre med badkar. Totalt 141 kvm golvyta, varav 19 kvm loft.",
  risks=[
    ("Föreningen lever på en skolas hyra", "Hög", "Lokalen om 800 kvm är uthyrd till en skola, "
     "och årsavgifterna står för bara 10 % av intäkterna – det är därför avgiften är "
     "1 253 kr/mån för 99 kvm. Om skolan flyttar eller hyran sänks måste avgifterna bära "
     "huset. Begär lokalhyresavtalet och dess löptid."),
    ("Hela skulden fick ny ränta i vintras", "Medel", "13,34 Mkr med ränteändring "
     "januari–mars 2026. En procentenhet kostar föreningen 133 tkr om året – 44 % av "
     "avgifterna men 5 % av omsättningen."),
    ("Taket är från 1986", "Medel", "Mäklaren anger taket till 1986, och bokslutet redovisar "
     "ingen plan för det."),
    ("Biytan och loftet", "Låg", "42 kvm av golvytan är biyta, varav 19 kvm loft. Modellen "
     "räknar boarean; biytan ligger vid sidan av."),
    ("Avgiften räknas upp med KPI", "Låg", "Den är låg, men den stiger varje år."),
  ],
  strengths=[
    "<b>Högst upp i etage med loft</b>, över fyra meter i takhöjd.",
    "<b>Öppen spis</b> och <b>söderbalkong</b> över takåsarna.",
    "Två badrum och 141 kvm golvyta.",
    "<b>Månadsavgift 1 253 kr</b>, i en förening som äger sin mark.",
    "Stambyte 2009, balkonger 2017, fönster 2022.",
    "Mitt emellan Mariatorget och Medborgarplatsen.",
  ],
  price_reason="Utgångspriset 11 500 000 kr motsvarar 116 200 kr/kvm boarea, eller 81 600 "
             "kr/kvm om biarean räknas med. Det som talar upp är läget högst upp med "
             "söderbalkong, takhöjden, loftet, den öppna spisen och en avgift som är en bråkdel "
             "av områdets. Det som talar ned är att den låga avgiften hänger på en enda "
             "lokalhyresgäst, ett tak från 1986 och att en stor del av ytan är biyta.",
  renovation="Ingen. Bostaden är renoverad och i gott skick.",
 ),

 dict(
  slug="assessorsgatan14", added_on="2026-09-28",
  name="Assessorsgatan 14",
  district="Södermalm (Maria), Stockholm",
  heading="3 rok, 85 kvm, våning 5 av 5 – kakelugn och västerbalkong högst upp, på tomträtt",
  agent="Bjurfors (Emilia Susnjevic)",
  url_booli="https://www.booli.se/annons/6285299",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/sodermalm-maria/"
             "assessorsgatan-14/",
  asking_price=None, living_area=85, secondary_area=0, rooms="3", fee=4036,
  running_costs=None,
  fee_note=" – bredband tillkommer med 128 kr/mån",
  floor="5 av 5", lift="Ja",
  balcony="Ja – balkong i västerläge från vardagsrummet",
  build_year="1904–1905",
  energy="F – primärenergital 167 kWh/kvm/år mot nybyggnadskravet 86 (specifik "
         "energianvändning 160). Fjärrvärme. Åtgärdsförslag lämnade. Giltig till 2029-09-23.",
  association="Brf Ritaren 7, Södermalm", org_number="769600-2265",
  land="<b>Tomträtt</b> – föreningen innehar fastigheten Ritaren 7 med tomträtt; avtalet löper "
       "till och med 2029-08-31, och avgälden höjs.",
  owns_land=False,
  association_size="15 bostadsrätter om 1 245 kvm och en lokal om 150 kvm, uthyrd till "
                   "Medborgarskolan, i ett hus från 1905, samt fem garageplatser. Äkta förening, "
                   "som förvärvade fastigheten 2000.",
  accounts_year="2025 (inskannad)",
  forening=dict(sparande_kvm=94, skuld_kvm=0, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="skuldfri vid bokslutet. Foreningen tar ett mindre lan for reliningen "
                    "2026; beloppet ar inte angivet och raknas darfor inte"),
  key_figures=[
    ("Räntebärande skuld", "ingen vid bokslutet; ett mindre lån för reliningen 2026, belopp "
     "ej angivet"),
    ("Soliditet", "98 %"),
    ("Räntekänslighet", "0 % – inga lån"),
    ("Sparande / kvm", "94 kr (2024: 160 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "584 kr (2024: 487 kr)"),
    ("Årsavgifternas andel av intäkterna", "68 %"),
    ("Resultat", "−437 tkr, i huvudsak portrenovering och stamspolning"),
    ("Tomträtt", "avtalet löper till 2029-08-31; avgälden höjs årligen"),
    ("Avgiftshöjning", "20 % från 2025, som ligger i annonsens avgift; fler höjningar "
     "aviserade men inte fastställda"),
    ("Energiprestanda", "167 kWh/kvm/år, klass F"),
  ],
  maintenance_done="Stammarna relinades 2026 efter att en spolning 2025 visat behovet. Taket "
                  "renoverades och hissen byttes 2015, fasaden renoverades 2023 och portarna "
                  "2025. Fönstren kittades om och målades 2008.",
  maintenance_plan="Utöver reliningen finns inga planerade renoveringar enligt mäklaren. "
                 "Enligt bokslutet återupptas därefter arbetet med fönsterbyte eller "
                 "fönsterrenovering; offerterna visar stor spridning.",
  view="Högst upp i ett hus från 1905 på Assessorsgatan, en lugn gata i Maria nära Helgalunden "
       "och Tjurbergsparken. Vardagsrummet och balkongen vetter i väster mot gården och ser "
       "över takåsarna bortom; sovrummen åt det andra hållet.",
  light="<b>Högst upp och genomgående</b>: vardagsrummet har tre fönster och balkongdörr i "
        "väster, och bostaden har fönster åt två håll. Framför balkongen ligger takåsar och "
        "himmel. Det som håller betyget under toppen är att huset är lika högt som grannhusen, "
        "så utsikten går över tak och inte längre.",
  light_rating="Mycket god",
  light_short="Översta våningen, genomgående, västerbalkong över takåsarna",
  condition="Välhållen med originaldetaljer: fiskbensparkett, brädgolv och en kakelugn med "
            "rökgasfläkt från 2018 som är i bruk. Badrummet totalrenoverades 2013, köket fick en "
            "ny vägg med skåp och vitvaror 2015, och vardagsrummets fönster fick "
            "värmeavvisande glas 2019. Arean 85 kvm är föreningens uppgift; beskrivningen "
            "anger 82.",
  risks=[
    ("Tomträtt som omförhandlas 2029", "Kritisk", "Föreningen äger inte marken. "
     "Tomträttsavtalet löper ut 2029-08-31, och avgälden höjs redan årligen – det var skälet "
     "till att avgiften höjdes 20 % 2025, och fler höjningar är aviserade. En omförhandlad "
     "avgäld kan höja boendekostnaden kraftigt. Bostaden uppfyller inte grundkravet att "
     "föreningen äger marken."),
    ("Litet sparande i en liten förening", "Medel", "94 kr/kvm 2025 och femton "
     "bostadsrätter. Lokalhyresgästens kontrakt löpte till 2026-02-01."),
    ("Ett lån för reliningen", "Låg", "Föreningen tar ett mindre lån för reliningen 2026; "
     "beloppet är inte angivet."),
    ("Arean", "Låg", "85 kvm enligt registret, 82 kvm enligt mäklarens beskrivning. Mät."),
  ],
  strengths=[
    "<b>Kakelugn i bruk</b>, med rökgasfläkt.",
    "Översta våningen, genomgående, med västerbalkong över takåsarna.",
    "Skuldfri förening med stammar relinade 2026.",
    "Renoverat badrum och fiskbensparkett.",
    "Lugn gata nära Helgalunden och Tjurbergsparken, och Årstaviken en kort promenad bort.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden ligger på förhand – så bedömningen "
             "görs ur slutpriser vid Södra Station, den närmaste poolen i Maria. Det som talar "
             "upp är läget högst upp med västerbalkong, kakelugnen och en skuldfri förening. "
             "Det som talar ned är tomträtten: avtalet omförhandlas 2029, avgälden stiger, och "
             "slutpriserna i poolen gäller i huvudsak föreningar som äger sin mark.",
  renovation="Ingen. Badrummet är från 2013 och köket delvis förnyat 2015.",
 ),

 dict(
  slug="angskarsgatan6", added_on="2026-09-28", active=False, left_list_on="2026-10-08",
  name="Ängskärsgatan 6",
  district="Gärdet (Nedre Gärdet), Stockholm",
  heading="3 rok, 88 kvm, våning 6 av 7 – öppen spis och balkong högt upp i ett funkishus vid "
          "Tessinparken",
  agent="Svensk Fastighetsförmedling (Johan Ekenstam)",
  url_booli="https://www.booli.se/annons/6285337",
  url_agency="https://www.svenskfast.se/bostadsratt/stockholm/stockholm/stockholm/ostermalm/"
             "nedre-gardet/angskarsgatan/470359/",
  asking_price=11500000, living_area=88, secondary_area=0, rooms="3", fee=5980,
  running_costs=None,
  fee_note=" – grundutbud för tv och bredband ingår",
  floor="6 av 7", lift="Ja",
  balcony="Ja – balkong från vardagsrummet, högt upp",
  build_year="1935",
  energy="Uppgift saknas – varken annonsen eller mäklarens valv redovisar en "
         "energideklaration.",
  association="Brf Majtalaren nr 7, Gärdet", org_number="716416-7541",
  land="Äganderätt – föreningen äger fastigheten Majtalaren 7.",
  owns_land=True,
  association_size="48 bostadsrätter om 2 753 kvm i ett funkishus från 1935 vid Tessinparken, "
                   "med garage om fem platser. Äkta förening, registrerad 1980.",
  accounts_year="2025",
  forening=dict(sparande_kvm=162, skuld_kvm=5891, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="16,22 Mkr hos Stadshypotek; 5,03 Mkr redovisas som kortfristiga. Ett nytt "
                    "lan om 1 Mkr togs 2025 for trapphuset och entredorren"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 891 kr (2024: 5 616 kr)"),
    ("Räntebärande skuld totalt", "16,22 Mkr hos Stadshypotek i sju lån på 2,62–2,96 %; "
     "5,03 Mkr med villkorsändring under 2026, resten 2027–2029"),
    ("Soliditet", "15 %"),
    ("Räntekänslighet", "7,24 %"),
    ("Sparande / kvm totalyta", "162 kr (2024: 121 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "813 kr (2024: 731 kr)"),
    ("Årsavgifternas andel av intäkterna", "89 %"),
    ("Resultat", "−362 tkr"),
    ("Fond för yttre underhåll", "2,29 Mkr"),
    ("Avgiftshöjning", "15 % under 2025, som ligger i annonsens avgift"),
  ],
  maintenance_done="Stammar och el byttes 1992–1994. Fönster och balkongdörrar renoverades "
                  "2016, fasaden renoverades med ny takfot och nya fönsterbleck 2022, och "
                  "plåttaket målades om 2019. Hissen renoverades 2019 och 2022, trapphuset och "
                  "entrén 2025 och entréporten byttes 2026.",
  maintenance_plan="Underhållsplanen upprättades 2016, sträcker sig till 2065 och uppdaterades "
                 "2024; en ny har tagits fram av en extern firma 2026. Inga större projekt är "
                 "redovisade.",
  view="Sjätte våningen av sju i ett funkishus från 1935 invid Tessinparken på Nedre Gärdet. "
       "Annonsen har ännu inga bilder ur bostaden, bara från området; ritningen visar "
       "vardagsrum och balkong åt ett håll, köket åt ett annat och sovrummen åt ett tredje.",
  light="<b>Högt upp med fönster åt tre håll</b> enligt ritningen: vardagsrummet med balkong, "
        "köket med två fönster och två sovrum med fönster åt var sitt håll, på sjätte "
        "våningen av sju i ett funkishus med luftigt avstånd mellan husen. Annonsen visar inga "
        "bilder ur bostaden, så vad som står framför fönstren är inte bedömt ur bilder.",
  light_rating="Mycket god",
  light_short="Våning 6 av 7, fönster åt tre håll – bedömt ur ritning och läge, inga bilder ur "
              "bostaden",
  condition="Enligt mäklaren: nyrenoverat badrum, stort kök med bänkskivor i marmor och "
            "vitvaror från Smeg, öppen spis i vardagsrummet och gäst-wc i hallen. Annonsen "
            "visar inga bilder ur bostaden.",
  risks=[
    ("Inga bilder ur bostaden", "Medel", "Annonsen visar bara området. Ljus, utsikt och skick "
     "är bedömda ur ritning och mäklarens text. Se bostaden innan något annat."),
    ("Låg soliditet och en avgift som höjts", "Medel", "15 % soliditet och en avgiftshöjning om "
     "15 % 2025 för att möta högre räntor och underhåll. Skulden, 5 891 kr/kvm, ligger nära "
     "materialets median."),
    ("Stammarna är från 1992–1994", "Medel", "Ett stambyte kan ligga inom innehavstiden, och "
     "bokslutet redovisar ingen plan för det."),
    ("Ingen energideklaration", "Låg", "Varken annonsen eller mäklarens valv har en. Begär "
     "den."),
  ],
  strengths=[
    "<b>Öppen spis</b> och balkong högt upp i ett funkishus från 1935.",
    "Fönster åt tre håll enligt ritningen.",
    "Nyrenoverat badrum och Smeg-kök.",
    "Tessinparken utanför, Gärdet och Djurgården på promenadavstånd.",
    "Föreningen äger sin mark, med fasad 2022 och fönster 2016.",
  ],
  price_reason="Utgångspriset 11 500 000 kr motsvarar 130 700 kr/kvm – bedömningen görs ur "
             "slutpriser på Nedre Gärdet, där Ängskärsgatan har egna affärer. Det som talar upp "
             "är läget högt upp vid Tessinparken, den öppna spisen, balkongen och ett "
             "renoverat badrum. Det som talar ned är att annonsen ännu saknar bilder ur "
             "bostaden, stammar från tidigt 1990-tal och en förening med låg soliditet som höjt "
             "avgiften kraftigt.",
  renovation="Ingen enligt mäklaren; skicket är inte visat i bilder.",
 ),

 # -- tillkomna med listlasningen 29 september 2026
 dict(
  slug="hagaesplanaden73", added_on="2026-09-29",
  name="Hagaesplanaden 73",
  district="Hagastaden (Vasastan), Stockholm",
  heading="4 rok, 93,5 kvm, våning 4 – nyproduktion 2024 i Cederhusen med balkong mot Norra "
          "Stationsparken",
  agent="Bronze Fastighetsförmedling (Marianna Maatouk)",
  url_booli="https://www.booli.se/bostad/4515304",
  url_agency="https://bronzefast.se/bostader/lagenhet-hagaesplanaden-73-stockholm/",
  asking_price=None, living_area=93.5, secondary_area=0, rooms="4", fee=5979, running_costs=525,
  fee_note=" – värme och vatten ingår; bredband och tv tillkommer med 229 kr/mån",
  floor="4 tr", lift="Ja",
  balcony="Ja – från vardagsrummet, mot Norra Stationsparken",
  build_year="2024",
  energy="B – primärenergital 50 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme, FTX. "
         "Giltig till 2033-12-12.",
  association="Brf Pilastern i Haga", org_number="769637-2999",
  land="Äganderätt – föreningen äger fastigheten Humboldt 2.", owns_land=True,
  association_size="134 bostadsrätter om 8 078 kvm och 4 lokaler om 459 kvm i Folkhems "
                   "trähus Cederhusen från 2024. Äkta förening, registrerad 2019. 223 "
                   "medlemmar och 21 överlåtelser under 2025.",
  accounts_year="2025",
  forening=dict(sparande_kvm=105, skuld_kvm=16771, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="135,5 Mkr hos SEB, varav 63,1 Mkr med villkorsandring i juni 2026. "
                    "Bokslutet anger ingen nettoskuld; maklarens indirekta nettoskuld "
                    "1 266 586 kr star i nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "16 771 kr (2024: 16 886 kr)"),
    ("Räntebärande skuld totalt", "135,5 Mkr hos SEB på 2,35–3,16 %; 63,1 Mkr villkorsändras "
     "i juni 2026"),
    ("Bostadens indirekta nettoskuld", "1 266 586 kr enligt mäklaren, räknad på andel av "
     "årsavgift"),
    ("Räntegaranti", "Folkhem garanterar en räntekostnad motsvarande 3,25 % till juni 2027"),
    ("Kassa", "20,7 Mkr"),
    ("Soliditet", "84 %"),
    ("Räntekänslighet", "19,1 %"),
    ("Sparande / kvm totalyta", "105 kr (2024: 49 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "878 kr"),
    ("Resultat", "−6,9 Mkr, varav 7,8 Mkr avskrivningar"),
    ("Energiprestanda", "50 kWh/kvm/år, klass B"),
  ],
  maintenance_done="Huset är färdigställt 2024, så det finns ingen underhållshistorik att "
                  "läsa. Tvåårsbesiktningen gjordes i mars 2026; vad den fann framgår inte av "
                  "bokslutet.",
  maintenance_plan="Underhållsplan upprättad 2025 som sträcker sig till 2075. Inga större "
                 "åtgärder är aviserade.",
  view="Fjärde våningen i Cederhusen vid Hagaesplanaden. Vardagsrummet, balkongen och ett av "
       "sovrummen vetter mot Norra Stationsparken, med lekplatser och unga träd nedanför och "
       "Hagastadens höga hus runt parken. Köket och två sovrum vetter mot en tegelfasad på "
       "nära håll.",
  light="<b>Parksidan är öppen</b>: vardagsrummet har pardörrar mot balkongen och ytterligare "
        "ett fönsterparti, och framför dem ligger parken. Fönster åt två håll. Det som håller "
        "betyget på God är baksidan – köket och två sovrum ser en tegelfasad på några meters "
        "avstånd – och att Hagastadens höga hus står runt parken.",
  light_rating="God",
  light_short="4 tr, vardagsrum och balkong mot Norra Stationsparken – men köket och två "
              "sovrum mot en fasad",
  condition="<b>Nyproduktion från 2024</b> i Folkhems trähus: vitbetsad enstavsparkett i ask, "
            "detaljer i ek och natursten, tre sovrum och <b>två badrum</b>, det ena med "
            "tvättmaskin och torktumlare. Köket har plats för en större matgrupp. Treglas"
            "fönster, fjärrvärme och FTX.",
  risks=[
    ("Föreningens skuld är 16 771 kr/kvm", "Hög", "Det är i nivå med de andra nyproducerade "
     "föreningarna i Hagastaden och tre till fyra gånger vad de äldre innerstadsföreningarna "
     "i urvalet bär. Räntekänsligheten är 19,1 %: en procentenhet högre snittränta kräver "
     "en avgiftshöjning på nästan en femtedel."),
    ("Räntegarantin löper ut i juni 2027", "Medel", "Folkhem garanterar en räntekostnad "
     "motsvarande 3,25 % till tre år efter att lånen slutplacerades. Lånen ligger i dag under "
     "den nivån, så garantin bär ingenting nu – men den som räknar på avgiften efter 2027 "
     "ska räkna utan den."),
    ("Nära hälften av lånen villkorsändras i juni 2026", "Medel", "63,1 av 135,5 Mkr, på "
     "2,35–2,37 %. Fråga vad de fick för ränta."),
    ("Baksidan vetter mot en fasad på nära håll", "Låg", "Köket och två av sovrummen."),
  ],
  strengths=[
    "<b>4 rok om 93,5 kvm</b> med tre sovrum och <b>två badrum</b> – ingenting behöver göras.",
    "Balkong från vardagsrummet mot <b>Norra Stationsparken</b>, och Hagaparken en kort "
    "promenad bort.",
    "Trähus i Cederhusen med ask, ek och natursten; energiklass B.",
    "Föreningen äger marken och har 20,7 Mkr i kassan.",
  ],
  price_reason="Inget utgångspris är publicerat, så bedömningen görs helt ur slutpriser i "
             "Hagastaden, där nyproduktionen runt Norra Stationsparken har egna affärer. Det "
             "som talar upp är skicket, fyra rum med två badrum och parkutsikten från "
             "balkongen. Det som talar ned är en förening med 16 771 kr/kvm i skuld och en "
             "baksida mot en fasad på nära håll.",
  renovation="Ingenting i bostaden. Den kostnad som är känd ligger i föreningen: bostadens "
             "andel av skulden är enligt mäklaren omkring 1,27 Mkr netto.",
 ),

 dict(
  slug="kampementsgatan14", added_on="2026-09-29", active=False, left_list_on="2026-10-12",
  name="Kampementsgatan 14",
  district="Gärdet (Övre Gärdet), Stockholm",
  heading="3 rok, 83,7 kvm, våning 5 av 8 – inglasad balkong i sydväst, på tomträtt",
  agent="Fastighetsbyrån Östermalm (Cornelia Strömberg)",
  url_booli="https://www.booli.se/bostad/3926882",
  url_agency="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/"
             "stockholms-stad/objekt/?objektID=3585808",
  asking_price=None, living_area=83.7, secondary_area=0, rooms="3", fee=5368,
  running_costs=None,
  fee_note=" – värme och vatten ingår",
  floor="5 av 8", lift="Ja",
  balcony="Ja – inglasad, i sydväst, från köket; föreningen bytte alla balkonger 2025",
  build_year="1963",
  energy="D – primärenergital 98 kWh/kvm/år mot nybyggnadskravet 85. Bergvärme med "
         "fjärrvärme som reserv. Giltig till 2029-12-14.",
  association="Brf Kampementet 2", org_number="769600-1465",
  land="TOMTRÄTT – avgälden stiger årligen till 4,6 Mkr från juli 2027 och är sedan fast "
       "till juni 2042", owns_land=False,
  association_size="160 lägenheter, varav 158 bostadsrätter och 2 hyresrätter, och 4 lokaler "
                   "i två åttavåningshus från 1963 på Kampementsgatan 4–16. Äkta förening; "
                   "husen förvärvades 2001. En Hemköpsbutik i huset.",
  accounts_year="2025",
  forening=dict(sparande_kvm=147, skuld_kvm=2106, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="29,8 Mkr hos Stadshypotek, tagna 2025 for balkongbytet, mot 11,8 Mkr i "
                    "kassan. Bokslutet anger ingen nettoskuld"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "2 106 kr (2024: 0 kr)"),
    ("Räntebärande skuld totalt", "29,8 Mkr hos Stadshypotek på 2,84–3,04 %, tagna 2025 för "
     "balkongbytet"),
    ("Kassa", "11,8 Mkr"),
    ("Bostadens indirekta nettoskuld", "107 800 kr enligt mäklaren"),
    ("Soliditet", "86 %"),
    ("Räntekänslighet", "2,8 %"),
    ("Sparande / kvm totalyta", "147 kr (2024: 210 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "742 kr"),
    ("Tomträttsavgäld", "3,9 Mkr 2025, stigande till 4,6 Mkr från juli 2027"),
    ("Avgiftshöjning", "10 % 2025 och 2 % 2026, som ligger i annonsens avgift"),
    ("Energiprestanda", "98 kWh/kvm/år, klass D"),
  ],
  maintenance_done="Stammarna byts partiellt när medlemmarna renoverar våtrum – i drygt 120 "
                  "lägenheter sedan 2004 – och relinades 2009. Taket fick ny beläggning 2001 "
                  "och renoverades 2002. Hissarna byttes 2001 och renoverades 2019. Alla "
                  "balkonger byttes och glasades in 2025. Bergvärme sedan 2008 och solceller "
                  "sedan 2018.",
  maintenance_plan="Femtioårig underhållsplan som uppdateras årligen. 2026: målning av "
                 "balkongsnickerier, vissa fasadrenoveringar, värmeåtervinning ur frånluften "
                 "och fortsatta partiella stambyten.",
  view="Femte våningen av åtta i ett av Kampementets två vita skivhus. Balkongen och "
       "vardagsrummet vetter mot sydväst, över gräsmattor och träd mellan husen mot "
       "grannhuset; sovrummen åt andra hållet.",
  light="Högt sydvästläge med fönster åt två håll, och öppet mellan husen – men utsikten "
        "stannar vid grannhuset på andra sidan gräsmattan, och annonsen visar bara två bilder.",
  light_rating="God",
  light_short="5 av 8 i sydväst, fönster åt två håll – grannhuset tvärs över gräsmattan",
  condition="Beskrivet men knappt visat: annonsen har två bilder, båda av huset. Kök med "
            "ljusa luckor och matplats, badrum med golvvärme och separat tvättdel, gäst-wc, "
            "ekparkett. Åldern på kök och badrum anges inte.",
  risks=[
    ("Tomträtt", "Hög", "Avgälden stiger till 4,6 Mkr om året från juli 2027 och är sedan fast "
     "till juni 2042, då den omförhandlas. Den är redan föreningens näst största kostnad."),
    ("Skicket är inte visat", "Medel", "Två bilder, båda av huset. Kök och badrum är beskrivna "
     "men inte daterade."),
    ("Partiella stambyten", "Låg", "Föreningen byter stammar lägenhet för lägenhet; fråga om "
     "den här bostadens är bytta."),
  ],
  strengths=[
    "Högt sydvästläge med <b>nyrenoverad inglasad balkong</b>.",
    "Liten skuld och 11,8 Mkr i kassan; bergvärme och solceller.",
    "Gäst-wc och badrum med tvättdel.",
    "Gärdet, Fältöversten och tunnelbanan på gångavstånd.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden ligger som kommande försäljning – "
             "så bedömningen görs ur slutpriser på Övre Gärdet, där Kampementsgatan har egna "
             "affärer. Det som talar upp är läget högt upp i sydväst och en förening med liten "
             "skuld. Det som talar ned är tomträtten och att skicket inte är visat.",
  renovation="Går inte att bedöma: kök och badrum är beskrivna men varken visade eller "
             "daterade.",
 ),

 dict(
  slug="banergatan55", added_on="2026-09-29", active=False, left_list_on="2026-10-08",
  name="Banérgatan 55",
  district="Gärdet (Nedre Gärdet), Stockholm",
  heading="3 rok, 72 kvm, våning 5 av 6 – hörnlägenhet med balkong mot trädkronorna",
  agent="Fastighetsbyrån Östermalm (Richard Petersson)",
  url_booli="https://www.booli.se/annons/6289180",
  url_agency="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/"
             "stockholms-stad/objekt/?objektID=3371106",
  asking_price=None, living_area=72, secondary_area=0, rooms="3", fee=4840, running_costs=853,
  fee_note=" – bredband ingår",
  floor="5 av 6", lift="Ja",
  balcony="Ja – från vardagsrummet, med morgon- och förmiddagssol",
  build_year="1951",
  energy="F – primärenergital 166 kWh/kvm/år mot nybyggnadskravet 85, deklarerat 2019. "
         "Föreningen har installerat bergvärme sedan dess (2021). Giltig till 2029-11-09.",
  association="Brf Nya Kampsången 4", org_number="769612-3285",
  land="Äganderätt – föreningen äger fastigheten Kampsången 4.", owns_land=True,
  association_size="24 bostadsrätter om 1 800 kvm och 2 lokaler om 222 kvm i ett hus från "
                   "1951 ritat av Sture Frölén. Äkta förening, registrerad 2005; huset "
                   "förvärvades 2011. Två överlåtelser under 2025.",
  accounts_year="2025",
  forening=dict(sparande_kvm=422, skuld_kvm=6500, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="11,7 Mkr hos SEB och Nordea mot 1,97 Mkr i kassa och klientmedel. "
                    "Bokslutet anger ingen nettoskuld; maklarens indirekta nettoskuld "
                    "385 091 kr star i nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "6 500 kr (2024: 6 798 kr)"),
    ("Räntebärande skuld totalt", "11,7 Mkr i sju lån hos SEB och Nordea på 0,99–4,31 %; "
     "2,9 Mkr villkorsändras under 2026"),
    ("Bostadens indirekta nettoskuld", "385 091 kr enligt mäklaren"),
    ("Kassa och klientmedel", "1,97 Mkr"),
    ("Soliditet", "83 %"),
    ("Räntekänslighet", "8,22 %"),
    ("Genomsnittlig skuldränta", "2,68 %"),
    ("Sparande / kvm totalyta", "422 kr (2024: 430 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "791 kr"),
    ("Årsavgifternas andel av intäkter", "59,5 % – lokalerna bär resten"),
    ("Avgiftshöjning", "4 % 2025, som ligger i annonsens avgift"),
    ("Energiprestanda", "166 kWh/kvm/år, klass F – deklarerat före bergvärmen"),
  ],
  maintenance_done="Stambyte i kök och badrum och omdragen el 2011; värmesystemet 2012. "
                  "Fönstren renoverades och ljuddämpades 2013 och målades 2024. Fasadens "
                  "sockel 2023; taket målades på södra sidan 2018. Bergvärme sedan 2021.",
  maintenance_plan="Underhållsplan till 2075, uppdaterad 2025. 2026: ny frånluftsfläkt och "
                 "injustering av ventilationen. Hissrenovering är planerad men inte daterad.",
  view="Femte våningen av sex i hörnet mot Valhallavägen. Balkongen och vardagsrummet ser "
       "rakt ut i stora lövträd med husen på andra sidan bortom kronorna; kök, sovrum och "
       "matsal har fönster åt de två andra hållen.",
  light="<b>Hörnlägenhet med fönster åt tre håll</b>, femte våningen av sex. Framför "
        "vardagsrummet och balkongen står trädkronorna och bortom dem är det öppet. Balkongen "
        "har morgon- och förmiddagssol.",
  light_rating="Mycket god",
  light_short="5 av 6, hörnlägenhet med fönster åt tre håll och balkong i trädkronorna",
  condition="Välhållen: fiskbensparkett, kök med matplats och diskmaskin, badrum med dusch "
            "och tvättmaskin. Stammarna byttes 2011. Arean är 72 kvm.",
  risks=[
    ("Liten förening", "Medel", "24 lägenheter: varje oförutsedd kostnad delas på få. Två "
     "lokaler bär 40 % av intäkterna, och en tom lokal märks i avgiften."),
    ("Energiklass F", "Låg", "Deklarationen är från 2019, före bergvärmen 2021; den verkliga "
     "förbrukningen är sannolikt lägre."),
    ("Hissen ska renoveras", "Låg", "Planerad men inte daterad eller prissatt."),
  ],
  strengths=[
    "<b>Hörnläge med fönster åt tre håll</b> och balkong i trädkronorna.",
    "Stammar bytta 2011, bergvärme sedan 2021 och sparande om 422 kr/kvm.",
    "Föreningen äger marken; lånen är spridda till 2029.",
    "Tessinparken och Gärdet runt hörnet.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden ligger som kommande försäljning – "
             "så bedömningen görs ur slutpriser på Nedre Gärdet. Det som talar upp är "
             "hörnläget högt upp med fönster åt tre håll och en förening som bytt stammar och "
             "sparar. Det som talar ned är storleken – 72 kvm för tre rum – och ett badrum "
             "med dusch som inte är daterat.",
  renovation="Ingen som är prissatt. Köket och badrummet är välhållna men inte daterade.",
 ),

 dict(
  slug="rorgangargatan11", added_on="2026-09-29", active=False, left_list_on="2026-10-08",
  name="Rorgängargatan 11",
  district="Hammarby Sjöstad (Sickla Udde), Stockholm",
  heading="3 rok, 97,5 kvm, våning 6 av 6 – högst upp med två balkonger och sjöutsikt, på "
          "tomträtt",
  agent="Real Estate Stockholm (Tiiu Eneroth)",
  url_booli="https://www.booli.se/bostad/595418",
  url_agency="https://realestatestockholm.se/till-salu/MDI4M3wwMDAwMDAwMTM5OXw1OA..",
  asking_price=9425000, living_area=97.5, secondary_area=0, rooms="3", fee=6245,
  running_costs=515,
  fee_note=" – värme och kallvatten ingår; bredband 65 kr/mån tillkommer",
  floor="6 av 6", lift="Ja",
  balcony="Ja – två: cirka 15 kvm i väster med markis, och en i öster från köket",
  build_year="2008",
  energy="E – primärenergital 107 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme med "
         "bergvärme. Giltig till 2033-02-26.",
  association="Brf Båtbyggaren", org_number="716421-2172",
  land="TOMTRÄTT – avgälden stiger från 1,5 Mkr (2025) till 3,1 Mkr från april 2031",
  owns_land=False,
  association_size="135 lägenheter i två gröna sexvåningshus och ett höghus om 13 våningar "
                   "vid Sjöstadsviken, byggda av Riksbyggen 2007–2008. Äkta förening; "
                   "husen förvärvades 2007. Två takterrasser, gästlägenhet och garage.",
  accounts_year="2025",
  forening=dict(sparande_kvm=246, skuld_kvm=5637, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="59,0 Mkr hos Stadshypotek; 22,8 Mkr pa 0,90-1,03 % fick ny ranta i mars "
                    "2026. Bokslutet anger ingen nettoskuld"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "5 637 kr (2024: 5 794 kr)"),
    ("Räntebärande skuld totalt", "59,0 Mkr hos Stadshypotek; 22,8 Mkr på 0,90–1,03 % fick "
     "ny ränta i mars 2026"),
    ("Bostadens andel av nettoskulden", "505 200 kr enligt mäklaren"),
    ("Kassa", "5,9 Mkr enligt förvaltningsberättelsen"),
    ("Soliditet", "86 %"),
    ("Räntekänslighet", "6,55 %"),
    ("Genomsnittlig skuldränta", "1,72 %"),
    ("Sparande / kvm totalyta", "246 kr (2024: 215 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "861 kr"),
    ("Tomträttsavgäld", "1,5 Mkr till mars 2026, 1,98 Mkr för 2026, 3,1 Mkr från april 2031"),
    ("Avgiftshöjning", "5 % 2025 och 6 % 2026, som ligger i annonsens avgift"),
    ("Energiprestanda", "107 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Huset är från 2008. Stammarna spolades 2022; fogar och fönsteromfogning "
                  "på höghuset 2023–2024. Inget av de stora byggnadsdelarna har bytts.",
  maintenance_plan="Underhållsplan till 2072, uppdaterad 2025. Hissarna renoveras 2027.",
  view="Högst upp i ett av de gröna låghusen vid Sjöstadsviken. Västerbalkongen om cirka 15 "
       "kvm ser över gården mot Sjöstadsviken och Hammarby sjö med Södermalm bortom; "
       "österbalkongen från köket mot gatan och grannhusen.",
  light="<b>Högst upp, genomgående, med balkonger åt motsatta väderstreck</b> – sol från "
        "morgon till kväll, och 260 cm i tak. Västersidan är öppen över gården mot vattnet; "
        "östersidan har grannhusens fasader tvärs över gatan.",
  light_rating="Mycket god",
  light_short="Högst upp, genomgående, balkonger i öster och väster och vatten över gården",
  condition="Nya golv i hela bostaden 2025. Marbodal-kök med kalkstensbänk och köksö, "
            "diskmaskin från 2025, badrum med dusch och klädvårdsnisch, gäst-wc. Planerad "
            "som en fyra och går att återställa till fyra rum.",
  risks=[
    ("Tomträtt – avgälden fördubblas", "Hög", "Från 1,5 Mkr till 3,1 Mkr om året mellan 2026 "
     "och 2031. Skillnaden motsvarar i storleksordningen 15–18 % av årsavgifterna."),
    ("Lån som fick ny ränta i mars 2026", "Medel", "22,8 Mkr låg på 0,90–1,03 % till mars "
     "2026. Snitträntan 1,72 % går upp."),
    ("En lokalhyresgäst har sagt upp sig", "Låg", "Eskils tryckeri lämnar i september 2026, "
     "och föreningen hade i februari ingen ny hyresgäst."),
  ],
  strengths=[
    "<b>Högst upp med två balkonger</b>, den västra om cirka 15 kvm med markis.",
    "Sjöutsikt över Sjöstadsviken och Hammarby sjö.",
    "97,5 kvm med 260 cm i tak, planerad som fyra rum.",
    "Tvärbanan vid Sickla Udde runt hörnet; Nackareservatet nära.",
  ],
  price_reason="Utgångspriset är 9 425 000 kr. Bedömningen görs ur slutpriser i "
             "Katarina/Sofia, där Hammarby Sjöstad dominerar. Det som talar upp är läget "
             "högst upp med två balkonger och vatten i utsikten. Det som talar ned är "
             "tomträtten, vars avgäld fördubblas till 2031.",
  renovation="Ingen. Golven är nya 2025 och köket välhållet.",
 ),

 dict(
  slug="torsplan8", added_on="2026-09-29",
  name="Torsplan 8",
  district="Hagastaden (Vasastan), Stockholm",
  heading="3 rok, 77 kvm, våning 12 – två balkonger högt upp i Norra Tornen",
  agent="Bergets Ro Fastighetsförmedling (Ronni Mleczkovicz)",
  url_booli="https://www.booli.se/bostad/4043853",
  url_agency="https://www.bergetsro.se/houses/torsplan-8-4/",
  asking_price=9800000, living_area=77, secondary_area=0, rooms="3", fee=7472,
  running_costs=908,
  fee_note=" – värme och vatten ingår; bredband 250 kr/mån tillkommer",
  floor="12", lift="Ja",
  balcony="Ja – två: från vardagsrummet och från sovrummet",
  build_year="2018",
  energy="D – primärenergital 95 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme. Giltig "
         "till 2032-05-01.",
  association="Brf Innovationen", org_number="769629-5893",
  land="Äganderätt – föreningen äger fastigheten Innovationen 1.", owns_land=True,
  association_size="182 lägenheter om 14 408 kvm och 4 lokaler i det östra av Norra Tornen, "
                   "36 våningar, från 2018. Äkta förening. Gym, bastu, biosalong och "
                   "gästlägenhet. 22 överlåtelser under 2025.",
  accounts_year="2025",
  forening=dict(sparande_kvm=145, skuld_kvm=16398, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="skulden for lagenheter utan frivilligt kapitaltillskott, som bokslutet "
                    "redovisar i tre nivaer; maklarens indirekta nettoskuld 1 261 068 kr "
                    "motsvarar den nivan. 215,6 Mkr hos Nordea, allt med villkorsandring "
                    "under 2026"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "16 398 kr för lägenheter utan "
     "kapitaltillskott, som den här; 12 526 kr vid 25 % och 8 115 kr vid 50 % tillskott"),
    ("Räntebärande skuld totalt", "215,6 Mkr hos Nordea på 2,30–3,85 %, allt med "
     "villkorsändring under 2026"),
    ("Bostadens indirekta nettoskuld", "1 261 068 kr enligt mäklaren"),
    ("Kassa", "5,4 Mkr"),
    ("Soliditet", "85 %"),
    ("Räntekänslighet", "13 %"),
    ("Sparande / kvm", "145 kr (2024: −67 kr)"),
    ("Årsavgift / kvm", "555 kr drift och 700 kr kapital utan tillskott"),
    ("Resultat", "−17,7 Mkr, varav 21,9 Mkr avskrivningar"),
    ("Avgiftshöjning", "Inga planerade enligt styrelsen i mars 2026"),
    ("Energiprestanda", "95 kWh/kvm/år, klass D"),
  ],
  maintenance_done="Huset är från 2018. Stammarna spolades 2025; hissarna har krävt "
                  "återkommande åtgärder.",
  maintenance_plan="<b>Föreningen saknar fastställd underhållsplan</b> – det står uttryckligen "
                 "i bokslutet – och styrelsen arbetar med att ta fram en. Fjärrkyla till "
                 "lägenheterna är i planeringsfasen.",
  view="Tolfte våningen i Norra Tornen vid Torsplan. Från vardagsrummet och den ena balkongen "
       "ser man över Hagastadens nya kvarter; från sovrummets balkong rakt ned över "
       "Vasastans takåsar mot Gustav Vasa kyrkas kupol och Söder.",
  light="<b>Tolfte våningen med glaspartier från golv till tak</b> och balkonger åt två håll. "
        "Framför fönstren är det öppet – Vasastans takåsar och Hagastadens kvarter långt "
        "nedanför – och ingen fasad står nära.",
  light_rating="Utmärkt",
  light_short="12 tr, glas från golv till tak och balkonger åt två håll över takåsarna",
  condition="Nyskick från 2018: öppen planlösning mellan kök och vardagsrum, integrerade "
            "vitvaror, badrum med tvättmaskin och torktumlare, platsbyggda garderober.",
  risks=[
    ("Föreningens skuld är 16 398 kr/kvm för den här lägenheten", "Hög", "Medlemmar kunde "
     "2024 betala ett frivilligt kapitaltillskott; den här bostaden bär hela sin andel, "
     "omkring 1,26 Mkr netto enligt mäklaren. Räntekänsligheten är 13 %."),
    ("Alla lån villkorsändrades under 2026", "Hög", "215,6 Mkr hos Nordea låg på 2,30–3,85 % "
     "med villkorsändring februari–september 2026. Styrelsen har beslutat att sprida "
     "bindningstiderna."),
    ("Ingen underhållsplan", "Medel", "Bokslutet säger rakt ut att föreningen saknar "
     "fastställd underhållsplan."),
    ("Två rättsliga tvister", "Medel", "En tvist om återbetalning av handpenning där Högsta "
     "domstolen väntas döma under 2026, och ett återvinningskrav om 2,0 Mkr från "
     "konkursförvaltaren i Oscar Properties."),
  ],
  strengths=[
    "<b>Tolfte våningen</b> med glas från golv till tak och <b>två balkonger</b>.",
    "Nyskick från 2018; föreningen äger marken.",
    "Gym, bastu, biosalong och gästlägenhet i huset.",
    "Hagaparken och Vasaparken på promenadavstånd.",
  ],
  price_reason="Utgångspriset är 9 800 000 kr. Bedömningen görs ur slutpriser i Hagastaden, "
             "där Norra Tornen har egna affärer. Det som talar upp är höjden, ljuset och de "
             "två balkongerna. Det som talar ned är avgiften – 7 472 kr för 77 kvm – och en "
             "förening med hög skuld, alla lån med ny ränta 2026 och ingen underhållsplan.",
  renovation="Ingenting i bostaden.",
 ),

 # -- tillkomna med listlasningen 1 oktober 2026
 dict(
  slug="torsgatan63", added_on="2026-10-01", active=False, left_list_on="2026-10-08",
  name="Torsgatan 63",
  district="Vasastan (Birkastan), Stockholm",
  heading="3 rok, 93 kvm, våning 5 – kakelugn och två balkonger i ett hus från 1914",
  agent="Erik Olsson Fastighetsförmedling (Julius Sonerud)",
  url_booli="https://www.booli.se/bostad/771929",
  url_agency="https://www.erikolsson.se/homes/Lagenhet-3rum-Torsgatan-63-Vasastan-Stockholm-kommun-6012652",
  asking_price=10495000, living_area=93, secondary_area=0, rooms="3", fee=5787,
  running_costs=583,
  fee_note=" – värme, vatten, kabel-tv och bostadsrättstillägg ingår",
  floor="5", lift="Ja",
  balcony="Ja – två små: mot Torsgatan från matsalen och mot gården från sovrummet",
  build_year="1914–1916",
  energy="E – primärenergital 132 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme. Giltig "
         "till 2029-03-06.",
  association="BF Torbjörn u.p.a.", org_number="702002-3540",
  land="Äganderätt – föreningen äger fastigheten Kakelugnen 3, köpt 1924.", owns_land=True,
  association_size="21 lägenheter om 1 409 kvm, upplåtna med andel i bostadsförening, och 3 "
                   "lokaler om 176 kvm i ett hus från 1914–1916. En äkta bostadsförening "
                   "u.p.a., registrerad 1924, som lyder under lagen om ekonomiska föreningar "
                   "och inte under bostadsrättslagen.",
  accounts_year="2025",
  forening=dict(sparande_kvm=210, skuld_kvm=4103, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="5,78 Mkr hos Stadshypotek, varav 4,96 Mkr med villkorsandring i "
                    "november-december 2026, mot 1,06 Mkr i klientmedel. Bokslutet anger "
                    "ingen nettoskuld; maklarens indirekta nettoskuld 307 145 kr star i "
                    "nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "4 103 kr – oförändrat sedan 2022"),
    ("Räntebärande skuld totalt", "5,78 Mkr hos Stadshypotek på 2,56–4,17 %; 4,96 Mkr "
     "villkorsändras i november–december 2026"),
    ("Bostadens indirekta nettoskuld", "307 145 kr enligt mäklaren"),
    ("Kassa (klientmedel)", "1,06 Mkr"),
    ("Soliditet", "0 % – huset står kvar till anskaffningsvärdet från 1924"),
    ("Räntekänslighet", "5,9 %"),
    ("Genomsnittlig skuldränta", "3,61 %"),
    ("Sparande / kvm totalyta", "210 kr (2024: 230 kr)"),
    ("Årsavgift / kvm", "695 kr"),
    ("Årsavgifternas andel av intäkter", "68,9 % – tre lokaler bär resten"),
    ("Avgiftshöjning", "9 % från januari 2026, som ligger i annonsens avgift"),
    ("Energiprestanda", "132 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Stammar, fasad och tak renoverades 1989–1990, och köksstammen i de mindre "
                  "treorna byttes 2023. Nytt tak 2021. Fönstren mot gården byttes 2018 och de "
                  "mot gatan renoverades 2022. Hissen 2015, värmecentralen 2011.",
  maintenance_plan="Underhållsplan till 2055, uppdaterad 2025. Fasaden mot gatan renoveras "
                 "2026–2027; i övrigt inga större åtgärder i närtid enligt styrelsen.",
  view="Femte våningen på Torsgatan. Vardagsrum och matsal vetter mot gatan, med husen på "
       "andra sidan i samma höjd och Norra Tornen i fjärran; sovrummet och köket mot gården, "
       "där balkongen ser ut över takåsarna.",
  light="Högt upp med fönster åt två håll och stora fönsterpartier i sällskapsrummen – men "
        "mot gatan står fasaderna tvärs över i samma höjd, och mot gården är det takåsar och "
        "gårdsfasader.",
  light_rating="God",
  light_short="Våning 5, fönster åt två håll – fasaderna tvärs över gatan i samma höjd",
  condition="Bevarad sekelskiftesvåning: fiskbensparkett och brädgolv, spegeldörrar, generös "
            "takhöjd och en kakelugn i vardagsrummet. Köket har profilerade luckor och "
            "träbänk, badrummet är helkaklat med badkar, och det finns separat wc och "
            "klädkammare. Åldern på kök och badrum anges inte.",
  risks=[
    ("En bostadsförening u.p.a., inte en bostadsrättsförening", "Hög", "Bostadsrättslagen "
     "gäller inte fullt ut, och bankerna lånar ut mot andel i bostadsförening på egna villkor. "
     "Det avgör hur mycket av ramen som går att använda, och det ska vara utrett före bud."),
    ("Hela skulden utom 0,8 Mkr får ny ränta i slutet av 2026", "Medel", "4,96 av 5,78 Mkr. "
     "Räntekänsligheten är låg, 5,9 %, och skulden är liten."),
    ("Fasaden mot gatan renoveras 2026–2027", "Låg", "Planerad i underhållsplanen; "
     "kostnaden och finansieringen redovisas inte."),
    ("Kök och badrum är inte daterade", "Låg", "Båda är i bruk men åldern framgår inte."),
  ],
  strengths=[
    "<b>Kakelugn</b> och bevarade sekelskiftesdetaljer: fiskbensparkett, spegeldörrar och "
    "generös takhöjd.",
    "<b>Två balkonger</b>, mot gatan och mot gården.",
    "Separat vardagsrum och matsal; klädkammare och separat wc.",
    "Liten skuld, och tak, fönster och hiss är gjorda de senaste tio åren.",
  ],
  price_reason="Föreslagen budstart är 10 495 000 kr. Bedömningen görs ur slutpriser i "
             "Birkastan. Det som talar upp är sekelskiftesvåningen med kakelugn, de två "
             "balkongerna och en förening med liten skuld. Det som talar ned är "
             "upplåtelseformen – andel i en bostadsförening u.p.a. – och utsikten, som mot "
             "gatan stannar vid husen på andra sidan.",
  renovation="Går inte att prissätta: köket och badrummet är i bruk men inte daterade.",
 ),

 dict(
  slug="mjolnarvagen4b", added_on="2026-10-01", active=False, left_list_on="2026-10-16",
  name="Mjölnarvägen 4B",
  district="Kvarnholmen, Nacka",
  heading="4 rok, 104 kvm, våning 10 av 11 – takterrass om 40 kvm över Saltsjön och "
          "Djurgården",
  agent="Tradition Mäkleri (Thérèse Lennefalk Löfgren)",
  url_booli="https://www.booli.se/bostad/4310936",
  url_agency="https://tradition.se/bostad/lagenhet/mjolnarvagen-4b-nacka-obj5q26h8d2tl28zkqjb8",
  asking_price=10950000, living_area=104, secondary_area=0, rooms="4", fee=6769, running_costs=750,
  fee_note=" – värme och kallvatten ingår; bredband och tv 165 kr/mån tillkommer",
  floor="10 av 11", lift="Ja",
  balcony="Ja – takterrass om cirka 40 kvm i väster från vardagsrummet, och en inglasad "
          "balkong i öster",
  build_year="2020–2021",
  energy="D – primärenergital 76 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme, FTX. "
         "Deklarerad 2021-06-17.",
  association="Brf Kajplats Kvarnholmen", org_number="769633-1300",
  land="Äganderätt – föreningen äger sin mark.", owns_land=True,
  association_size="223 bostadsrätter om 16 703 kvm och 5 lokaler om 291 kvm i fem hus om "
                   "tio till tolv våningar på kajen, färdigställda 2021. Äkta förening; "
                   "fastigheten förvärvades 2018. Garage i två plan, fyra gemensamma "
                   "takterrasser. 28 överlåtelser under 2025.",
  accounts_year="2025",
  forening=dict(sparande_kvm=162, skuld_kvm=14342, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="239,6 Mkr hos Stadshypotek; 141,7 Mkr villkorsandras under 2026, varav "
                    "49,1 Mkr pa 0,85 % i juni. Kassan ar 0,6 Mkr. Bokslutet anger ingen "
                    "nettoskuld; maklarens indirekta nettoskuld 1 357 081 kr star i "
                    "nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "14 342 kr (2024: 14 581 kr)"),
    ("Räntebärande skuld totalt", "239,6 Mkr hos Stadshypotek på 0,85–3,46 %; 141,7 Mkr "
     "villkorsändras under 2026, varav 49,1 Mkr på 0,85 % i juni"),
    ("Bostadens indirekta nettoskuld", "1 357 081 kr enligt mäklaren"),
    ("Kassa och kortfristiga placeringar", "0,6 Mkr"),
    ("Soliditet", "85 %"),
    ("Räntekänslighet", "17,06 %"),
    ("Sparande / kvm totalyta", "162 kr (2024: 174 kr)"),
    ("Årsavgift / kvm bostadsrättsyta", "817 kr – oförändrad sedan 2024"),
    ("Resultat", "−2,15 Mkr"),
    ("Avgiftshöjning", "Inga beslutade enligt mäklaren"),
    ("Energiprestanda", "76 kWh/kvm/år, klass D"),
  ],
  maintenance_done="Husen är färdigställda 2021, så det finns ingen underhållshistorik att "
                  "läsa.",
  maintenance_plan="Underhållsplan till 2075, uppdaterad 2026. Inget underhåll av betydelse "
                 "är planerat de närmaste fem till tio åren.",
  view="Tionde våningen av elva på kajen. Takterrassen och vardagsrummet vetter mot väster "
       "och söder, över grannhusens tak mot Stockholms inlopp och stadssiluetten; den "
       "inglasade balkongen i öster mot vattnet och Djurgårdens skog med Kaknästornet. Från "
       "köket och sovrummen ser man Kvarnholmens trädkronor.",
  light="<b>Hörnlägenhet högt upp med fönster åt tre håll</b> – söder, väster och öster – "
        "och en takterrass om 40 kvm utanför vardagsrummet. Framför fönstren är det öppet: "
        "vatten, Djurgården och grannhusens tak långt nedanför.",
  light_rating="Utmärkt",
  light_short="Våning 10 av 11, fönster åt tre håll och takterrass över Saltsjön",
  condition="Nyskick från 2021: vitlaserad askparkett, kök från Vedum med köksö och "
            "kompositsten, Siemens-vitvaror, två badrum med dusch varav ett med tvättdel, "
            "klädkammare och externt förråd om 6 kvm.",
  risks=[
    ("Föreningens skuld är 14 342 kr/kvm", "Hög", "Omkring 1,36 Mkr netto följer med "
     "bostaden enligt mäklaren. Räntekänsligheten är 17 %: en procentenhet högre snittränta "
     "kräver en avgiftshöjning på en sjättedel."),
    ("49,1 Mkr på 0,85 % fick ny ränta i juni 2026", "Hög", "Det billigaste lånet sattes om "
     "till marknadsränta, och 141,7 av 239,6 Mkr får nya villkor under 2026. Avgiften är "
     "oförändrad sedan 2024 och inga höjningar är beslutade – fråga vad lånen fick för ränta "
     "och vad budgeten 2027 säger."),
    ("Ingen kassa att tala om", "Medel", "0,6 Mkr i en förening med 223 lägenheter; allt "
     "oförutsett lånas."),
    ("Nacka, inte Stockholm", "Låg", "Båtpendeln till Nybrokajen tar cirka 20 minuter och "
     "bussen till Slussen cirka 15."),
  ],
  strengths=[
    "<b>Takterrass om 40 kvm</b> i väster och en inglasad balkong i öster.",
    "<b>Utsikt över Saltsjön, stadssiluetten och Djurgården</b> från tionde våningen.",
    "Hörnlägenhet med fönster åt tre håll, tre sovrum och två badrum.",
    "Nyskick från 2021; föreningen äger marken.",
  ],
  price_reason="Utgångspriset är 10 950 000 kr. Bedömningen görs ur slutpriser på "
             "Kvarnholmen, samma pool som Mjölnarvägen 26 "
             "och Kvarnholmsvägen 126. Det som talar upp är takterrassen, höjden och utsikten "
             "över vattnet. Det som talar ned är föreningen: 14 342 kr/kvm i skuld, en "
             "räntekänslighet om 17 % och ett lån på 0,85 % som sattes om i juni.",
  renovation="Ingenting i bostaden.",
 ),

 # -- tillkomna med listlasningen 2 oktober 2026
 dict(
  slug="storskarsgatan6", added_on="2026-10-02", active=False, left_list_on="2026-10-11",
  name="Storskärsgatan 6",
  district="Gärdet (Nedre Gärdet), Stockholm",
  heading="3 rok, 80 kvm, våning 6 av 7 – hörnlägenhet vid Tessinparken med öppen spis och "
          "balkong runt hörnet",
  agent="Fastighetsbyrån Östermalm (Richard Petersson)",
  url_booli="https://www.booli.se/bostad/750582",
  url_agency="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/objekt/?objektID=2669609",
  asking_price=10950000, living_area=80, secondary_area=0, rooms="3", fee=5515,
  running_costs=582,
  fee_note=" – värme, vatten, kabel-tv och bredband ingår",
  floor="6 av 7", lift="Ja",
  balcony="Ja – balkong som löper runt husets sydöstra hörn",
  build_year="1936",
  energy="F – primärenergital 180 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme, "
         "förstärkt självdrag. Giltig till 2029-05-29.",
  association="Brf Storskär", org_number="716417-7508",
  land="Äganderätt – föreningen äger fastigheten Röda Rosen 4, köpt 1987.", owns_land=True,
  association_size="40 bostadsrätter om 2 312 kvm och en lokal om 112 kvm i ett hus från "
                   "1936 vid Tessinparken. Äkta förening, registrerad 1982. Föreningen äger "
                   "en tiondel av samfälligheten som sköter kvarterets park.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-121, skuld_kvm=5350, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="12,37 Mkr hos SEB mot 2,15 Mkr i kassan. Skulden steg fran 2,47 Mkr nar "
                    "fasaden, kungsbalkongerna och en brandskada lanefinansierades 2025. "
                    "Bokslutet anger ingen nettoskuld; maklarens indirekta nettoskuld 365 272 "
                    "kr star i nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "5 350 kr (2024: 1 068 kr) – fasaden är "
     "lånefinansierad"),
    ("Räntebärande skuld totalt", "12,37 Mkr hos SEB på 2,33–3,12 %; 5,70 Mkr villkorsändras "
     "under 2026"),
    ("Bostadens indirekta nettoskuld", "365 272 kr enligt mäklaren"),
    ("Kassa", "2,15 Mkr"),
    ("Soliditet", "0 % – årets förlust om 9,1 Mkr, fasaden kostnadsförd på ett år"),
    ("Räntekänslighet", "7,47 %"),
    ("Genomsnittlig skuldränta", "2,85 %"),
    ("Sparande / kvm totalyta", "−121 kr (2024: 106 kr)"),
    ("Årsavgift / kvm", "717 kr"),
    ("Årsavgifternas andel av intäkter", "71,2 %"),
    ("Avgiftshöjning", "10 % i mars 2025 och 10 % i mars 2026; båda ligger i annonsens "
     "avgift"),
    ("Energiprestanda", "180 kWh/kvm/år, klass F"),
  ],
  maintenance_done="Köks- och badrumsstammarna byttes 1994 och elen 1997. Nytt plåttak 2012, "
                  "ledningar till gatan 2013, ny fjärrvärmecentral 2019 och stamspolning 2020. "
                  "Alla fönster och balkongdörrar renoverades 2021–2022 med energiglas, och "
                  "fasaden och kungsbalkongerna totalrenoverades 2025. De öppna spisarna och "
                  "rökgångarna helrenoverades 2004 och sköts av föreningen.",
  maintenance_plan="Underhållsplan till 2074, uppdaterad 2024. Med fasad, fönster, tak och "
                 "stammar gjorda återstår inga tunga poster i närtid.",
  view="Sjätte våningen av sju, i husets sydöstra hörn. Balkongen och vardagsrummet ser ut "
       "över Tessinparkens trädkronor och Gärdets tak; mäklaren beskriver utsikten från Breda "
       "Blick på Skansen till Katarina kyrka.",
  light="<b>Hörnlägenhet högt upp med fönster åt två håll</b> – söder och öster – och en "
        "balkong som löper runt hörnet. Framför fönstren är det öppet: parken och "
        "grannhusens tak nedanför, och sol från morgon till kväll.",
  light_rating="Mycket god",
  light_short="Våning 6 av 7, hörnläge åt söder och öster över Tessinparken",
  condition="Fiskbensparkett, öppen spis i vardagsrummet och platsbyggda garderober. Köket är "
            "modernt med stor matplats som kan bli ett tredje sovrum. Badrum med dusch och "
            "separat wc; badrummets ålder anges inte. Gasledningen i köket finns kvar.",
  risks=[
    ("Skulden femdubblades 2025", "Medel", "Från 1 068 till 5 350 kr/kvm när fasaden "
     "lånefinansierades, och 5,70 av 12,37 Mkr villkorsändras under 2026. Räntekänsligheten "
     "är 7,47 %, alltså låg, och de tunga arbetena är gjorda."),
    ("Soliditet 0 % efter en förlust om 9,1 Mkr", "Låg", "Fasaden kostnadsfördes på ett år i "
     "stället för att skrivas av. Det säger mer om bokföringen än om föreningen, men det "
     "egna kapitalet är negativt tills det hämtats in."),
    ("Energiklass F", "Låg", "180 kWh/kvm/år. Fönstren fick energiglas 2022, efter "
     "deklarationen."),
    ("Badrummet är inte daterat", "Låg", "Beskrivet men varken visat eller daterat."),
  ],
  strengths=[
    "<b>Öppen spis</b> i vardagsrummet, renoverad med rökgångarna 2004.",
    "<b>Balkong runt husets sydöstra hörn</b>, högt över Tessinparken.",
    "Fasad, fönster, tak och stammar är gjorda; föreningen äger marken.",
    "Matplatsen kan bli ett tredje sovrum enligt mäklarens alternativa planritning.",
  ],
  price_reason="Utgångspriset är 10 950 000 kr. Bedömningen görs ur slutpriser på Nedre "
             "Gärdet, kvarteren kring Tessinparken. Det som talar upp "
             "är höjden, hörnläget, parken och den öppna spisen. Det som talar ned är en "
             "förening som just lånat till fasaden och har avgiften höjd två år i rad.",
  renovation="Ingenting som behöver göras enligt annonsen; badrummets ålder anges inte.",
 ),

 dict(
  slug="valhallavagen38", added_on="2026-10-02",
  name="Valhallavägen 38",
  district="Östermalm (vid Roslagsgatan), Stockholm",
  heading="3 rok, 72 kvm, våning 4 av 5 – två balkonger och två kakelugnar i ett hus från 1905",
  agent="Erik Olsson Fastighetsförmedling (Gabriella Löves)",
  url_booli="https://www.booli.se/annons/6292986",
  url_agency="https://www.erikolsson.se/homes/Lagenhet-3rum-Valhallavagen-38-Ostermalm-Stockholm-kommun-5997312",
  asking_price=9750000, living_area=72, secondary_area=0, rooms="3", fee=4206,
  running_costs=800,
  fee_note=" – värme och vatten ingår",
  floor="4 av 5", lift="Ja",
  balcony="Ja – två: en rymlig mot innergården från sovrummet och en mot Valhallavägen från "
          "vardagsrummet",
  build_year="1905",
  energy="F – primärenergital 139 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme, självdrag. "
         "Giltig till 2031-02-25.",
  association="Brf Morkullan 28", org_number="716419-6326",
  land="Äganderätt – föreningen äger fastigheten Morkullan 28, köpt 1986.", owns_land=True,
  association_size="21 bostadsrätter om 1 406 kvm och två lokaler om 170 kvm, uthyrda, i ett "
                   "gathus från 1905 med gårdshus. Äkta förening, registrerad 1986. Gemensam "
                   "innergård och bastu.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-309, skuld_kvm=4618, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="6,49 Mkr hos SEB, varav 5,39 Mkr villkorsandras under 2026, mot 0,48 Mkr "
                    "i likvida medel. Bokslutet anger ingen nettoskuld; maklarens indirekta "
                    "nettoskuld 303 814 kr star i nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "4 618 kr – oförändrat sedan 2022, ingen "
     "amortering"),
    ("Räntebärande skuld totalt", "6,49 Mkr hos SEB på 2,61–2,97 %; 5,39 Mkr villkorsändras "
     "under 2026"),
    ("Bostadens indirekta nettoskuld", "303 814 kr enligt mäklaren"),
    ("Likvida medel", "0,48 Mkr"),
    ("Soliditet", "49 %"),
    ("Räntekänslighet", "6,58 %"),
    ("Genomsnittlig skuldränta", "2,81 %"),
    ("Sparande / kvm totalyta", "−309 kr (2024: −233 kr)"),
    ("Årsavgift / kvm", "702 kr – oförändrad sedan 2024"),
    ("Resultat", "−0,74 Mkr, andra förluståret i rad"),
    ("Avgiftshöjning", "Ingen beslutad. Styrelsen skriver att den behöver utreda om "
     "avgiftsuttaget räcker, och att nya lån behövs för kommande investeringar"),
    ("Energiprestanda", "139 kWh/kvm/år, klass F"),
  ],
  maintenance_done="Vatten- och avloppsstammar, elstigare och fönster byttes och hiss "
                  "installerades 1986. Taket målades 2009, fjärrvärme 2011, delar av "
                  "gatufasaden 2012 och balkonger och gårdsbjälklag 2013. Stammarna spolades "
                  "2021. Kakelugnarna sotades 2015.",
  maintenance_plan="Underhållsplan till 2028, uppdaterad 2026. Takmålning 2026–2027; fasad, "
                 "balkonger och fönster mot Valhallavägen tidigast 2027; en utredning om "
                 "stambyte börjar hösten 2026.",
  view="Fjärde våningen av fem. Vardagsrummet och köket vetter mot Valhallavägen, en bred "
       "esplanad med träd; sovrummen och den stora balkongen mot en lummig innergård där "
       "trädkronorna når upp till balkongen.",
  light="Fönster åt två håll, med sol från morgon till kväll enligt annonsen. Mot gatan är det "
        "öppet över esplanaden, mot gården är det trädkronor och gårdsfasader i samma höjd.",
  light_rating="God",
  light_short="Våning 4 av 5, fönster åt två håll – esplanaden och en lummig gård",
  condition="Sekelskiftesvåning med nyslipade trägolv, ljusa väggar och två kakelugnar, "
            "kontrollerade av säljaren 2026. Köket har vita luckor, rött kakel och "
            "bänkdiskmaskin; badrummet är helkaklat med dusch och tvättmaskin, och det finns "
            "separat wc. Kökets och badrummets ålder anges inte.",
  risks=[
    ("En förening som går med förlust och inte höjer avgiften", "Hög", "Sparandet är "
     "negativt två år i rad, avgiften oförändrad sedan 2024 och lokalhyran har delvis "
     "uteblivit. Styrelsen skriver själv att avgiftsuttaget ska utredas och att nya lån "
     "behövs."),
    ("Stammarna är från 1986, och fasad och fönster mot gatan står på tur", "Medel",
     "Utredningen om stambyte börjar hösten 2026; fasad, balkonger och fönster tidigast "
     "2027. Kassan är 0,48 Mkr, så det mesta lånas."),
    ("5,39 av 6,49 Mkr villkorsändras under 2026", "Låg", "Räntekänsligheten är 6,58 % och "
     "skulden liten."),
    ("Kök och badrum är inte daterade", "Låg", "Köket ser äldre ut på bilderna."),
  ],
  strengths=[
    "<b>Två fungerande kakelugnar</b>, i vardagsrummet och i det stora sovrummet.",
    "<b>Två balkonger</b>, den rymliga mot en lummig och tyst innergård.",
    "Liten skuld per kvm, och föreningen äger marken.",
    "Gemensam bastu och innergård.",
  ],
  price_reason="Föreslagen budstart är 9 750 000 kr. Bedömningen görs ur slutpriser i "
             "kvarteren kring Surbrunnsgatan. Det som talar upp är de två kakelugnarna, de två "
             "balkongerna och den gröna gården. Det som talar ned är en förening utan "
             "sparande, med stambyte och fasad framför sig och en kassa som inte räcker till "
             "något av dem.",
  renovation="Går inte att prissätta: köket och badrummet är i bruk men inte daterade.",
 ),

 dict(
  slug="sankteriksplan15", added_on="2026-10-02", active=False, left_list_on="2026-10-08",
  name="Sankt Eriksplan 15",
  district="Vasastan (Sankt Eriksplan), Stockholm",
  heading="2,5 rok, 72 kvm, högst upp – öppen spis och söderbalkong över takåsarna",
  agent="Edward & Partners (Peter Eriksén)",
  url_booli="https://www.booli.se/bostad/721267",
  url_agency="https://edwardpartners.se/bostader/sankt-eriksplan-15",
  asking_price=11500000, living_area=72, secondary_area=0, rooms="2,5", fee=3091,
  running_costs=1085,
  fee_note=" – värme, vatten, tv och bredband ingår",
  floor="5 av 5", lift="Ja",
  balcony="Ja – söderbalkong från matplatsen, över takåsarna",
  build_year="1927",
  energy="D – primärenergital 92 kWh/kvm/år mot nybyggnadskravet 74. Fjärrvärme, självdrag "
         "och frånluft. Giltig till 2033-05-05.",
  association="Brf Loket 7", org_number="716417-8951",
  land="Äganderätt – föreningen äger fastigheten Loket 7, köpt 2002.", owns_land=True,
  association_size="42 bostadsrätter om 2 784 kvm och fem lokaler om 552 kvm, uthyrda, i ett "
                   "hus från 1927 med två uppgångar mot Sankt Eriksplan och stor innergård. "
                   "Äkta förening, registrerad 2002.",
  accounts_year="2025",
  forening=dict(sparande_kvm=545, skuld_kvm=5208, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="14,5 Mkr hos Nordea i tva lan med forfall 2026-02-05 och 2026-05-06, mot "
                    "2,14 Mkr i kassan. 1 Mkr amorteras om aret. Bokslutet anger ingen "
                    "nettoskuld; maklarens indirekta skuldsattning 402 515 kr star i "
                    "nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "5 208 kr (2021: 7 632 kr) – 1 Mkr amorteras "
     "om året"),
    ("Räntebärande skuld totalt", "14,5 Mkr hos Nordea på 2,37–2,40 %, i två lån som båda "
     "förföll under första halvåret 2026"),
    ("Bostadens indirekta skuldsättning", "402 515 kr enligt mäklaren"),
    ("Kassa", "2,14 Mkr"),
    ("Soliditet", "79 %"),
    ("Räntekänslighet", "10,6 %"),
    ("Sparande / kvm totalyta", "545 kr (2024: 459 kr)"),
    ("Årsavgift / kvm", "490 kr – oförändrad sedan 2022"),
    ("Årsavgifternas andel av intäkter", "30,7 % – fem lokaler bär resten"),
    ("Avgiftshöjning", "Ingen; styrelsen har inte för avsikt att höja"),
    ("Energiprestanda", "92 kWh/kvm/år, klass D"),
  ],
  maintenance_done="Vatten- och avloppsstammar, ventilation och el i en omfattande renovering "
                  "1996. Fasad och fönsterkarmar mot Sankt Eriksplan, kungsbalkonger och "
                  "takterrasser 2007, ny fjärrvärmecentral 2010. Stammarna spolades 2011 och "
                  "2020. Taket renoverades 2024 för att hålla minst tio år till.",
  maintenance_plan="Underhållsplan till 2072, reviderad 2024. Inga större poster – tak, värme, "
                 "vatten eller avlopp – inom fem till tio år enligt styrelsen; tvättstugan är "
                 "den största utgiften i femårsperioden.",
  view="Högst upp i huset. Från balkongen och köket ser man i söder och väster över "
       "takåsarna mot Atlasområdet och Kungsholmen; vardagsrummet vetter mot Sankt Eriksplan "
       "och gatans trädrader.",
  light="<b>Översta våningen med fri utsikt</b> – takåsar framför fönstren i söder och väster "
        "och den öppna platsen på andra sidan. Spröjsade fönster med djupa nischer åt två håll.",
  light_rating="Mycket god",
  light_short="Våning 5 av 5, fritt över takåsarna i söder och väster",
  condition="Renoverad 2024–2025: slipade och oljade fiskbensgolv, travertin med golvvärme i "
            "hallen, handmålade köksluckor och marmorbänk, badrum i Carraramarmor med "
            "golvvärme och ny vägghängd toalett. Öppen spis vid matplatsen, spegeldörrar och "
            "spröjsade fönster. Ett sovrum; en alternativ planritning gör bostaden till en "
            "trea.",
  risks=[
    ("Hela skulden fick ny ränta under 2026", "Medel", "Båda lånen, 14,5 Mkr, förföll i "
     "februari och maj. Räntekänsligheten är 10,6 %, men föreningen sparar 545 kr/kvm och "
     "amorterar 1 Mkr om året."),
    ("En lokal står tom efter en hyresgästs konkurs", "Låg", "Nio månaders hyra uteblev "
     "2025; en ny hyresgäst finns från februari 2026."),
    ("Ett sovrum", "Låg", "En trea kräver en vägg enligt mäklarens alternativa planritning."),
  ],
  strengths=[
    "<b>Öppen spis</b> vid matplatsen, i bruk på bilderna.",
    "<b>Högst upp med fri utsikt</b> och en söderbalkong över takåsarna.",
    "Nyrenoverad 2024–2025 med material av hög klass.",
    "En förening med starkt sparande och låg avgift, som amorterar; den äger marken.",
  ],
  price_reason="Utgångspriset är 11 500 000 kr. Bedömningen görs ur slutpriser kring "
             "Sabbatsberg och Atlasområdet. Det som talar upp är våningen, utsikten, den öppna "
             "spisen och renoveringen. Det som talar ned är att bostaden är en tvåa med ett "
             "sovrum, och ett pris som ligger högt för 72 kvm.",
  renovation="Ingenting i bostaden – den renoverades 2024–2025.",
 ),

 dict(
  slug="birkagatan28a", added_on="2026-10-02", active=False, left_list_on="2026-10-16",
  name="Birkagatan 28A",
  district="Vasastan (Birkastan), Stockholm",
  heading="3 rok, 77 kvm, våning 2,5 av 4 – två kakelugnar och burspråk i en skuldfri "
          "förening",
  agent="SkandiaMäklarna (Joakim Andersson)",
  url_booli="https://www.booli.se/annons/6290729",
  url_agency="https://www.skandiamaklarna.se/hitta-hem/bostadsratt/stockholm/vasastan/128150557/",
  asking_price=None, living_area=77.1, secondary_area=0, rooms="3", fee=2541,
  running_costs=229,
  fee_note=" – värme, vatten, kabel-tv och bredband ingår",
  floor="2,5 av 4", lift="Ja",
  balcony="Ja – mot gården",
  build_year="1903",
  energy="C – primärenergital 72 kWh/kvm/år mot nybyggnadskravet 74. Fjärrvärme och "
         "frånluftsvärmepump. Giltig till 2030-10-01.",
  association="Brf Gjutaren 16", org_number="716418-6434",
  land="Äganderätt – föreningen äger fastigheten Gjutaren 16, köpt 1997.", owns_land=True,
  association_size="30 bostadsrätter om 2 352 kvm och fyra lokaler om 510 kvm i husen "
                   "Birkagatan 28 och Tomtebogatan 7 från 1903. Äkta förening, registrerad "
                   "1984. Lokalerna bär mer än hälften av intäkterna.",
  accounts_year="2025",
  forening=dict(sparande_kvm=191, skuld_kvm=319, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="Ett lan om 0,75 Mkr hos Swedbank mot 1,57 Mkr i likvida medel; styrelsen "
                    "har beslutat att amortera bort det. Maklaren anger skuldfri"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "319 kr – ett lån om 0,75 Mkr som styrelsen "
     "beslutat lösa"),
    ("Likvida medel", "1,57 Mkr"),
    ("Bostadens indirekta nettoskuld", "0 kr enligt mäklaren"),
    ("Soliditet", "95 %"),
    ("Räntekänslighet", "0,78 %"),
    ("Sparande / kvm totalyta", "191 kr (2024: 174 kr)"),
    ("Årsavgift / kvm", "409 kr"),
    ("Årsavgifternas andel av intäkter", "46 % – fyra lokaler bär resten"),
    ("Avgiftshöjning", "5 % i januari 2025; styrelsen planerar 10 % från årsskiftet "
     "2026/27, som inte ligger i annonsens avgift"),
    ("Energiprestanda", "72 kWh/kvm/år, klass C"),
  ],
  maintenance_done="Fönstren på femte våningen byttes 2024, liksom alla liggande "
                  "avloppsledningar i källaren; stammarna spolades samma år och ventilationen "
                  "i lokalerna uppgraderades 2024–2025. När stammarna senast byttes framgår "
                  "inte.",
  maintenance_plan="Underhållsplan 2022–2052, uppdaterad 2026. Fönsterrenovering på våning "
                 "1–4 hösten 2026, yttertaket 2027 och omputsning av gatufasaderna 2028, båda "
                 "efter bedömning. Enligt mäklaren betalas de med befintlig kassa.",
  view="Våning 2,5 av 4, genomgående. Burspråket vetter mot Birkagatan, en smal gata med "
       "uteserveringar och sekelskiftesfasader tvärs över; balkongen mot gården.",
  light="Genomgående med burspråk mot gatan och balkong mot gården. Men lågt i huset: "
        "fasaderna tvärs över Birkagatan står nära, och mot gården är det gårdsfasader.",
  light_rating="Måttlig",
  light_short="Våning 2,5 av 4, genomgående med burspråk – fasaderna tvärs över står nära",
  condition="Sekelskiftestrea med enhetlig fiskbensparkett, två kakelugnar och burspråk. "
            "Bostaden är i skedet Snart till salu, och annonsen visar ännu inga bilder "
            "inifrån – kök och badrum är varken beskrivna eller visade.",
  risks=[
    ("Ingenting är visat inifrån", "Medel", "Bostaden är i skedet Snart till salu; skicket på "
     "kök och badrum går inte att bedöma före visningen."),
    ("Avgiften höjs 10 % från 2027", "Låg", "Planerat av styrelsen och inte i annonsens "
     "avgift; den är ändå låg."),
    ("Lokalerna bär mer än halva intäkterna", "Låg", "1,1 Mkr om året från fyra lokaler. "
     "En tom lokal syns i avgiften."),
    ("Stammarnas ålder framgår inte", "Låg", "Bara de liggande ledningarna i källaren är "
     "bytta, 2024."),
  ],
  strengths=[
    "<b>Två kakelugnar</b>, burspråk och fiskbensparkett.",
    "<b>En förening utan skuld</b> och med 95 % soliditet; underhållet betalas ur kassan.",
    "Låg avgift, även efter den planerade höjningen.",
    "Genomgående planlösning med balkong mot gården.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden ligger som kommande försäljning – "
             "så bedömningen görs ur slutpriser i Birkastan. Det som talar upp är kakelugnarna, "
             "burspråket och en förening utan skuld. Det som talar ned är det låga läget mot en "
             "smal gata och att skicket inte är visat.",
  renovation="Går inte att prissätta: skicket är beskrivet men inte visat.",
 ),

 # -- tillkomna med listlasningen 8 oktober 2026
 dict(
  slug="sigtunagatan5", added_on="2026-10-08", active=False, left_list_on="2026-10-16",
  name="Sigtunagatan 5",
  district="Vasastan (vid Vasaparken), Stockholm",
  heading="3 rok, 62 + 13 kvm, vindsvåning 6 av 6 – terrass i sydväst och fungerande eldstad "
          "under takbjälkarna",
  agent="Fastighetsbyrån Vasastan (Robert Ljungström)",
  url_booli="https://www.booli.se/annons/6286235",
  url_agency="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/objekt/?objektID=3333894",
  asking_price=11995000, living_area=62, secondary_area=13, rooms="3", fee=3229,
  running_costs=850,
  fee_note=" – värme, vatten och bredband ingår",
  floor="6 av 6 (vind)", lift="Ja",
  balcony="Ja – terrass om cirka 5 kvm i sydväst, sol från lunch till kväll",
  build_year="1911",
  energy="Primärenergital 105 kWh/kvm/år enligt mäklaren; energideklarationen är inskannad.",
  association="Brf Kamelian 24", org_number="716409-9033",
  land="Äganderätt – föreningen äger fastigheten Kamelian 24, köpt 1987.", owns_land=True,
  association_size="22 bostadsrätter om 1 832 kvm och två lokaler om 345 kvm i gathus och "
                   "gårdshus från 1911 vid Vasaparken. Äkta förening, registrerad 1986. Åtta "
                   "garageplatser hyrs ut.",
  accounts_year="2025",
  forening=dict(sparande_kvm=231, skuld_kvm=1999, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="3,66 Mkr hos Nordea mot cirka 0,83 Mkr i kassa och pa konton hos "
                    "forvaltaren. Bokslutet anger ingen nettoskuld"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "1 999 kr"),
    ("Räntebärande skuld totalt", "3,66 Mkr hos Nordea; 2,06 Mkr på 3,43 % villkorsändras "
     "2026-07-15, 1,6 Mkr på 2,71 % 2027"),
    ("Likvida medel", "cirka 0,83 Mkr, varav 0,63 Mkr på räntekonto"),
    ("Soliditet", "80 %"),
    ("Räntekänslighet", "3,61 %"),
    ("Genomsnittlig skuldränta", "3,85 %"),
    ("Sparande / kvm totalyta", "231 kr (2024: 135 kr)"),
    ("Årsavgift / kvm", "554 kr"),
    ("Årsavgifternas andel av intäkter", "66,5 % – lokaler och garage bär resten"),
    ("Avgiftshöjning", "10 % i januari 2025, som ligger i annonsens avgift; ingen planerad "
     "för 2026"),
  ],
  maintenance_done="Rör- och elstammar byttes 1984 och fasaden putsades om 1994. Nya balkonger "
                  "2001–2002, nytt gårdsbjälklag 2003–2004, ny fjärrvärmeanläggning 2009, "
                  "taket målat 2015 och fönstren 2016 och 2025. Stammarna spolades 2006 och "
                  "2020, och gårdshusets hiss renoverades 2024–2025.",
  maintenance_plan="Ny underhållsplan 2026–2076. Ingen större renovering är planerad för "
                 "innevarande år; stammarna från 1984 är planens tyngsta kommande post.",
  view="Vindsvåning högst upp i huset, med terrassen och vardagsrummets fönster mot sydväst "
       "över Vasastans takåsar. Vasaparken ligger vid huset men syns inte från bostaden på "
       "bilderna.",
  light="<b>Högst upp, med himmel och takåsar framför fönstren</b> och en terrass i sydväst "
        "med sol från lunch till kväll. Vindens takfönster och kupor ger mindre fönsteryta än "
        "en vanlig våning, men ingenting skymmer.",
  light_rating="Mycket god",
  light_short="Vind 6 av 6, terrass i sydväst över takåsarna",
  condition="Vindsvåning med takhöjd upp till 4,10 m och synliga takbjälkar. Köket i vitt med "
            "diskmaskin och fläkt från 2020; badrummet helkaklat med dusch och tvättmaskin "
            "(2022). Eldstaden byggdes 2021 och fungerar enligt säljaren. Ombyggd från tvåa "
            "till trea; föreningen har den registrerad som 65 kvm.",
  risks=[
    ("Stammarna är från 1984", "Medel", "Spolade 2020 men inte relinade eller bytta. Den nya "
     "underhållsplanen till 2076 bör säga när; skulden är låg nog att bära ett stambyte."),
    ("Biarea i snedtak", "Låg", "13 av 75 kvm är biarea under snedtak; föreningen räknar "
     "lägenheten som 65 kvm och en tvåa."),
    ("2,06 Mkr villkorsändras i juli 2026", "Låg", "Räntekänsligheten är 3,61 % och skulden "
     "liten."),
  ],
  strengths=[
    "<b>Fungerande eldstad</b> under takbjälkarna, byggd 2021.",
    "<b>Terrass i sydväst</b> högst upp över takåsarna.",
    "Låg skuld, positivt sparande och föreningen äger marken.",
    "Vasaparken utanför porten.",
  ],
  price_reason="Utgångspriset är 11 995 000 kr. Bedömningen görs ur slutpriser i kvarteren "
             "kring Sabbatsberg och Vasaparken. Det som talar upp är vindsläget, terrassen, "
             "eldstaden och föreningen. Det som talar ned är att en femtedel av ytan är biarea "
             "under snedtak.",
  renovation="Ingenting som behöver göras enligt annonsen; kök och bad är i gott skick.",
 ),

 dict(
  slug="ludvigsbergsgatan33", added_on="2026-10-08", active=False, left_list_on="2026-10-11",
  name="Ludvigsbergsgatan 33",
  district="Södermalm (Skinnarviksberget), Stockholm",
  heading="3 rok, 81 kvm, våning 5 av 6 – utsikt över Riddarfjärden i en skuldfri förening på "
          "tomträtt",
  agent="BOSTHLM Södermalm (Cecilia Heikkilä Steen)",
  url_booli="https://www.booli.se/bostad/662772",
  url_agency="https://www.bosthlm.se/objekt/1965823",
  asking_price=10495000, living_area=81, secondary_area=0, rooms="3", fee=3735,
  running_costs=700,
  fee_note=" – värme, vatten och kabel-tv ingår; bredband tillkommer med 90 kr/mån",
  floor="5 av 6", lift="Ja",
  balcony="Ja – i söderläge mot gården, något större än standard, med markis",
  build_year="1963",
  energy="F – primärenergital 168 kWh/kvm/år mot nybyggnadskravet 80. Bergvärme och "
         "solceller sedan 2026.",
  association="Brf Skinnarviksberget nr 2", org_number="716422-0829",
  land="Tomträtt – Haren 3, upplåten av Stockholms stad med avtal 2024–2044. Avgälden stiger "
       "från 1,42 Mkr 2025 till 2,03 Mkr 2028 och ligger sedan fast till 2044.",
  owns_land=False,
  association_size="97 lägenheter, varav 93 bostadsrätter och fyra hyresrätter, om 7 042 kvm "
                   "i ett hus från 1963 av Sverker Feuk. Äkta förening; köpte fastigheten av "
                   "Svenska Bostäder 2001. 61 parkeringsplatser.",
  accounts_year="2025",
  forening=dict(sparande_kvm=52, skuld_kvm=0, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="skuldfri med 6,86 Mkr i kassan. Tomtrattsavgalden stiger med 0,6 Mkr om "
                    "aret till 2028"),
  key_figures=[
    ("Räntebärande skuld", "0 kr – skuldfri"),
    ("Kassa", "6,86 Mkr (2024: 7,13 Mkr)"),
    ("Soliditet", "97,8 %"),
    ("Sparande / kvm totalyta", "52 kr (2024: −2 kr)"),
    ("Årsavgift / kvm", "573 kr"),
    ("Tomträttsavgäld", "1,42 Mkr 2025, 1,60 Mkr 2026, 1,80 Mkr 2027 och 2,03 Mkr 2028–2043"),
    ("Avgiftshöjning", "10 % 2025 och 5 % i april 2026, som ligger i annonsens avgift. "
     "Styrelsen skriver att den måste se över hur den stigande avgälden ska täckas"),
    ("Energiprestanda", "168 kWh/kvm/år"),
  ],
  maintenance_done="Stammarna relinades 2012–2013 och elstigarna byttes 2016. Bergvärme 2017, "
                  "fönstren målade 2019–2020, och taket lades om 2024 med solceller som togs i "
                  "drift 2026. Badrummet i lägenheten renoverades 2022.",
  maintenance_plan="Underhållsplanen ska revideras med den nya förvaltaren. Under tio år "
                 "ligger fasaden, utemiljön och relining av inkommande vatten; de betalas ur "
                 "kassan.",
  view="Femte våningen av sex på Skinnarviksberget. Vardagsrummet och det mindre sovrummet ser "
       "fritt över Riddarfjärden, Stadshuset och Münchenbryggeriet; köket och det större "
       "sovrummet med balkongen vetter mot en grön innergård.",
  light="<b>Fritt över Riddarfjärden</b> från vardagsrummets fönsterparti, utan insyn och "
        "utan något som skymmer. Mot gården en balkong i söder över takåsar och grönska.",
  light_rating="Utmärkt",
  light_short="Våning 5 av 6, fritt över Riddarfjärden och en söderbalkong mot gården",
  condition="Ljus sextiotalstrea med ekparkett. Köket är delvis i originalutförande med nyare "
            "vitvaror; badrummet renoverades 2022 i mikrocement med badkar, och det finns "
            "separat wc. Stor klädkammare och ett förråd som används som kontor.",
  risks=[
    ("Tomträtt med stigande avgäld", "Hög", "Avgälden stiger från 1,42 till 2,03 Mkr om året "
     "till 2028 – omkring en sjättedel av årsavgifterna – och avtalet omförhandlas 2044. "
     "Styrelsen har inte bestämt hur ökningen ska täckas."),
    ("Köket är i original", "Låg", "Fungerande med moderna vitvaror, men ett kök från "
     "sextiotalet."),
    ("Energiklass F", "Låg", "168 kWh/kvm/år; bergvärme och solceller drar ned kostnaden."),
  ],
  strengths=[
    "<b>Utsikt över Riddarfjärden och Stadshuset</b> från vardagsrummet.",
    "<b>Skuldfri förening</b> med 6,86 Mkr i kassan och nytt tak.",
    "Balkong i söderläge mot en grön gård.",
    "Badrummet renoverat 2022.",
  ],
  price_reason="Utgångspriset är 10 495 000 kr. Bedömningen görs ur slutpriser kring "
             "Mariatorget. Det som talar upp är utsikten och den skuldfria föreningen. Det som "
             "talar ned är tomträtten och den stigande avgälden, och ett kök i original.",
  renovation="Köket är delvis i originalutförande; ett nytt kök är en möjlighet snarare än "
             "ett behov, eftersom det fungerar och har nya vitvaror.",
 ),

 dict(
  slug="katarinabangata37", added_on="2026-10-08",
  name="Katarina Bangata 37",
  district="Södermalm (vid Nytorget), Stockholm",
  heading="3 rok, 70,5 kvm, våning 4 – totalrenoverad 2024 med balkong mot gården",
  agent="Alicia Edelman (Markus Olsson)",
  url_booli="https://www.booli.se/bostad/631965",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/katarina-bangata-37-stockholm-obj5nzrdmc3hcmn6qj4bv",
  asking_price=9250000, living_area=70.5, secondary_area=0, rooms="3", fee=4890,
  running_costs=708,
  fee_note=" – värme och vatten ingår; bredband tillkommer med 149 kr/mån",
  floor="4", lift="Ja",
  balcony="Ja – mot innergården, med kvällssol",
  build_year="1912",
  energy="E – primärenergital 144 kWh/kvm/år mot nybyggnadskravet 80. Fjärrvärme. Utförd "
         "2018.",
  association="Bostadsföreningen Alfa UPA", org_number="702000-0282",
  land="Äganderätt – föreningen äger fastigheten Bondetorpet 16.", owns_land=True,
  association_size="52 andelslägenheter om 3 776 kvm i ett hus från 1912 på Katarina Bangata "
                   "och Södermannagatan. En äldre bostadsförening, registrerad 1919, som "
                   "beskattas som privatbostadsföretag. Gemensam takvåning med takterrass, "
                   "bastu och kamin.",
  accounts_year="2025",
  forening=dict(sparande_kvm=250, skuld_kvm=4927, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="18,6 Mkr hos Nordea pa 2,37 % till 2027-02-15 mot 0,95 Mkr i kassan. "
                    "Bokslutet anger ingen nettoskuld; maklarens indirekta nettoskuld 333 522 kr "
                    "star i nyckeltalen men raknas inte"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "4 927 kr (2024: 5 086 kr) – amorteras"),
    ("Räntebärande skuld totalt", "18,6 Mkr hos Nordea på 2,37 %, bunden till 2027-02-15"),
    ("Bostadens indirekta nettoskuld", "333 522 kr enligt mäklaren"),
    ("Kassa", "0,95 Mkr"),
    ("Soliditet", "3 % – en bokföringsfråga i en förening från 1919"),
    ("Räntekänslighet", "6 %"),
    ("Genomsnittlig skuldränta", "2,81 %"),
    ("Sparande / kvm totalyta", "250 kr (2024: 189 kr)"),
    ("Årsavgift / kvm", "822 kr"),
    ("Avgiftshöjning", "15 % i januari 2024, som ligger i annonsens avgift; ingen ny "
     "aviserad"),
  ],
  maintenance_done="Stammarna byttes 2021. Taket målades 2024–2025, balkongerna piskades 2024 "
                  "och hissen fick ny motor och nytt styrsystem 2025.",
  maintenance_plan="Underhållsplan från 2009, uppdaterad 2022, med 590 000 kr om året till "
                 "underhållsfonden. Närmast tvättstuga och soprum.",
  view="Fjärde våningen. Vardagsrummet och köket ser över Katarina Bangatas trädrad och "
       "himmel; sovrummet och balkongen vetter mot innergården.",
  light="Stora fönster med mycket himmel mot gatan och en balkong mot gården med kvällssol. "
        "Katarina Bangata är bred, men fasaderna tvärs över står i samma höjd.",
  light_rating="God",
  light_short="Våning 4, fönster mot Katarina Bangata och balkong mot gården",
  condition="Totalrenoverad 2024: nytt kök med Bertazzoni-spis, ny el och nytt elskåp, nya "
            "gasledningar, slipade golv och platsbyggd förvaring. Badrummet renoverades 2021 "
            "vid föreningens stambyte, med golvvärme. Det tredje rummet är litet och skapades "
            "2024.",
  risks=[
    ("En äldre bostadsförening", "Låg", "Bostadsföreningen Alfa UPA är ingen "
     "bostadsrättsförening i lagens mening; villkoren för ägande och medlemskap står i "
     "stadgarna. Banker lånar ut på andelen, men det är värt att fråga föreningen."),
    ("Skulden är på medelnivå", "Låg", "4 927 kr/kvm, bunden till februari 2027 och "
     "amorteras."),
    ("Det tredje rummet är litet", "Låg", "Ett barnrum eller arbetsrum."),
  ],
  strengths=[
    "<b>Totalrenoverad 2024</b>, badrummet 2021 med nya stammar.",
    "Nytorget runt hörnet.",
    "Gemensam takvåning med takterrass och bastu.",
    "Balkong mot innergården med kvällssol.",
  ],
  price_reason="Utgångspriset är 9 250 000 kr. Bedömningen görs ur slutpriser i Tullgården "
             "kring Nytorget. Det som talar upp är renoveringen och läget. Det som talar ned "
             "är en lägenhet utan utsikt och en skuld på medelnivå.",
  renovation="Ingenting – totalrenoverad 2024 och badrummet 2021.",
 ),

 dict(
  slug="tomtebogatan13b", added_on="2026-10-08", active=False, left_list_on="2026-10-11",
  name="Tomtebogatan 13B",
  district="Vasastan (Birkastan), Stockholm",
  heading="2 rok, 71 kvm, våning 4 av 4 – högst upp med kakelugn och söderbalkong, utan hiss",
  agent="Tradition Fastighetsmäkleri (Magnus Larsson)",
  url_booli="https://www.booli.se/annons/6300829",
  url_agency="https://tradition.se/bostad/lagenhet/tomtebogatan-13-b-4-tr-stockholm-obj5q3m4lg2tl258xv4bq",
  asking_price=9875000, living_area=71, secondary_area=0, rooms="2", fee=4201,
  running_costs=550,
  fee_note=" – värme och vatten ingår; tv, bredband och telefoni tillkommer med 169 kr/mån",
  floor="4 av 4", lift="Nej",
  balcony="Ja – i söderläge mot innergården, från köket",
  build_year="1909",
  energy="E – primärenergital 137 kWh/kvm/år mot nybyggnadskravet 78. Fjärrvärme. Utförd "
         "2018.",
  association="Brf Eldaren 3", org_number="716417-7946",
  land="Äganderätt – föreningen äger fastigheten Eldaren 3, köpt 1982.", owns_land=True,
  association_size="31 bostadsrätter om 2 054 kvm och fyra lokaler om 680 kvm – en "
                   "boxningsklubb, ett glasmästeri och en fotvård – i gathus och gårdshus från "
                   "1909. Äkta förening, registrerad 1982. Båda råvindarna är outnyttjade.",
  accounts_year="2025",
  forening=dict(sparande_kvm=226, skuld_kvm=5988, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="12,3 Mkr hos Nordea pa bokslutsdagen; maklaren anger 11,1 Mkr per "
                    "2026-10-06. Kassan 1,23 Mkr. Bokslutet ar inskannat och last sida for sida"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "5 988 kr på bokslutsdagen; 11,1 Mkr i oktober "
     "2026 enligt mäklaren, alltså omkring 5 400 kr"),
    ("Räntebärande skuld totalt", "12,3 Mkr hos Nordea på 2,37–2,40 %; båda lånen "
     "villkorsändras under 2026"),
    ("Kassa", "1,23 Mkr"),
    ("Soliditet", "0 %"),
    ("Räntekänslighet", "8,14 %"),
    ("Genomsnittlig skuldränta", "2,74 %"),
    ("Sparande / kvm totalyta", "226 kr (2024: 164 kr, 2023: −96 kr)"),
    ("Årsavgift / kvm", "735 kr"),
    ("Årsavgifternas andel av intäkter", "58,7 % – lokalerna bär 1,05 Mkr"),
    ("Avgiftshöjning", "5 % i januari 2025 och 5 % i januari 2026, båda i annonsens avgift. "
     "Beslut om nästa års avgift tas i november 2026"),
    ("Energiprestanda", "137 kWh/kvm/år, klass E"),
  ],
  maintenance_done="Huset totalrenoverades 1972 med nya vatten- och avloppsstammar och "
                  "elstigare. Nytt plåttak 1991, målat 2006 och 2021; fasaden renoverades "
                  "2002, balkongerna kom 2000, gårdsbjälklagen 2019 och treglasfönster i alla "
                  "lägenheter 2023. Delar av avloppsstammarna i källaren byttes 2007–2014.",
  maintenance_plan="Underhållsplan 2025–2074. Stammarna från 1972 är den tunga posten som "
                 "återstår.",
  view="Högst upp i huset, med fönster åt två håll: mot himmel och takåsar, och mot gården "
       "där balkongen ligger i söder.",
  light="<b>Högst upp med fönster i dubbla väderstreck</b> och fritt över takåsarna, utan "
        "insyn. Balkongen mot gården ligger i söder och har sol hela dagen enligt annonsen.",
  light_rating="Mycket god",
  light_short="Våning 4 av 4, dubbla väderstreck över takåsarna, söderbalkong",
  condition="Omsorgsfullt renoverad sekelskiftestvåa med stuckatur, spegeldörrar, furugolv och "
            "en fungerande kakelugn. Matsalsköket har disk- och tvättmaskin bakom luckor; "
            "badrummet är helkaklat med golvvärme. Renoveringarna är inte daterade.",
  risks=[
    ("Stammarna är från 1972", "Medel", "Delar av avloppsstammarna i källaren är bytta, men "
     "stammarna i husets lägenheter är från totalrenoveringen. Ett stambyte ligger i den "
     "närmaste tioårsperioden."),
    ("Ingen hiss till fjärde våningen", "Låg", "Gathuset har en hiss, men inte uppgången till "
     "lägenheten enligt annonsen."),
    ("Hela skulden villkorsändras under 2026", "Låg", "Räntekänsligheten är 8,14 %, och "
     "lokalerna bär en stor del av intäkterna."),
  ],
  strengths=[
    "<b>Fungerande kakelugn</b>, stuckatur och sekelskiftesdetaljer.",
    "<b>Högst upp i dubbla väderstreck</b>, med söderbalkong.",
    "Fyra lokaler och två outnyttjade råvindar i föreningen.",
    "Treglasfönster sedan 2023.",
  ],
  price_reason="Utgångspriset är 9 875 000 kr. Bedömningen görs ur slutpriser i Birkastan. Det "
             "som talar upp är läget högst upp, kakelugnen och renoveringen. Det som talar ned "
             "är att den saknar hiss, har ett sovrum, och en förening med stammar från 1972.",
  renovation="Ingenting som behöver göras enligt annonsen.",
 ),

 dict(
  slug="bergsgatan26", added_on="2026-10-08",
  name="Bergsgatan 26",
  district="Kungsholmen (Östra Kungsholmen), Stockholm",
  heading="2,5 rok, 67 kvm, våning 2 av 5 – kakelugn och balkong mot gården i en högt belånad "
          "förening",
  agent="Widerlöv (Natalie Strand)",
  url_booli="https://www.booli.se/annons/6109523",
  url_agency="https://widerlov.se/bostader/bergsgatan-26/",
  asking_price=None, living_area=67, secondary_area=0, rooms="2,5", fee=6249,
  running_costs=690,
  fee_note=" – värme och vatten ingår; balkongen tillkommer med 79 kr/mån och bredband med "
           "129 kr/mån",
  floor="2 av 5", lift="Ja",
  balcony="Ja – från vardagsrummet, mot grönska och innergård",
  build_year="1882",
  energy="F – primärenergital 152 kWh/kvm/år mot nybyggnadskravet 80. Fjärrvärme.",
  association="Brf Emerald 2", org_number="769629-6479",
  land="Äganderätt – föreningen äger fastigheten Smaragden 2, köpt 2016.", owns_land=True,
  association_size="13 bostadsrätter och fyra hyresrätter om 228 kvm, totalt 1 078 kvm, i ett "
                   "hus från 1882. Äkta förening, ombildad 2016.",
  accounts_year="2025",
  forening=dict(sparande_kvm=217, skuld_kvm=26471, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="22,5 Mkr hos SEB mot 1,46 Mkr i kassan, varav 15 Mkr villkorsandras under "
                    "2026. 16 729 kr/kvm av skulden motsvarar hyresratternas ombildningsvarde. "
                    "Maklarens indirekta nettoskuld 1 609 342 kr"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "26 471 kr – oförändrad sedan ombildningen"),
    ("Räntebärande skuld totalt", "22,5 Mkr hos SEB på 1,03–2,95 %; 15 Mkr villkorsändras "
     "under 2026"),
    ("Bostadens indirekta nettoskuld", "1 609 342 kr enligt mäklaren"),
    ("Kassa", "1,46 Mkr"),
    ("Soliditet", "70 %"),
    ("Räntekänslighet", "24,44 %"),
    ("Genomsnittlig skuldränta", "2,14 %"),
    ("Sparande / kvm totalyta", "217 kr (2024: 168 kr)"),
    ("Årsavgift / kvm", "1 076 kr"),
    ("Avgiftshöjning", "Ingen planerad, men styrelsen skriver att en kan komma under året "
     "beroende på räntorna"),
  ],
  maintenance_done="Stammarna byttes 1980 och spolades 2016, 2021 och 2026. Hissen renoverades "
                  "2017 och värmecentralen byttes 2018. Gårdsfasaden renoveras och fönstren "
                  "målas 2026.",
  maintenance_plan="Underhållsplan till 2035–2037. Fasaden mot gården och fönstren i "
                 "vindslägenheterna 2026; övrig fönsterrenovering är uppskjuten.",
  view="Andra våningen av fem. Vardagsrummet och balkongen vetter mot grönska och innergård, "
       "köket och sovrummet mot Bergsgatan.",
  light="Lågt i huset. Mot gården grönska och gårdsfasader, mot gatan fasaderna tvärs över "
        "Bergsgatan.",
  light_rating="Måttlig",
  light_short="Våning 2 av 5, balkong mot en grön gård",
  condition="Sekelskiftesvåning med breda golvtiljor, stuckatur och en fungerande kakelugn, "
            "besiktigad 2025. Köket i grått med kyl och frys från 2025; badrummet är nyligen "
            "renoverat med golvvärme. Walk-in closet från 2025.",
  risks=[
    ("Mycket hög skuld", "Hög", "26 471 kr/kvm, bostadens andel 1,6 Mkr, och "
     "räntekänsligheten är 24 %: en procentenhet högre ränta kräver en fjärdedel högre "
     "avgift. Två tredjedelar av lånen villkorsändras under 2026."),
    ("Hyresrätterna är tänkta att bära skulden", "Medel", "Fyra hyresrätter om 228 kvm ska "
     "enligt mäklaren betala av lånen när de säljs – det är en förhoppning och inte en plan."),
    ("Stammarna är från 1980", "Låg", "Spolade tre gånger."),
  ],
  strengths=[
    "<b>Fungerande kakelugn</b>, besiktigad 2025.",
    "Balkong mot en grön innergård.",
    "Nyrenoverat badrum.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden ligger som kommande försäljning – "
             "så bedömningen görs ur slutpriser på Östra Kungsholmen. Det som talar upp är "
             "kakelugnen och sekelskiftesdetaljerna. Det som talar ned är föreningens skuld och "
             "det låga läget.",
  renovation="Ingenting som behöver göras enligt annonsen.",
 ),

 dict(
  slug="sandhamnsgatan42b", added_on="2026-10-08",
  name="Sandhamnsgatan 42B",
  district="Gärdet (Övre Gärdet), Stockholm",
  heading="5 rok, 118 kvm, våning 7 av 7 – fyra sovrum och stor balkong i sydväst, på tomträtt",
  agent="Länsförsäkringar Fastighetsförmedling Östermalm (Viktor Bjälkenfalk)",
  url_booli="https://www.booli.se/bostad/720324",
  url_agency="https://www.lansfast.se/till-salu/bostadsratt/stockholm/stockholm/stockholm/sandhamnsgatan-42b-7-tr/cmbolgh5abjd82srvas25l0/",
  asking_price=10995000, living_area=118, secondary_area=0, rooms="5", fee=9413,
  running_costs=None,
  fee_note=" – värme, vatten och grundutbud tv ingår; bredband tillkommer med 85 kr/mån",
  floor="7 av 7", lift="Ja",
  balcony="Ja – stor balkong i sydväst högst upp, utan balkong ovanför",
  build_year="1993",
  energy="E – primärenergital 103 kWh/kvm/år mot nybyggnadskravet 75. Utförd 2026.",
  association="Brf Smyrna", org_number="716426-2763",
  land="Tomträtt – mäklaren anger att föreningen inte äger marken, och bokslutet redovisar "
       "tomträttsavgäld och ett vunnet mål i Högsta domstolen om dess höjning. Bokslutets "
       "rad om äganderätt är fel.",
  owns_land=False,
  association_size="86 bostadsrätter om 7 240 kvm och en lokal i ett hus från 1993. Äkta "
                   "förening, registrerad 1991. Delar garage och gård med grannföreningen.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-430, skuld_kvm=7244, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="52,45 Mkr hos SEB mot 5,49 Mkr i likvida medel; 42,35 Mkr villkorsandras "
                    "under 2026. Sparandet 2025 (1 343 kr) ar redovisningstekniskt -- en "
                    "aterford avgaldsskuld -- sa 2024 ars varde anvands"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "7 244 kr"),
    ("Räntebärande skuld totalt", "52,45 Mkr hos SEB på 1,09–2,64 %; 42,35 Mkr "
     "villkorsändras under 2026"),
    ("Bostadens indirekta nettoskuld", "813 540 kr enligt mäklaren"),
    ("Likvida medel", "5,49 Mkr"),
    ("Soliditet", "46 %"),
    ("Räntekänslighet", "5,81 %"),
    ("Sparande / kvm totalyta", "1 343 kr 2025, men redovisningstekniskt; −430 kr 2024"),
    ("Årsavgift / kvm", "1 247 kr"),
    ("Avgiftsändring", "Sänkt 10 % i juli 2025, 10 % i december 2025 och 10 % i april 2026"),
  ],
  maintenance_done="Hissarna moderniserades 2023 och stammarna spolades 2024. Värmesystemet "
                  "underhölls 2020–2024.",
  maintenance_plan="Underhållsplan 2022–2070, uppdaterad 2026. Under 2026 byts undercentral, "
                 "värmepump och ventiler.",
  view="Högst upp i huset. Vardagsrummet och den stora balkongen vetter mot sydväst och "
       "grönska; Gärdets fält ligger några kvarter bort.",
  light="<b>Högsta våningen med stora fönsterpartier</b> och en balkong i sydväst utan "
        "balkong ovanför. Framför är det grönska och lägre hus.",
  light_rating="Mycket god",
  light_short="Våning 7 av 7, stor balkong i sydväst över grönska",
  condition="Lägenhet från 1993 med fyra sovrum, två badrum (det större med fönster, badkar och "
            "tvättmaskin) och ett kök med köksö. Skicket beskrivs men renoveringar dateras "
            "inte.",
  risks=[
    ("Tomträtt", "Hög", "Föreningen äger inte marken. Avgälden har just prövats i Högsta "
     "domstolen, där föreningen vann."),
    ("Hög skuld som villkorsändras nu", "Medel", "7 244 kr/kvm, varav fyra femtedelar får ny "
     "ränta under 2026 – samtidigt som avgiften sänkts tre gånger."),
    ("Hög avgift", "Medel", "9 413 kr/mån för 118 kvm."),
  ],
  strengths=[
    "<b>Fyra sovrum och två badrum</b> på 118 kvm.",
    "<b>Stor balkong i sydväst</b> högst upp.",
    "Hissarna nya 2023.",
  ],
  price_reason="Utgångspriset är 10 995 000 kr. Bedömningen görs ur slutpriser på Övre Gärdet. "
             "Det som talar upp är ytan, höjden och balkongen. Det som talar ned är tomträtten, "
             "skulden och avgiften.",
  renovation="Går inte att prissätta: skicket är beskrivet men inte visat.",
 ),

 dict(
  slug="bjurholmsplan17", added_on="2026-10-08",
  name="Bjurholmsplan 17",
  district="Södermalm (Sofia, vid Nytorget), Stockholm",
  heading="3,5 rok, 84 kvm, våning 3 av 5 – hörnlägenhet med burspråk över Bjurholmsplan",
  agent="Bjurfors Södermalm (Adde Duna)",
  url_booli="https://www.booli.se/annons/6296734",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/sodermalm-sofia/bjurholmsplan-17/",
  asking_price=None, living_area=84, secondary_area=0, rooms="3,5", fee=4973,
  running_costs=None,
  fee_note=" – värme och vatten ingår; bredband tillkommer med 169 kr/mån",
  floor="3 av 5", lift="Ja",
  balcony="Nej",
  build_year="1929",
  energy="E – primärenergital 148 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme.",
  association="Brf Harven 58", org_number="716403-4014",
  land="Äganderätt – föreningen äger fastigheten Harven 58.", owns_land=True,
  association_size="45 bostadsrätter om 1 829 kvm och en lokal om 120 kvm i ett hus från "
                   "1929–1930 vid Bjurholmsplan.",
  accounts_year="2025",
  forening=dict(sparande_kvm=44, skuld_kvm=3514, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="6,43 Mkr hos Stadshypotek mot 0,17 Mkr i likvida medel; 5,44 Mkr "
                    "villkorsandras under 2026. Maklarens indirekta nettoskuld 242 140 kr"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "3 514 kr"),
    ("Räntebärande skuld totalt", "6,43 Mkr hos Stadshypotek på 2,86–3,34 %; 5,44 Mkr "
     "villkorsändras under 2026"),
    ("Bostadens indirekta nettoskuld", "242 140 kr enligt mäklaren"),
    ("Likvida medel", "0,17 Mkr"),
    ("Soliditet", "77 %"),
    ("Räntekänslighet", "4,77 %"),
    ("Sparande / kvm totalyta", "44 kr (2024: −3 kr, 2023: −7 kr)"),
    ("Årsavgift / kvm", "737 kr"),
    ("Avgiftshöjning", "5 % i juni 2025, som ligger i annonsens avgift"),
  ],
  maintenance_done="Stammarna och elstigarna byttes 1989–1990. Fasad, fönster, balkonger och "
                  "tak renoverades 2017, hissen 2015 och värmecentralen 2019. Två vattenläckor "
                  "2025; stammarna spolas 2026.",
  maintenance_plan="Underhållsplan 2024–2073. Under 2026 stamspolning och nytt soprum.",
  view="Tredje våningen av fem, i husets hörn. Burspråket och vardagsrummets fönster ser ut "
       "över Bjurholmsplans kastanjeträd.",
  light="Hörnlägenhet med burspråk och stora spröjsade fönster mot en grön plan. Framför är "
        "det öppet över parken, men huset är lågt och fönstren spröjsade.",
  light_rating="God",
  light_short="Våning 3 av 5, hörnläge med burspråk över Bjurholmsplan",
  condition="Fiskbensparkett, spröjsade fönster och djupa fönsternischer från 1929. Köket är "
            "vitt med gashäll; badrummet är sammanslaget av två, med fristående badkar och "
            "golvvärme, och har separat tvättstuga och walk-in closet. Ingen balkong.",
  risks=[
    ("Ingen balkong", "Medel", "Annonsen nämner ingen."),
    ("Svagt sparande och liten kassa", "Medel", "44 kr/kvm och 0,17 Mkr i likvida medel; "
     "fem sjättedelar av lånen villkorsändras under 2026."),
    ("Bostaden är inte till salu ännu", "Låg", "Den ligger \"på förhand\" hos Bjurfors."),
  ],
  strengths=[
    "<b>Hörnläge med burspråk</b> över Bjurholmsplans kastanjer.",
    "Fasad, fönster och tak renoverade 2017.",
    "Nytorget runt hörnet.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden ligger på förhand – så bedömningen "
             "görs ur slutpriser i SoFo. Det som talar upp är hörnläget och parken. Det som "
             "talar ned är att den saknar balkong och att föreningens sparande är svagt.",
  renovation="Ingenting som behöver göras enligt annonsen.",
 ),

 dict(
  slug="volundsgatan3", added_on="2026-10-08", active=False, left_list_on="2026-10-11",
  name="Völundsgatan 3",
  district="Vasastan (Sankt Eriksplan), Stockholm",
  heading="3 rok, 74 kvm, våning 2 av 5 – öppen spis och nyrenoverat kök, balkong från "
          "sovrummet",
  agent="Lilian & Co (Ashkan Jalilian)",
  url_booli="https://www.booli.se/annons/6053490",
  url_agency="https://lilianco.se/bostader/OBJ5P4M3S52WPV8W59XB3/",
  asking_price=10995000, living_area=74, secondary_area=0, rooms="3", fee=4141,
  running_costs=367,
  fee_note=" – värme, vatten, bredband och tv ingår",
  floor="2 av 5", lift="Ja",
  balcony="Ja – från sovrummet",
  build_year="1929",
  energy="E – primärenergital 109 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme.",
  association="Brf Tendern 5", org_number="769618-0814",
  land="Äganderätt – föreningen äger fastigheten Tendern 5, köpt 2010.", owns_land=True,
  association_size="21 bostadsrätter om 1 021 kvm, en hyreslägenhet och två lokaler om "
                   "130 kvm i ett hus från 1929–1930. Äkta förening, registrerad 2008.",
  accounts_year="2025",
  forening=dict(sparande_kvm=298, skuld_kvm=3542, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="3,47 Mkr hos Nordea Hypotek, varav 3,30 Mkr pa 0,92 % som villkorsandrades "
                    "2026-02-18, mot 0,61 Mkr i likvida medel. Maklarens indirekta nettoskuld "
                    "262 000 kr"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "3 542 kr (2024: 4 031 kr) – amorteras"),
    ("Räntebärande skuld totalt", "3,47 Mkr hos Nordea Hypotek; 3,30 Mkr låg på 0,92 % och "
     "fick ny ränta i februari 2026"),
    ("Bostadens indirekta nettoskuld", "262 000 kr enligt mäklaren"),
    ("Likvida medel", "0,61 Mkr"),
    ("Soliditet", "90 %"),
    ("Räntekänslighet", "4,47 %"),
    ("Sparande / kvm totalyta", "298 kr (2024: 281 kr)"),
    ("Årsavgift / kvm", "792 kr"),
    ("Avgiftsändring", "Sänkt 14 % i oktober 2025"),
    ("Resultat", "−0,41 Mkr, gårdsrenoveringen kostnadsförd"),
  ],
  maintenance_done="Stammarna i kök och badrum och elstigarna byttes 2010. Fönstren "
                  "renoverades 2015, fasaden fram och bak 2021 och innergården 2024–2025.",
  maintenance_plan="Underhållsplan 2025–2074. Trapphuset renoveras från 2026.",
  view="Andra våningen av fem i ett hus från 1929 vid Sankt Eriksplan. Vardagsrummet mot "
       "gatan, sovrummet med balkongen mot gården.",
  light="Lågt i huset på en smal gata, med gårdsfasader mot balkongen.",
  light_rating="Måttlig",
  light_short="Våning 2 av 5, balkong mot gården",
  condition="Fiskbensparkett i vardagsrummet och stavparkett i övrigt, öppen spis i "
            "vardagsrummet och ett nyrenoverat kök med stenbänkskiva. Två sovrum och ett "
            "kontor; badrummet beskrivs inte.",
  risks=[
    ("Lånet på 0,92 % har fått ny ränta", "Medel", "Nästan hela skulden låg på 0,92 % till "
     "februari 2026 – samtidigt som avgiften sänktes 14 %. Räntekostnaden stiger med "
     "omkring 50 000 kr om året; räntekänsligheten är 4,47 %, så det bärs."),
    ("Badrummet är inte beskrivet", "Låg", "Stammarna är från 2010."),
    ("Lågt i huset", "Låg", "Andra våningen."),
  ],
  strengths=[
    "<b>Öppen spis</b> i vardagsrummet.",
    "Nyrenoverat kök med stenbänkskiva.",
    "Stammar från 2010, fasad 2021, och en förening med låg skuld som amorterar.",
  ],
  price_reason="Utgångspriset är 10 995 000 kr, och budgivning pågår. Bedömningen görs ur "
             "slutpriser kring Sabbatsberg och Sankt Eriksplan. Det som talar upp är den öppna "
             "spisen, köket och föreningen. Det som talar ned är det låga läget.",
  renovation="Ingenting som behöver göras enligt annonsen; badrummet är inte beskrivet.",
 ),

 dict(
  slug="smedsbacksgatan32", added_on="2026-10-08", active=False, left_list_on="2026-10-11",
  name="Smedsbacksgatan 32",
  district="Gärdet (Övre Gärdet), Stockholm",
  heading="3 rok, 82 kvm i två plan, våning 5 och vind – terrass om 15 kvm högst upp, "
          "östbalkong mot Lidingö och fungerande eldstad",
  agent="Länsförsäkringar Fastighetsförmedling Östermalm",
  url_booli="https://www.booli.se/annons/5419599",
  url_agency="https://www.lansfast.se/till-salu/bostadsratt/stockholm/stockholm/stockholm/smedsbacksgatan-32/cmbolgh5hik0v9knmokfmv0/",
  asking_price=11995000, living_area=82, secondary_area=0, rooms="3", fee=4443,
  running_costs=931,
  fee_note=" – värme, vatten och grundutbud tv ingår; bredband tillkommer med 129 kr/mån",
  floor="5 av 5, med etage på vinden", lift="Ja",
  balcony="Ja – två: en terrass om cirka 15 kvm högst upp och en balkong i högt österläge "
          "från köket",
  build_year="1940",
  energy="F – primärenergital 195 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme, "
         "självdrag med mekanisk frånluft. Utförd 2019.",
  association="Brf Smedsbacksgatan 32", org_number="769604-4192",
  land="Äganderätt – föreningen äger fastigheten, köpt 2001.", owns_land=True,
  association_size="28 bostadsrätter och två hyresrätter om 1 144 kvm och tre förrådslokaler i "
                   "ett hus från 1940. Äkta förening. Elva lägenheter har fungerande öppen spis.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-241, skuld_kvm=4426, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="4,65 Mkr hos Swedbank mot 3,43 Mkr i likvida medel. Skulden halverades "
                    "2025 med intakterna fran en upplaten hyresratt och en upplaten ravind. "
                    "Bokslutet anger ingen nettoskuld"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "4 426 kr (2024: 8 490 kr) – halverad med "
     "upplåtelseintäkter"),
    ("Räntebärande skuld totalt", "4,65 Mkr hos Swedbank på 2,54–2,61 %, villkorsändrad "
     "februari–mars 2026"),
    ("Bostadens indirekta nettoskuld", "80 124 kr enligt mäklaren"),
    ("Likvida medel", "3,43 Mkr, avsatta bland annat till takomläggningen"),
    ("Soliditet", "82 %"),
    ("Räntekänslighet", "5,51 % (2024: 10,35 %)"),
    ("Genomsnittlig skuldränta", "2,65 %"),
    ("Sparande / kvm totalyta", "−241 kr (2024: 4 kr)"),
    ("Årsavgift / kvm", "804 kr"),
    ("Avgiftshöjning", "Ingen beslutad"),
    ("Energiprestanda", "195 kWh/kvm/år"),
  ],
  maintenance_done="Stammarna, köken och badrummen byttes 2004 tillsammans med elstigarna. "
                  "Taket renoverades 2006, fasaden och balkongerna 2009, hissen 2010 och alla "
                  "fönster och balkongdörrar 2023. Stammarna spolades 2024.",
  maintenance_plan="Taket läggs om 2026 och radiatorventilerna byts 2027; pengarna är avsatta. "
                 "Underhållsplanen är från 2002 och uppdaterades senast 2016.",
  view="Högst upp i huset med ett etage på vinden. Köksbalkongen ser österut över Frihamnens "
       "kontorshus och hamn mot Värtan, Lidingö och Kaknästornet; terrassen högst upp har fri utsikt och sol från morgon till "
       "kväll.",
  light="<b>Högst upp, med fri utsikt från terrassen och österut mot Lidingö</b> från köket. "
        "Övervåningen har stora fönster, hög takhöjd och takfönster i sovrummet.",
  light_rating="Utmärkt",
  light_short="Våning 5 av 5 med etage, terrass högst upp och östbalkong mot Lidingö",
  condition="Kök på entréplanet med fungerande eldstad; ett mindre kök, vardagsrummet och "
            "terrassen på övervåningen, som byggdes på föreningens upplåtna råvind 2025. Det "
            "större badrummet är påkostat med jacuzzi och golvvärme. 16 kvm under snedtak "
            "räknas inte som boarea.",
  risks=[
    ("Underhållsplanen är gammal", "Medel", "Upprättad 2002 och uppdaterad 2016. Taket läggs "
     "om 2026 med avsatta medel; för stammarna från 2004 finns ingen aktuell plan."),
    ("Negativt sparande", "Medel", "−241 kr/kvm 2025, men kassan är 3,43 Mkr efter "
     "upplåtelserna och skulden halverad."),
    ("Energiklass F", "Låg", "195 kWh/kvm/år; fönstren byttes 2023, efter deklarationen."),
    ("Etaget är nybyggt", "Låg", "Fråga efter slutbesked och bygglov för vindsinredningen."),
  ],
  strengths=[
    "<b>Terrass om 15 kvm högst upp</b>, med fri utsikt och sol hela dagen.",
    "<b>Fungerande eldstad</b> i köket.",
    "Balkong i högt österläge mot Lidingö.",
    "Skulden halverad 2025 och 3,43 Mkr i kassan.",
  ],
  price_reason="Utgångspriset är 11 995 000 kr. Bedömningen görs ur slutpriser på Övre "
             "Gärdet. Det som talar upp är terrassen, utsikten, etaget och eldstaden. Det som "
             "talar ned är att en del av ytan ligger under snedtak och att föreningens "
             "underhållsplan är gammal.",
  renovation="Ingenting som behöver göras enligt annonsen.",
 ),

 dict(
  slug="siloplatsen2", added_on="2026-10-08",
  name="Siloplatsen 2",
  district="Nacka (Kvarnholmen), Stockholm",
  heading="3 rok, 82 kvm, våning 8 av 11 – hörnlägenhet med två balkonger över Saltsjön och "
          "Stockholms silhuett",
  agent="Tradition Fastighetsmäkleri (Carina Käll Knaust)",
  url_booli="https://www.booli.se/annons/6296118",
  url_agency="https://tradition.se/bostad/lagenhet/siloplatsen-2-8tr-nacka-obj5pz3k5j2shms9725bw",
  asking_price=8995000, living_area=82, secondary_area=0, rooms="3", fee=5470,
  running_costs=551,
  fee_note=" – värme, kallvatten, bredband och tv ingår; varmvattnet debiteras efter förbrukning",
  floor="8 av 11", lift="Ja",
  balcony="Ja – två: en mot Saltsjön och Djurgården från vardagsrummet och en i väster mot "
          "Stockholms silhuett från båda sovrummen",
  build_year="2018",
  energy="C – primärenergital 66 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme. Utförd 2024.",
  association="Brf Silouette", org_number="769627-2298",
  land="Äganderätt – föreningen äger fastigheten Sicklaön 38:13.", owns_land=True,
  association_size="130 bostadsrätter om cirka 9 668 kvm i tre hus från 2018 vid Kvarnholmens "
                   "kaj, Stockholm Lighthouse, byggda av Peab. Lounge med 270 graders utsikt, "
                   "bastu och 116 garageplatser.",
  accounts_year="2025",
  forening=dict(sparande_kvm=215, skuld_kvm=13969, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="135,1 Mkr pa 0,94-1,81 % hos Swedbank, Handelsbanken och Stadshypotek; "
                    "89,7 Mkr villkorsandras under 2026 och resten i januari 2027. Bokslutets "
                    "textlager ar trasigt -- last som bild"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "13 969 kr – nyproduktionens skuld, amorteras "
     "långsamt"),
    ("Räntebärande skuld totalt", "135,1 Mkr på 0,94–1,81 %; 89,7 Mkr villkorsändras under "
     "2026 och 45,8 Mkr i januari 2027"),
    ("Soliditet", "82 %"),
    ("Räntekänslighet", "18,62 %"),
    ("Genomsnittlig skuldränta", "1,31 %"),
    ("Sparande / kvm totalyta", "215 kr (2024: 163 kr)"),
    ("Årsavgift / kvm", "747 kr"),
    ("Avgiftshöjning", "5 % i januari 2026 och 10 % i maj 2026, som ligger i annonsens avgift; "
     "styrelsen planerar årliga höjningar de kommande fem åren"),
    ("Energiprestanda", "66 kWh/kvm/år, klass C"),
  ],
  maintenance_done="Huset stod klart 2018. Hissarna reparerades 2025 och avloppsstammarna "
                  "filmas och spolas 2026.",
  maintenance_plan="Underhållsplan till 2039. Inga väsentliga renoveringar under de närmaste "
                 "fem åren.",
  view="Åttonde våningen av elva, i husets hörn vid Kvarnholmens kaj. Från vardagsrummets "
       "balkong Saltsjön, Djurgården och inloppet mot skärgården; från sovrummens balkong i "
       "väster Stockholms silhuett.",
  light="<b>Hörnläge högt över Saltsjön med stora fönster åt två håll</b> och ingenting som "
        "skymmer; balkongen i väster har sol från lunch till solnedgång.",
  light_rating="Utmärkt",
  light_short="Våning 8 av 11, hörnläge över Saltsjön, två balkonger",
  condition="Nyproduktion från 2018 med kök i Carraramarmor och mässing, badrum med tvättmaskin "
            "och torktumlare, klädkammare och platsbyggda garderober.",
  risks=[
    ("Mycket hög skuld som snart får ny ränta", "Hög", "13 969 kr/kvm på en snittränta om "
     "1,31 %. Två tredjedelar villkorsändras under 2026 och resten i januari 2027; "
     "räntekänsligheten är 18,62 %, så en procentenhet högre ränta kräver nästan en femtedel "
     "högre avgift. Styrelsen har redan höjt två gånger 2026 och planerar årliga höjningar."),
    ("En ny förening", "Låg", "Inga tunga underhållsposter på länge, men inte heller någon "
     "historik."),
  ],
  strengths=[
    "<b>Utsikt över Saltsjön, Djurgården och staden</b> från två balkonger.",
    "Hörnläge högt upp.",
    "Nyproduktion utan underhållsskuld; föreningen äger marken.",
  ],
  price_reason="Utgångspriset är 8 995 000 kr. Bedömningen görs ur slutpriser på Kvarnholmen. "
             "Det som talar upp är utsikten, hörnläget och de två balkongerna. Det som talar "
             "ned är föreningens skuld och avgiftshöjningarna som väntar.",
  renovation="Ingenting – nyproduktion från 2018.",
 ),

 dict(
  slug="ormbergsvagen20", added_on="2026-10-08", active=False, left_list_on="2026-10-16",
  name="Ormbergsvägen 20",
  district="Hägersten-Liljeholmen (Gröndal), Stockholm",
  heading="2 rok, 75 kvm, våning 7 av 7 – högst upp med stor terrass mot Mälaren",
  agent="Fastighetsbyrån",
  url_booli="https://www.booli.se/annons/6274639",
  url_agency="https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/objekt/?objektID=3476028",
  asking_price=8495000, living_area=75, secondary_area=0, rooms="2", fee=2726,
  running_costs=565,
  fee_note=" – värme, vatten, kabel-tv och bostadsrättstillägg ingår; bredband tillkommer med "
           "65 kr/mån",
  floor="7 av 7", lift="Ja",
  balcony="Ja – stor terrass mot vattnet",
  build_year="2003",
  energy="E – primärenergital 140 kWh/kvm/år mot nybyggnadskravet 84. Fjärrvärme.",
  association="Brf Mälarklippan", org_number="769607-3316",
  land="Äganderätt – föreningen äger fastigheten Bommen 8, köpt 2001.", owns_land=True,
  association_size="130 bostadsrätter om 12 589 kvm, tio lokaler om 3 302 kvm och ett garage "
                   "om 4 774 kvm i landstingets kontorshus från 1982–1983, ombyggt av JM "
                   "2002–2003. Egen badbrygga, gym, bastu och gästlägenheter.",
  accounts_year="2025",
  forening=dict(sparande_kvm=160, skuld_kvm=10088, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="127 Mkr hos Nordea, hela beloppet villkorsandras under 2026, mot 6,84 Mkr i "
                    "kassan. Lokalerna och garaget bar tva tredjedelar av intakterna"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "10 088 kr – oförändrad, ingen amortering"),
    ("Räntebärande skuld totalt", "127 Mkr hos Nordea på 0,60–2,32 %; hela beloppet "
     "villkorsändras under 2026"),
    ("Kassa", "6,84 Mkr (2024: 12,08 Mkr)"),
    ("Soliditet", "71 %"),
    ("Räntekänslighet", "25 %"),
    ("Sparande / kvm totalyta", "160 kr (2024: 129 kr)"),
    ("Årsavgift / kvm", "400 kr – sänkt 30 % 2018 och 15 % 2021"),
    ("Årsavgifternas andel av intäkter", "33 % – lokaler och garage bär resten"),
    ("Avgiftshöjning", "Ingen aktuell för 2026 enligt styrelsen"),
    ("Resultat", "−5,28 Mkr; fasaden målades om för 8,75 Mkr"),
  ],
  maintenance_done="Huset byggdes om till bostäder 2002–2003. Stammarna spolades 2012, och "
                  "fasaderna målades om 2025.",
  maintenance_plan="Ny underhållsplan 2025–2074. Projekt om cirka 1 Mkr 2026; inga större "
                 "renoveringar planerade.",
  view="Högst upp i huset vid Mälaren. Terrassen och vardagsrummets stora fönster ser ut över "
       "vattnet mot Stockholms silhuett.",
  light="<b>Högst upp med fri utsikt över Mälaren</b> från terrassen och stora fönsterpartier; "
        "ingenting skymmer mot vattnet.",
  light_rating="Utmärkt",
  light_short="Våning 7 av 7, terrass mot Mälaren och Stockholms silhuett",
  condition="Tvåa om 75 kvm där det stora sovrummet är avdelat till två små rum och två "
            "garderober skärmar av köket; båda går att riva enligt säljaren. Kök och badrum "
            "beskrivs inte närmare.",
  risks=[
    ("Mycket hög skuld som får ny ränta under 2026", "Hög", "10 088 kr/kvm och 127 Mkr, allt "
     "villkorsändras under 2026, och 15 Mkr låg på 0,60 %. Räntekänsligheten är 25 %: "
     "avgiften är så låg att en procentenhet högre ränta kräver en fjärdedel högre avgift."),
    ("Lokalerna bär föreningen", "Medel", "Två tredjedelar av intäkterna kommer från lokaler "
     "och garage; en lokalhyresgäst har sagt upp sitt avtal till årsskiftet 2026/27."),
    ("Kök och badrum är inte beskrivna", "Låg", "Från ombyggnaden 2003."),
  ],
  strengths=[
    "<b>Stor terrass mot Mälaren</b> högst upp.",
    "Låg avgift.",
    "Egen badbrygga, gym och bastu i föreningen.",
  ],
  price_reason="Utgångspriset är 8 495 000 kr. Bedömningen görs ur slutpriser i Gröndal. Det "
             "som talar upp är terrassen och utsikten. Det som talar ned är föreningens skuld "
             "och en låg avgift som vilar på lokalhyror.",
  renovation="Går inte att prissätta: kök och badrum är inte beskrivna.",
 ),

 dict(
  slug="pontonjargatan33", added_on="2026-10-08",
  name="Pontonjärgatan 33",
  district="Kungsholmen (Norr Mälarstrand), Stockholm",
  heading="2 rok, 63 kvm, våning 2 av 6 – öppen spis och söderbalkong mot Riddarfjärden",
  agent="Bjurfors Kungsholmen",
  url_booli="https://www.booli.se/annons/6008370",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/kungsholmen-norr-malarstrand/pontonjargatan-33-2tr/",
  asking_price=None, living_area=63, secondary_area=0, rooms="2", fee=4187,
  running_costs=700,
  fee_note=" – värme, vatten och kabel-tv ingår; bredband tillkommer med 109 kr/mån",
  floor="2 av 6", lift="Ja",
  balcony="Ja – i söderläge mot Norr Mälarstrand och Riddarfjärden",
  build_year="1931",
  energy="E – primärenergital 142 kWh/kvm/år mot nybyggnadskravet 79. Fjärrvärme.",
  association="Brf Brobyggaren 4", org_number="716416-6923",
  land="Äganderätt – föreningen äger fastigheten Brobyggaren 4.", owns_land=True,
  association_size="31 bostadsrätter om 1 340 kvm och en lokal om 177 kvm i ett hus från 1931 "
                   "ovanför Norr Mälarstrand. Äkta förening, bildad 1979. Gemensam takterrass "
                   "i söder.",
  accounts_year="2025",
  forening=dict(sparande_kvm=-290, skuld_kvm=4517, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="hos Nordea Hypotek, villkorsandras under 2026, mot 0,42 Mkr i likvida "
                    "medel. Skulden fyrdubblades 2024 for fasaden"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "4 517 kr (2023: 1 163 kr) – fasaden lånades"),
    ("Likvida medel", "0,42 Mkr"),
    ("Soliditet", "19 %"),
    ("Räntekänslighet", "7,16 %"),
    ("Sparande / kvm totalyta", "−290 kr (2024: −225 kr)"),
    ("Årsavgift / kvm", "631 kr före höjningarna"),
    ("Avgiftshöjning", "15 % i juli 2025 och 40 % i januari 2026, båda i annonsens avgift; "
     "ingen ytterligare planerad enligt mäklaren"),
  ],
  maintenance_done="Stammarna byttes 1995 och balkongerna 2008. Taket lades om omkring 1985 och "
                  "renoverades och målades 2020; fasaden och fönstren åt båda håll renoverades "
                  "2024. Trefas el 2018.",
  maintenance_plan="Underhållsplan 2016–2070, uppdaterad 2022. Inga större renoveringar "
                 "planerade.",
  view="Andra våningen av sex i kvarteret ovanför Norr Mälarstrand. Vardagsrummet och "
       "balkongen vetter mot söder och Riddarfjärden; sovrummet mot Pontonjärgatan.",
  light="Genomgående med balkong i söder och utsikt mot Riddarfjärden, men lågt i huset: "
        "vattnet syns över gatan och strandpromenadens träd.",
  light_rating="God",
  light_short="Våning 2 av 6, söderbalkong mot Riddarfjärden",
  condition="Trettiotalstvåa med fiskbensparkett, fungerande öppen spis och ett kök från "
            "Puustelli med köksö. Helkaklat badrum med regndusch. Två klädkammare.",
  risks=[
    ("En förening som just höjt avgiften 61 %", "Hög", "15 % och sedan 40 % på ett halvår, "
     "efter en fasadrenovering och en tom lokal. Sparandet är negativt två år i rad och "
     "soliditeten 19 %."),
    ("Bostaden är inte till salu ännu", "Låg", "Den ligger \"på förhand\" hos Bjurfors."),
  ],
  strengths=[
    "<b>Fungerande öppen spis</b> och fiskbensparkett.",
    "<b>Söderbalkong mot Riddarfjärden.</b>",
    "Fasad, fönster och tak nyligen renoverade.",
  ],
  price_reason="Inget utgångspris är publicerat – bostaden ligger på förhand – så bedömningen "
             "görs ur slutpriser på Nedre Kungsholmen. Det som talar upp är läget, balkongen "
             "och den öppna spisen. Det som talar ned är föreningens ekonomi.",
  renovation="Ingenting som behöver göras enligt annonsen.",
 ),

 dict(
  slug="gronviksvagen191", added_on="2026-10-08", active=False, left_list_on="2026-10-11",
  name="Grönviksvägen 191",
  district="Bromma (Nockeby), Stockholm",
  heading="3 rok, 66,5 kvm, våning 2 av 3 – sjöutsikt över Mälaren och balkong i sydväst",
  agent="Fjelkners Fastighetsmäkleri",
  url_booli="https://www.booli.se/bostad/325262",
  url_agency="https://www.fjelkners.se/till-salu/beskrivning/CMBOLGH5OPBBFGA3QPU6TVS",
  asking_price=None, living_area=66.5, secondary_area=0, rooms="3", fee=4181,
  running_costs=833,
  fee_note="",
  floor="2 av 3", lift="Nej",
  balcony="Ja – rymlig balkong i fritt sydvästläge mot Mälaren",
  build_year="1929",
  energy="D – primärenergital 76 kWh/kvm/år mot nybyggnadskravet 75.",
  association="Brf Isbjörnen 4", org_number="716417-4158",
  land="Äganderätt – friköpt enligt Boolis föreningssida.", owns_land=True,
  association_size="Sju bostadsrätter om 736 kvm bland Nockebys villor. Föreningen har inga "
                   "lokaler och bär hela sin ekonomi på medlemmarnas avgifter.",
  accounts_year="2020",
  forening=dict(sparande_kvm=132, skuld_kvm=4477, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="3,30 Mkr hos Handelsbanken mot 0,17 Mkr i kassan. Den senaste "
                    "publicerade arsredovisningen avser 2020; sparandet ar raknat av oss ur "
                    "resultat, avskrivningar och underhall"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "4 477 kr (2020) – 3,30 Mkr hos Handelsbanken"),
    ("Kassa", "0,17 Mkr (2020)"),
    ("Soliditet", "11 % (2020)"),
    ("Sparande / kvm", "cirka 132 kr, beräknat av oss ur bokslutet 2020", ),
    ("Medlemsavgifter", "273 tkr om året (2020)"),
    ("Underlag", "Den senaste publicerade årsredovisningen avser 2020; mäklaren anger inga "
     "planerade förändringar (kontrollerat 2026-10-02)"),
  ],
  maintenance_done="Murar och undertak renoverades 2019; fönstren på södersidan och fasaden "
                  "2025.",
  maintenance_plan="Ingen redovisad.",
  view="Andra våningen av tre bland villorna i Nockeby. Vardagsrummet, köket och det stora "
       "sovrummet ser över Mälaren.",
  light="<b>Fri sjöutsikt över Mälaren</b> och en balkong i sydväst med sol från förmiddag "
        "till kväll; framför är det villaträdgårdar och vatten.",
  light_rating="Mycket god",
  light_short="Våning 2 av 3, sjöutsikt och balkong i sydväst",
  condition="Fiskbensparkett i alla rum. Ombyggd från tvåa till trea 2022; badrummet fräschades "
            "upp samma år. Kök med träfronter och vinkyl, separat tvättrum och walk-in closet.",
  risks=[
    ("Föreningens ekonomi är okänd", "Medel", "Sju lägenheter och inget publicerat bokslut."),
    ("Bostaden är inte till salu ännu", "Låg", "Snart till salu, utan pris och visning."),
  ],
  strengths=[
    "<b>Sjöutsikt över Mälaren</b> och balkong i sydväst.",
    "Nockeby torg och spårvagnen nära.",
  ],
  price_reason="Inget utgångspris är publicerat, så bedömningen görs ur slutpriser i "
             "Nockeby. Det som talar upp är sjöutsikten och balkongen. Det som talar ned är "
             "att föreningen inte går att bedöma.",
  renovation="Ingenting som behöver göras enligt annonsen.",
 ),

 dict(
  slug="marviksvagen5", added_on="2026-10-08",
  name="Marviksvägen 5",
  district="Årsta (Årstaberg), Stockholm",
  heading="5 rok, 123 kvm – gavellägenhet med två inglasade balkonger och utsikt över "
          "Södermalm och Årstaviken",
  agent="Notar (Maria Ragnarsson)",
  url_booli="https://www.booli.se/annons/6294527",
  url_agency="https://www.notar.se/kopa-bostad/objekt/OBJ5Q3G2JZ2M6NTQZ7MBT",
  asking_price=None, living_area=123, secondary_area=0, rooms="5", fee=7992,
  running_costs=None,
  fee_note=" – bredband och förråd ingår enligt mäklaren",
  floor="Uppgift saknas (Booli anger bottenvåning; annonsen beskriver utsikt från alla rum)",
  lift="Ja",
  balcony="Ja – två stora, inglasade",
  build_year="2008",
  energy="E – primärenergital 126 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme; "
         "solceller sedan 2024.",
  association="Brf Skälderviken 1", org_number="769614-0404",
  land="Äganderätt – föreningen äger fastigheten Skagern 3.", owns_land=True,
  association_size="127 bostadsrätter om 10 654 kvm i fyra punkthus om nio våningar på "
                   "Årstaberget, byggda 2008–2009. 74 garageplatser.",
  accounts_year="2024",
  forening=dict(sparande_kvm=247, skuld_kvm=7674, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="81,75 Mkr hos Nordea mot 2,77 Mkr i kassan; 26 Mkr pa 0,80 % "
                    "villkorsandrades 2026-04-30. Arsredovisningen 2024 fran Boolis "
                    "foreningssida"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "7 674 kr (2024)"),
    ("Räntebärande skuld totalt", "81,75 Mkr hos Nordea; 26 Mkr på 0,80 % fick ny ränta i "
     "april 2026"),
    ("Kassa", "2,77 Mkr"),
    ("Soliditet", "80 %"),
    ("Räntekänslighet", "9,36 %"),
    ("Sparande / kvm", "247 kr"),
    ("Årsavgift / kvm", "820 kr – oförändrad 2024"),
  ],
  maintenance_done="Huset är från 2008–2009; underhållet redovisas inte.",
  maintenance_plan="Ingen redovisad.",
  view="Gavelläge på Årstaberget med fönster åt tre väderstreck och utsikt över Södermalm, "
       "Årstaviken och Årstaskogen.",
  light="<b>Fönster åt tre väderstreck</b> och fri utsikt över Årstaviken mot Södermalm "
        "enligt annonsen. Våningen är inte angiven.",
  light_rating="Mycket god",
  light_short="Gavelläge, tre väderstreck, utsikt över Årstaviken",
  condition="Modernt utförande med två badrum, det ena med badkar och tvätt. Kök med matplats "
            "och utgång till den ena balkongen. Inga bilder av skicket är daterade.",
  risks=[
    ("Föreningens ekonomi är okänd", "Medel", "Inget bokslut publicerat."),
    ("Hög avgift", "Medel", "7 992 kr/mån."),
    ("Bostaden är inte till salu ännu", "Låg", "Snart till salu, utan pris och visning."),
  ],
  strengths=[
    "<b>Två inglasade balkonger</b> och utsikt över Årstaviken.",
    "Fem rum och två badrum.",
    "Årstaskogen och vattnet nedanför huset.",
  ],
  price_reason="Inget utgångspris är publicerat, så bedömningen görs ur slutpriser på "
             "Årstaberg. Det som talar upp är ytan och utsikten. Det som talar ned är avgiften "
             "och en förening som inte går att bedöma.",
  renovation="Ingenting som behöver göras enligt annonsen.",
 ),

 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 dict(
  slug="nordenflychtsvagen62", added_on="2026-10-11",
  name="Nordenflychtsvägen 62",
  district="Kungsholmen (Hornsbergs strand), Stockholm",
  heading="4 rok, 89 kvm, våning 11 – sjöutsikt över Ulvsundasjön och rymlig balkong",
  agent="Erik Olsson (Pia Lasses)",
  url_booli="https://www.booli.se/bostad/4011876",
  url_agency="https://www.erikolsson.se/homes/Lagenhet-4rum-Nordenflychtsvagen-62-11-tr-Hornsbergs-Strand-Stockholm-kommun-6003393",
  asking_price=10595000, living_area=89, secondary_area=0, rooms="4", fee=5055,
  running_costs=None,
  fee_note=" – golvvärmen ingår; tv och bredband via Ownit",
  floor="11", lift="Ja",
  balcony="Ja – rymlig balkong mot husets baksida, och en fransk balkong i ett sovrum",
  build_year="2017",
  energy="B – primärenergital 53 kWh/kvm/år mot nybyggnadskravet 85. Markvärmepump. Giltig "
         "till 2030.",
  association="Brf Etaget", org_number="769619-1621",
  land="Äganderätt – föreningen äger marken.", owns_land=True,
  association_size="103 bostadsrätter om 7 958 kvm och fyra uthyrda lokaler i ett hus från 2017 "
                   "vid Hornsbergs strand. Garage, gemensam takterrass om cirka 300 kvm med kök "
                   "och en övernattningslägenhet.",
  accounts_year="2025",
  forening=dict(sparande_kvm=172, skuld_kvm=15138, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="120,5 Mkr pa en snittranta om 2,05 %, varav 61,7 Mkr kortfristiga. "
                    "Sparandet ar raknat pa totalytan"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "15 138 kr (2024: 15 276 kr)"),
    ("Räntebärande skuld totalt", "120,5 Mkr, varav 61,7 Mkr villkorsändras inom ett år"),
    ("Soliditet", "81 %"),
    ("Räntekänslighet", "24 %"),
    ("Genomsnittlig skuldränta", "2,05 %"),
    ("Sparande / kvm totalyta", "172 kr"),
    ("Årsavgift / kvm", "633 kr"),
    ("Avgiftshöjning", "10 % 2025 och 9,5 % den 1 januari 2026, som ligger i annonsens avgift"),
  ],
  maintenance_done="Huset stod klart 2017. Stamspolning 2025.",
  maintenance_plan="Underhållsplan 2025–2075. 2026: målning av entréer och trapphus, OVK och byte "
                   "av skadad trall på takterrassen.",
  view="Elfte våningen. Kök och vardagsrum ser ut över Ulvsundasjön och Hornsbergs strand; "
       "balkongen vetter mot husets baksida.",
  light="<b>Högt upp med sjöutsikt</b> och över tre meter i takhöjd, utan insyn.",
  light_rating="Utmärkt",
  light_short="Våning 11, utsikt över Ulvsundasjön",
  condition="Nyproduktion från 2017 i toppskick: specialritat kök, två badrum med golvvärme och "
            "walk-in closet.",
  risks=[
    ("Mycket hög skuld", "Hög", "15 138 kr/kvm och en räntekänslighet på 24 %; hälften av "
     "lånen villkorsändras inom ett år. Avgiften har höjts två år i rad."),
  ],
  strengths=[
    "<b>Sjöutsikt över Ulvsundasjön</b> från elfte våningen.",
    "Nyproduktion i toppskick; föreningen äger marken.",
  ],
  price_reason="Utgångspriset är 10 595 000 kr. Bedömningen görs ur slutpriser vid Hornsbergs "
             "strand. Det som talar upp är utsikten och höjden. Det som talar ned är föreningens "
             "skuld.",
  renovation="Ingenting – nyproduktion från 2017.",
 ),

 dict(
  slug="kvarnholmsvagen104a", added_on="2026-10-11",
  name="Kvarnholmsvägen 104A",
  district="Nacka (Kvarnholmen), Stockholm",
  heading="5 rok, 111 kvm, våning 5 av 5 – nyproduktion med terrass mot inloppet",
  agent="Domus Fastighetsförmedling (Tidor Ablahad)",
  url_booli="https://www.booli.se/bostad/4527551",
  url_agency="https://domusfast.se/bostader/OBJ5Q3GPWV38R5MB8K9BD",
  asking_price=11995000, living_area=111, secondary_area=8, rooms="5", fee=6717,
  running_costs=None,
  fee_note=" – värme och förråd ingår; tv och bredband tillkommer med 169 kr/mån",
  floor="5 av 5", lift="Ja",
  balcony="Ja – terrass om cirka 10 kvm med utsikt över Stockholms inlopp",
  build_year="2025",
  energy="C – primärenergital 59 kWh/kvm/år mot nybyggnadskravet 75 (specifik "
         "energianvändning 66). Fjärrvärme. Deklaration 2025-03-24, giltig till 2035-03-24.",
  association="Brf Disponenten 1 i Nacka", org_number="769626-6209",
  land="Äganderätt – föreningen äger fastigheterna Sicklaön 38:38 och 38:39.", owns_land=True,
  association_size="91 bostadsrätter om 6 831 kvm i två hus från 2025 på Kvarnholmen, byggda "
                   "av Peab. Föreningslokal och gästlägenhet; garageplatser hyrs i en närliggande "
                   "gemensamhetsanläggning.",
  accounts_year="2025",
  forening=dict(sparande_kvm=107, skuld_kvm=12741, namnare="totalyta",
                kalla="ekonomisk_plan",
                anm="Belaningen i drift enligt den ekonomiska planen: 87,9 Mkr pa bostads- och "
                    "lokalarea, utan foreningens andel 3,17 Mkr av garagesamfallighetens lan. "
                    "Bokslutet 2025 ar upprattat fore inflyttningen, med byggkreditivet kvar, "
                    "och speglar inte skulden i drift. Mäklarens indirekta nettoskuld, 1 525 843 "
                    "kr pa 111 kvm, ar omkring 13 700 kr/kvm med garaget"),
  key_figures=[
    ("Belåning / kvm BOA + LOA", "12 741 kr enligt den ekonomiska planen – 87,9 Mkr i tre lån "
     "om 29,3 Mkr på två, tre och fyra år; därtill föreningens andel 3,17 Mkr av "
     "garagesamfällighetens lån"),
    ("Kalkylränta / bankoffert", "3,30 % / 2,98 % (SEB, november 2024)"),
    ("Bostadens indirekta nettoskuld", "1 525 843 kr enligt mäklaren, omkring 13 700 kr/kvm"),
    ("Årsavgift / kvm BOA + LOA", "935 kr inklusive el, vatten och bredband, 754 kr utan"),
    ("Avsättning till underhåll, amortering och kassaflöde / kvm", "107 kr år 1, 252 kr i "
     "snitt år 1–20"),
    ("Räntekänslighet", "+13,7 % på årsavgiften vid en procentenhet högre ränta, enligt "
     "planens känslighetsanalys"),
    ("Räntebärande skuld / kvm i bokslutet 2025", "50 780 kr – byggkreditivet före insatserna, "
     "inte föreningens skuld i drift"),
  ],
  maintenance_done="Huset stod klart 2025.",
  maintenance_plan="Föreningen följer en långsiktig underhållsplan; inga större åtgärder planerade.",
  view="Högst upp i huset med en terrass mot Stockholms inlopp, båtlivet och kryssningsfartygen.",
  light="<b>Högst upp, utan insyn, med utsikt över inloppet</b> från terrassen.",
  light_rating="Utmärkt",
  light_short="Våning 5 av 5, terrass mot inloppet",
  condition="Nyproduktion från 2025 med två duschrum och externt förråd.",
  risks=[
    ("Föreningens skuld är inte läst ur ett bokslut i drift", "Medel", "Det första bokslutet "
     "upprättades före inflyttningen, så skulden vilar på den ekonomiska planen. Där är "
     "lånen 87,9 Mkr fördelade på två, tre och fyra år, men planen säger själv att den "
     "slutliga placeringen kan bli en annan."),
    ("Räntekänslighet", "Medel", "En procentenhet högre ränta höjer årsavgiften med 13,7 % "
     "enligt planen. Det första lånet villkorsändras efter två år."),
  ],
  strengths=[
    "<b>Terrass om cirka 10 kvm med utsikt över inloppet</b>.",
    "Nyproduktion högst upp i huset.",
  ],
  price_reason="Utgångspriset är 11 995 000 kr. Bedömningen görs ur slutpriser på Kvarnholmen. "
             "Det som talar upp är terrassen och utsikten. Det som talar ned är en "
             "nybyggd förening med 12 741 kr/kvm i lån och ett första bokslut som ännu inte "
             "visar ekonomin i drift.",
  renovation="Ingenting – nyproduktion från 2025.",
 ),

 dict(
  slug="tegelviksgatan14", added_on="2026-10-11", active=False, left_list_on="2026-10-11",
  name="Tegelviksgatan 14",
  district="Södermalm (Norra Hammarbyhamnen), Stockholm",
  heading="4 rok, 92 kvm, våning 5 – nyproduktion med stor balkong i söderläge",
  agent="SkandiaMäklarna",
  url_booli="https://www.booli.se/annons/6292485",
  url_agency="https://www.skandiamaklarna.se/hitta-hem/bostadsratt/stockholm/sodermalm-sofia/127659345/",
  asking_price=8950000, living_area=92, secondary_area=0, rooms="4", fee=6790,
  running_costs=None, fee_note="",
  floor="5", lift="Ja",
  balcony="Ja – stor balkong i söderläge mot innergården",
  build_year="2023",
  energy="C – primärenergital 72 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme. Giltig till "
         "2033.",
  association="Brf Sofia Södra", org_number="769638-2568",
  land="Äganderätt – föreningen äger fastigheten Kaxin 1.", owns_land=True,
  association_size="173 bostadsrätter om 12 760 kvm och fyra lokaler i JM:s kvarter Persikan "
                   "från 2023. Innergård, takterrass och garage.",
  accounts_year="2025",
  forening=dict(sparande_kvm=92, skuld_kvm=15841, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="Snittranta 4,59 %; bokslutet ar inskannat och last som bild"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "15 841 kr"),
    ("Soliditet", "85 %"),
    ("Räntekänslighet", "15,97 %"),
    ("Genomsnittlig skuldränta", "4,59 %"),
    ("Sparande / kvm totalyta", "92 kr"),
    ("Årsavgift / kvm", "992 kr"),
  ],
  maintenance_done="Huset stod klart 2023.",
  maintenance_plan="Underhållsplan från 2024 till 2053; inga renoveringar planerade.",
  view="Femte våningen; köket ser ut över Tvätt-Malins park och balkongen över innergården.",
  light="Fönster åt två håll och 2,80 m i takhöjd; balkongen i söder har sol mitt på dagen.",
  light_rating="Mycket god",
  light_short="Våning 5, park och innergård, balkong i söder",
  condition="Nyproduktion från 2023 i utmärkt skick.",
  risks=[
    ("Mycket hög skuld på hög ränta", "Hög", "15 841 kr/kvm på en snittränta om 4,59 % och en "
     "räntekänslighet på 16 %."),
  ],
  strengths=[
    "Stor balkong i söderläge.",
    "Nyproduktion; föreningen äger marken.",
  ],
  price_reason="Utgångspriset är 8 950 000 kr. Bedömningen görs ur slutpriser i Katarina och "
             "Sofia. Det som talar upp är ytan och balkongen. Det som talar ned är föreningens "
             "skuld.",
  renovation="Ingenting – nyproduktion från 2023.",
 ),

 dict(
  slug="sanktgoransgatan78", added_on="2026-10-11",
  name="Sankt Göransgatan 78",
  district="Kungsholmen (vid Fridhemsplan), Stockholm",
  heading="3 rok, 80 kvm, våning 4 av 4 – sekelskiftestrea högst upp med takåsar och gård",
  agent="Historiska Hem",
  url_booli="https://www.booli.se/annons/6302681",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-kungsholmen-sankt-goransgatan-78-OBJ5PX7CD92TJL6JJTGB1/",
  asking_price=9900000, living_area=80, secondary_area=0, rooms="3", fee=1715,
  running_costs=651,
  fee_note=" – tv och bredband tillkommer med 213 kr/mån",
  floor="4 av 4", lift="Ja",
  balcony="Nej – ett tidigare bygglov för balkong från köket finns",
  build_year="1900 (ombyggt 1951)",
  energy="E – primärenergital 106 kWh/kvm/år mot nybyggnadskravet 74. Fjärrvärme. Giltig till "
         "2033.",
  association="Brf Knoppen 22", org_number="769603-7428",
  land="Äganderätt – föreningen äger fastigheten Knoppen 22.", owns_land=True,
  association_size="26 bostadsrätter om 2 592 kvm och sex lokaler om 588 kvm i ett hörnhus vid "
                   "Fridhemsplan. Lokalhyrorna bär nästan tre fjärdedelar av intäkterna.",
  accounts_year="2025",
  forening=dict(sparande_kvm=237, skuld_kvm=2064, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="5,35 Mkr, samtliga kortfristiga; 1,9 Mkr lanades 2025 till fonsterrenoveringen"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "2 064 kr (2024: 1 447 kr)"),
    ("Räntebärande skuld totalt", "5,35 Mkr, samtliga villkorsändras inom ett år"),
    ("Soliditet", "87 %"),
    ("Räntekänslighet", "7,21 %"),
    ("Genomsnittlig skuldränta", "2,69 %"),
    ("Sparande / kvm totalyta", "237 kr"),
    ("Årsavgift / kvm", "286 kr"),
    ("Årsavgifternas andel av intäkterna", "28 %"),
  ],
  maintenance_done="Taket lades om 2010. Fasad och fönster reparerades 2020, fönster och entréer "
                   "målades om 2025, hissarna byttes 2022. Kökstammarna filmades och provtrycktes "
                   "2021.",
  maintenance_plan="Underhållsplan till 2071. Stamspolning och översyn av taket 2026, byte av "
                   "elstigar 2028.",
  view="Fjärde och översta våningen. Vardagsrummet och ett sovrum vetter mot Sankt Göransgatan och "
       "en skola, köket och det andra sovrummet mot en grönskande innergård och takåsarna.",
  light="Högst upp med höga fönster, takåsar och himmel åt gården.",
  light_rating="Mycket god",
  light_short="Våning 4 av 4, gata och gård med takåsar",
  condition="Köket helrenoverat 2023; badrummet med golvvärme och tvättmaskin från 2023. Bevarade "
            "originaldetaljer.",
  risks=[
    ("Lokalhyrorna bär föreningen", "Medel", "Årsavgifterna står för 28 % av intäkterna; sex "
     "lokaler står för resten."),
    ("Stammarna är inte bytta", "Medel", "Stamspolning och filmning, men inget stambyte "
     "redovisat."),
  ],
  strengths=[
    "<b>Låg skuld och mycket låg avgift.</b>",
    "Högst upp i huset, nyrenoverat kök.",
  ],
  price_reason="Utgångspriset är 9 900 000 kr. Bedömningen görs ur slutpriser på Övre "
             "Kungsholmen. Det som talar upp är läget högst upp och avgiften. Det som talar ned är "
             "att balkong saknas.",
  renovation="Ingenting – köket renoverades 2023.",
 ),

 dict(
  slug="ninaeinhornsgata1", added_on="2026-10-11",
  name="Nina Einhorns gata 1",
  district="Hagastaden, Stockholm",
  heading="4 rok, 92,5 kvm, våning 4 – nyproduktion med två balkonger",
  agent="Bergets Ro Fastighetsförmedling",
  url_booli="https://www.booli.se/bostad/4106172",
  url_agency="https://www.bergetsro.se/houses/nina-einhorns-gata-1-6/",
  asking_price=10895000, living_area=92.5, secondary_area=0, rooms="4", fee=5668,
  running_costs=None,
  fee_note=" – tv och bredband tillkommer med 292 kr/mån; el och varmvatten efter förbrukning",
  floor="4", lift="Ja",
  balcony="Ja – två balkonger",
  build_year="2018",
  energy="C – primärenergital 69 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme. Giltig till "
         "2031.",
  association="Brf Hagaterrassen 1", org_number="769631-5055",
  land="Äganderätt – föreningen äger marken.", owns_land=True,
  association_size="205 bostadsrätter om 13 851 kvm och tio lokaler i Hagastaden, byggda 2018–2019. "
                   "Garage i två plan, gemensamhetslokal med takterrass.",
  accounts_year="2025",
  forening=dict(sparande_kvm=200, skuld_kvm=15911, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="Snittranta 2,38 %; tre fjardedelar av lanen ar rorliga. Bokslutet ar "
                    "inskannat och last som bild"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "15 911 kr (2024: 16 545 kr)"),
    ("Soliditet", "84 %"),
    ("Räntekänslighet", "18,85 %"),
    ("Genomsnittlig skuldränta", "2,38 %"),
    ("Sparande / kvm totalyta", "200 kr"),
    ("Årsavgift / kvm", "844 kr"),
  ],
  maintenance_done="Huset stod klart 2018–2019.",
  maintenance_plan="Inga genomförda eller kommande renoveringar enligt föreningen.",
  view="Fjärde våningen i Hagastaden, mot gatan och den kommande Stationsparken.",
  light="Två balkonger och fönster åt flera håll; stadsläge.",
  light_rating="Mycket god",
  light_short="Våning 4, två balkonger",
  condition="Nyproduktion från 2018 med påkostade materialval.",
  risks=[
    ("Mycket hög skuld med rörlig ränta", "Hög", "15 911 kr/kvm och en räntekänslighet på 19 %; "
     "tre fjärdedelar av lånen har rörlig ränta."),
  ],
  strengths=[
    "Två balkonger.",
    "Nyproduktion; föreningen äger marken.",
  ],
  price_reason="Utgångspriset är 10 895 000 kr. Bedömningen görs ur slutpriser i Hagastaden. Det "
             "som talar upp är ytan och de två balkongerna. Det som talar ned är föreningens skuld.",
  renovation="Ingenting – nyproduktion från 2018.",
 ),

 dict(
  slug="fleminggatan45", added_on="2026-10-11",
  name="Fleminggatan 45",
  district="Kungsholmen (vid Kronobergsparken), Stockholm",
  heading="3,5 rok, 90 kvm, våning 2 – balkong och öppen spis",
  agent="Bjurfors",
  url_booli="https://www.booli.se/bostad/574818",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/kungsholmen/fleminggatan-45/",
  asking_price=None, living_area=90, secondary_area=0, rooms="3,5", fee=3519,
  running_costs=708,
  fee_note=" – värme, vatten, tv och bredband ingår",
  floor="2", lift="Ja",
  balcony="Ja – från sällskapsdelen",
  build_year="1937",
  energy="F – primärenergital 190 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme. Giltig till "
         "2029.",
  association="Brf Jordgubben 20", org_number="769607-8471",
  land="Äganderätt – föreningen äger fastigheten Jordgubben 20.", owns_land=True,
  association_size="46 bostadsrätter om 2 490 kvm och sex lokaler om 764 kvm, bland dem två "
                   "restauranger, i ett hus från 1937.",
  accounts_year="2025",
  forening=dict(sparande_kvm=312, skuld_kvm=3708, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="9,23 Mkr hos Nordea pa 2,49 % med villkorsandring 2026-01-20; 2,77 Mkr i "
                    "kassan"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "3 708 kr (2024: 3 909 kr)"),
    ("Räntebärande skuld totalt", "9,23 Mkr hos Nordea på 2,49 %, villkorsändrad 2026-01-20"),
    ("Kassa", "2,77 Mkr"),
    ("Soliditet", "83 %"),
    ("Räntekänslighet", "7 %"),
    ("Sparande / kvm", "312 kr"),
    ("Årsavgift / kvm", "525 kr"),
    ("Årsavgifternas andel av intäkterna", "41 %"),
  ],
  maintenance_done="Stambyte 2004–2005. Tvättstugan helrenoverad 2022, takfläktarna bytta 2024, "
                   "fasad och balkong tätade 2025.",
  maintenance_plan="Underhållsplan från 2016 med tio års horisont. Inga beslutade avgiftshöjningar.",
  view="Andra våningen mot Fleminggatan, mellan Kronobergsparken och Fridhemsplan.",
  light="Andra våningen i stadsgata.",
  light_rating="Måttlig",
  light_short="Våning 2 mot Fleminggatan",
  condition="Kök och badrum är beskrivna men inte daterade; därtill gäst-wc.",
  risks=[
    ("Lokalhyrorna bär föreningen", "Medel", "Årsavgifterna står för 41 % av intäkterna; "
     "resten kommer från sex lokaler, bland dem två restauranger."),
    ("Underhållsplanen är gammal", "Medel", "Upprättad 2016 med tio års horisont."),
  ],
  strengths=[
    "Öppen spis och balkong.",
    "Låg skuld och låg avgift.",
  ],
  price_reason="Inget utgångspris är satt; bedömningen görs ur slutpriser på Övre Kungsholmen. "
             "Det som talar upp är ytan och eldstaden. Det som talar ned är det låga läget.",
  renovation="Kök och badrum är inte daterade, så renoveringsbehovet går inte att bedöma.",
 ),

 dict(
  slug="folkskolegatan20", added_on="2026-10-11",
  name="Folkskolegatan 20",
  district="Södermalm (Hornstull), Stockholm",
  heading="4 rok, 83 + 19 kvm, våning 5 av 5 – vindsvåning med braskamin och stor terrass i söder",
  agent="Alicia Edelman",
  url_booli="https://www.booli.se/annons/6303451",
  url_agency="https://aliciaedelman.se/bostad/lagenhet/folkskolegatan-20-stockholm-obj5q344m23hcmgp6sjbm",
  asking_price=10800000, living_area=83, secondary_area=19, rooms="4", fee=5450,
  running_costs=607,
  fee_note=" – värme, vatten och bredband ingår",
  floor="5 av 5", lift="Ja",
  balcony="Ja – stor terrass i söderläge med fri utsikt över takåsarna",
  build_year="1929",
  energy="E – primärenergital 146 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme. Giltig till "
         "2029.",
  association="Brf Fabriken 31 i Stockholm", org_number="769604-4382",
  land="Äganderätt – föreningen äger fastigheten Fabriken 31.", owns_land=True,
  association_size="51 bostadsrätter om 2 605 kvm i ett hus från 1929 vid Hornstull.",
  accounts_year="2025",
  forening=dict(sparande_kvm=195, skuld_kvm=6526, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="17,0 Mkr hos Swedbank och SEB; 5,5 Mkr villkorsandrades 2026-01-23. "
                    "Bokslutet ar inskannat och last som bild"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "6 526 kr (2024: 6 718 kr)"),
    ("Räntebärande skuld totalt", "17,0 Mkr; 5,5 Mkr villkorsändrades i januari 2026"),
    ("Kassa", "1,37 Mkr"),
    ("Soliditet", "68 %"),
    ("Räntekänslighet", "7 %"),
    ("Genomsnittlig skuldränta", "3,15 %"),
    ("Sparande / kvm", "195 kr"),
    ("Årsavgift / kvm", "870 kr"),
    ("Avgiftshöjning", "3 % den 1 januari 2026, som ligger i annonsens avgift"),
  ],
  maintenance_done="Stambyte 1998. Tak och fasad 2013, takarbeten 2020, fönster 2021–2022, "
                   "stamspolning 2022.",
  maintenance_plan="Underhållsplan från 2018 på 50 år. Stamspolning, OVK och nya värmekablar på "
                   "taket 2026; balkongerna åtgärdas efter besiktningen 2025.",
  view="Högst upp över Södermalms takåsar, med terrassen i söder och fri utsikt över staden.",
  light="<b>Vindsvåning högst upp med terrass i söderläge och sol hela dagen</b>; takfönster i "
        "köket och upp till 3,3 meter i takhöjd.",
  light_rating="Utmärkt",
  light_short="Vindsvåning 5 av 5, terrass i söder över takåsarna",
  condition="Inflyttningsklar vindsvåning med köksö och stort badrum med badkar och dusch.",
  risks=[
    ("Snedtak", "Låg", "En del av golvytan ligger under snedtak; 19 kvm räknas som biarea."),
  ],
  strengths=[
    "<b>Stor terrass i söderläge</b> och fungerande braskamin.",
    "Stambyte, tak, fasad och fönster gjorda.",
  ],
  price_reason="Utgångspriset är 10 800 000 kr. Bedömningen görs ur slutpriser vid Hornstull. Det "
             "som talar upp är terrassen, eldstaden och läget högst upp. Det som talar ned är "
             "snedtaket.",
  renovation="Ingenting – inflyttningsklar.",
 ),

 dict(
  slug="ingemarsgatan5", added_on="2026-10-11", active=False, left_list_on="2026-10-11",
  name="Ingemarsgatan 5",
  district="Vasastan (Sibirien), Stockholm",
  heading="3 rok, 88 kvm, våning 6 – hörnläge mot Vanadislunden",
  agent="Bergets Ro Fastighetsförmedling",
  url_booli="https://www.booli.se/bostad/133642",
  url_agency="https://www.bergetsro.se/houses/ingemarsgatan-5/",
  asking_price=10350000, living_area=88, secondary_area=0, rooms="3", fee=4776,
  running_costs=1050,
  fee_note=" – tv, bredband, värme och vatten ingår",
  floor="6", lift="Ja",
  balcony="Nej",
  build_year="1969 (påbyggt 2004–2007)",
  energy="E – primärenergital 112 kWh/kvm/år mot nybyggnadskravet 75. Fjärrvärme och "
         "bergvärme. Giltig till 2032.",
  association="Brf Ingemar 13", org_number="769606-5460",
  land="Äganderätt – föreningen äger fastigheten Ingemar 13.", owns_land=True,
  association_size="42 bostadsrätter om 3 429 kvm och en hyreslokal på Ingemarsgatan 5 och "
                   "Roslagsgatan 44, med 24 garageplatser.",
  accounts_year="2025",
  forening=dict(sparande_kvm=328, skuld_kvm=6664, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="22,85 Mkr pa en snittranta om 3,0 %, samtliga kortfristiga; 2,55 Mkr i kassan"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "6 664 kr (2024: 6 882 kr)"),
    ("Räntebärande skuld totalt", "22,85 Mkr, samtliga villkorsändras inom ett år"),
    ("Kassa", "2,55 Mkr"),
    ("Soliditet", "74 %"),
    ("Räntekänslighet", "10 %"),
    ("Genomsnittlig skuldränta", "3,0 %"),
    ("Sparande / kvm totalyta", "328 kr"),
    ("Årsavgift / kvm totalyta", "657 kr"),
  ],
  maintenance_done="Våtrummens stammar, fönster, tak, balkonger och hiss gjordes 2004–2007 i "
                   "samband med påbyggnaden. Stamspolning 2015, ny fjärrvärmeanläggning 2019, "
                   "trapphuset 2021.",
  maintenance_plan="Inga planerade renoveringar och inga avgiftsändringar enligt styrelsen "
                   "2026-10-07.",
  view="Sjätte våningen i hörnläge, med utsikt över Vanadislunden, sekelskiftesfasader och "
       "takåsar.",
  light="<b>Hörnläge högt upp med stora fönster åt två håll</b> och eftermiddagssol.",
  light_rating="Mycket god",
  light_short="Våning 6, hörnläge mot Vanadislunden",
  condition="Kök med köksö och marmorbänkar; stort badrum.",
  risks=[
    ("Hela skulden villkorsändras inom ett år", "Medel", "22,85 Mkr på 3,0 %; räntekänsligheten "
     "är 10 %."),
  ],
  strengths=[
    "<b>Hörnläge mot Vanadislunden</b>.",
    "Garage i huset.",
  ],
  price_reason="Utgångspriset är 10 350 000 kr. Bedömningen görs ur slutpriser i Sibirien. Det "
             "som talar upp är läget och ljuset. Det som talar ned är att balkong saknas.",
  renovation="Ingenting – kök och badrum är i gott skick.",
 ),

 dict(
  slug="tralgrand1", added_on="2026-10-11",
  name="Trålgränd 1",
  district="Södermalm (vid Hammarbykanalen), Stockholm",
  heading="3 rok, 89 kvm, våning 6 – högst upp med två balkonger mot vatten och takåsar",
  agent="Notar",
  url_booli="https://www.booli.se/annons/6303450",
  url_agency="https://www.notar.se/kopa-bostad/objekt/CMBOLGH5OATQ9DABRU20879",
  asking_price=8995000, living_area=89, secondary_area=0, rooms="3", fee=4963,
  running_costs=88, fee_note="",
  floor="6", lift="Ja",
  balcony="Ja – två stora balkonger från kök och vardagsrum",
  build_year="1993",
  energy="E – primärenergital 150 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme. Giltig till "
         "2030.",
  association="Brf Tullstugan 3", org_number="769603-7451",
  land="Äganderätt – föreningen äger marken.", owns_land=True,
  association_size="En stor förening med omkring 240 medlemmar och 23 hyresrätter vid "
                   "Hammarbykanalen, med lokaler, inomhusgarage, fyra tvättstugor och "
                   "övernattningslägenhet.",
  accounts_year="2025",
  forening=dict(sparande_kvm=59, skuld_kvm=341, namnare="totalyta",
                kalla="arsredovisning",
                anm="Foreningen amorterade 28 Mkr 2025 med pengar fran upplatna hyresratter. "
                    "Skulden ar redovisad per kvm totalyta. Bokslutet ar inskannat och last som bild"),
  key_figures=[
    ("Räntebärande skuld / kvm totalyta", "341 kr (2024: 1 540 kr) – i praktiken skuldfri"),
    ("Kassa", "3,0 Mkr"),
    ("Soliditet", "97 %"),
    ("Räntekänslighet", "1 %"),
    ("Sparande / kvm totalyta", "59 kr"),
    ("Årsavgift / kvm", "678 kr"),
    ("Avgiftshöjning", "4 % 2025, som ligger i annonsens avgift"),
  ],
  maintenance_done="Gården är nyrenoverad.",
  maintenance_plan="Hissarna moderniseras successivt 2027–2031 för omkring 800 000 kr per hiss; "
                   "taket över garaget renoveras 2026–2027.",
  view="Sjätte och översta våningen med utsikt över Hammarbykanalen och takåsarna från två "
       "balkonger.",
  light="<b>Högst upp, genomgående, med stora fönsterpartier</b> och två balkonger mot vatten och "
        "takåsar.",
  light_rating="Utmärkt",
  light_short="Våning 6, genomgående, vatten och takåsar",
  condition="Kök med matplats och helkaklat badrum; inte daterade.",
  risks=[
    ("Lågt sparande inför hisslyften", "Medel", "Sparandet är 59 kr/kvm, och hissarna ska "
     "moderniseras 2027–2031."),
  ],
  strengths=[
    "<b>Två stora balkonger mot vatten och takåsar</b>.",
    "En i praktiken skuldfri förening.",
  ],
  price_reason="Utgångspriset är 8 995 000 kr. Bedömningen görs ur slutpriser i Tullgården. Det "
             "som talar upp är läget högst upp och balkongerna. Det som talar ned är att kök och "
             "badrum inte är daterade.",
  renovation="Kök och badrum är inte daterade, så renoveringsbehovet går inte att bedöma.",
 ),

 dict(
  slug="hornsgatan178", added_on="2026-10-11",
  name="Hornsgatan 178",
  district="Södermalm (Högalid), Stockholm",
  heading="4 rok, 88 kvm, våning 4 av 5 – genomgående sekelskiftesfyra med balkong mot gården",
  agent="Bjurfors",
  url_booli="https://www.booli.se/bostad/438931",
  url_agency="https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/sodermalm-hogalid/hornsgatan-178-4tr/",
  asking_price=10450000, living_area=88, secondary_area=0, rooms="4", fee=4785,
  running_costs=355,
  fee_note=" – värme och vatten ingår; kabel-tv och bredband tillkommer med 63 kr/mån",
  floor="4 av 5", lift="Ja",
  balcony="Ja – balkong i nordväst mot innergården",
  build_year="1883 (ombyggt 1985)",
  energy="D – primärenergital 113 kWh/kvm/år mot nybyggnadskravet 84. Fjärrvärme. Giltig till "
         "2030.",
  association="Brf Sågen 6", org_number="769611-1421",
  land="Äganderätt – föreningen äger fastigheten Sågen 6.", owns_land=True,
  association_size="13 bostadsrätter om 813 kvm och tre lokaler om 185 kvm i ett hus från 1883.",
  accounts_year="2025",
  forening=dict(sparande_kvm=298, skuld_kvm=9431, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="7,67 Mkr hos SEB pa 2,34-2,51 % med villkorsandring 2026-11-28; 2,41 Mkr i "
                    "kassan. Rantekansligheten ar raknad av oss ur skulden och arsavgifterna"),
  key_figures=[
    ("Räntebärande skuld / kvm boarea", "9 431 kr (2024: 11 276 kr)"),
    ("Räntebärande skuld totalt", "7,67 Mkr hos SEB, villkorsändras 2026-11-28"),
    ("Kassa", "2,41 Mkr"),
    ("Soliditet", "66 %"),
    ("Räntekänslighet", "omkring 14 % (beräknad)"),
    ("Sparande / kvm totalyta", "298 kr"),
    ("Årsavgift / kvm", "666 kr"),
  ],
  maintenance_done="Fönster mot gatan och gården 2008, takmålning och värmecentral 2019, relining "
                   "av serviceledning i källaren 2025.",
  maintenance_plan="Fönstren mot gatan målas 2026. Stambyte väntas om sju till tio år.",
  view="Fjärde våningen, genomgående: vardagsrummet mot Hornsgatan i söder, sovrummen och "
       "balkongen mot innergården.",
  light="Fyra fönster i fil mot söder och tre meter i takhöjd; balkongen i nordväst har "
        "kvällssol.",
  light_rating="God",
  light_short="Våning 4 av 5, genomgående, Hornsgatan i söder",
  condition="Köksgolv, häll och bänk nya 2025; badrummet är inte daterat.",
  risks=[
    ("Hög skuld i en liten förening", "Medel", "9 431 kr/kvm i en förening med tretton "
     "lägenheter; hela skulden villkorsändras i november 2026."),
    ("Stambyte inom tio år", "Medel", "Mäklaren anger stambyte om sju till tio år."),
  ],
  strengths=[
    "Genomgående med fyra fönster i fil mot söder.",
    "Balkong mot innergården.",
  ],
  price_reason="Utgångspriset är 10 450 000 kr. Bedömningen görs ur slutpriser vid Hornstull. Det "
             "som talar upp är planlösningen och ljuset. Det som talar ned är skulden och det "
             "kommande stambytet.",
  renovation="Ingenting akut – köket delvis förnyat 2025.",
 ),

 dict(
  slug="ekhagsvagen12b", added_on="2026-10-11",
  name="Ekhagsvägen 12",
  district="Ekhagen, Stockholm",
  heading="3,5 rok, 105 kvm, våning 3 av 3 – öppen spis, bastu och balkong med sjöutsikt",
  agent="Historiska Hem",
  url_booli="https://www.booli.se/annons/4917868",
  url_agency="https://historiskahem.se/objekt/tillsalu-stockholm-ekhagen-ekhagsvagen-12-OBJ18440_1911805206/",
  asking_price=8900000, living_area=105, secondary_area=0, rooms="3,5", fee=6822,
  running_costs=1379,
  fee_note=" – bredband, tele och tv tillkommer med 149 kr/mån",
  floor="3 av 3", lift="Ja",
  balcony="Ja – med utsikt över Saltsjön och plats för en matgrupp för fyra",
  build_year="1935 (arkitekt Björn Hedvall)",
  energy="E – primärenergital 132 kWh/kvm/år mot nybyggnadskravet 85. Bergvärme. Giltig till "
         "2029.",
  association="Brf Ekhagentolv", org_number="769603-7535",
  land="Äganderätt – föreningen äger marken (fastigheten Ekollonet 1, förvärvad 2001)",
  owns_land=True,
  association_size="22 bostadsrätter och sex förråd som hyrs ut till medlemmar. Tre "
                   "garageplatser.",
  accounts_year="2025",
  forening=dict(sparande_kvm=332, skuld_kvm=8350, namnare="bostadsrattsyta",
                kalla="arsredovisning"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "8 350 kr"),
    ("Soliditet", "46 %"),
    ("Sparande / kvm totalyta", "332 kr"),
    ("Räntekänslighet", "9,52 %"),
    ("Årsavgift / kvm bostadsrättsyta", "877 kr"),
    ("Genomsnittlig skuldränta", "2,82 %"),
  ],
  maintenance_done="Stambyte och nya elstigar 2004. Fasad, balkonger, tak och fönster 2017. "
                   "Värmesystemet byttes 2024 till luft-vattenvärmepumpar.",
  maintenance_plan="Fönstren energieffektiviseras hösten 2026. Avgiften sänktes 18 % 2025.",
  view="Översta våningen med utsikt över Saltsjön mot Cedergrenska tornet, och ekar utanför.",
  light="<b>Sjöutsikt från vardagsrum och balkong</b>, högst upp; läget mot norr och öster ger "
        "morgonsol och sval sommar.",
  light_rating="Utmärkt",
  light_short="Våning 3 av 3, sjöutsikt mot Saltsjön",
  condition="Stort badrum med bubbelbadkar och bastu, gästtoalett och ett extra duschrum.",
  risks=[
    ("Hög skuld per kvadratmeter", "Medel", "8 350 kr/kvm och en räntekänslighet på 9,52 %; "
     "hela skulden villkorsändras inom ett år."),
  ],
  strengths=[
    "<b>Sjöutsikt och eldningsbar öppen spis</b>.",
    "Bastu och tre våtrum.",
  ],
  price_reason="Utgångspriset är 8 900 000 kr. Bedömningen görs ur slutpriser i Ekhagen. Det som "
             "talar upp är utsikten och eldstaden. Det som talar ned är föreningens skuld och "
             "avgiften.",
  renovation="Ingenting – i gott skick.",
 ),

 dict(
  slug="karlbergsvagen33b", added_on="2026-10-11", active=False, left_list_on="2026-10-16",
  name="Karlbergsvägen 33B",
  district="Vasastan (Sankt Eriksplan), Stockholm",
  heading="3 rok, 84 kvm, våning 1 av 5 – gårdslägenhet från 1902 med balkong",
  agent="Svensk Fastighetsförmedling",
  url_booli="https://www.booli.se/annons/6137035",
  url_agency="https://www.svenskfast.se/bostadsratt/stockholm/stockholm/stockholm/vasastan/karlbergsvagen-33b--o-g-/460109/",
  asking_price=10950000, living_area=84, secondary_area=0, rooms="3", fee=5362,
  running_costs=None,
  fee_note=" – värme, vatten och internet ingår; kabel-tv tillkommer med 60 kr/mån",
  floor="1 av 5", lift="Ja",
  balcony="Ja – mot den lugna innergården",
  build_year="1902 (totalrenoverat 1985)",
  energy="E – primärenergital 115 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme. Giltig till "
         "2030.",
  association="Brf Karlbergsvägen 33", org_number="716460-2240",
  land="Äganderätt – föreningen äger fastigheten Kamelian 16.", owns_land=True,
  association_size="19 bostadsrätter om 1 624 kvm och en hyreslägenhet i gatu- och gårdshus.",
  accounts_year="2025",
  forening=dict(sparande_kvm=98, skuld_kvm=4629, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="7,25 Mkr, samtliga kortfristiga, pa en snittranta om 3,11 %. Bokslutet ar "
                    "inskannat och last som bild"),
  key_figures=[
    ("Räntebärande skuld / kvm upplåten yta", "4 629 kr"),
    ("Räntebärande skuld totalt", "7,25 Mkr, samtliga villkorsändras inom ett år"),
    ("Soliditet", "66 %"),
    ("Räntekänslighet", "6,09 %"),
    ("Genomsnittlig skuldränta", "3,11 %"),
    ("Sparande / kvm totalyta", "98 kr"),
    ("Årsavgift / kvm", "761 kr"),
    ("Avgiftshöjning", "10 % den 1 september 2025, som ligger i annonsens avgift"),
  ],
  maintenance_done="Totalrenovering 1985 med stambyte, nya elstigar, hissar och fasad. Balkongen "
                   "mot Karlbergsvägen 2018, hissarna 2023, gården 2024.",
  maintenance_plan="Ny underhållsplan till 2036; nästa större åtgärder tidigast om fem år.",
  view="Första våningen i gårdshuset, mot en lugn och insynsskyddad innergård.",
  light="Första våningen mot gården; köket har tre fönster i burspråk.",
  light_rating="Måttlig",
  light_short="Våning 1 av 5 i gårdshus",
  condition="Modernt kök i burspråk med stenbänk; helkaklat badrum med fönster.",
  risks=[
    ("Lågt sparande och kort skuld", "Medel", "Sparandet är 98 kr/kvm, och hela skulden "
     "villkorsändras inom ett år."),
  ],
  strengths=[
    "Lugnt gårdsläge med balkong.",
    "En tidigare eldstad kan återställas.",
  ],
  price_reason="Utgångspriset är 10 950 000 kr. Bedömningen görs ur slutpriser kring "
             "Sabbatsberg. Det som talar upp är skicket och gårdsläget. Det som talar ned är den "
             "låga våningen.",
  renovation="Ingenting – kök och badrum är moderna.",
 ),

 dict(
  slug="torsgatan25", added_on="2026-10-11",
  name="Torsgatan 25",
  district="Vasastan (Atlas), Stockholm",
  heading="3,5 rok, 78 kvm, våning 5 av 5 – hörnlägenhet högst upp med tre balkonger mot Vasaparken",
  agent="Fastighetsmäklarna",
  url_booli="https://www.booli.se/annons/6306621",
  url_agency="https://fastighetsmaklarna.se/till-salu/torsgatan-25-mdc1m3wwmdawmdawotazmnw1oa/",
  asking_price=10900000, living_area=78, secondary_area=0, rooms="3,5", fee=3711,
  running_costs=None,
  fee_note=" – värme, vatten, bredband och tv ingår",
  floor="5 av 5", lift="Ja",
  balcony="Ja – tre balkonger om 16, 6,5 och 4 kvm; den största från sovrummet mot Vasaparken, "
          "två med elmarkis",
  build_year="1928",
  energy="E – primärenergital 141 kWh/kvm/år mot nybyggnadskravet 85. Fjärrvärme. Giltig till "
         "2029.",
  association="Brf Eken nr 18", org_number="702000-4326",
  land="Äganderätt – föreningen äger fastigheten Loket 17.", owns_land=True,
  association_size="26 bostadsrätter om 1 696 kvm och två lokaler i ett hus från 1928, med gård, "
                   "tvättstuga och cykelförråd.",
  accounts_year="2025",
  forening=dict(sparande_kvm=50, skuld_kvm=0, namnare="bostadsrattsyta",
                kalla="arsredovisning",
                anm="Skuldfri; 2,89 Mkr i kassan och 1,62 Mkr i fonden for yttre underhall. "
                    "Sparandet foll fran 92 till 50 kr/kvm 2025"),
  key_figures=[
    ("Räntebärande skuld", "0 kr – skuldfri"),
    ("Kassa", "2,89 Mkr"),
    ("Soliditet", "95 %"),
    ("Räntekänslighet", "0 %"),
    ("Sparande / kvm totalyta", "50 kr (2024: 92 kr)"),
    ("Årsavgift / kvm", "577 kr"),
    ("Avgiftshöjning", "10 % den 1 juni 2025, som ligger i annonsens avgift; ingen planerad "
                       "enligt styrelsen"),
  ],
  maintenance_done="Avloppsstammarna bytta i omgångar 1982, 1986 och 2011; nytt plåttak 1986; "
                   "fasaden renoverad 1996 och lagad 2011; fönstren renoverade 2013; nya elstigar "
                   "2018. Stamspolning 2012 och 2024.",
  maintenance_plan="Fastighetsägarnas konsulter bedömer att en stamrenovering är nödvändig inom "
                   "tre till fem år. Inget är beslutat, och styrelsen ser över finansieringen; "
                   "mäklaren skriver att den kan driva en avgiftshöjning. Årsredovisningen säger "
                   "att en aktuell underhållsplan finns, mäklaren att en långsiktig plan ska tas "
                   "fram 2026.",
  view="Femte och översta våningen i hörnet mot Vasaparken, med utsikt över parken mot city och "
       "Norra tornen, och över Atlasområdet mot Kungsholmen.",
  light="<b>Högst upp i hörnet med fönster åt tre håll</b>, över Vasaparken och Atlasområdet; "
        "vardagsrummets bågformade fönster och tre balkonger.",
  light_rating="Utmärkt",
  light_short="Våning 5 av 5, hörn åt tre håll, Vasaparken",
  condition="Kök från Canadakök i massiv björk och helkaklat badrum med badkar, båda äldre och "
            "inte daterade; trägolv, stenfönsterbänkar och tavellister. Mäklaren skriver att "
            "lägenheten behöver lite kärlek. Flera av annonsens bilder är AI-möblerade.",
  risks=[
    ("Stamrenovering inom fem år utan finansiering", "Hög", "Konsulterna bedömer den nödvändig "
     "inom tre till fem år. Med 2,9 Mkr i kassan och 50 kr/kvm i sparande lär den lånas till, "
     "och mäklaren skriver själv att den kan driva en avgiftshöjning."),
    ("Lågt sparande", "Medel", "50 kr/kvm 2025, efter 92 kr året före."),
    ("Arean", "Låg", "78 kvm enligt annonsen, uppmätt 2026; föreningen anger 80 kvm och en "
     "mätning 2019 gav 79."),
  ],
  strengths=[
    "<b>Högst upp i hörnet mot Vasaparken, med tre balkonger</b>.",
    "En skuldfri förening som äger marken.",
  ],
  price_reason="Utgångspriset är 10 900 000 kr. Bedömningen görs ur slutpriser kring "
             "Sabbatsberg och Atlas. Det som talar upp är läget högst upp mot parken och "
             "balkongerna. Det som talar ned är kök och badrum som behöver göras om och den "
             "kommande stamrenoveringen.",
  renovation="Inget akut. Kök 250–450 tkr och badrum 200–350 tkr. Badrummet bör vänta på "
             "stamrenoveringen, som ligger tre till fem år bort.",
 ),

 # -- tillkommen med listlasningen 12 oktober 2026, med visning 13-19 oktober
 dict(
  slug="havsfruvagen4", added_on="2026-10-12",
  name="Havsfruvägen 4",
  district="Bromma (Smedslätten), Stockholm",
  heading="4 rok, 87 kvm, våning 2 av 3 – gavellägenhet med sjöglimt och öppen spis",
  agent="HusmanHagberg",
  url_booli="https://www.booli.se/bostad/420721",
  url_agency="https://www.husmanhagberg.se/objekt/annons/OBJ5NDFD3N2NWFFQJ2QB7",
  asking_price=8690000, living_area=87, secondary_area=0, rooms="4", fee=5039,
  running_costs=833,
  fee_note=" – värme och vatten ingår; bredbandet, 205 kr/mån, debiteras som tillägg",
  floor="2 av 3", lift="Nej",
  balcony="Ja – från vardagsrummet, med utsikt över området och en glimt av Mälaren",
  build_year="1940",
  energy="E – primärenergital 117 kWh/kvm/år mot nybyggnadskravet 85 (specifik "
         "energianvändning 92). Deklarationen 2020-02-21 avser olja och bergvärme; föreningen "
         "installerade fjärrvärme samma år. Giltig till 2030-02-21.",
  association="Brf Svanjungfrun 2", org_number="716419-5807",
  land="Äganderätt – föreningen äger fastigheten Svanjungfrun 2.", owns_land=True,
  association_size="13 bostadsrätter om 998 kvm i funkishus från 1940 på Havsfruvägen, med "
                   "tvättstuga och cykelrum. Äkta förening, registrerad 1986.",
  accounts_year="2023",
  forening=dict(sparande_kvm=-45, skuld_kvm=1057, namnare="bostadsrattsyta", matt="netto",
                kalla="arsredovisning",
                anm="nettoskuld 1,06 Mkr pa 998 kvm 2023: lan 1,31 Mkr mot 0,25 Mkr i kassan. "
                    "Bokslutet 2025 ligger bakom maklarens inloggning; maklaren anger "
                    "1 837 kr/kvm i dag och forvaltaren 145 263 kr i bostadens andel av "
                    "nettoskulden, omkring 1 670 kr/kvm"),
  key_figures=[
    ("Räntebärande skuld / kvm bostadsrättsyta", "1 311 kr (2023); enligt mäklaren 1 837 kr i dag"),
    ("Kassa och bank", "0,25 Mkr (2023)"),
    ("Nettoskuld / kvm bostadsrättsyta", "1 057 kr (2023)"),
    ("Bostadens andel av nettoskulden", "145 263 kr enligt förvaltaren NABO, via mäklaren"),
    ("Soliditet", "69 %"),
    ("Sparande / kvm totalyta", "−45 kr (2022: −15 kr)"),
    ("Räntekänslighet", "2,28 %"),
    ("Genomsnittlig skuldränta", "5,35 % (2023)"),
    ("Årsavgift / kvm", "574 kr 2023; omkring 695 kr enligt annonsens avgift"),
    ("Årets resultat", "−132 tkr (2023)"),
  ],
  maintenance_done="Stammarna relinade, kompletterat 2021 som garantiåtgärd; fjärrvärme "
                   "installerad 2020 i stället för olja och bergvärme; fönstren renoverade i "
                   "omgångar 2018–2023 och utvändigt i sin helhet 2025; fasaden bättringsmålad "
                   "2019; ny källartrappa och utemiljö 2023; radiatorventiler bytta 2025.",
  maintenance_plan="En underhållsplan från 2020, uppdaterad 2024 och inte publicerad. Målning av "
                   "portar och trappuppgångar pågår 2026, och tätning av burspråken på tredje "
                   "våningen är planerad.",
  view="Andra våningen av tre på husets gavel, över radhustaken, trädkronorna och lekparken "
       "mot Mälaren och Mälarhöjden på andra sidan.",
  light="<b>Gavelläge med fönster åt tre håll</b> över låga radhus och trädkronor, med en "
        "glimt av Mälaren; stora fönsterpartier i vardagsrummet och hörnfönster i sovrummet.",
  light_rating="Mycket god",
  light_short="Våning 2 av 3, gavel åt tre håll, sjöglimt",
  condition="Renoverad med bevarad funkischarm: påkostat kök med integrerade vitvaror, "
            "induktionshäll och ångugn, helkaklat badrum med dusch och en gästtoalett med "
            "tvättmaskin. Fiskbensparkett, golvvärme i hall, kök och badrum, och två "
            "källarförråd.",
  risks=[
    ("Bokslutet är från 2023", "Medel", "Mäklarens årsredovisning 2025 ligger bakom "
     "inloggning, och Boolis föreningssida har bara 2023. Enligt mäklaren har belåningen sedan "
     "stigit till 1 837 kr/kvm."),
    ("Förlust och negativt sparande", "Medel", "Föreningen gick med förlust 2020–2023 och "
     "sparandet var −45 kr/kvm 2023. Avgiften har sedan dess höjts med omkring en fjärdedel, "
     "vilket ligger i annonsens avgift."),
    ("Liten förening", "Låg", "Tretton lägenheter delar varje kostnad, så en enskild större "
     "åtgärd slår igenom direkt i avgiften."),
  ],
  strengths=[
    "<b>Gavellägenhet med fönster åt tre håll, sjöglimt och fungerande öppen spis</b>.",
    "En förening med mycket låg skuld som äger sin mark.",
    "Strandpromenaden vid Mälaren omkring 150 meter bort.",
  ],
  price_reason="Utgångspriset är 8 690 000 kr. Bedömningen görs ur slutpriser i Smedslätten, "
             "där underlaget är tunt. Det som talar upp är läget vid Mälaren, skicket, den "
             "öppna spisen och en förening med mycket låg skuld. Det som talar ned är andra "
             "våningen och en förening som gått med förlust.",
  renovation="Ingenting – köket är påkostat renoverat och badrummet helkaklat; bostaden säljs i "
             "skick att flytta in i.",
 ),

 # -- på begäran 16 oktober 2026; inte på Booli, säljs av Widerlöv Nyproduktion för Nordr
 dict(
  slug="alkemisten1904", added_on="2026-10-16",
  name="Alkemisten C-1904",
  district="Solna (Södra Hagalund)",
  heading="3,5 rok, 94 kvm, våning 9 av 10 – takvåning i nyproduktion med terrass om 59 kvm, "
          "tillträde hösten 2028",
  agent="Widerlöv Nyproduktion för Nordr",
  url_booli=None,
  url_agency="https://www.nordr.com/se/hitta-din-bostad/alkemisten/till-salu",
  # Booli's own keys, read off Nordr's page by hand (facts.PA_BEGARAN): every flat
  # is reached by lift, the terrace is what Booli tags as balcony, and Booli tags
  # a chimneyless ethanol stove as a fireplace -- see ELDSTAD for why the ranking
  # does not.
  amenities=["elevator", "balcony", "fireplace"],
  asking_price=12650000, fast_pris=True, living_area=94, secondary_area=0, rooms="3,5",
  fee=6136, running_costs=None,
  fee_note=" – preliminär, ur kostnadskalkylen; tv och bredband (192 kr/mån) samt uppmätt "
           "hushållsel och varmvatten (omkring 775 kr/mån) debiteras vid sidan av",
  floor="9 av 10", lift="Ja",
  balcony="Ja – terrass om cirka 59 kvm åt sydväst, delvis under en inglasad pergola",
  build_year="2028 (nyproduktion; bygglov 2026-06-17, tillträde för trapphus C beräknat till "
             "september–november 2028)",
  energy="Ingen energideklaration – huset är inte byggt.",
  association="Brf Alkemisten", org_number="769643-3544",
  land="Äganderätt – föreningen förvärvar fastigheten (del av Solna Jorden 2, under avstyckning) "
       "genom ett markbolag och får lagfart, enligt kostnadskalkylen.", owns_land=True,
  association_size="97 bostadsrätter om 6 190 kvm och fem lokaler om 440 kvm i ett lamellhus "
                   "om tre trapphus och 8–10 våningar vid Solnavägen, med 39 garageplatser i en "
                   "gemensamhetsanläggning. Byggherre och totalentreprenör är Nordr.",
  accounts_year="— (nyproduktion; kostnadskalkyl upprättad juli 2026, signerad 2026-08-31)",
  forening=dict(sparande_kvm=160, skuld_kvm=14900, namnare="bostadsrattsyta",
                andel_skuld_kr=1380145, kalla="kostnadskalkyl",
                anm="kostnadskalkylen: lan 92 231 001 kr i tre lika delar pa 90 dagar, 2 och "
                    "5 ar till kalkylrantan 4,00 %, genom 6 190 kvm bostadsrattsyta. Bostadens "
                    "andel enligt kolumnen Lan per lgh. Webbpriset ligger omkring 9 % under "
                    "kalkylens insats och upplatelseavgift; enligt kalkylens avsnitt C justeras "
                    "en andrad upplatelseavgift mot priset pa aktierna i markbolaget och inte "
                    "mot lanen. Sparandet ar kalkylens nyckeltal 7 (resultat fore avskrivningar "
                    "per kvm BOA + LOA)"),
  key_figures=[
    ("Pris (fast)", "12 650 000 kr enligt Nordrs webbpris – 134 574 kr/kvm. Kostnadskalkylen "
     "anger 13 915 000 kr (insats 9 045 000 kr och upplåtelseavgift 4 870 000 kr)"),
    ("Föreningens lån / kvm bostadsrättsyta", "14 900 kr – 92,2 Mkr i tre lån om 30,7 Mkr på "
     "90 dagar, två och fem år, till kalkylräntan 4,00 %"),
    ("Bostadens andel av lånen", "1 380 145 kr enligt kostnadskalkylen, 14 682 kr/kvm"),
    ("Belåningsgrad", "13,2 % av anskaffningsvärdet 696,4 Mkr"),
    ("Årsavgift / kvm BOA", "795 kr; 930 kr med det som debiteras vid sidan av"),
    ("Sparande / kvm BOA + LOA", "160 kr år 1 (resultat före avskrivningar); avsättning till "
     "yttre underhåll 60 kr/kvm"),
    ("Räntekänslighet", "+16,0 % på årsavgiften vid en procentenhet högre ränta, enligt "
     "kalkylens känslighetsanalys, från 930 till 1 079 kr/kvm"),
    ("Uppskjuten skatteskuld", "25,2 Mkr – realiseras bara om föreningen säljer fastigheten"),
    ("Hyresintäkter", "lokaler 1,01 Mkr och garage 0,84 Mkr om året; Nordr garanterar "
     "lokalhyran i 36 månader"),
  ],
  maintenance_done="Huset är inte byggt; bygglov beviljades 2026-06-17.",
  maintenance_plan="Ingen underhållsplan är publicerad. Kalkylen avsätter cirka 60 kr/kvm om "
                   "året till yttre underhåll enligt föreningens underhållsplan, och fem års "
                   "entreprenadgaranti gäller från slutbesiktningen.",
  # images/alkemisten1904/kvarteret.jpg ar Nordrs flygvisualisering over hela
  # detaljplanen (res.cloudinary.com/plyo/image/upload/c_scale,w_2048/f_auto,q_auto/
  # v1744277122/nordr/orrktlzrkubaimcmzrwf.jpg, versionsstampel 2025-04-10): Alkemisten
  # ar mittenkvarteret, med T-uppgangen pa torget at sydost och de obyggda
  # grannkvarteren pa var sida. omgivning_plyo.png ar en senare bild ur Nordrs
  # 3D-visare med grannkvarteren som vita volymer, och google_maps.png ar tomten
  # med norr uppat, for vaderstrecken. Ingen av dem trycks -- de ar underlag for
  # view och light.
  view="Takvåning under eget tak i trapphus C, där bara en del av huset har en tionde våning, i ett nytt kvarter vid den kommande tunnelbanestationen "
       "Södra Hagalund. Fönstren vetter åt nordväst mot gården och åt sydost mot torget vid "
       "tunnelbaneuppgången, och terrassen åt sydväst mot Solnavägen, enligt planritningens "
       "nordpil och kartan. Åt sydväst ligger kvarterets egna, lägre tak, och åt nordväst "
       "gårdshuset, som inte är högre, med grannkvarteret bortom Gata B. Grannkvarteren i samma "
       "detaljplan är inte byggda; i byggherrens 3D-visare reser sig huset på torgets andra "
       "sida flera våningar över bostadens tak där det möter spåren, och trappar ned mot "
       "Solnavägen. Alla bilder är visualiseringar – ingen är tagen ur bostaden.",
  light="<b>Takvåning med fönster åt tre håll, men öppet bara åt ett</b>: vardagsrummets "
        "fönsterparti från golv till tak vetter mot terrassen i sydväst, ut över kvarterets egna, "
        "lägre tak mot Solnavägen, och tar emot eftermiddagssolen. Vardagsrummet, arbetsrummet "
        "och det mindre sovrummet har fönster åt nordväst över gården, mot tak som inte är "
        "högre. Köket och sovrummet har fönster åt sydost mot torget, och på torgets andra sida "
        "visar byggherrens 3D-visare ett grannhus som reser sig flera våningar över bostadens "
        "tak – det är en husfasad och inget öppet landskap, och den skymmer den låga solen från "
        "sydost, mest under vinterhalvåret. Fönstren längs långsidorna sitter lutande i "
        "snedtaket, med bröstningshöjd omkring 1 m. Bedömningen vilar på planritningen, kartan "
        "och visualiseringar, eftersom varken huset eller grannhuset är byggt.",
  light_rating="Mycket god",
  light_short="Våning 9 av 10 under eget tak, fönster åt tre håll; öppet åt sydväst, grannhus över "
              "torget i sydost – bedömt ur ritning och visualiseringar",
  condition="Nyproduktion. Ekparkett, kök med laminatbänkskiva, induktionshäll, inbyggnadsugn "
            "och mikrovågsugn, helkaklat badrum med tvättmaskin och torktumlare, och en "
            "gästtoalett. Snedtak med takhöjd ned till 1,9 m längs fasaderna, etanolkamin i "
            "vardagsrummet och förråd i garageplanet. Tre kostnadsfria inredningsstilar; Nordr "
            "har en egen lägenhetsbeskrivning för C-1904 som mäklaren lämnar på begäran.",
  risks=[
    ("Projektet är inte beslutat", "Hög", "Nordrs anbud till föreningen är villkorat av "
     "byggstartsbeslut i Nordrs styrelse, myndighetstillstånd och att minst hälften av "
     "bostäderna räknat i värde är sålda, och det gäller till och med 2027-03-31. Förskotten "
     "är garanterade och återbetalas om projektet inte blir av."),
    ("Föreningens lån är inte placerade", "Medel", "Kalkylen räknar med 4,00 % på hela "
     "skulden. En procentenhet högre ränta höjer årsavgiften med 16 % enligt kalkylens "
     "känslighetsanalys, och en tredjedel av lånen är tänkt på 90 dagar."),
    ("Nyproduktionspåslaget", "Medel", "Priset är 134 574 kr/kvm. Nyproduktion säljs ofta "
     "med ett påslag som andrahandsmarknaden inte betalar tillbaka, och modellen värderar "
     "bostaden just som ett andrahandsköp."),
    ("Tillträdet ligger två år bort", "Medel", "Tillträde beräknas till september–november "
     "2028. Fram till dess bär ni marknadsrisken utan att kunna sälja, och kostnaden för ert "
     "nuvarande boende."),
    ("Ett kvarter som inte finns än", "Medel", "Tunnelbanan, grannkvarteren, sopsugen och "
     "gårdarna byggs i etapper. Hur utsikten och närmiljön blir avgörs av hus som ännu inte är "
     "byggda."),
    ("Nybildad förening", "Låg", "Nordr utser den första styrelsen och bär avgifterna för "
     "osålda bostäder tills de köps in sex månader efter färdigställandet. Garantibesiktningen "
     "är tillfället att få byggfel åtgärdade."),
  ],
  strengths=[
    "<b>Terrass om cirka 59 kvm</b>, delvis under en inglasad pergola.",
    "Takvåning under eget tak med fönster åt tre håll och takfönster.",
    "En förening som äger sin mark, med 13,2 % belåningsgrad och fem års entreprenadgaranti.",
    "Tunnelbanan vid porten när gröna linjen förlängts till Arenastaden.",
  ],
  price_reason="Priset 12 650 000 kr är byggherrens och motsvarar 134 574 kr/kvm. Modellen "
             "värderar bostaden mot slutpriser i sitt område, som ett andrahandsköp, och det är "
             "den jämförelsen som behövs: vad bostaden sannolikt är värd när den står färdig. "
             "Det som talar upp är terrassen, takvåningen och nyskicket. Det som talar ned "
             "är att kvarteret ännu inte är byggt och att tillträdet ligger två år bort.",
  renovation="Ingenting – nyproduktion med tillträde 2028.",
 ),

]

# Active objects: those that still stand in the saved list on Booli. The
# report is built, ranked and re-analysed from this list; ALL is used by the
# model, the backtest and the source list, and nothing in DEPARTED is fetched
# or re-read again.
ACTIVE = [o for o in ALL if o.get("active", True)]
DEPARTED = [o for o in ALL if not o.get("active", True)]

# Flats in the saved list that no run has selected yet, and so have never been
# analysed (uppdragsgivarens beslut 2026-10-11). Only what is needed to
# recognise the list row and fetch the listing page:
#   dict(slug=..., name=..., url_booli=..., added_on=<listans läsdatum>)
# They are not in ALL, because everything that reads ALL -- the model, the
# backtest, the association reference -- expects a full entry. Since
# 2026-10-16 a run selects every listed flat not shown before its start date,
# so an entry here is normally a flat added to the list since the last run:
# visning.py and the guard say so, and the entry moves into ALL with the full
# analysis. One that leaves the list before then is
# simply deleted: there is no evidence to keep.
EJ_ANALYSERADE = [
 # -- tillkommen med listlasningen 16 oktober 2026
 dict(slug="orvaroddsvag10", name="Orvar Odds väg 10", url_booli="https://www.booli.se/annons/6151223",
      added_on="2026-10-16"),
]

# Flats analysed on request (uppdragsgivarens beslut 2026-10-16): in the run
# whether or not they were shown before the start date and whether or not they
# stand in the saved list -- see common/requested.py. slug -> the day the
# client asked. The entry itself is a full entry in ALL like any other.
#
# A requested flat skips the selection on the association's grade: it gets a
# section and a place in the ranking whatever the grade, Okänd included. One
# that is not on Booli carries url_booli=None, and since there is then no
# Booli page to read its fittings off, an `amenities` list in Booli's own keys
# ("elevator", "balcony", "fireplace") read from the agency page by hand.
#
# Removing a request is deleting its row. A flat that stands in the saved list
# then goes back to being an ordinary one; one that does not is reported by
# booli_list.py as active but out of the list, and gets active=False and
# left_list_on like any departed flat -- its evidence is kept.
PA_BEGARAN = {
 "alkemisten1904": "2026-10-16",
}

for _s in PA_BEGARAN:
    if _s not in {o["slug"] for o in ACTIVE}:
        raise SystemExit("facts.PA_BEGARAN: %s har ingen aktiv post i facts.ALL — en bostad "
                         "på begäran analyseras hela vägen" % _s)


# What documentary evidence each object rests on. The columns are the annual
# accounts,
# energideklaration, foreningsuppgifter i ovrigt och en anmarkning; rapporten
# trycker tabellen under "Metod, kallor och forutsattningar".
#
# The table first lived in build_report.py, next to the code that renders it.
# It moved here because it is fact base and not rendering: it is handwritten,
# it describes the evidence and not the report, and above all it must be
# checkable against the directory without building a PDF.
# document_set.contradictions() reads it and objects when a column says
# "Saknas" about a document sitting in docs/ -- a claim that is otherwise
# quietly false and leans the wrong way, since what remains is the assessment
# inferred from the broker's summary when there is
# en reviderad arsredovisning att lasa i stallet.
#
# Entries are kept when an object falls out of the list, for the same reason
# ALL keeps its objects. What is counted over the report is therefore counted
# over ACTIVE and never
# over hela tabellen.
DOCUMENT_COVERAGE = {
 "alkemisten1904": ("Kostnadskalkyl 2026, läst – nyproduktion, föreningen har inget bokslut",
                    "Saknas – huset är inte byggt",
                    "Föreningens kostnadskalkyl och bofaktablad (via uppdragsgivaren), stadgar "
                    "(inskannade) och bostadsfakta ur Nordrs dokumentsida",
                    "Skulden vilar på kalkylens belåning före placeringen; lägenhetsbeskrivningen "
                    "för C-1904 finns hos mäklaren"),
 "havsfruvagen4": ("2023, läst – mäklarens bokslut 2025 ligger bakom inloggning", "2020, läst",
                   "Föreningens årsredovisning 2023, energideklaration och stadgar ur Boolis föreningssida + annons",
                   "Bokslutet är två år gammalt; skulden i dag finns bara som mäklarens och förvaltarens uppgift"),
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "torsgatan25": ("2025, läst", "Läst", "Föreningens årsredovisning 2025, energideklaration, stadgar "
                 "(inskannade) och mätbevis ur mäklarens valv + annonsens underhållshistorik",
                 "<b>Fullständigt underlag.</b> Skuldfri, men en stamrenovering väntar inom fem år"),
 "nordenflychtsvagen62": ("2025, läst", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens valv + annons",
                          "<b>Fullständigt underlag.</b> Mycket hög skuld i nyproduktion"),
 "kvarnholmsvagen104a": ("2025, läst – upprättad före inflyttningen", "Läst",
                         "Föreningens årsredovisning 2025, ekonomiska plan, energideklaration och stadgar ur mäklarens valv + annons",
                         "Bokslutet speglar byggkreditivet före insatserna; skulden i analysen är den ekonomiska planens belåning i drift"),
 "tegelviksgatan14": ("2025, läst (inskannad, som bild)", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Mycket hög skuld på hög ränta"),
 "sanktgoransgatan78": ("2025, läst", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur mäklarens valv + annonsens underhållshistorik",
                        "<b>Fullständigt underlag.</b> Låg skuld; lokalerna bär föreningen"),
 "ninaeinhornsgata1": ("2025, läst (inskannad, som bild)", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens valv + annons",
                       "<b>Fullständigt underlag.</b> Mycket hög skuld, mest på rörlig ränta"),
 "fleminggatan45": ("2025, läst", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur mäklarens valv + annons",
                    "<b>Fullständigt underlag.</b> Låg skuld; lokalerna bär mer än hälften av intäkterna"),
 "folkskolegatan20": ("2025, läst (inskannad, som bild)", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Stambyte, tak, fasad och fönster gjorda"),
 "ingemarsgatan5": ("2025, läst", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur mäklarens valv + annons",
                    "<b>Fullständigt underlag.</b>"),
 "tralgrand1": ("2025, läst (inskannad, som bild)", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur mäklarens valv + annons",
                "<b>Fullständigt underlag.</b> I praktiken skuldfri efter amorteringen 2025"),
 "hornsgatan178": ("2025, läst", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur mäklarens valv + annons",
                   "<b>Fullständigt underlag.</b> Valvet bär också en revisionsberättelse för en annan förening, Brf Grundbulten, som inte hör till bostaden"),
 "ekhagsvagen12b": ("2025, läst", "2019, läst", "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur mäklarens valv + annons",
                    "<b>Fullständigt underlag.</b>"),
 "karlbergsvagen33b": ("2025, läst (inskannad, som bild)", "Läst", "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur mäklarens valv + annons",
                       "<b>Fullständigt underlag.</b> Lågt sparande i en liten förening"),
 # -- tillkomna med listlasningen 8 oktober 2026
 "sigtunagatan5": ("2025, läst", "Inskannad – uppgiften ur mäklarens faktaruta",
                   "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) ur "
                   "mäklarens valv + annonsens historik över underhållet",
                   "<b>Fullständigt underlag.</b> Låg skuld och positivt sparande; stammarna är "
                   "från 1984"),
 "ludvigsbergsgatan33": ("2025, läst", "Läst",
                         "Föreningens årsredovisning 2025, energideklaration och stadgar "
                         "(inskannade) ur mäklarens valv + annons",
                         "<b>Fullständigt underlag.</b> Skuldfri, men på tomträtt med en avgäld "
                         "som stiger med 0,6 Mkr om året till 2028"),
 "katarinabangata37": ("2025, läst", "2018, läst",
                       "Föreningens årsredovisning 2025, energideklaration och stadgar "
                       "(inskannade) ur mäklarens valv + annons",
                       "<b>Fullständigt underlag.</b> En äldre bostadsförening från 1919, inte en "
                       "bostadsrättsförening"),
 "tomtebogatan13b": ("2025, läst (inskannad, sida för sida)", "2018, läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) "
                     "ur mäklarens valv + mäklarens uppgift om skulden i oktober 2026",
                     "<b>Fullständigt underlag.</b> Stammarna är från 1972"),
 "bergsgatan26": ("2025, läst", "Läst",
                  "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens "
                  "valv + annons",
                  "<b>Fullständigt underlag.</b> Skulden är 26 471 kr/kvm och "
                  "räntekänsligheten 24 %"),
 "sandhamnsgatan42b": ("2025, läst", "2026, läst",
                       "Föreningens årsredovisning 2025, revisionsberättelse, energideklaration och "
                       "stadgar (inskannade) ur mäklarens valv + annons",
                       "<b>Fullständigt underlag, och det rättar bokslutet.</b> Årsredovisningen "
                       "skriver äganderätt men redovisar tomträttsavgäld; mäklaren anger att "
                       "föreningen inte äger marken"),
 "bjurholmsplan17": ("2025, läst", "Läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar "
                     "(inskannade) ur mäklarens valv + annons",
                     "<b>Fullständigt underlag.</b> Svagt sparande och en liten kassa"),
 "volundsgatan3": ("2025, läst", "Läst",
                   "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens "
                   "valv + annons",
                   "<b>Fullständigt underlag.</b> Nästan hela skulden låg på 0,92 % till februari "
                   "2026"),
 "smedsbacksgatan32": ("2025, läst", "2019, läst",
                       "Föreningens årsredovisning 2025, energideklaration och stadgar "
                       "(inskannade) ur mäklarens valv + annons",
                       "<b>Fullständigt underlag.</b> Skulden halverades 2025 med intäkterna från "
                       "upplåtelser; taket läggs om 2026"),
 "siloplatsen2": ("2025, läst (som bild – textlagret är trasigt)", "2024, läst",
                  "Föreningens årsredovisning 2025, ekonomisk plan, energideklaration och stadgar "
                  "ur mäklarens valv + annons",
                  "<b>Fullständigt underlag.</b> 13 969 kr/kvm i skuld på en snittränta om "
                  "1,31 %, som villkorsändras 2026–2027"),
 "ormbergsvagen20": ("2025, läst", "Läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) "
                     "ur mäklarens valv + annons",
                     "<b>Fullständigt underlag.</b> 127 Mkr i skuld som villkorsändras under 2026; "
                     "lokalerna bär föreningen"),
 "pontonjargatan33": ("2025, läst", "Läst",
                      "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                      "mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Avgiften höjdes 15 % och 40 % på ett halvår"),
 "gronviksvagen191": ("2020, läst (inskannad)", "Läst",
                      "Föreningens årsredovisning 2020, energideklaration och stadgar "
                      "(inskannade) ur Boolis föreningssida + annons",
                      "<b>Gammalt underlag.</b> Mäklaren har inga handlingar, och den senaste "
                      "årsredovisning som finns att få är från 2020. Begär 2025 års bokslut"),
 "marviksvagen5": ("2024, läst", "Läst",
                   "Föreningens årsredovisning 2024, energideklaration och stadgar ur Boolis "
                   "föreningssida + annons",
                   "<b>Ett år gammalt underlag.</b> Mäklaren har inga handlingar ännu; "
                   "årsredovisningen 2024 kommer från Boolis föreningssida"),
 # -- tillkomna med listlasningen 2 oktober 2026
 "storskarsgatan6": ("2025, läst", "2019, läst",
                     "Föreningens årsredovisning 2025, energideklaration, stadgar (inskannade) och "
                     "historik över föreningens reparationer sedan 1987 ur mäklarens valv + annons",
                     "<b>Fullständigt underlag.</b> Bokslutet visar att fasaden lånefinansierades "
                     "2025 och att skulden steg från 1 068 till 5 350 kr/kvm"),
 "valhallavagen38": ("2025, läst", "2021, läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) "
                     "ur mäklarens valv + annons",
                     "<b>Fullständigt underlag, och det rättade annonsen.</b> Mäklaren skriver att "
                     "föreningen har god ekonomi; bokslutet visar negativt sparande två år i rad "
                     "och en styrelse som skriver att avgiftsuttaget måste utredas"),
 "sankteriksplan15": ("2025, inskannad – läst", "2023, läst",
                      "Föreningens årsredovisning 2025 (inskannad), energideklaration och "
                      "stadgar 2023 (inskannade) ur mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Båda lånen förföll under första halvåret 2026"),
 "birkagatan28a": ("2025, läst", "2020, läst",
                   "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) "
                   "ur mäklarens valv + annons",
                   "<b>Fullständigt underlag om föreningen</b>, men inga bilder inifrån bostaden. "
                   "Styrelsen har beslutat att lösa föreningens enda lån"),
 # -- tillkomna med listlasningen 1 oktober 2026
 "torsgatan63": ("2025, läst", "2019, läst",
                 "Föreningens årsredovisning 2025 och stadgar 2021 ur mäklarens valv, "
                 "årsredovisning 2022, energideklaration och stadgar 1996 ur Boolis "
                 "föreningssida + annons",
                 "<b>Fullständigt underlag.</b> Föreningen är en bostadsförening u.p.a.; "
                 "bokslutet visar en höjning om 9 % från januari 2026"),
 "mjolnarvagen4b": ("2025, läst", "2021, inskannad – uppgifterna ur mäklarens faktaruta",
                    "Föreningens årsredovisningar 2024 och 2025, ekonomisk plan, "
                    "energideklaration och stadgar (inskannade) ur mäklarens valv + annons",
                    "<b>Fullständigt underlag.</b> Bokslutet visar att 49,1 Mkr på 0,85 % "
                    "fick ny ränta i juni 2026"),
 # -- tillkomna med listlasningen 29 september 2026
 "hagaesplanaden73": ("2025, läst", "2023, läst",
                      "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                      "mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Bokslutet visar Folkhems räntegaranti om "
                      "3,25 % till juni 2027; mäklaren anger bostadens nettoskuld"),
 "kampementsgatan14": ("2025, läst", "2019, läst",
                       "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                       "mäklarens valv + annons",
                       "<b>Fullständigt underlag om föreningen, knappt något om bostaden.</b> "
                       "Annonsen har två bilder, båda av huset. Bokslutet visar tomträttens "
                       "avgäldstrappa till 2027"),
 "banergatan55": ("2025, läst", "2019, läst",
                  "Föreningens årsredovisning 2025, energideklaration och stadgar "
                  "(inskannade) ur mäklarens valv + annons",
                  "<b>Fullständigt underlag.</b> Energideklarationen är från före "
                  "bergvärmen 2021"),
 "rorgangargatan11": ("2025, läst", "2023, läst",
                      "Föreningens årsredovisning 2025, energideklaration och stadgar "
                      "(inskannade) ur mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Bokslutet visar att avgälden fördubblas "
                      "till 2031 och att 22,8 Mkr fick ny ränta i mars 2026"),
 "torsplan8": ("2025, läst", "2022, läst",
               "Föreningens årsredovisning 2025, energideklaration och stadgar (inskannade) "
               "ur mäklarens valv + annons",
               "<b>Fullständigt underlag.</b> Bokslutet redovisar skulden i tre nivåer efter "
               "kapitaltillskott; mäklarens nettoskuld visar att bostaden bär hela sin "
               "andel"),
 # -- tillkomna med listlasningen 28 september 2026
 "riddargatan28b": ("2025, läst", "2023, läst",
                    "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens "
                    "valv + annons",
                    "<b>Fullständigt underlag, och det tillför det annonsen tiger om.</b> "
                    "Bokslutet visar att tio av sexton miljoner låg på 1,26 % till mars 2026 "
                    "och att styrelsen utreder att sälja vind och garageplatser för att möta "
                    "högre räntekostnader"),
 "tjarhovsgatan12": ("2024/2025, läst", "2021, inskannad – uppgifterna ur mäklarens faktaruta",
                     "Föreningens årsredovisning 2024/2025, energideklaration, stadgar och "
                     "mätbevis ur mäklarens valv + annons",
                     "<b>Fullständigt underlag.</b> Bokslutet förklarar avgiften: årsavgifterna "
                     "är 5 % av intäkterna och lokalhyrorna bär föreningen. Det skiljer taket "
                     "som ommålat 2012, där mäklaren skriver omlagt 2013"),
 "tomtebogatan46": ("2024, läst – 2025 ligger i mäklarens valv bakom inloggning", "2019, läst",
                    "Föreningens årsredovisning 2024, ekonomisk plan, energideklaration och "
                    "stadgar ur Boolis föreningssida + mäklarens annons",
                    "<b>Ett år gammalt bokslut.</b> Mäklarens valv har årsredovisningen 2025, "
                    "men länken kräver inloggning hos Vitec. Bokslutet 2024 visar stammar och "
                    "fasad från 1980 och en soliditet om 8 %; annonsen säger ingenting om "
                    "någotdera"),
 "folkungagatan81": ("2025, läst", "2019, inskannad",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                     "mäklarens valv + annons",
                     "<b>Fullständigt underlag.</b> Bokslutet visar att alla tre lånen fick ny "
                     "ränta i januari–mars 2026"),
 "renstiernasgata28": ("2025, läst", "2021, läst",
                       "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                       "mäklarens valv + annons",
                       "<b>Fullständigt underlag.</b> Bokslutet visar stambytet i den nyare "
                       "delen och att det ökade lånen med knappt 11 Mkr; mäklaren uppger 4 Mkr "
                       "i amorteringar sedan"),
 "karlsviksgatan10": ("2025, läst", "2019, läst",
                      "Föreningens årsredovisning 2025, energideklaration, stadgar och mätbevis "
                      "ur mäklarens valv + annons",
                      "<b>Fullständigt underlag, och det bekräftar skuldfriheten</b>"),
 "rorstrandsgatan22a": ("2025, läst", "inskannad – klassen ur Booli",
                        "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                        "mäklarens valv + annons",
                        "<b>Fullständigt underlag.</b> Bokslutet visar att lånen sedan 2025 "
                        "följer Stibor med tremånaders ränteförfall"),
 "surbrunnsgatan4": ("2025, läst", "2019, läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                     "mäklarens valv + annons",
                     "<b>Fullständigt underlag, och det rättar annonsen.</b> Mäklaren skriver "
                     "att inga avgiftsförändringar är planerade; bokslutet redovisar ett "
                     "stambyte i köken 2026 med ett lån om cirka 6,8 Mkr och säger att "
                     "ytterligare höjningar inte kan uteslutas"),
 "folkungagatan102": ("2025, läst", "2019, läst",
                      "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                      "mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Bokslutet visar negativt eget kapital och "
                      "stammar från 1982 som annonsen inte nämner"),
 "hokensgata8": ("2025, läst", "2023, inskannad",
                 "Föreningens årsredovisning 2025, energideklaration och stadgar ur mäklarens "
                 "valv + annons",
                 "<b>Fullständigt underlag.</b> Bokslutet redovisar inget samlat stambyte efter "
                 "1974; mäklaren uppger att 95 % av stammarna bytts vid medlemmarnas "
                 "renoveringar"),
 "surbrunnsgatan16": ("2025, läst", "2021, läst",
                      "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                      "mäklarens valv + annons",
                      "<b>Fullständigt underlag, men mäklarens uppgifter om stammar och "
                      "avgifter är från 2023</b>"),
 "sjobjornsvagen12": ("2025, läst", "2019, läst",
                      "Föreningens årsredovisning 2025, energideklaration, stadgar, mätbevis "
                      "och frågelista ur mäklarens valv + annons",
                      "<b>Fullständigt underlag.</b> Frågelistan och mätbeviset är inskannade"),
 "hogbergsgatan67": ("2025, läst", "2020, läst",
                     "Föreningens årsredovisning 2025, energideklaration, stadgar och mätbevis "
                     "ur mäklarens valv + annons",
                     "<b>Fullständigt underlag, och bokslutet förklarar avgiften:</b> skolans "
                     "lokalhyra står för nio tiondelar av intäkterna"),
 "assessorsgatan14": ("2025, läst (inskannad)", "2019, läst",
                      "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                      "mäklarens valv + annons",
                      "<b>Fullständigt underlag, och det bekräftar tomträtten</b> – avtalet "
                      "löper till 2029-08-31"),
 "angskarsgatan6": ("2025, läst", "Saknas",
                    "Föreningens årsredovisning 2025 och stadgar ur mäklarens valv + annons",
                    "<b>Bokslutet är läst, men annonsen har inga bilder ur bostaden och ingen "
                    "energideklaration</b>"),
 # -- tillkomna med listlasningen 25 september 2026
 "lillavasterbron10": ("2025, läst", "2021, läst",
                       "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                       "mäklarens valv + annons",
                       "<b>Fullständigt underlag, och det nyanserar mäklarens bild av en "
                       "välskött förening.</b> Bokslutet ger skulden (48,4 Mkr, 8 518 kr/kvm), "
                       "räntekänsligheten 9,85 % och beskedet att ingen avgiftshöjning planeras, "
                       "och det bär två uppgifter annonsen saknar: att underhållsfonden bara är "
                       "2,0 Mkr och att 11,5 Mkr villkorsändrades i februari 2026. Stadgarna "
                       "är inskannade och har inte textutdrag"),
 "skoldgatan5": ("2024, läst – 2025 ligger i mäklarens valv bakom inloggning",
                 "2018, läst; mäklaren anger en ny deklaration 2024, klass B",
                 "Föreningens årsredovisning 2024, energideklaration och stadgar ur Boolis "
                 "föreningssida + mäklarens annons med utdrag ur bokslutet 2025",
                 "<b>Ett år gammalt bokslut, men mäklarens utdrag ur 2025 stämmer med "
                 "det.</b> Årsredovisningen 2024 ger skulden (29,0 Mkr, 3 533 kr/kvm efter "
                 "amorteringen om 11 Mkr), räntekänsligheten 6 % och ett sparande om 0 kr/kvm; "
                 "mäklaren anger för 2025 samma skuld och ett sparande om 22 kr/kvm. Bokslutet "
                 "2025 ligger i mäklarens valv men kräver inloggning hos Vitec och gick inte "
                 "att ladda ned. Stadgarna är inskannade och har inte textutdrag"),
 "badstrandsvagen26": ("2025, läst (inskannad)", "2021, läst",
                       "Föreningens årsredovisning och revisionsberättelse 2025, "
                       "energideklaration och stadgar ur mäklarens valv + annons",
                       "<b>Fullständigt underlag, och det bekräftar skuldfriheten men tillför "
                       "två saker.</b> Bokslutet visar att balkongrenoveringen tog 4,7 Mkr ur "
                       "underhållsfonden 2025, och att styrelsen planerar ett mindre lån i "
                       "slutet av första kvartalet 2026 för fönstren och gårdsbjälklaget – "
                       "beloppet anges inte. Årsredovisningen och stadgarna är inskannade och "
                       "har inte textutdrag"),
 # -- tillkommen med listlasningen 24 september 2026, senare samma dag
 "argangsgatan1": ("2025, läst", "2019, läst",
                   "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                   "mäklarens valv + annons",
                   "<b>Fullständigt underlag, och det nyanserar mäklarens bild.</b> Mäklaren "
                   "kallar skulden om 8 751 kr/kvm mycket låg; bokslutet visar att den ligger "
                   "över materialets median men sjunker år för år, med en amortering om 3,6 Mkr "
                   "och en underhållsfond om 18,5 Mkr. Det ger också räntekänsligheten 9,63 % "
                   "och beskedet att avgifterna är oförändrade för 2026. Stadgarna är "
                   "inskannade och har inte textutdrag"),
 # -- tillkomna med listlasningen 24 september 2026
 "fabrikorvagen20": ("2025, läst", "2020, läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                     "mäklarens valv + annons",
                     "<b>Fullständigt underlag, och det bekräftar mäklarens bild av en stabil "
                     "förening.</b> Bokslutet ger skulden (37,2 Mkr, 5 589 kr/kvm "
                     "bostadsrättsyta), räntekänsligheten 7,8 % och beskedet att ingen "
                     "avgiftshöjning är planerad. Det bär också två uppgifter som annonsen inte "
                     "har: att skulden inte amorterats sedan 2024, och att sparandet är 177 kr/kvm "
                     "med en underhållsfond om 3,48 Mkr. Stadgarna är inskannade och har inte "
                     "textutdrag"),
 "ekedalsgatan10": ("Saknas – nyproduktion, föreningen har inget bokslut",
                    "Saknas – huset är inte färdigställt",
                    "Prospekt, bofaktablad, prislista, materialbeskrivning och stadgar ur "
                    "mäklarens projektsida + annons",
                    "<b>Föreningens ekonomi är inte redovisad.</b> Varken ekonomisk plan eller "
                    "kostnadskalkyl är publicerad, och inget av dokumenten anger om föreningen "
                    "äger marken. Insatsen och avgiften är byggherrens, ur prislistan "
                    "2026-08-18. Stadgarna är inskannade och har inte textutdrag"),


 # -- tillkommen med listlasningen 23 september 2026, senare samma dag
 "pipersgatan16": ("2025, läst", "2020, läst",
                   "Föreningens årsredovisning 2025, energideklaration, stadgar och "
                   "mätbevis ur mäklarens valv + annons",
                   "<b>Fullständigt underlag, och det nyanserar mäklarens bild.</b> Mäklaren "
                   "skriver stabil förening med goda lokalintäkter; bokslutet visar också att "
                   "skulden steg från 197 till 225 Mkr under 2025, att avgiften höjts 13 och "
                   "7 % två år i rad, och att stambytet i föreningens övriga hus ska "
                   "finansieras till övervägande del med nya lån. Mätbeviset från 2024 anger "
                   "74 kvm boarea och 7 kvm biarea i den inglasade delen av terrassen, som "
                   "annonsen inte redovisar. Stadgarna är inskannade och har inte textutdrag"),
 # -- tillkommen med listlasningen 23 september 2026
 "formansvagen21": ("2025, läst", "2020, läst",
                    "Föreningens årsredovisning 2025, energideklaration och stadgar ur "
                    "mäklarens valv + annons",
                    "<b>Fullständigt underlag, och det bekräftar mäklarens bild.</b> Bokslutet "
                    "ger skulden (55,5 Mkr, 5 559 kr/kvm bostadsrättsyta), amorteringen om "
                    "4,0 Mkr under 2025, räntekänsligheten 10 % och beskedet att ingen "
                    "avgiftshöjning är beslutad för 2026. Det bär också två uppgifter som "
                    "annonsen inte har: att förskolan sagt upp sin lokal efter årsskiftet, och "
                    "att 16 Mkr av lånen hade konverteringsdag 2026-09-30. Mäklarens faktaruta "
                    "anger dessutom att bostaden är registrerad som <b>2 rok</b>"),

 # -- tillkomna med listlasningen 22 september 2026
 "upplandsgatan62": ("2025, läst", "2020, läst",
                     "Föreningens årsredovisning 2025 och stadgar ur mäklarens valv, "
                     "energideklarationen ur Boolis föreningssida + annons",
                     "<b>Fullständigt underlag.</b> Årsredovisningen bär två uppgifter som "
                     "mäklarens sammanfattning inte har: att skulden om 9,93 Mkr enligt "
                     "föreningens egen femårsprognos står kvar på 9,64 Mkr, alltså att "
                     "ingenting amorteras, och att stammarna renoverades 2015 tillsammans med "
                     "hissen. Mäklaren anger bostadens indirekta nettoskuld till 780 204 kr, "
                     "vilket stämmer med bokslutets lån och andelstal. Energideklarationen "
                     "anger att <b>varken radonmätning eller OVK är utförd</b> och att "
                     "åtgärdsförslag lämnats; vilka framgår inte av sammanfattningen"),
 "valhallavagen67": ("2025, läst", "läst, men odaterad i sammanfattningen",
                     "Föreningens årsredovisning 2025 (inskannad), energideklaration och "
                     "stadgar 1999 ur mäklarens valv; årsredovisning 2023 ur Boolis "
                     "föreningssida + annons",
                     "<b>Fullständigt underlag.</b> Bokslutet 2025 daterar stambytet 2004, "
                     "taket 2008, fasaden 2009 och fönstren 2019"),
 "fleminggatan105": ("2024, läst", "2018, läst",
                     "Föreningens årsredovisning 2024, energideklaration och stadgar + annons",
                     "<b>Läst, och det avgjorde objektet.</b> Varken Booli eller annonstexten "
                     "nämner marken, men årsredovisningen skriver rakt ut att <b>Brf Herden 5 "
                     "innehar marken med tomträtt</b>, att avgäldsperioden gick ut 2024-12-31 "
                     "och att det nya avtalet trappar upp avgälden till 1 658 900 kr om året "
                     "fram till 2029. Mäklarens kommentar till månadsavgiften uppskattar "
                     "effekten till omkring 5 % höjning per år i fem år. Redovisningen avser "
                     "2024 och är alltså ett år gammal"),
 "tulegatan32a": ("2023, läst", "2019, läst",
                  "Föreningens årsredovisning 2023, energideklaration och stadgar ur Boolis "
                  "föreningssida + annons",
                  "<b>Tunt, av samma skäl som Valhallavägen 67.</b> Mäklarsidan är en kommande "
                  "försäljning utan objektsbeskrivning och utan dokumentvalv, och "
                  "handlingarna kommer från Boolis föreningssida. Bokslutet för 2023 ger "
                  "skulden (8,42 Mkr, 4 621 kr/kvm), soliditeten (24 %) och beskedet att "
                  "skulden enligt föreningens egen prognos står kvar oförändrad om fem år — "
                  "men det daterar varken stam, fasad eller tak. Handlingen visar också att "
                  "<b>BF Trygg är en bostadsförening u.p.a.</b> och inte en "
                  "bostadsrättsförening, vilket Boolis sammanfattning inte skiljer på"),
 "sandhamnsgatan75c": ("2025, läst", "2020, läst",
                       "Föreningens årsredovisning 2025, energideklaration, stadgar och "
                       "materialbeskrivning + annons",
                       "<b>Fullständigt underlag, och det ändrar bilden i grunden.</b> "
                       "Mäklarsidans faktaruta lämnar raden för indirekt nettoskuldsättning "
                       "tom. Årsredovisningen fyller den: <b>22 486 kr/kvm bostadsrättsyta</b> "
                       "och 22 % räntekänslighet, med negativt sparande. Den bär dessutom två "
                       "uppgifter som inte står någon annanstans — att föreningen driver <b>krav "
                       "mot Oscar Properties underentreprenörer för badrum och takbeläggning</b> "
                       "efter byggherrens konkurs, och att <b>någon långsiktig underhållsplan "
                       "inte har upprättats</b>. Årsredovisningen är hämtad ur mäklarens valv "
                       "och läst med textlager"),

 # -- tillkommet med listlasningen 19 september 2026
 "roslagsgatan32": ("2025, läst", "2021, läst",
                    "Föreningens årsredovisning 2025, energideklaration, stadgar och mätbevis "
                    "+ mäklarens annons",
                    "<b>Fullständigt underlag, med textlager.</b> Årsredovisningen är läst i "
                    "sin helhet inklusive noter, och den bär två uppgifter som mäklarens "
                    "sammanfattning inte har: att lokalhyrorna (950 tkr) är större än "
                    "årsavgifterna (740 tkr), och att vindsprojektet präglats av en avtalstvist "
                    "med totalentreprenören som krävde en extrastämma. Energideklarationens "
                    "sammanfattning anger primärenergital men inte klassbokstaven; klassen är "
                    "beräknad av oss ur förhållandet till nybyggnadskravet"),
 # -- tillkomna med listlasningen 19 september 2026
 "nybodaringen89": ("2025, läst", "2019, läst",
                    "Föreningens årsredovisning 2025, energideklaration och stadgar + annons",
                    "<b>Fullständigt underlag.</b> Årsredovisningen är scannad utan textlager "
                    "och har lästs sida för sida. Den bär det som avgör objektet: "
                    "tomträttsavgälden 198 600 kr mot 148 950 kr året innan, och beskedet att "
                    "avtalet skrivs om under 2027"),
 "kungsgatan86": ("2023, läst", "2019, läst",
                  "Föreningens årsredovisning 2023, energideklaration och stadgar + annons",
                  "<b>Ur mäklarens dokumentvalv, och det avgör bedömningen.</b> Annonsen har "
                  "varken utgångspris, "
                  "faktaruta eller dokumentlänkar i den levererade sidan, men valvet bakom den "
                  "bär tre handlingar. Årsredovisningen bekräftar att föreningen är skuldfri – "
                  "och visar samtidigt att <b>fastigheten är upplåten med tomträtt</b>, med en "
                  "avgäld som enligt avtal stiger från 164 000 till 368 500 kr om året fram "
                  "till 2029. Ingen av de tidigare källorna nämnde marken. Redovisningen avser "
                  "2023 och är alltså två år gammal"),
 "bravallagatan9b": ("2025, läst", "2020, läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar + annons",
                     "<b>Fullständigt underlag.</b> Årsredovisningen är scannad utan textlager "
                     "och har lästs sida för sida; flerårsöversikten och underhållshistoriken "
                     "är avlästa därifrån och inte ur mäklarens sammanfattning. Det rättade en "
                     "sak: annonsens renoveringslista börjar 2011 och ser ut att sakna "
                     "stambyte, men årsredovisningen redovisar el- och rörstambyte 1996"),
 "skanegatan95": ("2025, läst", "2019, läst",
                  "Föreningens årsredovisning 2025, energideklaration och stadgar + annons",
                  "<b>Mäklarens dokumentvalv besvarar objektets tyngsta fråga.</b> "
                  "Årsredovisningen för 2025 "
                  "visar att det <b>kompletta stambytet med badrumsrenovering gjordes "
                  "2007–2008</b> – posten som i ett hus från 1968 annars hade stått öppen och "
                  "dessutom hotat badrummet från 2021. Den bekräftar äganderätten till marken, "
                  "ger skulden till 3 904 kr/kvm bostadsrättsyta mot säljtextens 2 462 kr/kvm "
                  "totalyta (samma lån, annan nämnare), och daterar underhållsplanens poster "
                  "till 2030. Energideklarationens sammanfattning anger primärenergital men "
                  "inte klassbokstaven; klassen är beräknad av oss ur förhållandet till "
                  "nybyggnadskravet"),
 "amarantergrand1": ("2025, läst", "2020, läst",
                     "Föreningens årsredovisning 2025, energideklaration och stadgar + annons",
                     "<b>Fullständigt underlag, och det behövdes.</b> Årsredovisningen är "
                     "scannad utan textlager och har lästs sida för sida. Den bär tre "
                     "uppgifter som inte står i mäklarens sammanfattning: att avgiften höjts "
                     "15 % + 15 % på ett halvår, att 10–12 stammar återstår för 6–7 Mkr, och "
                     "att det egna kapitalet till stor del är en uppskrivning"),

 # -- tillkomna med listuppdateringen 18 september 2026
 "sanktpaulsgatan18": ("2025, läst", "2018, läst",
                       "Föreningens årsredovisning, energideklaration och stadgar + annons",
                       "<b>Föreningsunderlaget är fullständigt men bostadens är tunt.</b> "
                       "Annonsen är en 'Kommande'-publicering: sju bilder, en planritning och en "
                       "faktaruta, men inget utgångspris, ingen rumsbeskrivning och inga "
                       "dokumentlänkar. Att bostaden tillhör Brf Magdalena 4 är bekräftat både "
                       "av Boolis föreningskoppling och av att föreningens årsredovisning "
                       "namnger fasadarbete mot S:t Paulsgatan"),
 "kvarnholmsvagen126": ("2025, läst (inskannad, sida för sida)",
                        "Saknas – ej redovisad i annonsen",
                        "Föreningens första årsredovisning 2025 ur mäklarens valv + ekonomisk "
                        "plan registrerad 2024-05-27 + annons",
                        "<b>Första bokslutet bekräftar planen.</b> Lånen om 105,2 Mkr är "
                        "placerade i fyra lika delar med villkorsändring ett per år 2026–2029, "
                        "på 2,50–3,03 % – lägre än planens antagna 4,60 %. Bokslutet omfattar "
                        "bara ett halvt år efter avräkningen med JM"),
 "hornsbergsstrand21": ("Saknas – föreningen bildades i januari 2026", "2025, läst",
                        "Ekonomisk plan registrerad hos Bolagsverket 2025-11-24 + "
                        "energideklaration + stadgar + annons",
                        "<b>Föreningen har ingen årsredovisning</b>, och mäklaren anger "
                        "uttryckligen att nettoskulden inte gått att få fram. Den ekonomiska "
                        "planen är läst i sin helhet; den är en skannad bild utan textlager och "
                        "har lästs sida för sida. Planen utgår från 100 % anslutningsgrad och "
                        "den faktiska graden är okänd"),
 "sandelsgatan23a": ("2025, läst", "Läst",
                     "Årsredovisning + energideklaration + stadgar + annons",
                     "Fullständigt underlag. Energideklarationens sammanfattning anger "
                     "primärenergital och nybyggnadskrav men inte energiklassens bokstav; "
                     "klassen är beräknad av oss ur förhållandet dem emellan"),
 "roslagsgatan37": ("2025, läst", "Läst", "Årsredovisning + energideklaration + stadgar + annons",
                    "Fullständigt underlag. Årsredovisningens teckensnitt saknar teckentabell och "
                    "har avkodats tecken för tecken; talkolumnerna har stämts av mot noterna"),
 "disponentgatan6": ("2025, läst (inskannad)", "2019, läst",
                     "Årsredovisning + energideklaration + annons",
                     "Fullständigt underlag. Årsredovisningen är en skannad bild och har lästs "
                     "sida för sida; samtliga nyckeltal har stämts av mot resultaträkning, "
                     "balansräkning och noter"),
 "fleminggatan70": ("2025, läst", "Läst", "Årsredovisning + energideklaration + stadgar + annons",
                    "Fullständigt underlag"),
 "heleneborgsgatan38": ("2025, läst", "2018, läst",
                        "Årsredovisning + energideklaration + frågedokument",
                        "Fullständigt underlag. Underhållsplanen och stadgarna är inskannade och "
                        "gick inte att läsa maskinellt"),
 "gotgatan69": ("2025, läst (inskannad)", "Läst",
                "Årsredovisning + energideklaration + stadgar + annons",
                "Fullständigt underlag. Årsredovisningen är en skannad bild och har lästs sida "
                "för sida. Observera att föreningen är en bostadsförening u.p.a. och redovisar "
                "andelsyta, inte bostadsrättsyta"),
 "bellmansgatan15": ("2025, läst", "2018, läst",
                     "Årsredovisning + energideklaration + mätbevis + annons",
                     "Fullständigt underlag. Flerårsöversiktens rader ligger förskjutna i PDF:en "
                     "och har radräknats om mot noterna; stadgarna är inskannade och gick inte "
                     "att läsa maskinellt"),
 "eknasvagen8b": ("2025, läst (inskannad)", "Läst",
                  "Årsredovisning + energideklaration + stadgar + annons",
                  "Årsredovisningen är en skannad bild där sifferkolumnerna är glesade tecken "
                  "för tecken; nyckeltalen har lästs om manuellt. Lånesumman går inte att läsa ut"),
 "kvarngatan22": ("2024, läst (inskannad)", "2020, läst", "Årsredovisning + stadgar + annons",
                  "Årsredovisningen är en skannad bild och har lästs sida för sida"),
 "pipersvag165": ("2024/2025, läst", "2020, läst",
                   "Föreningens årsredovisning 2024/2025, energideklaration och stadgar ur "
                   "mäklarens valv + Booli",
                   "<b>Fullständigt underlag om föreningen, tunt om bostaden.</b> Bokslutet "
                   "bekräftar skulden om 14,48 Mkr och visar 0,41 Mkr i kassan; pris och "
                   "driftkostnad är fortfarande inte publicerade"),
 "teknologgatan7c": ("2025, läst", "2019, läst", "Årsredovisning + energideklaration + annons",
                     "Fullständigt underlag. Mäklarens objektssida är renderad i webbläsaren och "
                     "dokumenten hämtade ur byråns eget dokumentgränssnitt"),
 "ekhagsvagen12": ("2025, läst", "2019, läst (inskannad)",
                   "Årsredovisning + energideklaration + stadgar + annons",
                   "Fullständigt underlag. Energideklarationen är en skannad bild och har lästs "
                   "som bild; annonssidan redovisar två lägenhetsnummer och två andelstal"),
 "artillerigatan85": ("2025, läst (inskannad)", "2019, uppgift ur annonsen",
                      "Årsredovisning + stadgar + annons",
                      "Årsredovisningen är en skannad bild och har lästs sida för sida. "
                      "Energideklarationens sammanfattning fanns inte i läsbart original; "
                      "primärenergitalet är byråns uppgift"),
 "valhallavagen172": ("2025, läst", "2023, läst",
                      "Årsredovisning + energideklaration + stadgar + byråns objektsdata",
                      "Fullständigt underlag. Dokumenten är hämtade från föreningens egen "
                      "hemsida, eftersom byrån inte publicerar dem; byråns strukturerade "
                      "objektsdata har lästs ur annonssidans egen datapost"),
 "lindvallsgatan2": ("<b>2024</b>, läst (inskannad)", "Läst",
                     "Årsredovisning + energideklaration + stadgar + annons",
                     "<b>Ingen årsredovisning för 2025 är publicerad.</b> Underlaget är alltså "
                     "ett år äldre än för övriga objekt. Årsredovisningen är en skannad bild och "
                     "har lästs sida för sida"),
 "karlbergsvagen78": ("2025, läst", "2018, läst",
                      "Årsredovisning + revisionsberättelse + budget 2026 + "
                      "energideklaration + stadgar + annons",
                      "Fullständigt underlag, och urvalets mest kompletta dokumentsamling. "
                      "Föreningen redovisar en egen nyckeltalsuppsättning utan soliditet och "
                      "sparande"),
 "alstromergatan35": ("2025, läst", "Läst", "Årsredovisning + energideklaration + stadgar + annons",
                      "Fullständigt underlag. Årsredovisningens teckensnitt saknar teckentabell "
                      "och har avkodats tecken för tecken; talkolumnerna har stämts av mot "
                      "byråns egna uppgifter"),
 "bellmansgatan19": ("2025, läst", "2025, läst",
                     "Årsredovisning + energideklaration + stadgar + annons",
                     "Fullständigt underlag. Flerårsöversiktens kolumner ligger förskjutna mot "
                     "radrubrikerna i PDF:en och har radräknats om period för period. "
                     "Mäklaren och årsredovisningen ger olika besked om avgiftshöjningen 2026"),
 "tulegatan25": ("2025, läst", "2020, läst", "Årsredovisning + energideklaration + annons",
                 "Fullständigt underlag. Årsredovisningens teckensnitt saknar teckentabell och "
                 "har avkodats tecken för tecken; stadgarna är inskannade och gick inte att läsa "
                 "maskinellt"),
 "atlasgatan20": ("2025, läst", "2018, läst",
                  "Årsredovisning + energideklaration + stadgar + ekonomisk plan + "
                  "stämmoprotokoll 2026-05-07 + radonintyg + annons",
                  "Fullständigt underlag. Stämmoprotokollet och byråns egen redovisning av "
                  "stam- och reliningprojektet 2027 är avgörande för bedömningen"),
 "mjolnarvagen26": ("2025, läst (inskannad)", "Saknas",
                    "Föreningens årsredovisning 2025, stadgar och mätbevis + annons",
                    "Årsredovisningen är en skannad bild utan textlager och har lästs sida för "
                    "sida. Den avser 2025: resultatet förbättrades från −58 till −27 tkr och "
                    "snitträntan fallit från 4,94 till 3,38 %, medan skulden står helt still. "
                    "Mätbeviset intygar boarea 80 kvm och golvyta 115 kvm, men namnger Brf Hamninloppet och inte Brf Saltsjöns Hamnkontor. Någon energideklaration finns inte publicerad"),
 "ostgotagatan19": ("2025, läst", "Läst", "Årsredovisning + energideklaration + stadgar + annons",
                    "Fullständigt underlag. Föreningen redovisar soliditet som 0 % i "
                    "flerårsöversikten, vilket är en redovisningsartefakt och inte ett "
                    "förbrukat eget kapital"),
 "danderydsgatan28b": ("2025, läst", "2019, läst (inskannad)",
                       "Årsredovisning + energideklaration + stadgar + annons",
                       "Föreningsdokumenten är fullständiga, men <b>mäklarens objektsbeskrivning "
                       "är tunn</b>: rumsbeskrivning, utfört och planerat underhåll samt besked "
                       "om avgiftsförändringar saknas helt"),
 "dobelnsgatan87": ("2025, läst", "2023, läst",
                    "Årsredovisning + energideklaration + stadgar + annons", "Fullständigt underlag"),
 "riddargatan54": ("2025, läst", "Läst", "Årsredovisning + energideklaration + ordningsregler + annons",
                   "Fullständigt underlag. Stadgarna är inskannade och gick inte att läsa "
                   "maskinellt"),
 "narkesgatan2": ("–", "–", "Boolis kvarvarande annonspost",
                  "<b>Annonsen är borttagen efter avslutad affär.</b> Kvar finns slutpris, "
                  "utgångspris, area, rum, avgift, driftkostnad, byggår och utrustning; "
                  "förening, våningsplan och dokument går inte att nå"),
 "katarinabangata33": ("2025, läst", "2018, läst",
                       "Föreningens årsredovisning 2025 med revisionsberättelse, "
                       "energideklaration och stadgar + mäklarens objektsdata + styrelsesvar "
                       "2026-03-23",
                       "<b>Ur mäklarens dokumentvalv.</b> Redovisningen bekräftar tomträtten "
                       "och skuldfriheten och säger två saker till: avgiften har höjts 10 % från "
                       "2025 <i>och</i> "
                       "15 % från 2026, och <b>styrelsen beslutade redan i september 2025 om en "
                       "stamrenovering genom relining med start tredje kvartalet 2026</b> – "
                       "ingetdera framgick av mäklarens uppgifter eller av styrelsens svar i "
                       "mars"),

 # -- tillkomna med listlasningen 20 september 2026
 "norrastationsgatan62b": ("2025, läst", "2022, klass C – deklarationen ej publicerad",
                           "Föreningens årsredovisning 2025, stadgar och föreningsinformation "
                           "+ mäklarens annons",
                           "<b>Fullständigt underlag på föreningssidan.</b> Årsredovisningen är "
                           "läst i sin helhet inklusive noter, och den bär de två uppgifter som "
                           "avgör objektet och som annonsen inte har: att belåningen är "
                           "16 946 kr/kvm och att 86,7 av 130,9 Mkr villkorsändras i december "
                           "2026. Energideklarationen finns inte publicerad – klassbokstaven C "
                           "och datumet 2022-11-08 kommer ur mäklarens faktaruta. "
                           "Tvåårsbesiktningens protokoll är inte publicerat"),
 "hagagatan14": ("2025, läst", "2019, läst",
                 "Föreningens årsredovisning 2025, energideklaration och stadgar + annons",
                 "<b>Fullständigt underlag, med textlager.</b> Årsredovisningen ger "
                 "underhållshistoriken år för år och visar att el- och VA-stammarna byttes "
                 "1990–91 – en uppgift mäklarens sammanfattning har men inte daterar lika "
                 "tydligt. Den bekräftar också att upplåtelseformen är andel i "
                 "bostadsförening, registrerad 1909"),
 "vastmannagatan22": ("2025, läst", "2023, läst",
                      "Föreningens årsredovisning 2025, energideklaration och stadgar + annons",
                      "<b>Fullständigt underlag, och det rättade annonsen.</b> Mäklaren skriver "
                      "att föreningen är stabil och välskött med bra ekonomi; årsredovisningen "
                      "redovisar fyra raka förlustår, negativt sparande och styrelsens egen "
                      "utsaga att <b>årsavgifterna måste höjas med minst 10 % under 2026</b>. "
                      "Den uppgiften finns ingen annanstans"),
}


# ---------------------------------------------------------------- underhall
# Nar foreningen senast gjorde sina tunga arbeten, och vad som ligger framfor
# den. Tabellen ar avlast ur maintenance_done och maintenance_plan i posterna
# ovan, alltsa ur arsredovisningarnas egna underhallshistoriker, och den ligger
# har och inte i varje post av samma skal som DOCUMENT_COVERAGE: det ar en
# tabell over objekt, den ska ga att lasa i ett svep, och forening.py maste
# kunna kontrollera den utan att bygga en rapport.
#
# Ett artal ar det ar arbetet var fardigt. None betyder *vet ej* och inte
# *aldrig gjort* -- posten utesluts da ur rakningen i stallet for att antas
# vara forfallen, och ett objekt utan en enda kand post far ingen
# underhallsjustering alls. Dar kallan uttryckligen sager att arbetet aldrig
# gjorts star byggaret med en anmarkning om saken; det ar ett pastaende ur
# underlaget och inte var gissning.
#
# Spolning ar inte stambyte. En stamspolning ar underhall av befintliga stammar
# och skjuter inte cykeln framat; relining och stambyte gor det. Den skillnaden
# ar hela skalet till att tabellen ar handskriven och inte nyckelordssokt ur
# prosan -- "stamspolning 2025" och "stambyte 2025" ser likadana ut for en
# sokning och betyder motsatta saker.
UNDERHALL = {
 "alkemisten1904": dict(stam=2028, fasad=2028, fonster=2028, tak=2028,
                       anm="nyproduktion, tilltrade beraknat 2028"),
 "havsfruvagen4": dict(stam=2021, fasad=None, fonster=2025, tak=None,
                      anm="relining kompletterad 2021; fonstren utvandigt 2025. Fasaden bara "
                          "battringsmalad 2019 och taket inte namnt"),
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "torsgatan25": dict(stam=2011, fasad=1996, fonster=2013, tak=1986, planerat={"stam": 2030},
                    anm="avloppsstammarna bytta i omgangar 1982, 1986 och 2011; stamrenovering "
                        "bedoms nodvandig inom tre till fem ar men ar inte beslutad. Fasadlagningen "
                        "2011 och takmalningen 2014 ar underhall, ingen omlaggning"),
 "nordenflychtsvagen62": dict(stam=2017, fasad=2017, fonster=2017, tak=2017, anm="nyproduktion 2017"),
 "kvarnholmsvagen104a": dict(stam=2025, fasad=2025, fonster=2025, tak=2025, anm="nyproduktion 2025"),
 "tegelviksgatan14": dict(stam=2023, fasad=2023, fonster=2023, tak=2023, anm="nyproduktion 2023"),
 "sanktgoransgatan78": dict(stam=None, fasad=None, fonster=None, tak=2010,
                            anm="takomlaggning 2010; stammarna filmade 2021 men inget stambyte "
                                "redovisat; fasad och fonster reparerade 2020 och malade 2025"),
 "ninaeinhornsgata1": dict(stam=2018, fasad=2018, fonster=2018, tak=2018, anm="nyproduktion 2018"),
 "fleminggatan45": dict(stam=2005, fasad=None, fonster=None, tak=None,
                        anm="stamrenovering 2004/2005; fasaden tatad 2025, inte renoverad"),
 "folkskolegatan20": dict(stam=1998, fasad=2013, fonster=2022, tak=2013,
                          anm="stambyte 1998, tak och fasad 2013, fonster 2021-22"),
 "ingemarsgatan5": dict(stam=2007, fasad=None, fonster=2007, tak=2007,
                        anm="vatrummens stammar, fonster och tak 2004-07 vid pabyggnaden"),
 "tralgrand1": dict(stam=None, fasad=None, fonster=None, tak=None,
                    anm="hus fran 1993; inga byten redovisade. Hissarna moderniseras 2027-31"),
 "hornsgatan178": dict(stam=None, fasad=None, fonster=2008, tak=None, planerat={"stam": 2034},
                       anm="fonster 2008; takmalning 2019 ar ingen omlaggning; stambyte om "
                           "sju till tio ar enligt maklaren"),
 "ekhagsvagen12b": dict(stam=2004, fasad=2017, tak=2017, fonster=2017, planerat={"fonster": 2026}),
 "karlbergsvagen33b": dict(stam=1985, fasad=1985, fonster=None, tak=None,
                           anm="totalrenovering 1985 med stambyte, elstigar och fasad"),
 # -- tillkomna med listlasningen 8 oktober 2026
 "sigtunagatan5": dict(stam=1984, fasad=1994, fonster=None, tak=None,
                       anm="ror- och elstambyte 1984, stamspolning 2006 och 2020, fasaden omputsad "
                           "1994; takmalning 2015 och fonstermalning 2016/2025 ar inte byten"),
 "ludvigsbergsgatan33": dict(stam=2013, fasad=None, fonster=None, tak=2024,
                             planerat={"fasad": 2030},
                             anm="relining 2012-13, takrenovering klar 2024 (40-50 ar), fasaden "
                                 "inom tio ar; fonstren maldes 2019-20"),
 "katarinabangata37": dict(stam=2021, fasad=None, fonster=None, tak=None,
                           anm="stambyte 2021 enligt maklaren; takmalning 2024-25 ar inte "
                               "omlaggning"),
 "tomtebogatan13b": dict(stam=1972, fasad=2002, fonster=2023, tak=1991,
                         anm="VA-stammar och elstigare 1972 vid totalrenoveringen, delar av "
                             "avloppet i kallaren 2007-14; platttak 1991 (malat 2006/2021), "
                             "fasad 2002, treglasfonster 2023"),
 "bergsgatan26": dict(stam=1980, fasad=2026, fonster=None, tak=None,
                      anm="stambyte 1980, spolat 2016/2021/2026; gardsfasaden renoveras 2026, "
                          "fonsterrenoveringen uppskjuten"),
 "sandhamnsgatan42b": dict(stam=1993, fasad=1993, fonster=1993, tak=1993,
                           anm="huset fran 1993; inget av de tunga arbetena gjort, stamspolning "
                               "2024"),
 "bjurholmsplan17": dict(stam=1990, fasad=2017, fonster=2017, tak=2017,
                         anm="stambyte och elstigare 1989-90; fasad, fonster, balkonger och tak "
                             "2017"),
 "volundsgatan3": dict(stam=2010, fasad=2021, fonster=2015, tak=None,
                       anm="stambyte kok och bad 2010, fonsterrenovering 2015, fasad 2021"),
 "smedsbacksgatan32": dict(stam=2004, fasad=2009, fonster=2023, tak=2006,
                           planerat={"tak": 2026},
                           anm="stambyte 2004, tak 2006 och omlaggning 2026 med avsatta medel, "
                               "fasad 2009, fonster 2023"),
 "siloplatsen2": dict(stam=2018, fasad=2018, fonster=2018, tak=2018,
                      anm="nyproduktion 2018"),
 "ormbergsvagen20": dict(stam=2003, fasad=2003, fonster=2003, tak=2003,
                         anm="ombyggt till bostader 2002-03; fasaden malad 2025, stamspolning "
                             "2012"),
 "pontonjargatan33": dict(stam=1995, fasad=2024, fonster=2024, tak=2020,
                          anm="rorstambyte 1995, tak omlagt omkring 1985 och renoverat 2020, "
                              "fasad och fonster bada sidor 2024"),
 "gronviksvagen191": dict(stam=None, fasad=2025, fonster=2025, tak=None,
                          anm="maklaren: fonster (soder) och fasad 2025; stammarna okanda"),
 "marviksvagen5": dict(stam=2008, fasad=2008, fonster=2008, tak=2008,
                       anm="husen fran 2008-2009"),
 # -- tillkomna 2026-10-02
 "storskarsgatan6": dict(stam=1994, fasad=2025, fonster=2022, tak=2012,
                         anm="stambyte kok och bad 1994, nytt platttak 2012, fonstren "
                             "totalrenoverade 2021-22, fasad och kungsbalkonger 2025 -- ur "
                             "bokslutet 2025 och foreningens reparationshistorik"),
 "valhallavagen38": dict(stam=1986, fasad=2012, fonster=1986, tak=None,
                         planerat={"fasad": 2027, "fonster": 2027},
                         anm="VA-stammar och fonster bytta 1986, stamspolning 2021. Taket maldes "
                             "2009 och ska malas 2026-27, vilket inte ar omlaggning. Fasad, "
                             "balkonger och fonster mot gatan tidigast 2027; utredning om "
                             "stambyte fran hosten 2026 -- ur maklarens historik och bokslutet"),
 "sankteriksplan15": dict(stam=1996, fasad=2007, fonster=2007, tak=None,
                          planerat={"tak": 2034},
                          anm="vatten- och avloppsstammar 1996, fasad och fonsterkarmar mot "
                              "Sankt Eriksplan 2007. Taket renoverades 2024 for att halla minst "
                              "tio ar till, alltsa en livstidsforlangning och ingen omlaggning: "
                              "planerat 2034"),
 "birkagatan28a": dict(stam=None, planerat={"fonster": 2026, "tak": 2027, "fasad": 2028},
                       anm="stammarnas alder framgar inte -- bara de liggande ledningarna i "
                           "kallaren byttes 2024. Fonster vaning 1-4 hosten 2026, yttertak 2027 "
                           "och gatufasader 2028 enligt underhallsplanen"),
 "valhallavagen67": dict(stam=2004, fasad=2009, fonster=2019, tak=2008,
                        anm="ror- och elstambyte 2004, tak omlagt 2008, fasaden mot "
                            "Valhallavagen 2009, fonsterrenovering 2019 -- ur bokslutet 2025"),
 # -- tillkomna 2026-10-01
 "torsgatan63": dict(stam=1990, fasad=1990, fonster=2018, tak=2021, planerat={"fasad": 2026},
                     anm="stammar, fasad och tak renoverades 1989-90; kokstammen i de mindre "
                         "treorna byttes 2023. Fonstren mot garden byttes 2018, de mot gatan "
                         "renoverades 2022. Fasaden mot gatan renoveras 2026-27"),
 "mjolnarvagen4b": dict(stam=2021, fasad=2021, fonster=2021, tak=2021,
                        anm="nyproduktion 2021"),
 # -- tillkomna 2026-09-29
 "hagaesplanaden73": dict(stam=2024, fasad=2024, fonster=2024, tak=2024,
                          anm="nyproduktion 2024; tvaarsbesiktningen gjordes i mars 2026"),
 "kampementsgatan14": dict(stam=2009, fasad=None, fonster=None, tak=2001,
                           anm="relining 2009 och partiella stambyten i drygt 120 av 158 "
                               "lagenheter sedan 2004 -- om bostadens ar bytta framgar inte. "
                               "Taket fick ny belaggning 2001; fasaden och fonstren ar "
                               "odaterade"),
 "banergatan55": dict(stam=2011, fasad=None, fonster=2013, tak=None,
                      anm="stambyte i kok och badrum 2011. Fonstren renoverades 2013 och "
                          "maldes 2024. Fasaden: bara sockeln 2023; taket maldes 2018, vilket "
                          "inte ar en omlaggning"),
 "rorgangargatan11": dict(stam=2008, fasad=2008, fonster=2008, tak=2008,
                          anm="huset ar fran 2008 och inget av de fyra ar bytt; stamspolning "
                              "2022"),
 "torsplan8": dict(stam=2018, fasad=2018, fonster=2018, tak=2018,
                   anm="nyproduktion 2018. Foreningen saknar faststalld underhallsplan"),
 # -- tillkomna 2026-09-28
 "riddargatan28b": dict(stam=None, fasad=None, fonster=None, tak=2023,
                        anm="taket pa gatuhuset lades om 2023. Foreningen byter stammar "
                            "partiellt vid medlemmarnas renoveringar, och bokslutet daterar "
                            "varken fasad eller fonster"),
 "tjarhovsgatan12": dict(stam=2025, fasad=2021, fonster=2011, tak=None,
                         anm="stambyte 1983 och relining av alla stammar 2025. Taket: "
                             "bokslutet anger ommalning 2012, maklaren omlaggning 2013 -- och "
                             "malning ar inte omlaggning"),
 "tomtebogatan46": dict(stam=1980, fasad=1980, fonster=2015, tak=None,
                        anm="stambyte och fasad 1980 enligt bokslutet 2024 (1980-talet enligt "
                            "maklaren). Fonstren mot gatan fick nya bagar och dubbelglas "
                            "2014-15; taket 'gicks igenom' 2007, vilket inte ar en omlaggning"),
 "folkungagatan81": dict(stam=2006, fasad=2008, fonster=2018, tak=None,
                         anm="fonstren renoverades 2018 och 2021-23. Taket ar odaterat; en "
                             "malning diskuteras"),
 "renstiernasgata28": dict(stam=2005, fasad=2020, fonster=None, tak=None,
                           anm="stambytet 2005 avser den gamla delen dar bostaden ligger; den "
                               "nyare delen 2025. Taket maldes 2018, vilket inte ar en "
                               "omlaggning, och fonstren i de gamla delarna ses over 2027-28"),
 "karlsviksgatan10": dict(stam=1985, fasad=2003, fonster=2009, tak=2021,
                          anm="de flesta stammar byttes under 1980-talet, de tva sista 2007. "
                              "Fonstren renoverades utvandigt 2009 och maldes 2019; plattaket "
                              "byttes 2021"),
 "rorstrandsgatan22a": dict(stam=2001, fasad=2023, fonster=2022, tak=2023,
                            anm="relining 2001 och partiella stambyten 2019"),
 "surbrunnsgatan4": dict(stam=1993, fasad=2010, fonster=2018, tak=None,
                         planerat={"stam": 2026},
                         anm="badrumsstammar 1991-95; kokstammar och kallarens ledningar byts "
                             "2026 med ett lan om cirka 6,8 Mkr. Fonstren mot garden 2017-18, "
                             "mot gatan odaterade. Yttertaket ska malas 2028"),
 "folkungagatan102": dict(stam=1982, fasad=None, fonster=None, tak=2019,
                          anm="ror- och elstambyte 1982, spolade sedan. Fasadrenoveringen 2013 "
                              "galler bara gardshusets baksida, och fonstren har malats, inte "
                              "renoverats"),
 "hokensgata8": dict(stam=1974, fasad=2004, fonster=None, tak=2005,
                     anm="avloppsstammarna 1974; enligt maklaren ar omkring 95 % bytta vid "
                         "medlemmarnas renoveringar, men foreningen har inget samlat stambyte. "
                         "Taket lades om pa A-huset 2004-05 och pa delar av B-huset 2017-18"),
 "surbrunnsgatan16": dict(stam=None, fasad=None, fonster=None, tak=2011,
                          anm="nytt tak 2011. Stammarna ar odaterade -- spolade och filmade "
                              "2014, 2019 och 2023 -- och fasad och fonster har bara malats"),
 "sjobjornsvagen12": dict(stam=2001, fasad=1998, fonster=2025, tak=2019,
                          anm="ror- och elstambyte 2001, liggande stammar 2018-19. Fonstren "
                              "renoverades i fyra etapper 2022-2025. Fasadputsningen 1998 ar "
                              "maklarens uppgift"),
 "hogbergsgatan67": dict(stam=2009, fasad=None, fonster=2022, tak=1986,
                         anm="stambyte 2009. Taket 1986 ar maklarens uppgift; fasaden lagades "
                             "2016, vilket inte ar en renovering"),
 "assessorsgatan14": dict(stam=2026, fasad=2023, fonster=2008, tak=2015,
                          anm="relining av stammarna 2026. Fonstren kittades om och maldes "
                              "2008; en fonsterrenovering planeras"),
 "angskarsgatan6": dict(stam=1993, fasad=2022, fonster=2016, tak=None,
                        anm="stammar och el 1992-94. Plattaket maldes om 2019, vilket inte ar "
                            "en omlaggning"),
 # -- tillkomna 2026-09-25
 "lillavasterbron10": dict(stam=2009, fasad=2009, fonster=2009, tak=2009,
                           anm="huset fardigstallt 2009. Arsredovisningens historik ar "
                               "lopande poster -- hissar, varmvatten, takens avvattning -- och "
                               "ingen av de fyra"),
 "skoldgatan5": dict(stam=1990, fasad=2019, fonster=1990, tak=2019,
                     planerat={"stam": 2035},
                     anm="takpannor och fasader 2019. Stammarna ar husets fran 1990 och har "
                         "bara spolats; stambytet ligger preliminart 2035 enligt maklarens "
                         "kontroll med styrelsen, med relining som alternativ. Energiglaset "
                         "2014 ar inte ett fonsterbyte"),
 "badstrandsvagen26": dict(stam=1995, fasad=1985, fonster=2015, tak=2023,
                           planerat={"fonster": 2026},
                           anm="VA-stammar 1995 och souterrangen 2018; spolningen 2025-26 ar "
                               "inte ett stambyte. Fasaden senast 1985 enligt maklarens "
                               "forteckning. Fonsterrenoveringen 2026 ar upphandlad och "
                               "tidsplanen fastslagen"),
 # -- tillkommen 2026-09-24, senare samma dag
 "argangsgatan1": dict(stam=2016, fasad=2016, fonster=2016, tak=2016,
                       anm="huset fardigstallt 2016. Arsredovisningens historik och plan for "
                           "2026 ar smaposter; stamspolningen 2024 ar inte ett stambyte"),
 # -- tillkomna 2026-09-24
 "fabrikorvagen20": dict(stam=2000, fasad=2000, fonster=2000, tak=2000,
                         anm="husen fardigstallda 2000. Arsredovisningen namner ingen av de "
                             "fyra posterna som gjord: hissmoderniseringen 2025 ar ingen av "
                             "dem, och stamspolningen samma ar ar inte ett stambyte"),
 "ekedalsgatan10": dict(stam=2026, fasad=2026, fonster=2026, tak=2026,
                        anm="nyproduktion under uppforande, tilltrade fran andra kvartalet 2027"),
 # -- tillkommen 2026-09-23, senare samma dag
 "pipersgatan16": dict(stam=2020, fasad=2013, fonster=1994, planerat={"stam": 2027},
                       anm="Pipersgatan 16-18 stambyttes 2019-2020, men det ar ett av tolv "
                           "hus: foreningens program fortsatter i de ovriga 2025-2028 och "
                           "finansieras till overvagande del med nya lan som alla medlemmar "
                           "bar, och star darfor som planerat (samma behandling som "
                           "johannesplan1). Fasaderna gjordes 2008-2013. Fonster och "
                           "balkongdorrar byttes 1994 -- lackningen 2025 ar inte ett byte. "
                           "Taket reparerades 2000-2002 och besiktades 2022; ingen omlaggning "
                           "pa Pipersgatan redovisas, sa taket ar okant"),
 # -- tillkommen 2026-09-23
 "formansvagen21": dict(stam=2004, fasad=2004, fonster=2004, tak=2004,
                        anm="huset fardigstallt 2004. Historiken i arsredovisningen gar "
                            "tillbaka till 2014 och namner ingen av de fyra posterna som "
                            "gjord: takarbetet 2014-2015 rattade en felaktig konstruktion pa "
                            "delar av taket, omfogningen 2022 ar inte en fasadrenovering och "
                            "avloppsarbetet i kallaren ar inte ett stambyte"),
 # -- tillkomna 2026-09-22. Tre av de fem nya objekten har en daterad historik
 # och star har; Valhallavagen 67 och Tulegatan 32A har det inte, och de far
 # darfor ingen rad alls i stallet for en rad gissad ur byggaret.
 "fleminggatan105": dict(stam=2005, tak=2013, fonster=2015,
                         anm="V/A-stammar och elstigare 2005, tak 2013, fonsterrenovering "
                             "2015. Fasaden ar inte daterad i maklarens historik och lamnas "
                             "darfor okand. Malning av vadringsbalkonger 2025 ar lopande "
                             "underhall och aterstaller ingen cykel"),
 "upplandsgatan62": dict(stam=2015, fasad=2018, fonster=2018,
                         anm="stamrenovering och hissombyggnad 2015, fasad med balkonger och "
                             "fonster 2018. Taket ar inte daterat i arsredovisningens historik"),
 "sandhamnsgatan75c": dict(stam=2018, fasad=2018, fonster=2018, tak=2018,
                           anm="huset fardigstallt 2018. Nagon langsiktig underhallsplan finns "
                               "inte - foreningen skriver rakt ut att den inte upprattats - och "
                               "de oppna posterna ar garantikrav mot Oscar Properties "
                               "underentreprenorer for badrum och takbelaggning, alltsa fel i "
                               "nyproduktionen och inte en forfallen cykel"),
 "folkungagatan118": dict(stam=2012, fonster=2025, planerat={"fasad": 2029},
                          anm="stambyte 2002-2012; underhallsplanen anger fasad 2029, maklaren 2026"),
 "mjolnarvagen26": dict(stam=2012, fasad=2012, fonster=2012, tak=2012,
                        anm="huset totalrenoverat 2012; styrelsen skriver att inget storre "
                            "underhall planeras de narmaste tre aren"),
 "atlasgatan11": dict(stam=1994, fonster=2017,
                      anm="stambyte och nya eldragningar 1994; fonster mot gard 2017. "
                          "Malning av takplat 2030 ar lopande underhall och satts inte som takar"),
 "robertalmstromsgatan10": dict(stam=2005, fasad=2007, tak=2007, fonster=2014),
 "katarinabangata33": dict(planerat={"stam": 2026},
                           anm="styrelsen beslutade i september 2025 om stamrenovering genom "
                               "relining, start tredje kvartalet 2026; kostnaden framgar inte"),
 "johannesplan1": dict(stam=2020, tak=2022, fasad=2023, fonster=2025,
                       planerat={"stam": 2027},
                       anm="trasiga rorstammar bytta 2019-2020; eventuell relining 2026-2027"),
 "bastugatan55": dict(stam=1975, fasad=2020, fonster=2024, tak=2014,
                      planerat={"stam": 2028},
                      anm="el- och rorstambyte vid totalrenoveringen 1975; forstudie for "
                          "stambyte 2026"),
 "kvarngatan22": dict(fonster=2010, planerat={"stam": 2035},
                      anm="stammarna bedomdes vid filmningen 2020 behova relining eller byte om "
                          "10-20 ar, alltsa 2030-2040"),
 "frejgatan37": dict(stam=1980, fonster=2021,
                     anm="huset ar fran 1980 och inget stambyte redovisas; byggaret star som "
                         "stamar. Byran redovisar ingen forteckning over kommande atgarder"),
 "nybrogatan73a": dict(stam=1997, fasad=2019, fonster=2012, tak=2011),
 "heleneborgsgatan38": dict(stam=1991, fasad=1990, fonster=2004, tak=2015,
                            planerat={"fasad": 2027, "fonster": 2026},
                            anm="badrumsstammar 1991, koksstammar 2019; maklarens fragedokument "
                                "anger fasadrenovering inom tva ar, arsredovisningen gor det inte"),
 "tulegatan25": dict(stam=2009, fasad=2019, fonster=2011, planerat={"fasad": 2027},
                     anm="rorstambyte 2008-2009; upphandling av fasadrenovering mot gatan 2026"),
 "bellmansgatan15": dict(stam=1930, fasad=2025, planerat={"fasad": 2027},
                         anm="arsredovisningen: stambyte finns varken i utfort underhall eller i "
                             "planen, och huset ar fran 1929-30. Byggaret star darfor som stamar"),
 "hantverkargatan81": dict(stam=2004, fasad=2018, tak=2018,
                           anm="rorstambyte 2003-2004; arsredovisningen anger inget storre "
                               "underhall de kommande fem aren"),
 "torstenssonsgatan8": dict(stam=2026, tak=2026, planerat={"fonster": 2028},
                            anm="stambytet pagar 2025-2026, cirka tva tredjedelar klart"),
 "pipersvag165": dict(stam=2018, fasad=2018, fonster=1940,
                      anm="fastigheten byggdes om i sin helhet 2016-2018, men fonstren ar tvaglas "
                          "och ingen plan for fonsterbyte finns - byggaret star som fonsterar"),
 "disponentgatan6": dict(stam=1986,
                         anm="samtliga V/A-stammar och elledningar byttes vid totalombyggnaden 1986"),
 "ekhagsvagen12": dict(stam=2004, fasad=2017, tak=2017, fonster=2017,
                       planerat={"fonster": 2026}),
 "eknasvagen8b": dict(anm="maklaren anger att huset ar stambytt och fasadrenoverat men inget ar, "
                          "och arsredovisningen redovisar inga beslutade projekt"),
 "lindvallsgatan2": dict(anm="ingen underhallsplan redovisas och arsredovisningen for 2024 anger "
                             "inget planerat underhall"),
 "dobelnsgatan87": dict(stam=1979, fasad=2014, fonster=2017, tak=1998),
 "artillerigatan85": dict(stam=2004, fasad=2002, tak=2002, fonster=2012),
 "riddargatan54": dict(stam=1980, planerat={"fasad": 2042, "fonster": 2042, "tak": 2062},
                       anm="stambyte 1980 med partiella byten lopande. Foreningens egen bedomning "
                           "av kvarvarande nyttjandetid fran 2026: fasad och fonster 16 ar, "
                           "yttertak 36 ar"),
 "ostgotagatan19": dict(stam=2020, tak=2021, fonster=2019, planerat={"fonster": 2027},
                        anm="stambyte 1985-86 med lopande partiella byten - den har lagenhetens "
                            "stam byttes 2020"),
 "karlbergsvagen78": dict(stam=2026, fasad=1988, fonster=1988, tak=1988,
                          planerat={"fasad": 2032, "fonster": 2028, "tak": 2029},
                          anm="stambyte sker successivt nar medlemmar renoverar; koksstammar "
                              "relinade 2025 och 2026. Tak och fasader renoverades 1987-88"),
 "alstromergatan35": dict(stam=2018, fasad=2025, planerat={"fasad": 2027},
                          anm="stambyte inklusive nya badrum 2018; fortsatt fasadrenovering "
                              "2027/2028 ska finansieras ur befintlig kassa"),
 "bellmansgatan19": dict(stam=2021, fasad=2026, tak=2011,
                         anm="totalspolning och renovering av samtliga avloppsledningar 2021"),
 "fleminggatan70": dict(stam=1986, fonster=2025, tak=2024),
 "danderydsgatan28b": dict(anm="arsredovisningen redovisar finansiellt arbete och inget storre "
                               "underhallsprojekt; maklarens objektsbeskrivning saknar utfort och "
                               "planerat underhall helt"),
 "narkesgatan2": dict(anm="annonsen ar borttagen efter avslutad affar"),
 "atlasgatan20": dict(stam=1984, fasad=2023, fonster=2025, tak=2023,
                      planerat={"stam": 2027},
                      anm="stambyte i kok och badrum 1982-1984; stam- och reliningprojektet "
                          "paborjas forsta kvartalet 2027 i hela fastigheten"),
 "gotgatan69": dict(stam=2009, fasad=2020, fonster=2023, tak=2016),
 "teknologgatan7c": dict(stam=2005, fasad=2017, fonster=2013,
                         anm="takmalning 2026 ar lopande underhall och ingen takomlaggning; "
                             "takaret star som okant"),
 "roslagsgatan37": dict(stam=2004, fasad=2017, tak=2007,
                        anm="VA-stammar i kok 1990-93, i badrum 2004. Inga beslutade storre "
                            "projekt - och darmed ingenting budgeterat"),
 "valhallavagen172": dict(fasad=2025,
                          anm="fasad och balkonger nyrenoverade. Femarsplanen upptar malning, "
                              "omputsning, spolning och sotning - lopande underhall som inte "
                              "aterstaller nagon cykel. Inget stambyte namns i underlaget, sa "
                              "stamaret star som okant"),
 "sanktpaulsgatan18": dict(stam=1930, fasad=2025, planerat={"fasad": 2027},
                           anm="inget stambyte i vare sig utfort underhall eller plan, och huset ar fran 1930"),
 "kvarnholmsvagen126": dict(stam=2025, fasad=2025, fonster=2025, tak=2025,
                            anm="nyproduktion inom garantitiden"),
 "hornsbergsstrand21": dict(stam=2012, fasad=2012, fonster=2012, tak=2012, fonderat=True,
                            anm="besiktningsmannens tioarslista om 10,6 Mkr ar fullt fonderad "
                                "redan vid forvarvet"),
 "sandelsgatan23a": dict(stam=2014, fasad=2010, fonster=2009, tak=2010,
                         anm="stambyte vatten och avlopp 2013-2014. Underhallsplanen stracker sig "
                             "bara till 2030"),
 "roslagsgatan32": dict(stam=1995, fasad=1986, fonster=1986, tak=2026,
                        anm="vindsomvandlingen pagar och omfattar takomlaggning, klar under 2026; "
                            "finansierad av vindsforsaljningen"),
 "nybodaringen89": dict(stam=1998, fasad=1998, fonster=1998, tak=1998,
                        anm="omradet uppfort 1998; underhallet av plattaket 2026 ar en malning "
                            "som finansieras med sparade medel och aterstaller ingen cykel"),
 "kungsgatan86": dict(stam=1995,
                      anm="genomgripande renovering 1994-95 med stambyte, kok, bad, el och "
                          "ventilation. Underhallsplanen ar inte publicerad"),
 "bravallagatan9b": dict(stam=1996, fonster=2017, tak=2020),
 "skanegatan95": dict(stam=2008, fonster=None, tak=None, fasad=None,
                      planerat={"tak": 2030},
                      anm="komplett stambyte med badrumsrenovering 2007-2008 enligt "
                          "arsredovisningen 2025. Fasad, fonster och tak ar inte daterade i "
                          "historiken - bara takplatens malning 2030, som ar malning och inte "
                          "omlaggning, och innergardens bjalklag 2028, som inte ar nagon av "
                          "de fyra posterna"),
 "amarantergrand1": dict(fasad=2021, fonster=2021, planerat={"stam": 2027},
                         kostnad_kr=6_500_000,
                         anm="stammarna byttes successivt 1991-1998, resten 2015 och 2025. "
                             "10-12 stammar aterstar till en beraknad investering om 6-7 Mkr i "
                             "en takt om cirka tre per ar"),
 "norrastationsgatan62b": dict(stam=2022, fasad=2022, fonster=2022, tak=2022,
                               anm="huset fardigstallt 2022. Foreningen har ingen aktuell "
                                   "underhallsplan - det star uttryckligen i arsredovisningen"),
 "hagagatan14": dict(stam=1991, fasad=1991, fonster=1991, tak=1991,
                     anm="el- och VA-stammar samt ventilation byttes 1990-91 i samband med att "
                         "fasader, trapphus, fonster och tak renoverades"),
 "vastmannagatan22": dict(stam=1998, fasad=2011, fonster=2024, tak=2010,
                          anm="rorstambyte 1997-98. Vid spolningen med filmning 2014 bedomdes "
                              "stammarna ha 10-15 ar kvar, alltsa 2024-2029"),
}


# ------------------------------------------------------------ foreningsrisk
# Det foreningsavdraget i priset inte bar. Priset ar ett vantevarde: en
# lanetyngd forening ger ett lagre rimligt pris, och till det priset ar
# bostaden inte en samre affar i genomsnitt. Det ni bar och priset inte bar ar
# spridningen runt vantevardet -- att lanen far ny ranta nasta ar, att avgiften
# redan ar aviserad uppat, att det egna kapitalet ar tunt -- och den vags i
# rangordningen och inte i priset. Se forening.betyg().
#
# Tabellen ar avlast for hand av samma skal som UNDERHALL: en hojning som redan
# ligger i annonsens avgift ar en helt annan sak an en som annu inte gor det,
# och bara den som laser handlingen ser skillnaden.
#
# Soliditeten stod har en dag och togs bort. Den ar i huvudsak ett matt pa nar
# foreningen bildades: Mjolnarvagen 26 har 89 % for att medlemmarna betalade
# marknadsmassiga insatser 2012, Hagagatan 14 har 8 % for att huset kostade vad
# det kostade 1909 -- och det forsta ar inte styrka och det andra inte svaghet.
# I betyget gjorde den en forening med sju medlemmar, 227 tkr i kassan och
# urvalets hogsta skuld bland markagarna till Stark.
#
#   rk         rantekansligheten: den avgiftshojning i procent som en
#               procentenhet hogre snittranta kraver.
#   andel_12m   andelen av lanen som redovisas som kortfristig, alltsa far ny
#               ranta inom tolv manader fran bokslutsdagen. Laget pa
#               bokslutsdagen och inte i dag; det ar lanestrukturen som mats.
#               None dar bokslutet inte gar att lasa pa den punkten.
#   netto_kvot  nettoskuld genom bruttoskuld, bara dar forening-faltet raknar
#               netto: en kassa lika stor som lanen tjanar pa samma
#               rantehojning som lanen kostar.
#   hojning     aviserad eller planlagd avgiftshojning i procent som INTE ingar
#               i annonsens avgift. En hojning som redan tratt i kraft ligger i
#               avgiften och darmed i avgiftsfaktorn, och raknas inte har.
#   lan_ej_placerade
#               True nar foreningens lan annu inte ar placerade -- en
#               nybildad forening fore fardigstallandet, dar avgiften vilar pa
#               en antagen ranta. Hela skulden far da sin ranta vid
#               placeringen, och andel_12m raknas som ett. Underforstatt for
#               kalla="kostnadskalkyl"; en ekonomisk plan maste saga det
#               uttryckligen, eftersom planen kan vara upprattad pa bada sidor
#               om placeringen. Att placeringen inte ar redovisad ar inte
#               samma sak: da ar andel_12m None, som for ett olast bokslut.
#               rk tas ur kalkylens kanslighetsanalys: hojningen av
#               arsavgiften per kvm vid en procentenhet hogre ranta, ar 1.
FORENINGSRISK = {
 "alkemisten1904": dict(rk=16.0, hojning=None,
                       anm="rk ur kostnadskalkylens kanslighetsanalys: 930 -> 1 079 kr/kvm ar 1 "
                           "vid en procentenhet hogre ranta. Lanen ar inte placerade (kalla="
                           "kostnadskalkyl), sa andelen som far ny ranta ar ett. Prognosens "
                           "hojning om 2 % om aret ar kalkylens inflationsantagande och ingen "
                           "aviserad hojning"),
 "havsfruvagen4": dict(rk=2.28, andel_12m=1.0,
                      anm="ur bokslutet 2023: alla tre lanen villkorsandrades under 2024, dagens "
                          "bindning ar inte last. Avgiften har sedan stigit fran 549 till omkring "
                          "698 kr/kvm och ligger i annonsens avgift"),
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "torsgatan25": dict(rk=0, anm="skuldfri; hojningen 10 % i juni 2025 ligger i avgiften, ingen "
                                "planerad enligt styrelsen"),
 "nordenflychtsvagen62": dict(rk=24, andel_12m=61.72 / 120.47,
                              anm="hojningarna 10 % 2025 och 9,5 % 2026 ligger i avgiften"),
 "kvarnholmsvagen104a": dict(rk=13.7, andel_12m=None,
                             anm="rk ur den ekonomiska planens kanslighetsanalys; lanen ar planerade "
                                 "pa 2, 3 och 4 ar men den slutliga placeringen ar inte redovisad, "
                                 "sa andelen som far ny ranta inom tolv manader ar okand"),
 "tegelviksgatan14": dict(rk=15.97, andel_12m=None, anm="lanenoten ar inte last"),
 "sanktgoransgatan78": dict(rk=7.21, andel_12m=1.0, anm="samtliga lan kortfristiga"),
 "ninaeinhornsgata1": dict(rk=18.85, andel_12m=0.75,
                           anm="tre av fyra lan rorliga; ingen hojning bedoms behovas"),
 "fleminggatan45": dict(rk=7, andel_12m=1.0, anm="ett lan, villkorsandrat 2026-01-20"),
 "folkskolegatan20": dict(rk=7, andel_12m=5.5 / 17.0,
                          anm="hojningen 3 % 2026 ligger i avgiften"),
 "ingemarsgatan5": dict(rk=10, andel_12m=1.0, anm="inga avgiftsandringar planerade"),
 "tralgrand1": dict(rk=1, andel_12m=None, anm="i praktiken skuldfri"),
 "hornsgatan178": dict(rk=14.2, andel_12m=1.0,
                       anm="rk raknad av oss: 1 % av 7,67 Mkr mot arsavgifterna 541 tkr"),
 "ekhagsvagen12b": dict(rk=9.52, andel_12m=1.0),
 "karlbergsvagen33b": dict(rk=6.09, andel_12m=1.0,
                           anm="hojningen 10 % i september 2025 ligger i avgiften"),
 # -- tillkomna med listlasningen 8 oktober 2026
 "sigtunagatan5": dict(rk=3.61, andel_12m=2.06 / 3.66,
                       anm="2,06 Mkr villkorsandras 2026-07-15; hojningen 10 % 2025 ligger i "
                           "annonsens avgift, ingen planerad"),
 "ludvigsbergsgatan33": dict(rk=0, hojning=12,
                             anm="skuldfri. Avgalden stiger 0,43 Mkr fran 2026 till 2028, omkring "
                                 "12 % av arsavgifterna, utan beslutad tackning"),
 "katarinabangata37": dict(rk=6, andel_12m=0.0,
                           anm="hela skulden bunden till 2027-02-15; ingen hojning aviserad"),
 "tomtebogatan13b": dict(rk=8.14, andel_12m=1.0,
                         anm="bada lanen villkorsandras 2026; hojningarna 5 % 2025 och 2026 "
                             "ligger i avgiften, nasta beslut i november"),
 "bergsgatan26": dict(rk=24.44, andel_12m=15.0 / 22.5,
                      anm="15 Mkr villkorsandras under 2026; ingen hojning planerad men "
                          "styrelsen utesluter den inte"),
 "sandhamnsgatan42b": dict(rk=5.81, andel_12m=42.35 / 52.45,
                           anm="avgiften sankt tre ganger 2025-26"),
 "bjurholmsplan17": dict(rk=4.77, andel_12m=5.4375 / 6.4275,
                         anm="hojningen 5 % i juni 2025 ligger i avgiften"),
 "volundsgatan3": dict(rk=4.47, andel_12m=1.0,
                       anm="3,30 Mkr pa 0,92 % fick ny ranta 2026-02-18; avgiften sankt 14 % "
                           "oktober 2025"),
 "smedsbacksgatan32": dict(rk=5.51, andel_12m=1.0,
                           anm="hela skulden villkorsandrades feb-mars 2026; ingen hojning "
                               "beslutad"),
 "siloplatsen2": dict(rk=18.62, andel_12m=89.7 / 135.05,
                      anm="snittranta 1,31 %; hojningarna 5 % och 10 % 2026 ligger i avgiften, "
                          "arliga hojningar planeras men utan procentsats"),
 "ormbergsvagen20": dict(rk=25, andel_12m=1.0,
                         anm="127 Mkr villkorsandras under 2026; ingen hojning aktuell for 2026 "
                             "enligt styrelsen"),
 "pontonjargatan33": dict(rk=7.16, andel_12m=1.0,
                          anm="hojningarna 15 % och 40 % ligger i annonsens avgift"),
 "gronviksvagen191": dict(rk=12.1, andel_12m=None,
                          anm="bokslut 2020: 3,30 Mkr mot 273 tkr i medlemsavgifter; "
                              "bindningstiderna framgar inte"),
 "marviksvagen5": dict(rk=9.36, andel_12m=34.375 / 81.75,
                       anm="bokslut 2024; 26 Mkr pa 0,80 % villkorsandrades 2026-04-30"),
 # -- tillkomna 2026-10-02
 "storskarsgatan6": dict(rk=7.47, andel_12m=5.6955 / 12.37025,
                         anm="5,70 Mkr villkorsandras under 2026. Hojningarna 10 % 2025 och "
                             "10 % 2026 ligger i annonsens avgift"),
 "valhallavagen38": dict(rk=6.58, andel_12m=5.393 / 6.493,
                         anm="3,71 Mkr 2026-09-28 och 1,69 Mkr 2026-03-28. Ingen hojning "
                             "beslutad; styrelsen skriver att avgiftsuttaget ska utredas och "
                             "att nya lan behovs, men inget belopp"),
 "sankteriksplan15": dict(rk=10.6, andel_12m=1.0,
                          anm="bada lanen, 14,5 Mkr, forfoll 2026-02-05 och 2026-05-06. "
                              "Styrelsen har inte for avsikt att hoja avgiften"),
 "birkagatan28a": dict(rk=0.78, andel_12m=1.0, hojning=10,
                       anm="lanet om 0,75 Mkr forfoll 2026-03-28 och ska amorteras bort. "
                           "Hojningen 10 % fran arsskiftet 2026/27 ar planerad av styrelsen "
                           "enligt maklaren och ligger inte i annonsens avgift"),
 # -- tillkomna 2026-10-01
 "torsgatan63": dict(rk=5.9, andel_12m=4.957 / 5.782,
                     anm="4,96 Mkr villkorsandras i november-december 2026. Hojningen 9 % "
                         "2026 ligger i annonsens avgift"),
 "mjolnarvagen4b": dict(rk=17.06, andel_12m=141.7 / 239.55,
                        anm="49,1 Mkr pa 0,85 % villkorsandrades 2026-06-30. Ingen "
                            "avgiftshojning beslutad"),
 # -- tillkomna 2026-09-29
 "hagaesplanaden73": dict(rk=19.11, andel_12m=63.537 / 135.480,
                          anm="63,1 Mkr pa 2,35-2,37 % med villkorsandring 2026-06-28. "
                              "Folkhems rantegaranti om 3,25 % loper till juni 2027. Hojningen "
                              "6 % 2025 ligger i annonsens avgift"),
 "kampementsgatan14": dict(rk=2.8, andel_12m=10.0 / 29.775,
                           anm="10 Mkr forlangdes i mars 2026 till 2,50 %. Hojningen 2 % 2026 "
                               "ligger i annonsens avgift. Avgalden stiger till 4,6 Mkr 2027, "
                               "men ingen hojning ar aviserad for den"),
 "banergatan55": dict(rk=8.22, andel_12m=2.9 / 11.7,
                      anm="sju lan med villkorsandring 2026-2029. Ingen hojning redovisad "
                          "for 2026"),
 "rorgangargatan11": dict(rk=6.55, andel_12m=22.792 / 58.986,
                          anm="22,8 Mkr pa 0,90-1,03 % fick ny ranta 2026-03-30. Hojningen 6 % "
                              "2026 ligger i annonsens avgift; avgalden stiger till 3,1 Mkr "
                              "2031 utan aviserad hojning"),
 "torsplan8": dict(rk=13, andel_12m=1.0,
                   anm="hela skulden villkorsandrades februari-september 2026. Inga "
                       "planerade avgiftsandringar enligt styrelsen i mars 2026"),
 # -- tillkomna 2026-09-28
 "riddargatan28b": dict(rk=12.5, andel_12m=10.0 / 16.001,
                        anm="10,0 Mkr (1,26 %) med ranteandring 2026-03-31; 6,0 Mkr till "
                            "2027-04-30. Ingen avgiftshojning redovisad"),
 "tjarhovsgatan12": dict(rk=46, andel_12m=0.5,
                         anm="rakenskapsaret slutar 2025-04-30; 1,1 av 2,2 Mkr konverterades "
                             "pa bokslutsdagen. Rantekansligheten ar en procentsats av en "
                             "arsavgift om 56 kr/kvm -- i kronor knappt 200 kr/man for bostaden"),
 "tomtebogatan46": dict(rk=7, andel_12m=1.0,
                        anm="bokslut 2024: hela skulden redovisad som kortfristig. Avgiften "
                            "sanktes 5 % fran april 2025"),
 "folkungagatan81": dict(rk=11, andel_12m=1.0,
                         anm="alla tre lanen villkorsandrades januari-mars 2026. Hojningen om "
                             "2 % 2026 ligger i annonsens avgift"),
 "renstiernasgata28": dict(rk=19.70, andel_12m=56.388 / 85.938,
                           anm="56,4 Mkr med villkorsandring under 2026. Ingen "
                               "avgiftshojning beslutad"),
 "karlsviksgatan10": dict(rk=0, anm="skuldfri"),
 "rorstrandsgatan22a": dict(rk=8.29, andel_12m=6.065 / 8.465,
                            anm="lanen ar knutna till Stibor med tremanaders ranteforfall"),
 "surbrunnsgatan4": dict(rk=4.2, andel_12m=1.0,
                         anm="hela skulden villkorsandras under 2026, och ett nytt lan om "
                             "cirka 6,8 Mkr tas for stambytet. Hojningarna 7 % 2025 och 12 % "
                             "2026 ligger i annonsens avgift; fler kan enligt bokslutet inte "
                             "uteslutas men ar inte beslutade"),
 "folkungagatan102": dict(rk=12.31, andel_12m=1.0,
                          anm="hela skulden med rorlig ranta eller villkorsandring under 2026"),
 "hokensgata8": dict(rk=7.16, andel_12m=7.26875 / 17.024,
                     anm="7,27 Mkr med villkorsandring under 2026, resten 2027-2029"),
 "surbrunnsgatan16": dict(rk=10.16, andel_12m=1.0,
                          anm="bada lanen villkorsandrades juni-juli 2026"),
 "sjobjornsvagen12": dict(rk=9.32, andel_12m=64.0 / 104.5,
                          anm="64,0 Mkr redovisas som kortfristiga"),
 "hogbergsgatan67": dict(rk=44, andel_12m=1.0,
                         anm="alla tre lanen med ranteandring januari-mars 2026. "
                             "Rantekansligheten ar 44 % mot arsavgifterna men 5 % mot "
                             "omsattningen -- skolans hyra bar foreningen. Avgiften raknas upp "
                             "med KPI, vilket inte ar en beslutad hojning i procent"),
 "assessorsgatan14": dict(rk=0,
                          anm="skuldfri vid bokslutet; ett mindre lan for reliningen 2026. "
                              "Hojningen om 20 % 2025 ligger i annonsens avgift; fler ar "
                              "aviserade men inte fastställda"),
 "angskarsgatan6": dict(rk=7.24, andel_12m=5.028 / 16.219,
                        anm="hojningen om 15 % 2025 ligger i annonsens avgift"),
 # -- tillkomna 2026-09-25
 "lillavasterbron10": dict(rk=9.85, andel_12m=11.5 / 48.4,
                           anm="11,5 Mkr (2,68 %) villkorsandrades 2026-02-25; ovriga tre lan "
                               "2027-2028. Ingen avgiftshojning planerad"),
 "skoldgatan5": dict(rk=6, andel_12m=1.0, hojning=2,
                     anm="bokslut 2024: alla tre lanen villkorsandrades under 2025. Hojningen "
                         "om 6 % till 2026 ligger i annonsens avgift; darefter 2 % om aret "
                         "enligt styrelsens beslut"),
 "badstrandsvagen26": dict(rk=0,
                           anm="skuldfri vid bokslutet; ett mindre lan planeras till slutet "
                               "av forsta kvartalet 2026. Hojningen om 3 % 2026 ligger i "
                               "annonsens avgift"),
 # -- tillkommen 2026-09-24, senare samma dag
 "argangsgatan1": dict(rk=9.63, andel_12m=33.988 / 137.2,
                       anm="33,988 Mkr (4,08 %) villkorsandrades 2026-03-30, inom tolv "
                           "manader fran bokslutet; ovriga tre lan 2027-2029. Avgifterna "
                           "oforandrade for 2026"),
 # -- tillkomna 2026-09-24
 "fabrikorvagen20": dict(rk=7.8, andel_12m=14.6 / 37.2,
                         anm="2,0 Mkr (2026-03-02), 6,3 Mkr (2026-03-28) och 6,3 Mkr "
                             "(2026-09-25) har villkorsandring inom tolv manader fran "
                             "bokslutet; ingen hojning planerad for 2026"),
 "ekedalsgatan10": dict(rk=None, andel_12m=None,
                        anm="nyproduktion; varken kostnadskalkyl eller ekonomisk plan publicerad"),
 # -- tillkommen 2026-09-23, senare samma dag
 "pipersgatan16": dict(rk=3.66, andel_12m=70000 / 225214300,
                       anm="kortfristig del 70 tkr, bara nasta ars amortering; forsta "
                           "villkorsandring 2027-09-30. Hojningen 2026 om 7 % ingar i "
                           "annonsens avgift och nagon ytterligare ar inte beslutad"),
 # -- tillkommen 2026-09-23
 "formansvagen21": dict(rk=10, andel_12m=16 / 55.5,
                        anm="16 Mkr med konverteringsdag 2026-09-30; ingen hojning "
                            "beslutad for 2026"),
 # -- tillkomna 2026-09-22
 "upplandsgatan62": dict(rk=11.17, andel_12m=0.48,
                         anm="inga avgiftshojningar planerade 2026 enligt arsredovisningen"),
 "valhallavagen67": dict(rk=9, andel_12m=4.329 / 8.329,
                        anm="2,63 Mkr pa 4,45 % forfoll i maj 2026 och omforhandlas; 1,7 Mkr "
                            "i februari 2026. Ingen avgiftshojning redovisad"),
 "tulegatan32a": dict(rk=7.6, andel_12m=1.0,
                      anm="bokslut 2023; rantekansligheten beraknad av oss"),
 "sandhamnsgatan75c": dict(rk=22, andel_12m=0.67,
                           anm="hojningen om cirka 10 % fran 2026-08-01 ligger i annonsens avgift"),
 "fleminggatan105": dict(rk=9.4, andel_12m=0.59, hojning=28,
                         anm="bokslut 2024. Maklaren anger cirka 5 % hojning per ar i fem ar for "
                             "den omforhandlade tomrattsavgalden"),
 # -- tillkomna 2026-09-20
 "norrastationsgatan62b": dict(rk=19.5, andel_12m=0.64),
 "hagagatan14": dict(rk=6.1, andel_12m=1.0),
 "vastmannagatan22": dict(rk=6.6, andel_12m=1.0, hojning=10,
                          anm="styrelsen aviserar minst 10 % hojning under 2026"),
 # -- tillkomna 2026-09-19
 "roslagsgatan32": dict(rk=14.6, andel_12m=0.56),
 "nybodaringen89": dict(rk=7.95, andel_12m=0.55),
 "bravallagatan9b": dict(rk=2.99, andel_12m=0.42),
 "amarantergrand1": dict(rk=9, andel_12m=0.40,
                         anm="bada hojningarna om 15 % har tratt i kraft"),
 "kungsgatan86": dict(rk=0, anm="skuldfri; bokslut 2023"),
 "skanegatan95": dict(rk=5.31, andel_12m=0.74),
 "sanktpaulsgatan18": dict(rk=2.59, andel_12m=0.38,
                           anm="hojningen om 6 % fran 2026-05-01 ligger i annonsens avgift"),
 "sandelsgatan23a": dict(rk=6.13, andel_12m=0.26),
 "kvarnholmsvagen126": dict(rk=17, andel_12m=0.25, hojning=20,
                            anm="rk ur planens kanslighetsanalys; bokslutet 2025 visar fyra lan om "
                                "26,3 Mkr med villkorsandring ett per ar 2026-2029. Planen lagger "
                                "in cirka 20 % hojning till ar fem"),
 "hornsbergsstrand21": dict(rk=9.4, andel_12m=None,
                            anm="ekonomisk plan och inget bokslut; bindningstiderna ar okanda"),
 # -- de ursprungliga
 "roslagsgatan37": dict(rk=6, andel_12m=1.0),
 "disponentgatan6": dict(rk=6.1, andel_12m=1.0, netto_kvot=3794 / 4710),
 "fleminggatan70": dict(rk=4.66, andel_12m=1.0),
 "heleneborgsgatan38": dict(rk=0, anm="skuldfri"),
 "gotgatan69": dict(rk=5.27, andel_12m=1.0, anm="hela lanestocken rorlig pa ett ar"),
 "bellmansgatan15": dict(rk=2.59, andel_12m=0.38,
                         anm="samma forening som Sankt Paulsgatan 18"),
 "eknasvagen8b": dict(rk=5.68, andel_12m=1.0),
 "kvarngatan22": dict(rk=3.1, andel_12m=1.0, anm="bokslut 2024"),
 "pipersvag165": dict(rk=9.74, andel_12m=9.48 / 14.48,
                     anm="rakenskapsar 2024/25. 4,74 Mkr villkorsandrades i oktober 2025 och "
                         "4,74 Mkr i april 2026. Ingen avgiftshojning aviserad"),
 "teknologgatan7c": dict(rk=3.28, andel_12m=1.0,
                         anm="hojningen om 12 % fran 2026-04-01 ligger i annonsens avgift"),
 "ekhagsvagen12": dict(rk=9.52, andel_12m=1.0),
 "artillerigatan85": dict(rk=3.72, andel_12m=0.39),
 "valhallavagen172": dict(rk=2.54, andel_12m=1.0,
                          anm="hojningen om 8 % fran 2026-07-01 ligger i annonsens avgift"),
 "lindvallsgatan2": dict(rk=5.8, andel_12m=1.0, anm="bokslut 2024"),
 "karlbergsvagen78": dict(rk=3.0, andel_12m=0.60),
 "alstromergatan35": dict(rk=15.51, andel_12m=0.43,
                          anm="hojningarna om 15 och 12 % har tratt i kraft"),
 "bellmansgatan19": dict(rk=5, andel_12m=0.62),
 "tulegatan25": dict(rk=8.5, andel_12m=1.0),
 "atlasgatan20": dict(rk=4.0, andel_12m=0.20, hojning=8,
                      anm="en tredje hojning om 8 % ar aviserad till 2027"),
 "mjolnarvagen26": dict(rk=11.1, andel_12m=None,
                        anm="hela skulden ar en checkrakningskredit redovisad som langfristig; "
                            "rantevillkoret gar inte att lasa ur det inskannade bokslutet"),
 "ostgotagatan19": dict(rk=8.03, andel_12m=0.70),
 "danderydsgatan28b": dict(rk=13.29, andel_12m=0.68),
 "dobelnsgatan87": dict(rk=2.56, andel_12m=1.0),
 "riddargatan54": dict(rk=8.32, andel_12m=1.0),
 "narkesgatan2": dict(anm="ingen forening redovisad"),
 "katarinabangata33": dict(rk=0, anm="skuldfri"),
 # -- utgangna, avlasta ur sina bokslut som de ovriga
 "folkungagatan118": dict(rk=2.95, andel_12m=1.0),
 "atlasgatan11": dict(rk=2.48, andel_12m=1.0),
 "johannesplan1": dict(rk=7.72, andel_12m=0.53),
 "bastugatan55": dict(rk=5.80, andel_12m=0.24),
 "nybrogatan73a": dict(rk=0, anm="skuldfri"),
 "hantverkargatan81": dict(rk=4, andel_12m=1.0),
 "torstenssonsgatan8": dict(rk=16.2, andel_12m=0.67, netto_kvot=0.45 / 26.37,
                            anm="kassan motsvarar nastan hela lanestocken"),
 "frejgatan37": dict(rk=0, anm="skuldfri enligt styrelsens svar; bokslutet ar inte publikt"),
 "robertalmstromsgatan10": dict(anm="arsredovisningen anger bara bostadens indirekta nettoskuld"),
}



# ------------------------------------------------------------ uterum och eldstad
# Tva av rangordningens kriterier sedan 2026-09-23 (Task.md, *Sa lases
# kriterierna*), avlasta for hand ur annonsens text, bilder och planritning.
#
# De ligger har och inte som falt i varje post av samma skal som UNDERHALL: det
# ar tabeller over objekt som ska ga att lasa i ett svep, och rank_check maste
# kunna kontrollera dem mot Boolis utrustningslista utan att bygga.
#
# Boolis lista ar inte kallan, och det ar hela poangen med att tabellen ar
# handskriven. Booli sager `balcony` om en fransk balkong och `fireplace` om en
# etanolkamin, och ingenting om en oppen spis som bara syns pa bilderna. Dar
# handavlasningen gar emot Booli star skalet i sista faltet; saknas det varnar
# rank_check.utrustning_motsagelser(), sa att ett avsteg alltid ar ett beslut
# och aldrig ett forbiseende.
#
# UTERUM: slug -> (grad, kvm eller None, anmarkning, skal mot Booli eller None).
# Grad ar Stor terrass / Stor balkong / Balkong / Ingen. Liten fanns fram till
# 2026-09-24 men bars av ingen bostad, och ett tomt steg gjorde hoppet fran ingen
# balkong till en balkong dubbelt sa stort i poangen (rank_check). En egen uteplats
# pa marken ar en terrass. En terrass raknas som stor om inte annonsen visar att
# den ar liten; tva balkonger bedoms tillsammans. En fransk balkong ar inget
# uterum, och inte heller en gemensam, bokningsbar takterrass.
UTERUM = {
 "alkemisten1904": ("Stor terrass", 59, "terrass om cirka 59 kvm i sydväst, delvis under en "
                    "inglasad pergola", None),
 "havsfruvagen4": ("Balkong", None, "balkong från vardagsrummet med en glimt av Mälaren", None),
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "torsgatan25": ("Stor balkong", 26.5, "tre balkonger om 16, 6,5 och 4 kvm", None),
 "nordenflychtsvagen62": ("Stor balkong", None, "rymlig balkong mot husets baksida", None),
 "kvarnholmsvagen104a": ("Stor terrass", 10, "terrass om cirka 10 kvm med utsikt över inloppet", None),
 "tegelviksgatan14": ("Stor balkong", None, "stor balkong i söderläge mot innergården", None),
 "sanktgoransgatan78": ("Ingen", None, "ett tidigare bygglov för balkong från köket", None),
 "ninaeinhornsgata1": ("Stor balkong", None, "två balkonger", None),
 "fleminggatan45": ("Balkong", None, "balkong från sällskapsdelen", None),
 "folkskolegatan20": ("Stor terrass", None, "stor terrass i söderläge med fri utsikt", None),
 "ingemarsgatan5": ("Ingen", None, "", None),
 "tralgrand1": ("Stor balkong", None, "två stora balkonger mot vatten och takåsar", None),
 "hornsgatan178": ("Balkong", None, "balkong i nordväst mot innergården", None),
 "ekhagsvagen12b": ("Balkong", None, "balkong med sjöutsikt, plats för matgrupp för fyra", None),
 "karlbergsvagen33b": ("Balkong", None, "balkong mot innergården", None),
 # -- tillkomna med listlasningen 8 oktober 2026
 "sigtunagatan5": ("Balkong", 5, "terrass om cirka 5 kvm i sydväst", None),
 "ludvigsbergsgatan33": ("Balkong", None, "balkong i söderläge mot gården, något större än standard", "Booli saknar balkong i utrustningslistan, men annonsen beskriver och visar den"),
 "katarinabangata37": ("Balkong", None, "balkong mot innergården med kvällssol", None),
 "tomtebogatan13b": ("Balkong", None, "balkong i söderläge mot innergården", None),
 "bergsgatan26": ("Balkong", None, "balkong mot grönska och innergård", None),
 "sandhamnsgatan42b": ("Stor balkong", None, "stor balkong i sydväst högst upp, utan balkong ovanför", None),
 "bjurholmsplan17": ("Ingen", None, "ingen balkong i annonsen", None),
 "volundsgatan3": ("Balkong", None, "balkong från sovrummet", None),
 "smedsbacksgatan32": ("Stor terrass", 15, "terrass om cirka 15 kvm högst upp och en balkong i österläge", None),
 "siloplatsen2": ("Stor balkong", None, "två balkonger, mot Saltsjön och i väster", None),
 "ormbergsvagen20": ("Stor terrass", None, "stor terrass mot Mälaren", None),
 "pontonjargatan33": ("Balkong", None, "balkong i söderläge mot Riddarfjärden", None),
 "gronviksvagen191": ("Stor balkong", None, "rymlig balkong i sydväst mot Mälaren", None),
 "marviksvagen5": ("Stor balkong", None, "två stora inglasade balkonger", None),
 "storskarsgatan6": ("Stor balkong", None, "balkong som löper runt husets sydöstra hörn, i två väderstreck", None),
 "valhallavagen38": ("Stor balkong", None, "två balkonger, en rymlig mot gården med markis och en mot gatan, bedömda tillsammans", None),
 "sankteriksplan15": ("Balkong", None, "söderbalkong från matplatsen över takåsarna", None),
 "birkagatan28a": ("Balkong", None, "balkong mot gården", None),
 "torsgatan63": ("Balkong", None, "två små balkonger, mot gatan och mot gården", None),
 "mjolnarvagen4b": ("Stor terrass", 40, "takterrass om cirka 40 kvm i väster och en inglasad balkong i öster", None),
 "hagaesplanaden73": ("Balkong", None, "balkong från vardagsrummet mot Norra Stationsparken", None),
 "kampementsgatan14": ("Balkong", None, "inglasad balkong i sydväst från köket", None),
 "banergatan55": ("Balkong", None, "balkong från vardagsrummet i trädkronorna", None),
 "rorgangargatan11": ("Stor balkong", 15, "västerbalkong om cirka 15 kvm med markis och en österbalkong från köket, bedömda tillsammans", None),
 "torsplan8": ("Stor balkong", None, "två balkonger, från vardagsrummet och från sovrummet, bedömda tillsammans", None),
 "riddargatan28b": ("Stor terrass", None, "egen uteplats på gården, upplåten med nyttjanderätt", None),
 "tjarhovsgatan12": ("Stor balkong", None, "takterrass om cirka 7 kvm i sydost och balkong i norr, bedömda tillsammans", None),
 "tomtebogatan46": ("Balkong", None, "balkong från sovrummet över takåsarna", None),
 "folkungagatan81": ("Stor balkong", None, "en ovanligt stor balkong mot gården enligt annonsen", None),
 "renstiernasgata28": ("Ingen", None, "föreningens takterrass är gemensam och räknas inte", None),
 "karlsviksgatan10": ("Balkong", None, "hörnbalkong i söderläge mot gården", None),
 "rorstrandsgatan22a": ("Balkong", None, "söderbalkong mot gården", None),
 "surbrunnsgatan4": ("Balkong", None, "kungsbalkong mot gatan i söderläge", None),
 "folkungagatan102": ("Balkong", None, "söderbalkong från köket mot gården", None),
 "hokensgata8": ("Balkong", None, "söderbalkong från köket mot gården", None),
 "surbrunnsgatan16": ("Balkong", None, "en terrass om några kvadratmeter enligt ritningen – liten, och bedömd som en balkong", None),
 "sjobjornsvagen12": ("Balkong", None, "balkong från vardagsrummet mot Mälaren", None),
 "hogbergsgatan67": ("Balkong", None, "söderbalkong från matplatsen; föreningens takterrass är gemensam och räknas inte", None),
 "assessorsgatan14": ("Balkong", None, "västerbalkong från vardagsrummet", None),
 "angskarsgatan6": ("Balkong", None, "balkong från vardagsrummet", None),
 "lillavasterbron10": ("Stor balkong", None, "stor balkong i högt västläge från köket, mot innergården", None),
 "skoldgatan5": ("Balkong", None, "inglasad söderbalkong från vardagsrummet, mot gården", None),
 "badstrandsvagen26": ("Ingen", None, "trappans vädringsbalkonger är gemensamma", None),
 "argangsgatan1": ("Stor balkong", None, "inglasad balkong i hela lägenhetens bredd, med infravärme", None),
 "fabrikorvagen20": ("Stor balkong", None, "stor balkong från matplatsen, mot vattnet", None),
 "ekedalsgatan10": ("Balkong", 6, "indragen hörnbalkong om 6 kvm; takterrassen är gemensam och räknas inte",
                    "Booli listar ingen balkong, men bofaktabladet och planritningen redovisar en"),
 "roslagsgatan37": ("Stor terrass", None, "stor terrass i sydväst", None),
 "formansvagen21": ("Stor balkong", None, "lång söderbalkong; den franska i köket räknas inte", None),
 "disponentgatan6": ("Balkong", None, "balkong mot Mälaren", None),
 "heleneborgsgatan38": ("Balkong", None, "balkong mot Långholmen i nordväst", None),
 "skanegatan95": ("Balkong", None, "söderbalkong med infravärme och markis", None),
 "folkungagatan118": ("Balkong", None, "egen balkong; föreningens takterrass är gemensam och räknas inte", None),
 "gotgatan69": ("Stor terrass", None, "stor privat terrass utan insyn", None),
 "bellmansgatan15": ("Stor balkong", None, "två balkonger åt skilda håll", None),
 "sanktpaulsgatan18": ("Ingen", None, "ingen balkong i annonsen eller på planritningen", None),
 "upplandsgatan62": ("Stor balkong", None, "två balkonger, den ena stor mot gården", None),
 "robertalmstromsgatan10": ("Stor terrass", None, "sydvästterrass med elmarkis", None),
 "eknasvagen8b": ("Stor balkong", None, "stor balkong med sjöutsikt", None),
 "sandelsgatan23a": ("Ingen", None, "bara fransk balkong i burspråket", None),
 "kvarngatan22": ("Stor terrass", None, "takterrass och två balkonger", None),
 "mjolnarvagen26": ("Stor terrass", None, "söderterrass", None),
 "pipersgatan16": ("Stor terrass", 25, "västerterrass om cirka 25 kvm och östbalkong", None),
 "johannesplan1": ("Balkong", None, "söderbalkong", None),
 "valhallavagen67": ("Balkong", None, "sydvästbalkong längs vardagsrummet", None),
 "bastugatan55": ("Stor terrass", None, "egen takterrass", None),
 "pipersvag165": ("Balkong", None, "balkong mot trädgården", None),
 "teknologgatan7c": ("Stor balkong", None, "balkong och en terrass om cirka 7 kvm", None),
 "kvarnholmsvagen126": ("Stor balkong", None, "stor balkong i söderläge", None),
 "ekhagsvagen12": ("Balkong", None, "balkong mot Lilla Värtan", None),
 "artillerigatan85": ("Stor balkong", None, "stor hörnbalkong", None),
 "valhallavagen172": ("Balkong", None, "insynsskyddad balkong", None),
 "bravallagatan9b": ("Balkong", None, "balkong, läge ej angivet", None),
 "fleminggatan70": ("Ingen", None, "annonsen nämner bara ett tidigare bygglov för terrass",
                    "Booli anger balkong, men annonsen redovisar ingen – bara ett bygglov som funnits"),
 "roslagsgatan32": ("Balkong", None, "balkong mot gården", None),
 "hantverkargatan81": ("Balkong", None, "söderbalkong mot gården", None),
 "lindvallsgatan2": ("Stor balkong", None, "stor balkong i norrläge", None),
 "atlasgatan11": ("Balkong", None, "söderbalkong mot gården", None),
 "alstromergatan35": ("Balkong", None, "balkong från köket", None),
 "bellmansgatan19": ("Stor balkong", None, "rymlig balkong mot gården", None),
 "tulegatan25": ("Stor terrass", None, "privat terrass i sydväst", None),
 "torstenssonsgatan8": ("Ingen", None, "bygglov för uteplats, men ingen uteplats",
                        "Booli anger uteplats; det som finns är ett bygglov för en"),
 "sandhamnsgatan75c": ("Stor terrass", None, "terrass mot Gärdet och en balkong", None),
 "amarantergrand1": ("Ingen", None, "ingen balkong, och stämmans beslut undantar översta våningen", None),
 "ostgotagatan19": ("Balkong", None, "balkong från köket", None),
 "tulegatan32a": ("Stor balkong", None, "rymlig balkong från köket", None),
 "karlbergsvagen78": ("Stor balkong", None, "stor söderbalkong mot gården", None),
 "norrastationsgatan62b": ("Balkong", None, "balkong mot innergården", None),
 "hagagatan14": ("Stor balkong", None, "stor möblerbar balkong mot gården", None),
 "danderydsgatan28b": ("Stor terrass", None, "egen uteplats mot gården", None),
 "vastmannagatan22": ("Stor terrass", None, "egen uteplats mot gården", None),
 "nybrogatan73a": ("Balkong", None, "balkong mot gården", None),
 "dobelnsgatan87": ("Stor terrass", None, "egen stenlagd uteplats i sydväst", None),
 "atlasgatan20": ("Ingen", None, "bara fransk balkong",
                  "Booli anger balkong om den franska balkongen"),
 "riddargatan54": ("Stor balkong", None, "stor sydvästbalkong", None),
 "kungsgatan86": ("Balkong", None, "balkong i väster", None),
 "fleminggatan105": ("Ingen", None, "bostaden saknar balkong", None),
 "narkesgatan2": ("Balkong", None, "bara Boolis uppgift", None),
 "frejgatan37": ("Balkong", 7, "balkong om cirka 7 kvm i sydväst", None),
 "katarinabangata33": ("Stor terrass", None, "privat takterrass", None),
 "hornsbergsstrand21": ("Ingen", None, "ingen balkong i annonsen", None),
 "nybodaringen89": ("Stor terrass", None, "stor terrass på övre planet", None),
}

# ELDSTAD: slug -> (grad, anmarkning, skal mot Booli eller None). Grad ar
# Fungerande / Mojlig / Ingen. Mojlig ar en eldstad som inte ar i bruk, en som
# enligt foreningen eller maklaren kan aterinstalleras eller byggas, och en
# befintlig skorsten att ansluta till. En eldstad som annonsen redovisar utan
# forbehall raknas som fungerande -- en maklare skriver ut det nar den inte ar
# det -- men att den far eldas avgors forst av sotarens intyg, och det star i
# checklistan. Sager annonsen ingenting ar svaret Ingen.
ELDSTAD = {
 "alkemisten1904": ("Ingen", "etanolkamin utan skorsten",
                    "Booli listar eldstad om en skorstensfri etanolkamin; amenities följer Booli"),
 "havsfruvagen4": ("Fungerande", "öppen spis i vardagsrummet",
                   "Boolis utrustningslista saknar eldstad, men annonsen beskriver en fungerande "
                   "öppen spis och bilderna visar den i bruk"),
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "torsgatan25": ("Ingen", "", None),
 "nordenflychtsvagen62": ("Ingen", "", None),
 "kvarnholmsvagen104a": ("Ingen", "", None),
 "tegelviksgatan14": ("Ingen", "", None),
 "sanktgoransgatan78": ("Möjlig", "fungerande rökgångar; plats för kakelugn", None),
 "ninaeinhornsgata1": ("Ingen", "", None),
 "fleminggatan45": ("Fungerande", "öppen spis i vardagsrummet", None),
 "folkskolegatan20": ("Fungerande", "braskamin i vardagsrummet", None),
 "ingemarsgatan5": ("Ingen", "", None),
 "tralgrand1": ("Ingen", "", None),
 "hornsgatan178": ("Ingen", "", None),
 "ekhagsvagen12b": ("Fungerande", "eldningsbar öppen spis i vardagsrummet", None),
 "karlbergsvagen33b": ("Möjlig", "en tidigare eldstad kan återställas",
                       "Booli anger eldstad, men annonsen beskriver bara möjligheten att återställa en"),
 # -- tillkomna med listlasningen 8 oktober 2026
 "sigtunagatan5": ("Fungerande", "eldstad byggd 2021", None),
 "ludvigsbergsgatan33": ("Ingen", "", None),
 "katarinabangata37": ("Ingen", "", "Booli anger eldstad, men annonsen nämner ingen"),
 "tomtebogatan13b": ("Fungerande", "kakelugn i vardagsrummet", None),
 "bergsgatan26": ("Fungerande", "kakelugn, besiktigad 2025", None),
 "sandhamnsgatan42b": ("Ingen", "", None),
 "bjurholmsplan17": ("Ingen", "", None),
 "volundsgatan3": ("Fungerande", "öppen spis i vardagsrummet", None),
 "smedsbacksgatan32": ("Fungerande", "eldstad i köket", None),
 "siloplatsen2": ("Ingen", "", None),
 "ormbergsvagen20": ("Ingen", "", None),
 "pontonjargatan33": ("Fungerande", "öppen spis i vardagsrummet", None),
 "gronviksvagen191": ("Ingen", "", None),
 "marviksvagen5": ("Ingen", "", None),
 "storskarsgatan6": ("Fungerande", "öppen spis i vardagsrummet", None),
 "valhallavagen38": ("Fungerande", "två kakelugnar, kontrollerade av säljaren 2026", "annonsen anger två fungerande kakelugnar; Booli listar ingen eldstad"),
 "sankteriksplan15": ("Fungerande", "öppen spis vid matplatsen, i bruk på bilderna", None),
 "birkagatan28a": ("Fungerande", "två kakelugnar", None),
 "torsgatan63": ("Fungerande", "kakelugn i vardagsrummet", "kakelugnen syns på bilderna och står på planritningen, och annonsen redovisar den utan förbehåll; Booli listar ingen eldstad"),
 "mjolnarvagen4b": ("Ingen", "", None),
 "hagaesplanaden73": ("Ingen", "", None),
 "kampementsgatan14": ("Ingen", "", None),
 "banergatan55": ("Ingen", "", None),
 "rorgangargatan11": ("Ingen", "", None),
 "torsplan8": ("Ingen", "", None),
 "riddargatan28b": ("Fungerande", "kakelugn i sällskapsrummet som eldas på bilderna; två kakelugnar i sovrummen är inte i bruk", None),
 "tjarhovsgatan12": ("Fungerande", "öppen spis i vardagsrummet med egen fläkt", None),
 "tomtebogatan46": ("Ingen", "", None),
 "folkungagatan81": ("Ingen", "", None),
 "renstiernasgata28": ("Ingen", "", None),
 "karlsviksgatan10": ("Fungerande", "två kakelugnar, i vardagsrummet och sovrummet; en eldas på bilderna", None),
 "rorstrandsgatan22a": ("Fungerande", "kakelugn i vardagsrummet i bruk; en kakelugn till i sovrummet", None),
 "surbrunnsgatan4": ("Fungerande", "öppen spis i sovrummet", None),
 "folkungagatan102": ("Fungerande", "två fungerande kakelugnar", None),
 "hokensgata8": ("Fungerande", "två kakelugnar som båda är i bruk", None),
 "surbrunnsgatan16": ("Fungerande", "öppen spis i vardagsrummet", None),
 "sjobjornsvagen12": ("Fungerande", "murad öppen spis i vardagsrummet", None),
 "hogbergsgatan67": ("Fungerande", "öppen spis i vardagsrummet", None),
 "assessorsgatan14": ("Fungerande", "kakelugn med rökgasfläkt från 2018",
                      "Booli listar ingen eldstad, men annonsen redovisar en fungerande kakelugn"),
 "angskarsgatan6": ("Fungerande", "öppen spis i vardagsrummet enligt mäklaren", None),
 "lillavasterbron10": ("Ingen", "", None),
 "skoldgatan5": ("Ingen", "", None),
 "badstrandsvagen26": ("Fungerande", "öppen spis i vardagsrummet som går att elda i", None),
 "argangsgatan1": ("Ingen", "", None),
 "fabrikorvagen20": ("Ingen", "", None),
 "ekedalsgatan10": ("Ingen", "", None),
 "roslagsgatan37": ("Fungerande", "eldstad i vindsvåningen", None),
 "formansvagen21": ("Ingen", "", None),
 "disponentgatan6": ("Ingen", "", None),
 "heleneborgsgatan38": ("Ingen", "", None),
 "skanegatan95": ("Ingen", "", None),
 "folkungagatan118": ("Fungerande", "fungerande öppen spis", None),
 "gotgatan69": ("Ingen", "", None),
 "bellmansgatan15": ("Fungerande", "fungerande öppen spis", None),
 "sanktpaulsgatan18": ("Fungerande", "murad öppen spis, med eld i på bilderna",
                       "Booli listar ingen eldstad, men annonsens bilder visar en i bruk"),
 "upplandsgatan62": ("Fungerande", "kakelugn", None),
 "robertalmstromsgatan10": ("Fungerande", "braskamin", None),
 "eknasvagen8b": ("Fungerande", "fungerande öppen spis", None),
 "sandelsgatan23a": ("Fungerande", "eldningsbar öppen spis", None),
 "kvarngatan22": ("Fungerande", "öppen spis", None),
 "mjolnarvagen26": ("Ingen", "", None),
 "pipersgatan16": ("Ingen", "", None),
 "johannesplan1": ("Fungerande", "kakelugn", None),
 "valhallavagen67": ("Fungerande", "öppen spis", None),
 "bastugatan55": ("Fungerande", "braskamin", None),
 "pipersvag165": ("Ingen", "", None),
 "teknologgatan7c": ("Fungerande", "fungerande öppen spis", None),
 "kvarnholmsvagen126": ("Ingen", "", None),
 "ekhagsvagen12": ("Ingen", "etanolkamin utan skorsten",
                   "Booli listar eldstad om en skorstensfri etanolkamin"),
 "artillerigatan85": ("Fungerande", "fungerande öppen spis", None),
 "valhallavagen172": ("Möjlig", "mäklaren och planritningen anger möjlig öppen spis", None),
 "bravallagatan9b": ("Fungerande", "fungerande kakelugn", None),
 "fleminggatan70": ("Ingen", "", None),
 "roslagsgatan32": ("Möjlig", "eldstad kan installeras i tornrummet", None),
 "hantverkargatan81": ("Fungerande", "fungerande kakelugn", None),
 "lindvallsgatan2": ("Ingen", "", None),
 "atlasgatan11": ("Fungerande", "fungerande öppen spis", None),
 "alstromergatan35": ("Fungerande", "braskamin med skorsten", None),
 "bellmansgatan19": ("Fungerande", "fungerande kakelugn från 1896", None),
 "tulegatan25": ("Fungerande", "fungerande öppen spis", None),
 "torstenssonsgatan8": ("Möjlig", "kakelugn, ej i bruk och ej trycktestad", None),
 "sandhamnsgatan75c": ("Ingen", "", None),
 "amarantergrand1": ("Ingen", "", None),
 "ostgotagatan19": ("Fungerande", "fungerande kakelugn, och en andra som kan återställas", None),
 "tulegatan32a": ("Fungerande", "kakelugn", None),
 "karlbergsvagen78": ("Möjlig", "kakelugn kan eventuellt återinstalleras", None),
 "norrastationsgatan62b": ("Ingen", "", None),
 "hagagatan14": ("Fungerande", "fungerande eldstad", None),
 "danderydsgatan28b": ("Fungerande", "öppen spis", None),
 "vastmannagatan22": ("Fungerande", "kakelugn", None),
 "nybrogatan73a": ("Fungerande", "fungerande kakelugn", None),
 "dobelnsgatan87": ("Möjlig", "kakelugn, ej i bruk och ej provad", None),
 "atlasgatan20": ("Fungerande", "öppen spis", None),
 "riddargatan54": ("Möjlig", "kakelugn, i dag inte fungerande", None),
 "kungsgatan86": ("Fungerande", "fungerande kakelugn", None),
 "fleminggatan105": ("Möjlig", "tre kakelugnar, angivna som dekorativa", None),
 "narkesgatan2": ("Fungerande", "bara Boolis uppgift", None),
 "frejgatan37": ("Fungerande", "eldstad i vardagsrummet",
                 "Booli listar ingen eldstad; mäklarens text beskriver en i vardagsrummet"),
 "katarinabangata33": ("Ingen", "", None),
 "hornsbergsstrand21": ("Ingen", "", None),
 "nybodaringen89": ("Ingen", "", None),
}


# ------------------------------------------------------------------ renovering
# Bostadens egen renovering, R i motiverat varde (valuation.motiverat_varde).
# Avlast for hand ur `renovation` i varje post, av samma skal som UNDERHALL:
# prosan blandar det som ar slitet med det som ar mojligt i samma mening, och
# for en nyckelordssokning ser "ett nytt kok" och "ett kok som gar att bygga
# om" likadana ut.
#
# Tre regler avgor vad som star har:
#
# Det som raknas ar ett **prissatt utbyte av nagot befintligt** -- kok, badrum,
# ytskikt. Tillagg och omdisponeringar raknas inte: ett tredje rum, en eldstad
# som tas i bruk, en terrass, en extra wc. De ar mojligheter, och att rakna dem
# vore att sanka vardet pa en bostad for att den har dem.
#
# Beloppet ar mitten av det spann prosan anger, i den regi prosan anger det;
# valuation.renovering_kontroll() varnar nar ett belopp inte ligger i nagot
# spann i prosan, sa att de tva inte glider isar. Kok ar oftast prissatta i
# egen regi och vatrum med anlitad entreprenor -- det ar prosans grund och
# inte en omrakning.
#
# Nar skicket inte gar att bedoma star bostaden i RENOVERING_OKAND med skalet,
# och det okanda raknas som noll: samma regel som for en oliast forening.
# Ett okant skick ar inte ett besked om att inget behovs, och det ska sta i
# objektets avsnitt.
#
# Hinken ar "akut" (inom 24 manader, ger ingen synlig vardehojning: tatskikt,
# fukt, el i bostaden) eller "vardehojande" (kok, badrum, ytskikt, oavsett
# nar). Ingen bostad i materialet har i dag en akut post.
#
# Varje objekt i ALL ska sta har, aven med en tom lista: tom betyder
# *genomgangen, inget att rakna*, och ett objekt som saknas ar ett som ingen
# last. Det sager renovering_kontroll() till om.
RENOVERING = {
 "alkemisten1904": [],
 "havsfruvagen4": [],
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "torsgatan25": [("vardehojande", "Kök", 350_000), ("vardehojande", "Badrum", 275_000)],
 "fleminggatan45": [], "tralgrand1": [],
 "nordenflychtsvagen62": [], "kvarnholmsvagen104a": [], "tegelviksgatan14": [],
 "sanktgoransgatan78": [], "ninaeinhornsgata1": [], "folkskolegatan20": [],
 "ingemarsgatan5": [], "hornsgatan178": [], "ekhagsvagen12b": [], "karlbergsvagen33b": [],
 # -- tillkomna med listlasningen 8 oktober 2026
 "sigtunagatan5": [], "ludvigsbergsgatan33": [], "katarinabangata37": [],
 "tomtebogatan13b": [], "bergsgatan26": [], "bjurholmsplan17": [], "volundsgatan3": [],
 "smedsbacksgatan32": [], "siloplatsen2": [], "pontonjargatan33": [],
 "gronviksvagen191": [], "marviksvagen5": [],
 "sandhamnsgatan42b": [], "ormbergsvagen20": [],
 "storskarsgatan6": [],
 "valhallavagen38": [],
 "sankteriksplan15": [],
 "birkagatan28a": [],
 "torsgatan63": [],
 "mjolnarvagen4b": [],
 "hagaesplanaden73": [],
 "banergatan55": [],
 "rorgangargatan11": [],
 "torsplan8": [],
 "kampementsgatan14": [],
 "riddargatan28b": [],
 "tjarhovsgatan12": [],
 "tomtebogatan46": [],
 "folkungagatan81": [],
 "renstiernasgata28": [],
 "karlsviksgatan10": [],
 "rorstrandsgatan22a": [],
 "surbrunnsgatan4": [],
 "folkungagatan102": [],
 "hokensgata8": [],
 "surbrunnsgatan16": [],
 "sjobjornsvagen12": [],
 "hogbergsgatan67": [],
 "assessorsgatan14": [],
 "angskarsgatan6": [],
 "lillavasterbron10": [],
 "skoldgatan5": [],
 "badstrandsvagen26": [],
 "folkungagatan118": [("vardehojande", "Kök", 325_000)],
 "mjolnarvagen26": [],
 "atlasgatan11": [],
 "robertalmstromsgatan10": [],
 "katarinabangata33": [],
 "johannesplan1": [],
 "bastugatan55": [],
 "kvarngatan22": [],
 "frejgatan37": [("vardehojande", "Kök och ytskikt i två plan", 1_300_000)],
 "nybrogatan73a": [],
 "heleneborgsgatan38": [("vardehojande", "Badrum", 300_000),
                        ("vardehojande", "Ytskikt", 200_000)],
 "tulegatan25": [],
 "bellmansgatan15": [],
 "hantverkargatan81": [("vardehojande", "Kök", 325_000)],
 "torstenssonsgatan8": [],
 "pipersvag165": [],
 "disponentgatan6": [],
 "ekhagsvagen12": [],
 "eknasvagen8b": [("vardehojande", "Kök", 350_000)],
 "lindvallsgatan2": [],
 "dobelnsgatan87": [("vardehojande", "Kök", 350_000),
                    ("vardehojande", "Duschrum", 275_000),
                    ("vardehojande", "Ytskikt och snickerier", 225_000)],
 "artillerigatan85": [("vardehojande", "Badrum", 275_000),
                      ("vardehojande", "Kök", 350_000)],
 "riddargatan54": [],
 "ostgotagatan19": [],
 "karlbergsvagen78": [],
 "alstromergatan35": [],
 "bellmansgatan19": [("vardehojande", "Kök", 350_000)],
 "fleminggatan70": [],
 "danderydsgatan28b": [],
 "narkesgatan2": [],
 "atlasgatan20": [],
 "gotgatan69": [],
 "teknologgatan7c": [("vardehojande", "Badrum", 275_000)],
 "roslagsgatan37": [],
 "valhallavagen172": [],
 "sanktpaulsgatan18": [("vardehojande", "Badrum", 275_000)],
 "kvarnholmsvagen126": [],
 "hornsbergsstrand21": [],
 "sandelsgatan23a": [],
 "roslagsgatan32": [],
 "nybodaringen89": [],
 "kungsgatan86": [],
 "bravallagatan9b": [],
 "skanegatan95": [],
 "amarantergrand1": [],
 "norrastationsgatan62b": [],
 "hagagatan14": [],
 "vastmannagatan22": [],
 "fleminggatan105": [],
 "valhallavagen67": [],
 "upplandsgatan62": [],
 "tulegatan32a": [],
 "sandhamnsgatan75c": [],
 "formansvagen21": [],
 "pipersgatan16": [],
 "fabrikorvagen20": [],
 "ekedalsgatan10": [],
 "argangsgatan1": [],
}

# Skicket, eller en del av det, gar inte att bedoma. Texten trycks i objektets
# avsnitt och borjar darfor med liten bokstav mitt i en mening.
RENOVERING_OKAND = {
 # -- tillkomna med listlasningen 11 oktober 2026, med visning 13-19 oktober
 "fleminggatan45": "köket och badrummet är beskrivna men inte daterade",
 "tralgrand1": "köket och badrummet är beskrivna men inte daterade",
 # -- tillkomna med listlasningen 8 oktober 2026
 "sandhamnsgatan42b": "skicket är beskrivet men renoveringarna är inte daterade",
 "ormbergsvagen20": "kök och badrum är inte beskrivna",
 "storskarsgatan6": "badrummet är beskrivet men varken visat eller daterat",
 "valhallavagen38": "köket och badrummet är i bruk men inte daterade",
 "birkagatan28a": "skicket är beskrivet men inte visat",
 "torsgatan63": "köket och badrummet är i bruk men inte daterade",
 "kampementsgatan14": "köket och badrummet är beskrivna men varken visade eller daterade",
 "folkungagatan81": "köket och badrummet är beskrivna men inte daterade",
 "folkungagatan102": "badrummet är inte beskrivet",
 "angskarsgatan6": "skicket är beskrivet men inte visat",
 "danderydsgatan28b": "mäklaren redovisar varken kök, badrum eller ytskikt",
 "narkesgatan2": "skicket är inte redovisat",
 "kungsgatan86": "annonsen anger varken kökets eller badrummets ålder",
 "amarantergrand1": "bostadens eget skick är inte redovisat",
 "vastmannagatan22": "skicket är beskrivet men varken visat eller daterat",
 "fleminggatan105": "annonsen anger ett renoveringsbehov utan att säga vilket",
 "valhallavagen67": "skicket är beskrivet i säljtext men inte visat",
 "tulegatan32a": "köket och badrummet är av okänd ålder",
 "teknologgatan7c": "köket är inte beskrivet, bara badrummet",
 "hagagatan14": "köket är inte beskrivet",
 "fabrikorvagen20": "köket och badrummet är husets ursprungliga från 2000 men inte prissatta",
 "bellmansgatan15": "köket står inför en uppgradering inom fem till tio år som inte är prissatt",
}
