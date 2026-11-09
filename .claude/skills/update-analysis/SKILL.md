---
name: update-analysis
description: Uppdatera lägenhetsanalysen för en av de två sparade listorna (killer eller billiga) från ett startdatum och bygg rapporten (`Analys Killer lägenheter från <datum>.pdf` eller `Analys Billiga lägenheter från <datum>.pdf`), hela vägen från den sparade Booli-listan via annonssidor, visningslogg, dokumentvalv och faktabas till bygget — alla bostäder i listan med en visning från startdatumet eller som aldrig visats, plus de bostäder uppdragsgivaren bett om. Kräver listan (killer eller billiga) och ett startdatum, i dag eller senare; tar också emot bostäder att lägga till eller ta bort på begäran. Avslutas med de bostäder som legat 30 dagar eller mer på Booli, som förslag att ta bort ur listan. Använd när uppdragsgivaren ber att "uppdatera analysen", "köra om analysen", "update the analysis" eller "re-generate the report" utan att peka ut något särskilt.
argument-hint: <killer|billiga> <från YYYY-MM-DD> [add <URL> ...] [remove <bostad> ...]
disable-model-invocation: true
---

# Att uppdatera analysen

Blir du ombedd att **uppdatera analysen** — utan att något särskilt pekas ut — är det den här
ordningen som gäller, hela vägen. Uppdragsgivaren vet när den sparade listan har rört sig, men
inte när en mäklare har lagt upp en årsredovisning: den frågan är vår, och den ska aldrig behöva
ställas för hand.

Allt körs ur `src/`.

**Skillen kräver först en lista**: `killer` eller `billiga`, och inget annat (uppdragsgivarens
beslut 2026-10-23). Lägenheterna sparas i två listor på Booli – **Killer lägenheter**
(`booli.se/sparade/bostader/836796`), bostäder att bo i länge, och **Billiga lägenheter**
(`booli.se/sparade/bostader/876024`), billigare och troligen ett kortare köp – och varje körning
gäller en av dem, med samma analysregler, och ger en egen rapport. Saknas listan, eller är det
första argumentet något annat än de två orden, fråga efter den innan något annat görs och gör
ingenting dessförinnan – gissa den inte ur datumet eller ur förra körningen. Också en
borttagning utan datum kräver listan. Faktabasen, visningsloggen och jämförelsematerialet är
gemensamma; listan väljs med `python booli_list.py <lista>` (sparad i `src/korning.json`) och
gäller för varje skript efter, och varje lista har sin avskrift (`src/lista_<lista>.json`) och
sitt startdatum. "Den sparade listan" nedan betyder körningens lista.

**Skillen kräver ett startdatum** — ett obligatoriskt argument, inget slutdatum
(uppdragsgivarens beslut 2026-10-16; från 2026-10-11 gällde en visningsperiod med två datum).
Analysen gäller varje bostad i den sparade listan som har en visning från startdatumet, eller som
aldrig har visats: utan planerad visning, snart till salu eller till salu. En bostad är utanför
bara när alla dess visningar ligger före startdatumet; en visning från dagen räcker för att den
ska ingå, vad som än hölls före (uppdragsgivarens beslut 2026-10-20 — till dess avgjorde den
första visningen). Rapporten heter `Analys Killer lägenheter från <datum>.pdf` respektive
`Analys Billiga lägenheter från <datum>.pdf`. Saknas datumet, fråga efter det innan något annat
görs — det och listan är de enda frågorna som ska ställas före steg 1; anta inte dagens datum. Ett datum utan år gäller innevarande år; "tisdag 13" är den närmaste sådana dagen
framåt.

**Startdatumet är i dag eller senare** (uppdragsgivarens beslut 2026-10-20); `python showings.py`
vägrar ett passerat datum. Fråga då efter ett nytt, som när datumet saknas. Kravet gäller datumet
som anges, inte det sparade: en körning som passerar midnatt behåller sitt, och en borttagning
utan datum ger ut samma rapport under listans sparade startdatum, också när det har passerat.

