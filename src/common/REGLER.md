# Regler som gäller båda analyserna

Gemensam för `laegenhet-2026` och `hus-2026`, speglad som resten av `src/common/`: ändra den
här och kör `python common/mirror.py --sync <andra repot>/src/common`. Varje repos `AGENTS.md`
sammanfattar reglerna och namnger sina egna mängder och tabeller; läs den här filen när en
uppgift rör urvalet eller rapportens innehåll. "Objekt" betyder bostad respektive hus.

## Startdatumet (uppdragsgivarens beslut 2026-10-16 och 2026-10-20)

- Varje körning anges med ett startdatum, i dag eller senare när det anges; det sparade får
  passera under en körning, eller när ett objekt tas bort utan nytt datum.
- Analysen – dokumentrundan, faktabasen, kontrollerna före bygget och rapporten – omfattar
  objekten i den sparade listan som har en visning från startdatumet eller aldrig har visats
  (utan planerad visning, snart till salu, till salu). En visning från dagen räcker, vad som än
  hölls före; ett objekt vars alla visningar ligger före startdatumet analyseras inte.
- `showings.py` sparar startdatumet i `src/visningsstart.json` – i en fil och inte på
  kommandoraden, så att skripten och bygget analyserar samma mängd – och läser visningarna ur
  annonssidornas `showingsV2`, i Stockholmstid. En visning "enligt överenskommelse" utan
  starttid räknas inte; en visning med datum men utan klockslag räknas.
- **Booli tar bort en visning ur annonsen när den är hållen.** `refresh_listings.py` och
  `showings.py` för därför in varje daterad visning i `src/visningslogg.json`, som aldrig
  rensas; `python showings.py --from-git` läser in dem git-historikens sidor bär. Loggen missar
  en visning som annonserats och hållits mellan två hämtningar, och en inställd visning står
  kvar som hållen – därför avslutas varje uppdatering med objekten som legat 30 dagar eller mer
  på Booli (`common/saved_list.long_on_booli()`), som förslag att ta bort ur listan.
- Det gemensamma (filerna, starttiden, Stockholmstiden) ligger i `common/viewing.py`;
  `showings.py` vet var repots annonssidor ligger och hur de läses.
- Dokumentskripten, vaktens dokumentspärrar, fingerprints och rapporten går bara över urvalet
  (`showings.selection(...)`); `refresh_listings.py` går över hela listan, eftersom det är
  annonssidorna som matar visningsloggen.
- Ett objekt i listan som aldrig analyserats står med en minimal rad i `facts.NOT_ANALYSED`
  tills en körning väljer det; väljer startdatumet det stoppar vakten tills det analyserats.

## Objekt på begäran (beslut 2026-10-16) – `common/requested.py`

- Analysen omfattar också objekt som uppdragsgivarna uttryckligen bett om, visade före
  startdatumet eller inte, med eller utan plats i listan – också ett som bara finns på byråns
  egen sida. Det står kvar i varje körning tills begäran dras tillbaka eller det är sålt.
- `facts.ON_REQUEST` (nyckel → dagen begäran gjordes) räknar upp dem, och var och en har en full
  post (`facts.py` stoppar annars). `showings.selection()` tar med dem oavsett startdatumet;
  `booli_list.deviations()` kräver inte att de står i listan.
- Rapporten märker dem "Tillagd/Tillagt på begäran", med "– inte på Booli" när det gäller, och
  räknar dem för sig (`build_report.BY_REQUEST`). Urvalets krav på upplåtelseform gäller också dem.
- Ett objekt som **inte finns på Booli**: dess sparade mäklarsida är dess annonssida
  (`showings.source_file()`), som vakten och valvliggaren daterar det efter, och
  `broker_documents.py` säger STOPP när sidan inte går att läsa eller säger "såld" oftare än
  förut (`requested.sold_news()`) – en fråga till uppdragsgivaren, aldrig en borttagning.
  Ordningen för att lägga till och ta bort står i skillen.

## Anmält intresse (beslut 2026-11-22, märket vänt 2026-11-26)

- `facts.EXPRESSED_INTEREST` räknar upp de objekt där uppdragsgivarna anmält intresse till mäklaren –
  en mängd nycklar, utan datum och utan anteckning. Varje analys har sin egen.
