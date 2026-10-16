# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Vad projektet är

Ett engångsverktyg som producerar `Analys Lägenheter från <datum>.pdf` – en svensk köpanalys av
bostadsrätter i Stockholm som inte har visats före ett givet startdatum. `Task.md` i roten är kravspecifikationen: den definierar värderingsmodellen (steg 1–6),
maxbudet och rapportens innehåll. Läs den innan något ändras i modellen.

**Den har däremot inte automatiskt företräde framför koden.** Ibland ligger sanningen i Task.md –
koden har glidit från vad som beställdes – och ibland i koden, som lärt sig något under arbetets
gång och bär motiveringen i en kommentar. Går de två isär är det alltså inte givet vilken som ska
ändras: **säg till om motsägelsen och låt uppdragsgivaren avgöra** i stället för att tyst följa den
ena. Det som aldrig är rätt är att lämna dem åtskilda – ändras regeln ska både koden och Task.md
ändras i samma veva.

**Vilka bostäder det gäller står däremot inte i `Task.md`** utan i en delad lista på Booli,
`booli.se/sparade/bostader/836796`, som uppdragsgivarna själva ändrar. Task.md pekar bara dit.
Listsidan kräver inloggning och bygger sin lista med JavaScript, så ett hämtskript utan
webbläsare får en sida helt utan bostäder — vilket ser ut som en tom lista och inte som ett fel.
Den läses därför i Claude-in-Chrome och skrivs av till `src/lista.json`; `booli_list.py` jämför sedan
avskriften med `facts.ALL` – hela faktabasen, inte bara de bostäder rapporten redovisar – och
vakten avbryter bygget om de inte säger samma sak.

Ren stdlib plus `reportlab` och `Pillow` (globalt installerade, Python 3.14, Windows). Ingen
paketfil, inget testramverk, ingen linter.

## Kommandon

Allt körs ur `src/`.

```
python visning.py 2026-10-17      # sätter startdatumet, loggar visningarna och visar urvalet
python visning.py --fran-git      # för in visningarna i git-historikens raw/obj/ i loggen
python build_report.py            # bygger ../Analys Lägenheter från <datum>.pdf (huvudkommandot)
python build_report.py --forbiga-vakt   # bygger trots att vakten säger stopp; förbigåendet trycks i rapporten

python refresh_listings.py               # hämtar om annonssidorna för objekten i listan (aldrig de utgångna), säger vad som rört sig hos källan
python refresh_listings.py <slug>        # bara ett objekt; --torrkor visar vad som skulle hämtas; --osalda hoppar över sålda
python areas.py                 # löser ut Boolis områdes-id per objekt -> raw/omraden.json
python pool_depth.py                    # mäter hur många sidor varje pool kräver innan hämtningen dras
python fetch_sold_prices.py              # slutpriser för alla finpooler -> raw/slutpriser.json
python fetch_sold_prices.py --vidga 12 tule    # vidgar namngivna pooler till 12 månaders fönster
python enrich.py                  # avgift/byggår/utrustning för de jämförelseobjekt modellen använder
python source_manifest.py                  # bygger docs/kallor.json; --luckor listar dokument utan adress
python source_manifest.py --satt <fil> <url>     # skriver in en dokumentadress för hand

python booli_list.py                   # den sparade listan på Booli mot rapportens objektsurval
python document_set.py                # vilka föreningsdokument varje objekt har i docs/, och vad som är nytt
python document_set.py --kvittera tulegatan25   # dokumentet är läst men föranledde ingen ändring
python broker_documents.py              # hämtar om mäklarsidorna, laddar ned nya dokument
python broker_documents.py --bara-lista # visar vad mäklaren har utan att ladda ned
python broker_documents.py --torrkor    # visar vilka sidor som skulle hämtas
python document_watch.py                # vilka objekt som saknar dokument, och vilka valv som är okontrollerade
python document_watch.py --chrome kungsgatan86              # valvet är läst i Claude-in-Chrome
python document_watch.py --chrome kungsgatan86 --fynd arsredovisning   # ... och där låg ett bokslut
```

Inspektion och kontroll (närmaste motsvarighet till tester – kör dessa efter modelländringar):

```
python method_figures.py               # alla skattade konstanter + backtest mot de sålda objekten
python valuation.py [slug ...]    # P25/median/P75 och motiverat värde per objekt med stegflaggor
python pool_regression.py          # k_boa, R², leave-one-out-stabilitet
python forening.py                  # föreningstermen: referensmedian, avdrag per objekt, motsägelser
python try_terms.py            # provar om byggår/avgift förbättrar modellen, och utgångsprisläsningens vikt
python backtest.py [pool ...]     # varje berikad försäljning värderad mot resten av sin pool: MAE, bias, täckning per J-variant
python sold.py                   # läser raw/obj/ – vilka objekt är sålda?
```

## Dataflöde

```
Booli (nätet)
  areas.py ──► raw/obj/<slug>.html          objektens egna annonssidor
  fetch_sold_prices.py ─► raw/slut/<pool>_pN.html ──► raw/slutpriser.json   jämförelsematerial per fin pool
  enrich.py ────► raw/jmf/<id>.html ────────► raw/berikning.json     avgift/byggår/utrustning
                                   │
Booli (sparad lista) ──läst i Chrome──► src/lista.json ──► booli_list.py ──► prebuild_check.py
facts.py  (handskriven faktabas per objekt: förening, risker, prosa)
  facts.forening ──► forening.py ──► referensmedian + föreningsavdrag per objekt
pools.py       (objekt -> fin/grov pool)
                                   ▼
  method_figures.py + pool_regression.py  ──► modellens konstanter
  valuation.py                      ──► J_låg / median / J_hög / motiverat värde per objekt
                                   ▼
  visning.py ──► src/visningsstart.json    (startdatumet)
             ──► src/visningslogg.json    (varje visning raw/obj/:s showingsV2 visat)
  build_report.py ──► ../Analys Lägenheter från <datum>.pdf
```