Booli tar bort en visning ur annonsen när den är hållen, så vilka visningar en bostad haft läses ur
**visningsloggen** `src/visningslogg.json`, som `refresh_listings.py` och `showings.py` fyller på
vid varje körning. Den ska checkas in med resten.

Därtill gäller analysen **bostäderna på begäran** i `facts.ON_REQUEST` (uppdragsgivarens beslut
2026-10-16), visade eller inte och med eller utan plats i listan — se *Bostäder på
begäran* nedan. Följer det med en `add <URL>` eller `remove <bostad>` görs det först,
före steg 1; en borttagning går också att be om utan datum, och gäller då det sparade
startdatumet.

## Hållning under körningen

- **Fråga inte om nya bostäder ska analyseras.** En bostad som står i den sparade listan men
  saknas i faktabasen får en minimal rad i `facts.NOT_ANALYSED` (slug, namn, `url_booli`,
  `added_on`). Ingår den från startdatumet — `python showings.py` säger det, och vakten
  stoppar på det — analyseras den hela vägen i samma körning, enligt *Att lägga till ett nytt objekt*
  nedan: posten flyttas till `facts.ALL`, med pooler, slutprishämtning,
  föreningsdokument och faktabastext. Bostäder som bara visats före startdatumet analyseras inte. En bostad som fallit ur båda listorna får `active=False` och
  `left_list_on=<listans läsdatum>`, också utan att frågas om — se steg 1 om den andra listan. Behandla varje STOPP-rad från
  `booli_list.py` och vakten som en arbetsuppgift, inte som ett vägval. (2026-09-19, när fem
  bostäder tillkommit, valde uppdragsgivaren "analysera alla fem nu" framför att bygga utan
  dem — frågan pausade uppdraget i onödan.)
- **Nedladdningar: fråga samlat, i två omgångar.** Föreningsdokument som PDF till `src/docs/`,
  tre annonsbilder per objekt till `src/images/<slug>/sel1..3.jpg` och mäklarsidans HTML till
  `src/raw/<slug>_<byrå>.html` är önskade — de är underlaget analysen vilar på, och har
  godkänts varje gång de frågats om. Nedladdning kräver ändå ett uttryckligt ja per session,
  men ska inte pausa arbetet styckvis. Ställ **fråga ett före steg 2**, med samtliga
  nedladdningar för nya objekt (filnamn, källa, storlek), och **fråga två direkt efter
  valvrundan i steg 4**, med samtliga fynd. Två frågor är normalt: valvrundan hittar
  regelbundet dokument hos *andra* objekt än de nytillkomna (2026-09-20 visade Kungsgatan 86:s
  årsredovisning att föreningen sitter på tomträtt).
- **Rapporten har ingen historik** (`src/common/REGLER.md`, *Rapporten*): ny rapporttext formulerar nuläget
  ("står i listan", "är såld"), aldrig förändringen sedan förra körningen.

## Ordningen

1. **Läs om körningens lista i Claude-in-Chrome** (`booli.se/sparade/bostader/836796` för
   `killer`, `booli.se/sparade/bostader/876024` för `billiga`) och skriv av den till
   `src/lista_<lista>.json` — se *Att läsa listan* nedan. Gör det varje gång, även när
   avskriften redan bär dagens datum, och fråga inte om det. Skriv inte in rader för hand — då
   kontrollerar avskriften bara sig själv. **`python booli_list.py <lista>`** väljer listan för
   resten av körningen och visar vad som skiljer den från faktabasen.
   Säger den att en aktiv bostad inte står i någon av listorna, och den andra listans avskrift
   inte är läst i dag, läs om också den andra listan och skriv av den till sin fil innan
   `active=False` sätts: bostaden kan ha flyttats dit, och då är den kvar. I övrigt behöver
   bara körningens lista läsas.