- Rapporten märker de rangordnade objekt som **inte** står där, men bara de utan planerad visning
  (beslut 2026-11-27): ett objekt med planerad visning får inget märke, varken i tabellen *Med
  planerad visning* eller i sitt avsnitt. Tabellen *Utan planerad visning* har kolumnen
  **Intresse** i stället för **Visning** (beslut 2026-11-30): "Ej anmält", eller tom när intresset
  är anmält. "Visning enligt överenskommelse" står där som en rad under namnet. Objektets avsnitt
  säger "Intresse ej anmält". Ett objekt med anmält intresse får
  inget märke, och tabellen *Utanför urvalet* har inget märke alls. Märket ändrar inget annat –
  inte urvalet, rangordningen, priserna eller vakten.
- Ett återkallat intresse är en raderad rad. Ett objekt som lämnar listan behåller sin rad, och
  en nyckel som faktabasen inte känner stoppar `facts.py`.

## Sålda och borttagna (beslut 2026-10-16)

- Ett objekt som startdatumet väljer men som är sålt, eller som står kvar i listan med annonsen
  borttagen, rangordnas inte och får inget avsnitt, inte heller på begäran: det finns inget kvar
  att besluta om. Det står i en tabell under *Övriga*, med utgångspris och slutpris där det
  finns, och får ingen prisbedömning.
- `OUT_OF_PLAY` läses ur listkortets skede `Borttagen` (`booli_list.withdrawn()`) – listan är
  den enda källa som säger att en annons tagits bort.
- Ett sålt objekt analyseras inte: `showings.selection()` släpper det (`showings.is_sold()`),
  så också dokumentrundan hoppar över det, och `showings.sold_in_run()` plockar fram det till
  tabellen. Dess slutpris räknas ändå i provet mot de sålda.

## Utgångna objekt (beslut 2026-10-01)

- Ett objekt som lämnat listan analyseras inte om: det rangordnas inte och får inget eget
  avsnitt, och inget skript hämtar eller läser om det, med ett undantag: slutpriset (nedan).
  Dess cachepost förs vidare orörd, så att ett objekt som kommer tillbaka inte räknas som nytt.
- Underlaget bevaras (faktabasen, `raw/`, `docs/`, bilderna): ett objekt som gick till någon
  annan är det enda facit vi har på prisnivån, och det enda det fortfarande gör är att räknas i
  provet mot de sålda.
- Handskriven prosa jämför inte ett objekt i listan med ett utgånget; ett slutpris i samma hus
  eller kvarter får nämnas som en affär, utan objektets namn.

## Slutpriser (beslut 2026-11-04) – `common/final_prices.py`

- Slutpriset hämtas för alla analyserade objekt, också efter att de lämnat listan.
  `final_prices.py` i varje repo läser ett utgånget objekts egen Booli-sida. Sidan ersätter den
  sparade bara när den visar en försäljning av samma annons: sålt objekt med pris, rätt adress,
  och daterad tidigast den dag annonsen publicerades. Annars lämnas den sparade sidan orörd.
- Kontrollen upphör 183 dagar efter att objektet lämnat listan, om inte en sparad slutprislista
  redan visar försäljningen. Varje körning läser högst 20 sidor, samma sida högst en gång i
  veckan, och skriptet stannar vid första nekande svar. `slutpriskontroll.json` minns var det
  slutade och checkas in med resten.
- Ett utgånget objekt vars annons aldrig kommer att visa en försäljning – mäklaren har lämnat
  byrån, annonsen är borttagen för gott – får fältet `no_final_price="<skäl>"` i sin post i
  faktabasen och läses inte mer (beslut 2026-11-25). Posten och underlaget står kvar.
- Rapportens sista avsnitt (*Bedömt mot verkligt slutpris*) har en rad per sålt analyserat
  objekt: bedömt slutpris, motiverat värde, slutpris och hur långt slutpriset låg över (+) eller
  under (−) det förväntade bedömda slutpriset, det förväntade motiverade värdet och maxbudet, i
  procent av det talet. Raderna står från högst till lägst mot maxbudet.
  Ett objekt sålt till fast pris har inget maxbud och får ett streck. Över raderna står en liten
  tabell med genomsnittet av de tre procenttalen; ett streck räknas inte med. Bedömningen räknas med
  dagens modell och underlag, utan den egna affären. Det är det enda stället i rapporten där ett
  utgånget objekt namnges, och flera listor delar samma tabell.

## Slutprislistornas ålder (beslut 2026-11-08) – `common/sold_lists.py`

- En slutprislista (pool) bakom ett tryckt pris förnyas när analysen uppdateras om den är
  äldre än 30 dagar (`STALE_DAYS`). Åldern räknas från när listan hämtades, aldrig från dess
  senaste försäljning: en tunn marknad kan gå en månad utan affär.