De två hämtskripten delar inte uppgift. `refresh_listings.py` hämtar **Booli-sidorna**, som bär skede,
pris, areor, avgift och utrustning i samma Next.js-blob oavsett byrå — det är därför de och inte
mäklarsidorna bär `fp_kalla`. `broker_documents.py` hämtar **mäklarsidorna**, som är de enda som
redovisar dokumentvalvet: Booli vet ingenting om föreningens årsredovisning. Täckningen är delvis
— sjutton av trettiosju sparade mäklarsidor bär sina dokumentlänkar i levererad HTML, resten
bygger listan med JavaScript eller lägger den bakom byråns dokumentserver och redovisas som
**okontrollerbara**, aldrig som "inget nytt". De kräver en runda i Claude-in-Chrome.

`build_report.py` **rör aldrig nätet**. Alla hämtningar är separata, manuellt körda skript.

`booli.hamta()` cachar på disk **utan utgångstid** – en fil som ligger i `raw/` hämtas aldrig om.
För att hämta om jämförelsematerial måste filerna raderas för hand. Objektens egna annonssidor är
undantaget: `refresh_listings.py` skriver över dem, men bara när svaret bevisligen är en läsbar Booli-sida.
Booli svarar 403 vid för täta anrop; `booli.PAUS` (9 s) och `BACKOFF` finns för att vara en artig
gäst och ska inte sänkas.

**Booli levererar sin JSON-blob i två skepnader, och cachen innehåller båda.** Fram till
2026-09 var sidorna Next.js Pages Router med en normaliserad Apollo-karta i
`<script id="__NEXT_DATA__">`; någon gång mellan den 20 och den 22 september 2026 blev de
App Router, där samma objekt kommer som en RSC-nyttolast styckad över
`self.__next_f.push([1,"...")`-anrop. Eftersom `raw/` aldrig går ut ligger båda formaten kvar
sida vid sida för alltid. `booli.poster()` är enda stället som vet det: den returnerar samma
sak ur båda — varje dict på sidan som bär `__typename` — och `areas()`, `props()` och
`sold.from_html()` filtrerar den listan. Formatbytet gav inget undantag utan lät
`from_html()` returnera `None` för samtliga objekt samtidigt, vilket `refresh_listings.py`
rapporterar som "FEL" per objekt och som läser som att Booli ligger nere.

**Boolis föreningssidor (`booli.se/bostadsrattsforening/<id>`) bär föreningens egna
handlingar** – årsredovisning, stadgar och energideklaration som PDF – och är den enda vägen
in när mäklaren inte har något valv, vilket är regel för bostäder i skedet *Snart till salu*.
Sidan anger vilket räkenskapsår uppgifterna vilar på, och det är ofta ett par år gammalt:
handlingen är läst, men `accounts_year` ska följa handlingen och inte dagens datum.
Föreningens id står i annonssidans `housingCoop`.

## Invarianter som koden aktivt skyddar

Dessa är inte stilpreferenser – de finns för fel som redan har inträffat i rapporten, och
motiveringen står i respektive moduls inledning. Bryt dem inte "tillfälligt".

- **Modellen är enda källan till J, motiverat värde och maxbud.** `build_report.check_prose()`
  avbryter bygget om faktabasens prosa innehåller egna prisintervall, värden eller maxbud
  (`FORBIDDEN_PHRASES`). Kostnader i kronor (renovering, stambyte) är tillåtna – de konkurrerar
  inte med modellen.
- **Konstanter skattas vid körning, aldrig skrivna som tal.** `method_figures.py` är enda källan till de
  tal som beskriver materialet, både de modellen räknar med och de rapporten trycker. Ett tal som
  skrivs av åldras utan att något går sönder.
- **Tidsfönstret ankras mot underlagets datahorisont, inte mot klockan** (`valuation.datahorisont`).
  Följer ankaret klockan svälter fönstret när hämtningen blir gammal, och inaktualitet förkläs till
  marknadsrörelse. Glappet flaggas i stället via `DATA_ALDER_MAN`.
- **Priset har tre lager** (Task.md steg 5–6), som i husanalysen: **bedömt slutpris** (J_låg–J_hög,
  vad marknaden betalar), **motiverat värde** (J − föreningsavdrag − R, vad bostaden är värd för
  oss) och **maxbud**, som är det motiverade värdets övre gräns och inget annat tal — ingen
  budgetarm, inget påslag för högt läge (borttaget 2026-09-20). `valuation.motiverat_varde()`
  räknar det andra lagret; `build_report.model()` bär `v_lag`/`v_med`/`v_hog`, och maxbudet bärs inte som
  ett eget fält. Det trycks ändå i en egen ruta i bandet under bilderna (`verdict_band()`), med
  sin källa utskriven — uppdragsgivarens beslut 2026-09-24. Fram till dess var budtaket J_hög och
  trycktes inte alls, för att samma tal under två rubriker kan börja säga olika saker; rutan
  finns för att den som budar behöver ett tal och inte ett intervall, och källan står där för
  att de två inte ska läsas som två svar. Provet mot de sålda mäter bara det första lagret.
  `v_med` är **motiverat mittvärde** — J_med med samma avdrag, termen kapad mot J_med — som i
  husanalysen: rangordningstabellens priskolumn, men det styr varken flaggor eller maxbud.