2. **`python refresh_listings.py`** — hämtar om annonssidorna i `raw/obj/` för hela körningens
   lista, också de ej analyserade, och säger vad som rört sig hos källan. Det är annonssidorna som bär
   visningarna, och skriptet för in dem i visningsloggen.
   Kör sedan **`python showings.py <från>`**: den sparar listans startdatum, loggar visningarna och
   listar bostäderna i urvalet med deras visningar från dagen ("ingen visning planerad" när de
   saknas), bostäderna på begäran märkta PÅ BEGÄRAN, och de som bara visats före dagen och därför är
   utanför. Varje rad märkt EJ ANALYSERAD är en arbetsuppgift (se ovan). Allt nedan gäller bara
   de bostäder i urvalet. Skriptet skriver sist ut bostäderna som legat 30 dagar eller mer på
   Booli — spara listan till slutet (steg 9). Det här steget är också det som gör dokumentvalven kontrollpliktiga igen:
   liggaren i `document_watch.py` mäts mot annonssidans hämtdatum. Svarar Booli med 403, se
   *När Booli blockerar skripten* nedan.
   Kör sist **`python fetch_sold_prices.py`** och **`python enrich.py`**: slutprispoolerna bakom
   varje bostad som trycks med pris – i urvalet, bortvald eller på begäran – förnyas när de är
   äldre än 30 dagar (uppdragsgivarens beslut 2026-11-08; gränsen är
   `common/sold_lists.STALE_DAYS`), stegvis tills sidorna når en försäljning poolen redan har.
   `--status` visar varje pools ålder utan att hämta. En pool som inte gick att förnya stoppar
   bygget; en jämförelse som saknar sin annonssida efter `enrich.py` är bara en varning. Steget
   ligger efter `showings.py`, eftersom det är startdatumet som säger vilka pooler körningen
   använder.
3. **`python broker_documents.py`** — hämtar om mäklarsidorna för bostäderna i urvalet, laddar
   ned det som saknas i `docs/` och stämplar de valv den faktiskt kunde läsa. För en bostad på
   begäran som inte finns på Booli är mäklarsidan den enda annonssidan: säger skriptet STOPP om
   den, se *Bostäder på begäran* nedan.
4. **`python document_watch.py`** — resten. Den listar de objekt som saknar ett bevakat dokument
   och vars valv ingen har öppnat sedan annonssidan hämtades om, och skriver ut vilka dokument som
   ska letas efter på varje sida. **Öppna dem i Claude-in-Chrome**, ladda ned det som finns till
   `docs/` (utdrag till `text/`), och kvittera rundan med
   `python document_watch.py --chrome <slug> [--found <typ> ...]`.

   Det här steget hoppas inte över för att mäklarsidan "såg likadan ut". Att hämtaren inte hittar
   några länkar är inte ett besked om att det inte finns några dokument — det är ett besked om att
   valvet ligger utom räckhåll för den. Mäklarspecifika knep (vilka valv som går att hämta
   direkt, BOM före `%PDF`, inloggningskrav, inskannade bokslut) står i projektets minne.
5. **`python document_set.py`** — vad som faktiskt tillkommit i `docs/`.
6. **Läs de nya dokumenten och för in dem i `facts.py`** — föreningsprosa, risker,
   `DOCUMENT_COVERAGE` och det typade `forening`-fältet, som modellen räknar med, samt raden i
   `ASSOCIATION_RISK` (räntekänslighet, kortfristig andel av lånen, aviserad höjning), som
   rangordningens föreningsbetyg räknar med. Ett bokslut som ändrar skulden ändrar priset, inte
   bara texten. Föranledde ett dokument ingen ändring kvitteras det med
   `python document_set.py --acknowledge <slug>`; skriv inte om texten för syns skull.
