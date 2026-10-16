---
name: update-analysis
description: Uppdatera lägenhetsanalysen för en visningsperiod och bygg rapporten (`Analys Lägenheter <från> – <till>.pdf`), hela vägen från den sparade Booli-listan via annonssidor, dokumentvalv och faktabas till bygget, plus de bostäder uppdragsgivaren bett om oavsett visning. Kräver ett start- och ett slutdatum; tar också emot bostäder att lägga till eller ta bort på begäran. Använd när uppdragsgivaren ber att "uppdatera analysen", "köra om analysen", "update the analysis" eller "re-generate the report" utan att peka ut något särskilt.
argument-hint: <från YYYY-MM-DD> <till YYYY-MM-DD> [lägg till <URL> ...] [ta bort <bostad> ...]
disable-model-invocation: true
---

# Att uppdatera analysen

Blir du ombedd att **uppdatera analysen** — utan att något särskilt pekas ut — är det den här
ordningen som gäller, hela vägen. Uppdragsgivaren vet när den sparade listan har rört sig, men
inte när en mäklare har lagt upp en årsredovisning: den frågan är vår, och den ska aldrig behöva
ställas för hand.

Allt körs ur `src/`.

**Skillen kräver två datum**, start och slut, båda inräknade (uppdragsgivarens beslut
2026-10-11). Analysen gäller bara de bostäder i den sparade listan vars mäklare har en visning
inom perioden; rapporten heter `Analys Lägenheter <från> – <till>.pdf`. Saknas datumen, fråga
efter dem innan något annat görs — det är den enda frågan som ska ställas före steg 1. Ett datum
utan år gäller innevarande år; "tisdag 13 till måndag 19" är den närmaste sådana veckan framåt.

Därtill gäller analysen **bostäderna på begäran** i `facts.PA_BEGARAN` (uppdragsgivarens beslut
2026-10-16), med eller utan visning och med eller utan plats i listan — se *Bostäder på
begäran* nedan. Följer det med en `lägg till <URL>` eller `ta bort <bostad>` görs det först,
före steg 1; en borttagning går också att be om utan datum, och gäller då den sparade perioden.

## Hållning under körningen

- **Fråga inte om nya bostäder ska analyseras.** En bostad som står i den sparade listan men
  saknas i faktabasen får en minimal rad i `facts.EJ_ANALYSERADE` (slug, namn, `url_booli`,
  `added_on`). Har den visning i perioden — `python visning.py` säger det, och vakten stoppar på
  det — analyseras den hela vägen i samma körning, enligt *Att lägga till ett nytt objekt* i
  `../../../AGENTS.md`: posten flyttas till `facts.ALL`, med pooler, slutprishämtning,
  föreningsdokument och faktabastext. Bostäder utan visning i perioden analyseras inte. En bostad som fallit ur listan får `active=False` och
  `left_list_on=<listans läsdatum>`, också utan att frågas om. Behandla varje STOPP-rad från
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
- **Rapporten har ingen historik** (Task.md, `../../../AGENTS.md`): ny rapporttext formulerar nuläget
  ("står i listan", "är såld"), aldrig förändringen sedan förra körningen.

## Ordningen

1. **Läs om den sparade listan i Claude-in-Chrome** (`booli.se/sparade/bostader/836796`) och skriv
   av den till `src/lista.json` — se *Att läsa listan* nedan. Gör det varje gång, även när
   `lista.json` redan bär dagens datum, och fråga inte om det. Skriv inte in rader för hand — då
   kontrollerar avskriften bara sig själv. `python booli_list.py` visar vad som skiljer listan
   från faktabasen.
2. **`python refresh_listings.py`** — hämtar om annonssidorna i `raw/obj/` för hela listan, också
   de ej analyserade, och säger vad som rört sig hos källan. Det är annonssidorna som bär
   visningarna.
   Kör sedan **`python visning.py <från> <till>`**: den sparar perioden och listar bostäderna med
   visning i den, och bostäderna på begäran märkta PÅ BEGÄRAN. Varje rad märkt EJ ANALYSERAD är en
   arbetsuppgift (se ovan). Allt nedan gäller bara de bostäder den listar. Det här steget är också det som gör dokumentvalven kontrollpliktiga igen:
   liggaren i `document_watch.py` mäts mot annonssidans hämtdatum. Svarar Booli med 403, se
   *När Booli blockerar skripten* nedan.