- **J tas över två läsningar av samma jämförelseobjekt** (`common/asking.py`, delad med
  husanalysen). Den första är det justerade beloppet; den andra är bostadens utgångspris ×
  jämförelseobjektets slutpris / dess utgångspris, för de objekt som har båda priserna
  (`berikning.json` bär `utgangspris`). Den andra justeras inte för någonting — `OBJECT_FACTOR`
  läggs bara på den första, eftersom mäklaren redan prissatt tomträtten — och behöver ingen
  tidsfaktor. Läsningarna väger **hälften var** (vald vikt, stödd av `backtest.py`;
  `try_terms.py` visar samma fråga mot de sålda). Har färre än `asking.MIN_RATIOS`
  jämförelseobjekt båda priserna läses marginalen ur hela materialet
  (`valuation.pooled_ratios()`). Saknar bostaden utgångspris vilar J på jämförelserna
  ensamma, och bandet säger "bara jämförelser". Detsamma gäller **fast pris**
  (`fast_pris=True` i faktabasen, `asking.FIXED_PRICE`): nyproduktion som byggherren säljer
  till fast pris läses aldrig genom jämförelsernas överbud. J heter då *bedömt
  andrahandsvärde*, och maxbudet ersätts av det fasta priset prövat mot det motiverade
  värdets övre gräns — i bandet, i stegen till motiverat värde och i budtabellen.
  `asking_price` är då hela priset till föreningen (insats + upplåtelseavgift) och `fee`
  prislistans månadsavgift utan det som debiteras vid sidan av.
  `method_figures.backtest()` redovisar felet kombinerat, med jämförelserna ensamma och med
  utgångspriset ensamt; ändras regeln ska det ske i `common/` och synkas med `mirror.py`.
- **Urvalsreglerna ligger i koden, inte i handen.** Stegarna `FONSTER_LADDER` / `BAND_LADDER`, taket
  `CAP` och samma-hus-regeln tillämpas av `valuation.valj()`; varje vidgning flaggas i rapporten.
- **Objektslistan är Boolis, och den kontrolleras.** `lista.json` är en daterad avskrift av
  listsidan — inte ett snapshot, eftersom sidan kräver inloggning och byggs med JavaScript.
  `booli_list.avvikelser()` kontrollerar först avskriften mot sig själv (rubrikens antal mot antalet
  rader; läsningen görs i omgångar, och en avklippt omgång ser annars ut som en färdig lista),
  sedan listan mot faktabasen. En bostad som står i listan utan att vara analyserad, eller som
  analyseras efter att den tagits bort, **stoppar bygget**: listan ligger utanför repot och rör sig
  utan att en enda fil ändras, så ingen felsignal uppstår av sig själv. Raderna knyts till objekt
  via Booli-id ur `url_booli` — listan blandar `/bostad/` och `/annons/`, så det är taljen som
  jämförs, aldrig adressen.
- **Rapporten har ingen historik** (uppdragsgivarens beslut 2026-09-25). Den beskriver läget som
  det är, aldrig hur det kom dit: inget "sedan förra versionen", inga tillkomna eller utfallna
  objekt, inga statusar per objekt (`ny`/`uppdaterad`/`oförändrad` stannar i terminalen och i
  cachen), inga "fram till 2026-09-24 låg termen i J" och inga "valvet öppnades den 22:a".
  Metoden redovisas i presens med sina skäl, och en bostad utanför listan beskrivs som det den
  är – såld, eller till salu men inte i listan – utan datum för när den lämnade listan.
  Historiken hör hemma i kommentarer, i CLAUDE.md och i git. Samma regel gäller husanalysen.
- **`build_report.LIST_DATE` läses ur `lista.json`**. Den stod förut skriven för hand. Skriv inte
  tillbaka den: ett datum som står kvar när listan lästs om får rapporten att beskriva en annan
  läsning än den vakten kontrollerat.
- **`ALL` vs `ACTIVE` vs `EJ_ANALYSERADE` i `facts.py`.** `ACTIVE` är de analyserade som står i
  den sparade listan; `ALL` inklusive utgångna driver modell, backtest och källförteckning.
  Utgångna objekt raderas aldrig – de bär `active=False` och `left_list_on=<datum>`, tillkomna
  bär `added_on=<datum>`. `EJ_ANALYSERADE` är bostäder i listan som ingen körning valt
  än: en minimal rad (slug, namn, `url_booli`, `added_on`) som räcker för att
  `booli_list.py` ska känna igen dem och `refresh_listings.py` hämta deras annonssida. De står
  utanför `ALL`, eftersom allt som läser `ALL` väntar sig en full post. Väljer startdatumet en
  sådan stoppar vakten tills den flyttats till `ALL` och analyserats; lämnar den listan
  raderas raden.
  Motsvarande rader i `pools.OBJEKT_POOL` och `pool_regression.INNERSTAD`/`EGNA` måste stå kvar.