7. **`python final_prices.py`** — slutpriserna för bostäder som lämnat listan. Läser högst 20
   sidor och stannar vid första nekande svar; det som inte hanns med tas nästa körning, utan att
   frågas om. Svarar Booli med 403 är skriptets lista över olästa sidor underlaget i *När Booli
   blockerar skripten*: sparas de för hand läses de in med `python final_prices.py --import
   <katalog>`, som flyttar en bevisad försäljning på plats och lämnar övriga sidor kvar. Reglerna
   står i `src/common/REGLER.md`, *Slutpriser*.
8. **`python method_figures.py`** om underlaget rört sig, sedan **`python build_report.py`**. Vakten
   säger till om något av stegen ovan hoppades över. Urvalet — föreningen äger marken och har
   betyget Medel eller bättre (inte Okänd) — räknas fram i bygget; betygskravet gäller inte
   bostäderna på begäran. Bostäder som klarar det och trycks för första gången saknar ofta
   bilder och `CAPTIONS`;
   bygget listar dem innan det börjar. Dessförinnan sparar bygget annonsens alla bilder till
   `images/<slug>/gallery/` för varje bostad med eget avsnitt, så de tre bilderna väljs därur och
   kopieras till `sel1..3.jpg`. Galleriet hämtas utan att fråga (uppdragsgivarens beslut
   2026-10-22) och stoppar aldrig bygget. Skriv sedan raderna. De som inte klarar urvalet behöver inga bilder. Bygg inte med `--override-guard` för att komma
   förbi ett stopp som hör till den här listan — förbigåendet trycks i rapporten.
   Rangordningstabellen, rapportens första tabell över bostäderna, har en kolumn **Visning**
   som bygget fyller ur annonssidan; den skrivs inte för hand.
9. **Avsluta svaret till uppdragsgivaren med bostäderna i körningens lista som legat 30 dagar
   eller mer på Booli** (uppdragsgivarens beslut 2026-10-16), som `python showings.py` skriver
   ut sist: adress och hur länge, och för de som redan är utanför när de visades. Föreslå att de
   tas bort ur den sparade listan. Skälet: visningsloggen ser inte en visning som annonserats och hållits
   mellan två körningar, så en bostad som legat länge kan ha visats utan att loggen vet det. Ta
   inte bort något ur listan själv, och gör det inte till en fråga som pausar arbetet — det är
   ett förslag i slutet.

Utgångna objekt står utanför samtliga steg utom slutprissteget (steg 7): de hämtas inte om för
något annat, deras valv är stängda och deras underlag är fryst med flit.

## Bostäder på begäran

Uppdragsgivaren kan be om en bostad, i en körning över en av listorna, som startdatumet inte väljer (beslut 2026-10-16): en som står
i listan men visades före startdatumet, eller en som inte står i listan alls — ofta en som bara finns
på byråns egen sida, eftersom Booli inte har fått den än. Den står i `facts.ON_REQUEST` och
analyseras och trycks i varje körning tills uppdragsgivaren ber om att få den borttagen eller
den är såld. Regeln som är gemensam med husanalysen står i `src/common/requested.py`.

**Att lägga till** (`add <URL>`; adressen är byråns sida eller Booli-sidan). Fråga inte
om den ska analyseras — det är vad begäran betyder.

- Analysera den hela vägen enligt *Att lägga till ett nytt objekt* nedan, med
  posten i `facts.ALL` och en rad `"<slug>": dict(asked_on="<dagens datum>", lista="<lista>")` i
  `facts.ON_REQUEST`, med körningens lista: den trycks bara i den listans rapport. Den ska inte
  in i någon `lista_<lista>.json` och inte i `facts.NOT_ANALYSED`.