3. **`python broker_documents.py`** — hämtar om mäklarsidorna för bostäderna i perioden, laddar
   ned det som saknas i `docs/` och stämplar de valv den faktiskt kunde läsa. För en bostad på
   begäran som inte finns på Booli är mäklarsidan den enda annonssidan: säger skriptet STOPP om
   den, se *Bostäder på begäran* nedan.
4. **`python document_watch.py`** — resten. Den listar de objekt som saknar ett bevakat dokument
   och vars valv ingen har öppnat sedan annonssidan hämtades om, och skriver ut vilka dokument som
   ska letas efter på varje sida. **Öppna dem i Claude-in-Chrome**, ladda ned det som finns till
   `docs/` (utdrag till `text/`), och kvittera rundan med
   `python document_watch.py --chrome <slug> [--fynd <typ> ...]`.

   Det här steget hoppas inte över för att mäklarsidan "såg likadan ut". Att hämtaren inte hittar
   några länkar är inte ett besked om att det inte finns några dokument — det är ett besked om att
   valvet ligger utom räckhåll för den. Mäklarspecifika knep (vilka valv som går att hämta
   direkt, BOM före `%PDF`, inloggningskrav, inskannade bokslut) står i projektets minne.
5. **`python document_set.py`** — vad som faktiskt tillkommit i `docs/`.
6. **Läs de nya dokumenten och för in dem i `facts.py`** — föreningsprosa, risker,
   `DOKUMENTLAGE` och det typade `forening`-fältet, som modellen räknar med, samt raden i
   `FORENINGSRISK` (räntekänslighet, kortfristig andel av lånen, aviserad höjning), som
   rangordningens föreningsbetyg räknar med. Ett bokslut som ändrar skulden ändrar priset, inte
   bara texten. Föranledde ett dokument ingen ändring kvitteras det med
   `python document_set.py --kvittera <slug>`; skriv inte om texten för syns skull.
7. **`python method_figures.py`** om underlaget rört sig, sedan **`python build_report.py`**. Vakten
   säger till om något av stegen ovan hoppades över. Urvalet — föreningsbetyg Medel eller bättre
   (inte Okänd) — räknas fram i bygget, och gäller inte bostäderna på begäran. Bostäder som
   klarar det och trycks för första gången saknar ofta bilder, `CAPTIONS` och `_FEE_ROWS`;
   bygget listar dem innan det börjar. Hämta bilderna (de ingår i nedladdningsfråga två) och
   skriv raderna. De som inte klarar urvalet behöver inga bilder. Bygg inte med `--forbiga-vakt` för att komma
   förbi ett stopp som hör till den här listan — förbigåendet trycks i rapporten.

Utgångna objekt står utanför samtliga steg: de hämtas inte om, deras valv är stängda och deras
underlag är fryst med flit.

## Bostäder på begäran

Uppdragsgivaren kan be om en bostad som perioden inte väljer (beslut 2026-10-16): en som står i
listan utan visning i perioden, eller en som inte står i listan alls — ofta en som bara finns
på byråns egen sida, eftersom Booli inte har fått den än. Den står i `facts.PA_BEGARAN` och
analyseras och trycks i varje körning tills uppdragsgivaren ber om att få den borttagen eller
den är såld. Regeln som är gemensam med husanalysen står i `src/common/requested.py`.

**Att lägga till** (`lägg till <URL>`; adressen är byråns sida eller Booli-sidan). Fråga inte
om den ska analyseras — det är vad begäran betyder.

- Analysera den hela vägen enligt *Att lägga till ett nytt objekt* i `../../../AGENTS.md`, med
  posten i `facts.ALL` och en rad `"<slug>": "<dagens datum>"` i `facts.PA_BEGARAN`. Den ska inte
  in i `lista.json` och inte i `facts.EJ_ANALYSERADE`.
- Finns den på Booli: `url_booli` som vanligt, och `refresh_listings.py` hämtar annonssidan.
- Finns den inte på Booli: `url_booli=None`, `url_agency` satt, och en lista `amenities` med
  Boolis egna nycklar (`"elevator"`, `"balcony"`, `"fireplace"`) avläst ur byråns annons — utan
  den värderas bostaden som om den saknade hiss och balkong. Pooler väljs för hand
  (`areas.py` har inget att läsa). Mäklarsidans HTML till `src/raw/<slug>_<byrå>.html` är då
  också bostadens annonssida: vakten och valvliggaren daterar den efter den filen.