- **En utgången bostad finns inte i rapporten och analyseras inte om** (uppdragsgivarens beslut
  2026-10-01). Den rangordnas inte, får ingen rad och inget avsnitt, och inget skript hämtar eller
  läser om den: `refresh_listings.py`, `areas.py`, `broker_documents.py`, `document_set.py` och
  `document_watch.py` går bara över `ACTIVE` (de tre sista dessutom bara över dem startdatumet
  väljer), och `incremental.classify()` får bara de analyserade i urvalet —
  de utgångnas cacheposter förs vidare orörda, så att en bostad som kommer tillbaka inte räknas
  som ny. Underlaget ligger kvar i `facts.ALL`, `raw/`, `docs/` och `images/`, och de kvarstående
  nycklarna i `CAPTIONS`, `RANK_REASONS` och de andra tabellerna per bostad trycks inte. Det
  enda en utgången bostad fortfarande gör i rapporten är att vara facit: den sålda tabellen,
  `method_figures.backtest()` och källförteckningen räknar över `ALL` och namnger den där — och
  bara där. Handskriven prosa om en bostad i listan ska inte jämföra den med en utgången; ett
  slutpris i samma hus kan nämnas som en affär, utan bostadens namn.
- **Analysen gäller bostäderna från ett startdatum** (uppdragsgivarens beslut 2026-10-16; från
  2026-10-11 en visningsperiod med två datum). Varje bostad i listan som inte har visats före
  startdatumet ingår — med visning från dagen eller utan planerad visning, snart till salu eller
  till salu — och en vars första visning ligger före dagen gör det inte. `visning.py` sparar
  startdatumet i `src/visningsstart.json` och läser visningarna ur annonssidornas
  `showingsV2`, i Stockholmstid; en visning utan datum räknas inte. Startdatumet ligger i en
  fil och inte på kommandoraden, för att fem skript och bygget ska analysera samma mängd.
  **Booli tar bort en visning ur annonsen när den är hållen**, så "visad före startdatumet" går
  inte att läsa ur en nyhämtad sida: `refresh_listings.py` och `visning.py` för in varje daterad
  visning i `src/visningslogg.json`, som aldrig rensas, och `python visning.py --fran-git` läser
  in dem som git-historikens sparade sidor bär. Loggen ser inte en visning som annonserats och
  hållits mellan två hämtningar, och en inställd visning står kvar som hållen; därför avslutas
  varje uppdatering med listan över bostäder som legat 30 dagar eller mer på Booli
  (`common/saved_list.long_on_booli()`), som förslag att ta bort ur listan.
  Det som är gemensamt med husanalysen — var startdatumet och loggen sparas, att en visning
  räknas först med en starttid, Stockholmstiden — ligger i `common/viewing.py`; `visning.py`
  står för det som är det här repots eget: var annonssidorna ligger och hur de läses.
  `broker_documents.py`, `document_set.py`, `document_watch.py`, vaktens dokumentspärrar,
  fingerprints och rapporten går bara över bostäderna startdatumet väljer
  (`visning.selection(ACTIVE)`); `refresh_listings.py` går över hela listan, och annonssidornas
  ålder mäts över hela listan, eftersom det är de sidorna som matar visningsloggen.
  Rangordningstabellen i avsnitt 1 har en kolumn **Visning** med bostadens visningar från
  startdatumet, eller "Ingen visning planerad" / "Visning enligt överenskommelse".
- **Bostäder på begäran** (uppdragsgivarens beslut 2026-10-16). `facts.PA_BEGARAN` (slug →
  dagen begäran gjordes) är bostäder som ingår i varje körning, visade före startdatumet eller
  inte och med eller utan plats i listan, tills begäran dras tillbaka eller bostaden är
  såld. Regeln som är gemensam med husanalysen står i `common/requested.py`. Posten är en full
  post i `facts.ALL`; `facts.py` stoppar på en rad utan aktiv post. `visning.selection()` tar med
  dem oavsett startdatumet, `booli_list.deviations()` kräver inte att de står i listan, och rapporten
  märker dem "Tillagd på begäran" och räknar dem för sig (`build_report.BY_REQUEST`). En som
  **inte finns på Booli** bär `url_booli=None` och sina bekvämligheter för hand i `amenities`
  (Boolis nycklar, som `valuation._subjekt()` annars läser ur annonssidan); dess sparade
  mäklarsida är dess annonssida (`visning.source_file()`), som vakten och valvliggaren daterar
  den efter, och `broker_documents.py` säger STOPP när sidan inte går att läsa eller säger
  "såld" oftare än förut (`requested.sold_news()`) — en fråga till uppdragsgivaren, aldrig en
  borttagning. Ordningen för att lägga till och ta bort står i skillen.
- **Urvalet: förening Medel eller bättre.**
  `build_report.REJECTED` är de analyserade som inte klarar `PASSING_GRADES` (Okänd klarar det
  inte); de nämns med skälet i en lista under rangordningen i
  avsnitt 1 och får inget avsnitt. En bostad på begäran prövas inte mot urvalet: den får eget
  avsnitt och plats i rangordningen oavsett betyg, och är föreningen Okänd trycks en varning i
  avsnittet. Ändras regeln ska Task.md (*Urval*) ändras i samma veva.
  Ingen övre gräns för antalet redovisade — `common/shortlist.py` togs bort 2026-10-11, i båda
  repona. En utvald bostad behöver bilder, `CAPTIONS`, `_FEE_ROWS`, `RANK_REASONS` och
  `_GREEN_RATING`; `build_report.missing_per_property()` listar det som saknas innan bygget
  börjar. En bortvald behöver bara det urvalet läser: föreningen och modellen.