- Finns den på Booli: `url_booli` som vanligt, och `refresh_listings.py` hämtar annonssidan.
- Finns den inte på Booli: `url_booli=None`, `url_agency` satt, och en lista `amenities` med
  Boolis egna nycklar (`"elevator"`, `"balcony"`, `"fireplace"`) avläst ur byråns annons — utan
  den värderas bostaden som om den saknade hiss och balkong. Pooler väljs för hand
  (`areas.py` har inget att läsa). Mäklarsidans HTML till `src/raw/<slug>_<byrå>.html` är då
  också bostadens annonssida: vakten och valvliggaren daterar den efter den filen.
- Nedladdningarna för den ingår i fråga ett, som för andra nya objekt.
- Urvalet på föreningens betyg gäller inte en bostad på begäran: den får eget avsnitt och plats i
  rangordningen oavsett betyg, och är föreningen Okänd trycks en varning i avsnittet. Kravet på
  att föreningen äger marken gäller däremot också den. Den behöver därför alltid bilder,
  `CAPTIONS`, `RANK_REASONS` och `_GREEN_RATING`, om den inte står på tomträtt.
- Rapporten märker den "Tillagd på begäran", med "– inte på Booli" när det gäller, och räknar
  den för sig i inledningen. Det görs av bygget; skriv det inte i prosan.

**Att ta bort** (`remove <bostad>`, eller när den är såld). Fråga inte om det. Radera raden i
`facts.ON_REQUEST`. Står bostaden i någon av de sparade listorna blir den en vanlig bostad i den igen. Står
den inte i någon av dem säger `booli_list.py` STOPP, och den får `active=False` och
`left_list_on=<dagens datum>` som vilken utgången bostad som helst — underlaget behålls.

**Såld.** En såld bostad trycks inte, varken i listan eller på begäran — `showings.py` släpper
den. En såld bostad på begäran tas dessutom bort enligt ovan. En som finns på Booli syns såld där. En som inte
finns på Booli har ingen sådan källa: `broker_documents.py` säger STOPP när dess mäklarsida inte
går att läsa eller säger "såld" oftare än den sparade kopian. Det är en fråga till
uppdragsgivaren, inte ett besked — blir svaret ja, ta bort den enligt ovan.

## Att läsa listan

Listan ligger utanför repot och rör sig utan att en enda fil ändras, så en avskrift är färskvara
oavsett vad datumet säger. Sidan kräver inloggning och byggs med JavaScript: ett hämtskript får
en tom lista som ser ut som en tom lista och inte som ett fel. Killer-listan heter på Booli sedan
2026-09-29 "Christophe och Malinda lägenhet". Avskriftens `namn` är listans namn som sidan visar
det och `url` listans adress; `booli_list.py` stoppar när adressen inte är den listans.

- Korten ligger som `a.object-card-link`. Plocka `href` (Booli-id:t är taljen), adress, område,
  pris, yta, rum, våning, avgift och skede.
- **Listan är paginerad, 35 kort per sida** (`?page=2`). Den sista bostaden på sida två ser
  annars ut som en bostad som fallit ur listan.
- Varje kort förekommer två gånger i DOM:en — dedupa på `href`. Sidan använder hårda mellanslag
  (U+00A0), som måste normaliseras före jämförelse med avskriften.
- Ett kort med skede **Borttagen** saknar `a.object-card-link` och räknas inte av kortsökningen;
  jämför antalet "Sparad …"-rader mot rubriken.
- Ett sålt kort visar "Slutpris" överst och bara datumet sist: avskriv skedet som
  `Slutpris <datum>` med tom `avgift`.
- **Rubriken räknar konsekvent en bostad mer** än sidans egen data (2026-10-01: 53 mot 52;
  2026-10-02: 57 mot 56). Kontrollera mot `totalCount` i sidans HTML och mot "Sparad …"-raderna;
  stämmer de två är avskriften hel. Skriv rubrikens tal i `antal_rubrik` och förklaringen i `anm`.