- Bygget stoppar när en sådan lista inte gick att förnya. Stoppet går alltid att häva utan
  `--override-guard`: sidorna sparas för hand (Ctrl+S, "Webpage, HTML only") och läses in med
  `fetch_sold_prices.py --import <katalog>`, som läser lista och sida ur sidans
  `rel="canonical"`.
- "Bakom ett tryckt pris" är varje objekt som trycks med modellens pris: rangordnat, bortvalt
  eller på begäran. Listor som bara utgångna objekt använder bär provet mot de sålda och
  förnyas inte för deras skull.

## Områdets framtid (beslut 2026-10-24) – `common/neighbourhood.py`

- Ett betyg för hur området sannolikt utvecklas, ur tre signaler: beslutad tunnelbana (bara
  linjer under byggnad, med regionens bedömda trafikstart), RegSO-områdets utveckling i inkomst
  och utbildning mot länets alla områden, och planerat byggande i närheten, läst för hand
  (`facts.NEIGHBOURHOOD_PLANS`). Skalan är Mycket god, God, Neutral, Svag, Mycket svag.
- Har RegSO-områdets befolkning i åldern 25–64 år vuxit med minst 30 % under perioden räknas
  befolkningssignalen som 0 (beslut 2026-10-25): där speglar inkomst och utbildning främst
  nybyggda bostäder och dem som flyttade in, något som sker en gång och inte är en trend.
  Studentområden lämnas som de är – en regel för dem vore skriven för ett enda område.
- Betyget når aldrig priset – varken bedömt slutpris, motiverat värde, maxbud eller husanalysens
  P. Det marknaden redan vet om området står i jämförelsepriserna, och ett påslag skulle räkna
  det två gånger. Det väger i rangordningen och står i varje objekts avsnitt med sina skäl.
- Det vi inte vet räknas som 0 med en flagga: inget läge, ingen statistik, planerna inte lästa.
- `fetch_neighbourhood.py` i varje repo hämtar underlaget till `raw/omradesdata.json`; bygget
  läser bara filen.

## Rapporten

- **Fyra slags avsnitt** (`build_report.story()`), vart och ett på ny sida med en post på
  översta nivån i PDF:ens bokmärken (`common/tables.Anchor`): *Kort svar*, ett avsnitt per
  rangordnat objekt i tabellens ordning – först de med en daterad visning från startdatumet,
  sedan de utan, var del i rangordningens ordning (beslut 2026-11-18; tabellen under *Kort
  svar* är delad på samma sätt och har ingen kolumn #), *Övriga* (bortvalda med skäl; sålda och borttagna)
  och *Bedömt mot verkligt slutpris*. De två sista utgår när de är tomma. Ingen övre gräns för
  antalet objekt.
- **Inget mer** (beslut 2026-10-16): inget omslag, inget metodavsnitt, inga jämförelser mellan
  objekten, ingen checklista, ingen källförteckning, inget förbehåll. Det modellen säger om ett
  enskilt objekt står i dess avsnitt; det som gäller materialet som helhet redovisas av
  inspektionsskripten, inte i rapporten.
- **Ingen historik** (beslut 2026-09-25): rapporten beskriver läget som det är, aldrig hur det
  kom dit – inget "sedan förra versionen", inga tillkomna eller utfallna objekt, inga statusar
  per objekt (ny/uppdaterad/oförändrad stannar i terminalen och i cachen), inga metodändringar.
  Metoden redovisas i presens med sina skäl; ett objekt utanför listan beskrivs som det det är,
  utan datum för när det lämnade listan. Säljarens publiceringsdatum för en handling är en
  uppgift om källan och får stå. Historiken hör hemma i kommentarer och i git.
- **Handskriven prosa namnger inga objekt i avsnitt som spänner över flera.** Mängden byts
  varje körning, och en mening som namnger objekt för hand namnger fel objekt veckan efter.
  Text per objekt står i tabeller med nyckeln som index; jämförelser mellan objekt görs av
  ordningen och modellen, inte av orden. Visningarna läses ur annonsen, inte ur texten.
- **Inga handskrivna tal som åldras i prosan**: platshållare i faktabasens text fylls vid bygget.
- **Bara det som ändrats analyseras om** (fingerprints); *Kort svar* och *Övriga* byggs alltid om.
- **Bygget rör aldrig nätet.** Varje hämtning är ett separat, manuellt kört skript.
- **Vakten tas inte bort.** `--override-guard` bygger ändå, och förbigåendet trycks i rapporten.