- **Handskriven prosa namnger inga bostäder i de avsnitt som spänner över flera.**
  Sammanfattning, jämförelser, föreningsekonomi och rekommendation räknas fram ur tabellerna per
  bostad (`RANK_REASONS`, `_GREEN_RATING`, betyget), eftersom mängden byts varje körning och en
  mening som namnger bostäder för hand namnger fel bostäder veckan efter. Text per bostad står i
  tabeller med slug som nyckel; budtabellens visningsdatum läses ur annonsen och inte ur texten.
- **Listan, startdatumet, rangordningen och rapportens innehåll är fyra frågor.**
  `build_report.OBJECTS` är de aktiva som startdatumet väljer, och `RANK_ALL` är rangordningen
  över dem som klarar urvalet — numret löper över hela rangordningen, så "plats 6" betyder samma
  sak i varje tabell. Mängderna: `RANK_ALL` (rangordningen, och allt som trycks med eget
  avsnitt; `FEATURED` är samma lista), `REJECTED` (analyserade men utanför urvalet),
  `OUT_OF_PLAY` (kvar i listan men med annonsen borttagen —
  `booli_list.withdrawn()`, läst ur kortets skede `Borttagen`; nedtonade, kort avsnitt via
  `out_of_play_section()`, inget maxbud) och `RANK` (det bland de redovisade som återstår att
  buda på). **En såld bostad trycks inte alls** (uppdragsgivarens beslut 2026-10-16), inte
  heller i listan eller på begäran: `visning.selection()` släpper den när annonssidan säger
  såld (`visning.is_sold()`), så också dokumentrundan hoppar över den. Dess slutpris räknas
  ändå i provet mot de sålda, som läser `facts.ALL`. **Allt som handlar om vad man ska
  göra räknas över `RANK`**: jämförelser, föreningsekonomi, budstrategi, rekommendation,
  täckningstabellen i avsnitt 2. Ett råd om en bostad som redan gått till någon annan är inte
  försiktigt, det är falskt — och ett råd om en bostad rapporten aldrig visar är värre, eftersom
  det inte finns något att läsa.
- **Källförteckningen och provet mot de sålda är bredare än rapporten**, med flit:
  källförteckningen omfattar alla analyserade i urvalet, också de bortvalda (det som är läst ska
  bokföras), och provet mot de sålda mäts på hela den mängd `method_figures.backtest()` räknar på,
  annars säger tabellen och meningen bredvid den olika saker. `booli_list.py` mäter listan mot
  `facts.ALL` och `facts.EJ_ANALYSERADE`, inte mot de redovisade.
- **Vaktens fingerprints kör bara på de aktiva.** En utgången bostads annonssida *har* rört sig
  — den bytte typ från `Listing` till `SoldProperty` när affären avslutades — men den är
  utanför analysen och klassas inte alls; dess cachepost står kvar orörd, så att en bostad som
  kommer tillbaka inte räknas som ny. Identiteten kontrolleras på de aktiva, och en träff på fel
  sida går till `SOURCE_DEVIATIONS` och varnar.
- **Begreppssidan definierar, metodavsnittet redovisar.** `build_report.concepts()` ligger
  onumrerad mellan omslaget och avsnitt 1 och är det enda stället där rapportens begrepp
  definieras — avsnitt 2 bär underlaget, skattningarna och deras svagheter, och fotnoten under
  rangordningen hänvisar dit i stället för att definiera om. Sidan är hämtad från husanalysens
  motsvarighet men inte avskriven. Sedan 2026-09-24 har den husets tre rader (bedömt slutpris,
  motiverat värde, maxbud), därför att modellen nu producerar två tal; husets budgetarm har den
  inte. Sidan numreras inte och refereras med namn, aldrig med sidnummer: den växer med
  modellen.
- **Föreningens ekonomi är en term i det motiverade värdet, och den är ensidig.** Den låg i J
  fram till 2026-09-24 och flyttades därför att provet mot de sålda inte märkte den —
  `method_figures.backtest()` räknar felet både med och utan termen, och rapporten trycker båda.
  Den kapas mot J_låg och J_hög var för sig. `forening.py` justerar för
  vår andel av föreningens skuld mätt mot materialets egen median, räknad vid körning över de
  föreningar vars underlag faktiskt är läst. Jämförelseobjektens föreningar är okända — Boolis
  slutprissidor bär en länk men inga siffror — så justeringen går från *typisk förening i
  kvarteret* till *den här föreningen*, och det ska stå i rapporten. Tre regler bär termen:
  skulden räknas **netto där årsredovisningen anger den** (brutto steg medelfelet från 8,5 till
  9,0 % på en enda förening med lika mycket i kassan som i lån), kapitaliseringsgraden är
  **antagen och inte skattad** — backtestet har vetorätt men inte bevisbörda, och det är
  okänsligt för graden — och en bostad vars förening inte är läst får **noll och en flagga**,
  aldrig medianen tyst. Soliditet och räntekänslighet ligger medvetet utanför: den första är i
  hög grad en bokföringsfråga, den andra är skulden en gång till.