- JS-verktygets utdata kapas vid ungefär 1000 tecken, men `get_page_text` gör det inte: lägg det
  som ska läsas i ett nyskapat `<article>` först i `body` och läs det med `get_page_text`
  (fungerar på Booli och mäklarsidor). Diffa annars mot befintlig avskrift i sidan i stället för
  att skriva ut alla rader.

## När Booli blockerar skripten

2026-09-29–30 svarade booli.se varje skriptat anrop (även startsidan) med en Cloudflare-utmaning:
HTTP 403, `Cf-Mitigated: challenge`, "Just a moment…". Det slår ut `refresh_listings.py`,
`areas.py`, `fetch_sold_prices.py` och `enrich.py`; mäklarsidor och dokument påverkas inte.
Blocket var tillfälligt — 2026-10-01 gick skripten igenom igen — så **testa med ett enda anrop**
innan något annat planeras, och vänta hellre än att tvinga fram något. Ett block kan också komma
mitt i en körning: 2026-11-01 släppte Booli igenom ett femtontal sidor åt `enrich.py` och
blockerade sedan igen.

Ta dig inte förbi utmaningen via Claude-in-Chrome: att låta webbläsaren ersätta det blockerade
skriptet är att kringgå botskyddet. Det gäller också en hämtloop (`fetch('/bostad/<id>')`) i en
booli.se-flik — den prövades i husanalysen 2026-10-06, och Booli strypte den. I stället sparar
uppdragsgivaren sidorna själv (Ctrl+S, "Webpage, HTML only") till Downloads (beslut 2026-11-01).
Uppdragsgivaren vill ha *allt* saknat underlag hämtat, inte bara det som ändrar råd.

**Visa listan över sidorna som saknas så snart ett skript har blockerats**, i svaret och utan
att vänta på att bli tillfrågad: per bostad, de aktiva först, med exakt URL och adress som
klickbara rader – inte bara en filsökväg. Säg vilka bostäders tryckta tal sidorna ändrar (de i
urvalet) och vilka som bara gör ett tal säkrare (de bortvalda, och de utgångna, som bara bär
backtestet). Erbjud samtidigt att i stället försöka igen senare med ett enda anrop; det är
uppdragsgivaren som väljer.

- Ta fram vilka sidor som behövs: nya objekt, sålda enligt listan, och aktiva vars listrad (pris,
  avgift, skede) skiljer sig från cachen i `raw/obj/`. Ge exakta URL:er ur avskriftens `href`
  — blanda inte ihop `/bostad/` och `/annons/` (en gissad `/bostad/` gav 404 för Roslagsgatan 37).
- **Slutprispoolernas sidor**: `fetch_sold_prices.py` skriver själv ut vilka sidor som återstår,
  per pool med exakt adress. Öppna adressen precis som den står – sidans egen adress tappar
  storleks- och rumsfiltret, och en sida med försäljningar utanför filtret vägras. Läs in dem med
  `python fetch_sold_prices.py --import <katalog>`: sidans `rel="canonical"` säger pool och
  sidnummer, så filnamnet spelar ingen roll. Når sidorna ännu inte en känd försäljning säger
  importen vilken sida som ska sparas härnäst.
- **Jämförelseobjektens sidor**: `enrich.py` skriver själv ut listan när sidor står kvar efter
  körningen, och `python enrich.py --missing` skriver ut den utan att hämta något – per bostad,
  med URL, adress och cachefilen `raw/jmf/<…>.html`.
- Kontrollera varje sparad fil innan den flyttas: Booli-id:t ur sidans `rel="canonical"` ska
  vara den efterfrågade URL:en och adressen ur `booli.poster()` jämförelseobjektets (eller
  bostadens). En annonssida flyttas till `raw/obj/<slug>.html`, en jämförelsesida till sin
  cachefil, och `python enrich.py` läser den därifrån utan att fråga Booli. Bygg sedan om. Töm
  Downloads på Booli-filerna efteråt (flytta dem till scratchpad).