- Nedladdningarna för den ingår i fråga ett, som för andra nya objekt.
- Urvalet på föreningens betyg gäller inte en bostad på begäran: den får eget avsnitt och plats i
  rangordningen oavsett betyg, och är föreningen Okänd trycks en varning i avsnittet. Den
  behöver därför alltid bilder, `CAPTIONS`, `_FEE_ROWS`, `RANK_REASONS` och `_GREEN_RATING`.
- Rapporten märker den "Tillagd på begäran", med "– inte på Booli" när det gäller, och räknar
  den för sig i inledningen. Det görs av bygget; skriv det inte i prosan.

**Att ta bort** (`ta bort <bostad>`, eller när den är såld). Fråga inte om det. Radera raden i
`facts.PA_BEGARAN`. Står bostaden i den sparade listan blir den en vanlig bostad i listan igen. Står
den inte där säger `booli_list.py` STOPP, och den får `active=False` och
`left_list_on=<dagens datum>` som vilken utgången bostad som helst — underlaget behålls.

**Såld.** En såld bostad på begäran tas bort enligt ovan; står den kvar i listan gäller sedan
listans vanliga regel för en såld bostad. En som finns på Booli syns såld där. En som inte
finns på Booli har ingen sådan källa: `broker_documents.py` säger STOPP när dess mäklarsida inte
går att läsa eller säger "såld" oftare än den sparade kopian. Det är en fråga till
uppdragsgivaren, inte ett besked — blir svaret ja, ta bort den enligt ovan.

## Att läsa listan

Listan ligger utanför repot och rör sig utan att en enda fil ändras, så en avskrift är färskvara
oavsett vad datumet säger. Sidan kräver inloggning och byggs med JavaScript: ett hämtskript får
en tom lista som ser ut som en tom lista och inte som ett fel. Den heter sedan 2026-09-29
"Christophe och Malinda lägenhet".

- Korten ligger som `a.object-card-link`. Plocka `href` (Booli-id:t är taljen), adress, område,
  pris, yta, rum, våning, avgift och skede.
- **Listan är paginerad, 35 kort per sida** (`?page=2`). Den sista bostaden på sida två ser
  annars ut som en bostad som fallit ur listan.
- Varje kort förekommer två gånger i DOM:en — dedupa på `href`. Sidan använder hårda mellanslag
  (U+00A0), som måste normaliseras före jämförelse med `lista.json`.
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
innan något annat planeras, och vänta hellre än att tvinga fram något.

Ta dig inte förbi utmaningen via Claude-in-Chrome: att låta webbläsaren ersätta det blockerade
skriptet är att kringgå botskyddet. Det gäller också en hämtloop (`fetch('/bostad/<id>')`) i en
booli.se-flik — den prövades i husanalysen 2026-10-06, och Booli strypte den. Går det inte att
vänta sparar uppdragsgivaren i stället sidorna själv (Ctrl+S, "Webpage, HTML only") till
Downloads. Uppdragsgivaren vill ha *allt* saknat underlag
hämtat, inte bara det som ändrar råd.

- Ta fram vilka sidor som behövs: nya objekt, sålda enligt listan, och aktiva vars listrad (pris,
  avgift, skede) skiljer sig från cachen i `raw/obj/`. Ge exakta URL:er ur `lista.json`s `href`
  — blanda inte ihop `/bostad/` och `/annons/` (en gissad `/bostad/` gav 404 för Roslagsgatan 37).
- Kör varje fil genom `sold.from_html()` och kontrollera adressen innan den flyttas till
  `raw/obj/<slug>.html`; töm Downloads på Booli-filerna efteråt.
- En **borttagen** annons `/bostad/<id>` visar Boolis värderingssida
  (`ResidenceWithSoldProperty`) med lägenhetens *förra* försäljning — cacha den inte, den läses
  som såld till ett gammalt pris. Flytta den till scratchpad.
- Filens mtime är hämtdatumet som vakten och `document_watch.py` räknar med.