- **Bostadens egen renovering är R i det motiverade värdet**, 0,7 × akut + 0,2 × värdehöjande
  (`valuation.VIKT_AKUT`/`VIKT_VARDEHOJANDE`). Posterna står i `facts.RENOVERING`, handavlästa ur
  varje posts `renovation`-prosa: bara ett **prissatt utbyte av något befintligt** räknas — kök,
  badrum, ytskikt — aldrig ett tillägg eller en omdisponering (ett tredje rum, en eldstad, en
  terrass), för att en möjlighet inte är en brist. Beloppet är mitten av prosans spann, och
  `valuation.renovering_kontroll()` varnar via vakten när de glider isär eller när ett objekt
  saknas i tabellen; en tom lista betyder *genomgången, inget att räkna*. Där skicket inte går
  att bedöma står bostaden i `facts.RENOVERING_OKAND` och får **noll och en flagga**, som en
  oläst förening. Tak, stammar och fasad hör inte hit: de är föreningens och ligger i
  föreningsavdraget.
- **Underhållshalvan vilar på `facts.UNDERHALL`**, en handavläst tabell över när varje förening
  senast gjorde stam, fasad, fönster och tak, plus det dess egen plan namnger. `None` betyder
  *vet ej* och utesluter posten; står byggåret där är det för att källan säger att arbetet aldrig
  gjorts. Tabellen är avläst för hand och inte nyckelordssökt ur prosan, därför att spolning inte
  är stambyte och takmålning inte är takomläggning — orden ser likadana ut för en sökning och
  betyder motsatta saker. Kostnaden är **en schablon för en hel runda**, inte fyra prislappar;
  en planerad post väger fullt men en förfallen cykel utan plan bara halvt. Lagd i J gör halvan
  backtestet något sämre (0,07 procentenheter när det mättes), rapporten säger det i presens,
  och det är den som ska omprövas först om fler objekt säljs.
- **Föreningen vägs också i rangordningen, men bara det priset inte bär.** `forening.betyg()`
  ger Mycket stark / Stark / Medel / Svag / Mycket svag / Okänd ur fyra mått — skuld och ofinansierat underhåll per kvm,
  räntechock (`rk × andel_12m`) och aviserad avgiftshöjning som inte ligger i annonsens avgift —
  mot materialets egna kvartiler. Lån som inte är placerade (`lan_ej_placerade` i
  `facts.FORENINGSRISK`, underförstått för `kalla="kostnadskalkyl"`) räknas med
  `andel_12m = 1`; en *oredovisad* placering är däremot `None`. Samma formel gäller ny och
  gammal förening. Ett betyg som vilar på en kostnadskalkyl eller ekonomisk plan märks
  *prognos* (`forening.PROGNOS`, `build_report.prognos_text()`). Riskmåtten står i `facts.FORENINGSRISK`, handavläst ur
  bokslutens lånenoter och händelser efter räkenskapsåret. Avdraget i kronor räknas **inte** in
  igen: det ligger redan i det motiverade värdet. Soliditeten är medvetet ute, ur både pris och betyg — den mäter
  när föreningen köpte sitt hus. Betyget är ett av rangordningens fem viktade kriterier.
  Bredvid det står en **poäng** 0–10 (`forening.poang()`) som ordnar föreningarna *inom*
  betyget: måtten summerade som avstånd från materialets mitt, placerade efter rang i betygets
  eget band (Medel 4–6 osv.), så att poäng och betyg aldrig säger emot varandra. Den skiljer
  bara lika i `rank_check.ordna()` och är ingen sjätte vikt — summan räknas på betyget. Där
  sammanvägningen hamnar två steg från betyget listar `python forening.py` det som en fråga om
  betygets regel, inte som något poängen ska jämna ut.
- **Rangordningen räknas fram, och vikterna står i Task.md** (*Så läses kriterierna*):
  ljus, natur, förening, uterum och eldstad, var och en med en skala av jämnt fördelade steg
  och en vikt som är poängen för hela skalan. `rank_check.ordna()` sorterar på summan; lika
  poäng skiljs åt kriterium för kriterium i viktordning, och ramen avgör sist — den är ingen
  vikt. `build_report.RANK_ALL` är resultatet och ingen lista: skriv aldrig in en plats för
  hand, ändra en grad eller en vikt. Fram till 2026-09-24 var ordningen handskriven, och
  vägningen i handen visade sig innehålla en regel ingen beställt, tillämpad på ett enda par.
  Vikterna i `rank_check.VIKT` och tabellen i Task.md ändras i samma veva, och rapporten
  trycker dem ur koden. Svansen står av regel och inte av poäng: först de markägare vars ljus
  inte gått att bedöma, sist tomträtterna.
  Ljuset (`light_rating` i varje post) bedöms ur planritning och bilder, först på hur öppet det
  är framför fönstren — vatten, park och takåsar är öppet, en gårdsfasad är det inte — och
  våningen räknas bara så långt den friar utsikten. Uterum och eldstad står i
  `facts.UTERUM` och `facts.ELDSTAD`, handavlästa ur annonsens text, bilder och planritning
  och inte ur Boolis utrustningslista: Booli säger `balcony` om en fransk balkong och
  `fireplace` om en kakelugn som inte är i bruk. `rank_check.utrustning_motsagelser()` varnar
  när de två säger emot varandra och posten inte säger varför. Fransk balkong och gemensam takterrass är inget uterum;
  en eldstad som annonsen inte nämner finns inte. **Hiss är inget kriterium** — den står i
  faktarutan och i priset, men en motivering får inte luta sig mot den.