- En jämförelsesida `/annons/<id>` som Booli märkt **Borttagen** (`Listing` utan pris) är samma
  lägenhet och duger: den ger avgift, byggår och utrustning men inget utgångspris, så
  jämförelseobjektet står utanför utgångsprisläsningen.
- En **borttagen** annons `/bostad/<id>` visar Boolis värderingssida
  (`ResidenceWithSoldProperty`) med lägenhetens *förra* försäljning — cacha den inte, den läses
  som såld till ett gammalt pris. Flytta den till scratchpad.
- Filens mtime är hämtdatumet som vakten och `document_watch.py` räknar med.

## Att lägga till ett nytt objekt

En bostad på begäran (`facts.ON_REQUEST`) följer samma steg utom det första: den behöver ingen
rad i listan, och finns den inte på Booli hoppas steg 3 över och poolerna väljs för hand. Se
*Bostäder på begäran* ovan.

1. Läs om körningens lista i Claude-in-Chrome och skriv av den till `src/lista_<lista>.json` —
   skriv inte in raden för hand, då kontrollerar avskriften bara sig själv. `python booli_list.py` visar
   vad som skiljer listan från faktabasen.
2. Är bostaden bara visad före startdatumet räcker en minimal rad i `facts.NOT_ANALYSED`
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
   `facts.ASSOCIATION_RISK`; det som inte går att läsa står som `None`, inte som en gissning. Har föreningen
   fler adresser än bostadens egen läggs de i `facts.ASSOCIATION_ADDRESSES`. En bostad som fallit ur listan får i stället `active=False` och
   `left_list_on=<datum>`, och behåller allt annat; den försvinner då ur rangordningen och
   rapporten. Läs igenom den handskrivna prosan om bostäderna i listan och stryk jämförelser
   med den — namnet ska inte stå kvar någon annanstans i prosan.
3. `python areas.py` för att hämta annonssidan och se Boolis områdeshierarki.
4. Välj fin och grov pool i `pools.py` – finpoolen på kvartersnivå, aldrig gatunivå – och lägg in
   objektet i `pools.OBJECT_POOL`. Ny finpool placeras dessutom i `pool_regression.INNER_CITY`
   eller `OWN`, som ett medvetet beslut och inte som bifang.
5. `python fetch_sold_prices.py` (bara nya pooler hämtas), sedan `python enrich.py`, och
   `python fetch_neighbourhood.py` för Områdets framtid (bostadens RegSO ur dess läge på
   annonssidan). Läs planerat byggande inom omkring 500 m i kommunens detaljplaner och för in
   det i `facts.NEIGHBOURHOOD_PLANS`; utan rad räknas signalen som 0 och flaggas.
6. Graderna som ger bostaden dess plats — `light_rating` satt enligt ljusets bedömningsgrund,
   en rad i `_GREEN_RATING`, `facts.OUTDOOR_SPACE` och `facts.FIREPLACE` (föreningens betyg räknas ur
   `forening`-fältet) — och en rad i `RANK_REASONS` som säger varför den står där den hamnade,
   en rad i `facts.RENOVATION` (tom lista om inget är slitet och prissatt; `RENOVATION_UNKNOWN` om
   skicket inte går att bedöma),
   föreningsdokument till `docs/` och en rad i `facts.DOCUMENT_COVERAGE`. Klarar bostaden
   urvalet behövs dessutom tre bilder i `images/<slug>/` med bildtexter i `CAPTIONS`. Klarar
   den inte urvalet trycks den bara i tabellen över bortvalda, och då behövs inga bilder – men
   underlaget hämtas, kontrolleras och bevaras precis som för de övriga. Spara också mäklarsidan som `raw/<slug>_<byrå>.html` – utan
   den kan objektets dokumentvalv aldrig kontrolleras, och `broker_documents.py` säger då "ingen sparad
   mäklarsida i raw/".
7. `python method_figures.py` och `python valuation.py <slug>` innan `python build_report.py`.