- **Skulden står på två ställen i faktabasen**, i `forening`-fältet modellen räknar med och i
  `key_figures` rapporten trycker. Det är med flit — tabellen är prosa med enheter och förbehåll,
  fältet är ett tal — men `forening.kontroll()` jämför dem och vakten varnar när de glider isär.
  Ett härlett tal märks `harledd=True`; hellre en rad till i nyckeltalstabellen än ett tal som
  bara finns i koden.
- **En såld bostads egen affär rensas ur poolen innan dess pris skattas** (`valuation.utan_egen()`,
  anropad från `build_report.model()`). Annars värderas den delvis mot sig själv, och det är just
  dess prisbedömning läsaren använder för att bedöma hur de kvarvarande står sig. Samma funktion
  används av `method_figures.backtest()`, så tabellernas median och backtestets är samma tal — de var
  förut två, räknade på olika mängder, i samma dokument.
- **Två fingerprints per objekt** i `build_report.py`: `fp_underlag` över vår egen avskrift och
  `fp_kalla` över vad annonssidan själv säger (`sald`, `slutpris`, `borttagen`). Bara den andra kan
  upptäcka att källan rört sig, och den betyder ingenting om inte `refresh_listings.py` har körts.
  Statusen de ger skrivs ut i terminalen och styr vakten, men trycks inte i rapporten.
- **Dokumentuppsättningen är en tredje axel**, inte en del av någon av summorna. Vilka
  föreningsdokument som ligger i `docs/` bokförs per objekt i cachen och ger status `nya dokument`.
  Att i stället hasha in dem i `fp_underlag` vore fel: "uppdaterad" betyder *vi har fört in något
  nytt*, och en nedladdad årsredovisning som ingen läst är raka motsatsen. Baslinjen flyttas fram
  först när avskriften hunnit ikapp, annars blir flaggan en engångssignal. Se `document_set.py`.
- **Vakten** (`prebuild_check.py`) stoppar bygget när annonssidorna är äldre än 14 dagar, när ett dokument
  tillkommit utan att vara inläst eller när urvalet glidit ifrån den sparade listan. Att en
  annonssida saknas eller pekar på fel bostad är däremot en **varning**: rapporten trycker raden
  under "Avvikelser mot källan", och en trasig sida låser inte bygget för de övriga bostäderna.
  Ta inte bort vakten – använd `--forbiga-vakt`, som skrivs ut i rapporten.
- **Ett tillkommet dokument är ett stopp**, inte en varning: i en bostadsrätt sitter de tunga
  posterna i föreningen, så ett läst bokslut flyttar hela föreningsbedömningen från mäklarens
  sammanfattning till granskade tal — och sammanfattningen är skriven av den som ska sälja. Spärren
  lyfts genom att dokumentet förs in i `facts.py`, eller — om det lästs utan att föranleda
  ändring — med `python document_set.py --kvittera <slug>`. Vakten stoppar också när
  `facts.DOKUMENTLAGE` säger "Saknas" om en handling som faktiskt ligger i `docs/`.
- **Ett okontrollerat dokumentvalv är också ett stopp**, ett steg närmare källan. Säger
  täckningstabellen att en årsredovisning saknas, och har ingen varit tillbaka hos mäklaren
  sedan annonssidan hämtades om, så påstår rapporten något ingen har kontrollerat — och för de
  flesta sidor kan hämtaren inte kontrollera det, eftersom valvet byggs med JavaScript eller
  ligger på byråns egen dokumentserver. `document_watch.py` för liggaren över när varje valv
  senast lästes och hur; `broker_documents.py` stämplar de valv den kunde läsa, och resten
  stämplas för hand efter en runda i Claude-in-Chrome. Det är den enda spärren vars åtgärd är
  ett ärende och inte en filändring. Att hämtaren inte hittar några länkar är aldrig ett
  besked om att det inte finns några dokument.

## Konventioner

- **Allt är på svenska**: modulnamn, funktioner, variabler, utdata. Koden i `src/*.py` skriver
  kommentarer och docstrings i translittererad svenska utan diakriter (`jamforelse`, `vaning`);
  strängar som hamnar i rapporten använder riktig svenska med å/ä/ö. Följ det som redan står i
  filen du ändrar.
- Varje modul har en docstring som förklarar *varför* den ser ut som den gör, ofta med det konkreta
  felet den infördes för att hindra. Håll den stilen – kommentarer motiverar beslut, inte mekanik.
- Skript som kan köras direkt gör `sys.stdout.reconfigure(encoding="utf-8")` och lägger `HERE` först
  i `sys.path`; modulerna importeras platt (`import pooler`), inte som paket.
- **Objektets slug** (`folkungagatan118`) är nyckeln överallt: `raw/obj/<slug>.html`,
  `images/<slug>/sel{1,2,3}.jpg`, `docs/<slug>_<typ>.pdf`, `pools.OBJEKT_POOL`, cachen.
- Bilder: tre per objekt i `images/<slug>/sel1..3.jpg`, hämtade för hand från byråns annonssida via
  Claude-in-chrome. `build_report.image_row()` genererar `sel*_c.jpg` (beskuren 3:2) automatiskt –
  radera dem om originalen byts. Bildtexter står i `BILDTEXT` i `build_report.py`.
- Handskriven prosa i `facts.py` får innehålla platshållare som `{dagar}`, `{ram_kvar}`,
  `{golvyta}`, `{j_golv}`; de fylls av `build_report.fill_placeholders()` så att texten inte åldras.
- Föreningsdokument ligger som PDF i `src/docs/`, utdrag som text i `src/text/`, och deras härkomst
  bokförs i `src/docs/kallor.json` via `source_manifest.py`. En lucka skrivs ut som `url: null` – den ska
  synas, inte döljas. Vilka dokument varje objekt *har* svarar `document_set.py` på (offline, sant om
  katalogen); vad mäklaren *har publicerat* svarar `broker_documents.py` på (rör nätet, sant om källan
  bara så långt en hämtare utan webbläsare ser). De två hör ihop men ska inte slås samman.
- **Cachefilen har en ägare**: `fingerprints.py`. `build_report.py` går inte att importera för att nå
  den – hela modulen är ett bygge på modulnivå – och `document_set.py --kvittera` måste kunna flytta
  baslinjen utan att rendera en PDF.
- `facts.DOKUMENTLAGE` är tabellen över vilket dokumentunderlag varje objekt vilar på, den
  rapporten trycker i avsnitt 2. Den bor i faktabasen och inte i `build_report.py` just för att
  `document_set.motsagelser()` ska kunna kontrollera den mot `docs/` utan att bygga.

## Att uppdatera analysen

Ordningen för att **uppdatera analysen** och bygga om rapporten står i skillen
`.claude/skills/update-analysis/SKILL.md`.

## Att lägga till ett nytt objekt

En bostad på begäran (`facts.PA_BEGARAN`) följer samma steg utom det första: den behöver ingen
rad i listan, och finns den inte på Booli hoppas steg 3 över och poolerna väljs för hand. Se
*Bostäder på begäran* i skillen.

1. Läs om den sparade listan i Claude-in-Chrome och skriv av den till `src/lista.json` — skriv
   inte in raden för hand, då kontrollerar avskriften bara sig själv. `python booli_list.py` visar
   vad som skiljer listan från faktabasen.
2. Är bostaden visad före startdatumet räcker en minimal rad i `facts.EJ_ANALYSERADE`
   (slug, namn, `url_booli`, `added_on`); den analyseras inte. Annars:
   lägg in posten i `facts.ALL` med `added_on=<listans läsdatum>` (fälten framgår av
   befintliga poster). Dit hör `forening=dict(...)`: skulden per kvm med sin nämnare,
   `matt="netto"` där årsredovisningen anger nettoskulden, och `kalla` som säger vad
   uppgiften vilar på. Nyproduktion utan bokslut läses ur kostnadskalkylen
   (`kalla="kostnadskalkyl"`, `docs/<slug>_kostnadskalkyl.pdf`): skulden är belåningen
   genom bostadsrättsytan, `andel_skuld_kr` lägenhetens rad i kolumnen *Lån per lgh*, och
   `rk` ur känslighetsanalysen; i `facts.DOCUMENT_COVERAGE` börjar första kolumnen då med
   "Kostnadskalkyl", så att den varken räknas som en årsredovisning eller som en som saknas.
   Säljs bostaden till fast pris sätts `fast_pris=True`. Står den inte i ett läst underlag får bostaden ingen
   föreningsjustering — skriv då `kalla="annons"` och inte en gissad siffra. Lägg också en rad i
   `facts.FORENINGSRISK`; det som inte går att läsa står som `None`, inte som en gissning. En bostad som fallit ur listan får i stället `active=False` och
   `left_list_on=<datum>`, och behåller allt annat; den försvinner då ur rangordningen och
   rapporten. Läs igenom den handskrivna prosan om bostäderna i listan och stryk jämförelser
   med den — namnet ska inte stå kvar någon annanstans än i den sålda tabellen och
   källförteckningen.
3. `python areas.py` för att hämta annonssidan och se Boolis områdeshierarki.
4. Välj fin och grov pool i `pools.py` – finpoolen på kvartersnivå, aldrig gatunivå – och lägg in
   objektet i `pools.OBJEKT_POOL`. Ny finpool placeras dessutom i `pool_regression.INNERSTAD`
   eller `EGNA`, som ett medvetet beslut och inte som bifang.
5. `python fetch_sold_prices.py` (bara nya pooler hämtas), sedan `python enrich.py`.
6. Graderna som ger bostaden dess plats — `light_rating` satt enligt ljusets bedömningsgrund,
   en rad i `_GREEN_RATING`, `facts.UTERUM` och `facts.ELDSTAD` (föreningens betyg räknas ur
   `forening`-fältet) — och en rad i `RANK_REASONS` som säger varför den står där den hamnade,
   en rad i `facts.RENOVERING` (tom lista om inget är slitet och prissatt; `RENOVERING_OKAND` om
   skicket inte går att bedöma),
   föreningsdokument till `docs/` och en rad i `facts.DOCUMENT_COVERAGE`. Klarar bostaden
   urvalet behövs dessutom tre bilder i `images/<slug>/` med bildtexter i `CAPTIONS`, en rad
   i `_FEE_ROWS` och gärna rader i budtabellens `_came` och checklistans `_check`. Klarar den
   inte urvalet trycks den bara i listan över bortvalda, och då behövs inga bilder – men
   underlaget hämtas, kontrolleras och bevaras precis som för de övriga. Spara också mäklarsidan som `raw/<slug>_<byrå>.html` – utan
   den kan objektets dokumentvalv aldrig kontrolleras, och `broker_documents.py` säger då "ingen sparad
   mäklarsida i raw/".
7. `python method_figures.py` och `python valuation.py <slug>` innan `python build_report.py`.
