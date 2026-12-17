---
name: update-analysis
description: Analysera en enda bostadsrätt åt en vän och bygg rapporten (`Analys <bostad>.pdf`), hela vägen från bostadens annonssida på Booli via slutprispooler, dokumentvalv och faktabas till bygget. Kräver bostadens adress på Booli som argument. Använd när uppdragsgivaren ber att "analysera bostaden", "uppdatera analysen", "update the analysis" eller "re-generate the report" på grenen friends.
argument-hint: <booli-url>
disable-model-invocation: true
---

# Att analysera en bostad

Den här grenen (`friends`) analyserar **en enda bostad**, åt en vän till uppdragsgivarna. Vilken
bostad det gäller är skillens argument, bostadens adress på Booli
(`/update-analysis https://www.booli.se/bostad/632775`). Saknas adressen, fråga efter den innan
något annat görs — det är den enda frågan som ska ställas före steg 1.

Allt körs ur `src/`.

Ingen rangordning görs, inget urval och ingen månadskostnad räknas: rapporten är bostadens avsnitt
med *Kort svar* före och *Bedömt mot verkligt slutpris* efter (`AGENTS.md`, *Rapporten*). Bostaden
trycks oavsett mark och föreningsbetyg. Bygget stannar om den är såld eller om annonsen är
borttagen — säg det då till uppdragsgivaren, det finns inget att buda på.

Uppdragsgivarnas egna bostäder står kvar i `facts.ALL`. De driver modellen och backtestet men väljs
aldrig; deras annonssidor och valv hämtas inte om.

## Hållning under körningen

- **Fråga inte om bostaden ska analyseras.** Står den inte i `facts.ALL` analyseras den hela vägen
  i samma körning, enligt *Att lägga till ett nytt objekt* nedan. Behandla varje STOPP-rad från
  skripten och vakten som en arbetsuppgift, inte som ett vägval.
- **Nedladdningar: fråga samlat, i två omgångar.** Föreningsdokument som PDF till `src/docs/`,
  tre annonsbilder till `src/images/<slug>/sel1..3.jpg` och mäklarsidans HTML till
  `src/raw/<slug>_<byrå>.html` är underlaget analysen vilar på. Nedladdning kräver ändå ett
  uttryckligt ja per session, men ska inte pausa arbetet styckvis. Ställ **fråga ett före steg 2**,
  med samtliga nedladdningar (filnamn, källa, storlek), och **fråga två direkt efter valvrundan i
  steg 4**, med samtliga fynd.
- **Rapporten har ingen historik**: rapporttexten formulerar nuläget ("är såld", "har visning"),
  aldrig förändringen sedan förra körningen.

## Ordningen

1. **`python showings.py <url>`** — sparar bostaden i `src/objekt.json` och säger om den är
   analyserad. Säger den EJ ANALYSERAD, gör *Att lägga till ett nytt objekt* nedan innan steg 2;
   säger den EJ AKTIV, sätt posten aktiv igen (ta bort `active=False` och `left_list_on`).
2. **`python refresh_listings.py`** — hämtar om bostadens annonssida i `raw/obj/` och säger om
   något rört sig hos källan. Kör sedan **`python fetch_sold_prices.py`** och
   **`python enrich.py`**: slutprispoolen bakom bostaden förnyas när den är äldre än 30 dagar
   (`common/sold_lists.STALE_DAYS`). `--status` visar poolens ålder utan att hämta. En pool som
   inte gick att förnya stoppar bygget; en jämförelse som saknar sin annonssida efter `enrich.py`
   är bara en varning, men sidorna visas ändå i svaret med URL i klartext (se *När Booli blockerar
   skripten*). Svarar Booli med 403, se samma avsnitt.
3. **`python broker_documents.py`** — hämtar om mäklarsidan, laddar ned det som saknas i `docs/`
   och stämplar valvet om den faktiskt kunde läsa det.
4. **`python document_watch.py`** — säger om bostadens valv saknar ett bevakat dokument och inte
   har öppnats sedan annonssidan hämtades om, och vilka dokument som ska letas efter. **Öppna det
   i Claude-in-Chrome**, ladda ned det som finns till `docs/` (utdrag till `text/`), och kvittera
   rundan med `python document_watch.py --chrome <slug> [--found <typ> ...]`.

   Det här steget hoppas inte över för att mäklarsidan "såg likadan ut". Att hämtaren inte hittar
   några länkar är inte ett besked om att det inte finns några dokument — det är ett besked om att
   valvet ligger utom räckhåll för den. Mäklarspecifika knep (vilka valv som går att hämta
   direkt, BOM före `%PDF`, inloggningskrav, inskannade bokslut) står i projektets minne.
5. **`python document_set.py`** — vad som faktiskt tillkommit i `docs/`.
6. **Läs de nya dokumenten och för in dem i `facts.py`** — föreningsprosa, risker,
   `DOCUMENT_COVERAGE`, det typade `forening`-fältet och raden i `ASSOCIATION_RISK`
   (räntekänslighet, kortfristig andel av lånen, aviserad höjning), som föreningsbetyget räknar
   med. Föranledde ett dokument ingen ändring kvitteras det med
   `python document_set.py --acknowledge <slug>`; skriv inte om texten för syns skull.
7. **`python method_figures.py`** om underlaget rört sig, sedan **`python build_report.py`**. Vakten
   säger till om något av stegen ovan hoppades över; bygg inte med `--override-guard` för att komma
   förbi ett stopp som hör till den här listan — förbigåendet trycks i rapporten. Bygget sparar
   först annonsens alla bilder till `images/<slug>/gallery/` (utan att fråga, och det stoppar
   aldrig bygget), så de tre bilderna väljs därur och kopieras till `sel1..3.jpg`. Saknas bilder,
   `CAPTIONS` eller `_GREEN_RATING` listar bygget det innan det börjar.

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
att vänta på att bli tillfrågad: bostaden först, med exakt URL och adress på varje
rad – inte bara en filsökväg. **URL:en skrivs ut i klartext**, hela adressen synlig
(`https://www.booli.se/bostad/1234567  Gatan 1`), aldrig gömd bakom en länktext i Markdown:
uppdragsgivaren kopierar den till webbläsaren (beslut 2026-11-14, samma regel som i
husanalysen). Säg vilka sidor som ändrar bostadens tryckta tal och vilka som bara gör ett tal
säkrare. Erbjud samtidigt att i stället försöka igen senare med ett enda anrop; det är
uppdragsgivaren som väljer.

- Bostadens egen annonssida: ge URL:en exakt som den angavs — blanda inte ihop `/bostad/` och
  `/annons/` (en gissad `/bostad/` gav 404 för Roslagsgatan 37).
- **Slutprispoolernas sidor**: `fetch_sold_prices.py` skriver själv ut vilka sidor som återstår,
  per pool med exakt adress. Öppna adressen precis som den står – sidans egen adress tappar
  storleks- och rumsfiltret, och en sida med försäljningar utanför filtret vägras. Läs in dem med
  `python fetch_sold_prices.py --import <katalog>`: sidans `rel="canonical"` säger pool och
  sidnummer, så filnamnet spelar ingen roll. Når sidorna ännu inte en känd försäljning säger
  importen vilken sida som ska sparas härnäst.
- **Jämförelseobjektens sidor**: `enrich.py` skriver själv ut listan när sidor står kvar efter
  körningen, och `python enrich.py --missing` skriver ut den utan att hämta något – per bostad,
  med URL, adress och cachefilen `raw/jmf/<…>.html`. **Visa den listan i svaret med detsamma**,
  med URL i klartext och adress, i samma format och vid samma tillfälle som slutprissidorna. Det
  gäller också när det bara är en varning från `enrich.py` eller vakten, utan att Booli har
  blockerat. Ett antal eller en adress räcker inte (uppdragsgivarens beslut 2026-11-27: två
  saknade jämförelsesidor nämndes utan URL och fick frågas efter).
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

1. Lägg in posten i `facts.ALL` med `added_on=<dagens datum>` och `url_booli` exakt som den
   angavs (fälten framgår av befintliga poster). Dit hör `forening=dict(...)`: skulden per kvm
   med sin nämnare, `matt="netto"` där årsredovisningen anger nettoskulden, och `kalla` som säger
   vad uppgiften vilar på. Nyproduktion utan bokslut läses ur kostnadskalkylen
   (`kalla="kostnadskalkyl"`, `docs/<slug>_kostnadskalkyl.pdf`): skulden är belåningen
   genom bostadsrättsytan, `andel_skuld_kr` lägenhetens rad i kolumnen *Lån per lgh*, och
   `rk` ur känslighetsanalysen; i `facts.DOCUMENT_COVERAGE` börjar första kolumnen då med
   "Kostnadskalkyl", så att den varken räknas som en årsredovisning eller som en som saknas.
   Säljs bostaden till fast pris sätts `fast_pris=True`. Står skulden inte i ett läst underlag
   får bostaden ingen föreningsjustering — skriv då `kalla="annons"` och inte en gissad siffra.
   Lägg också en rad i `facts.ASSOCIATION_RISK`; det som inte går att läsa står som `None`, inte
   som en gissning. Har föreningen fler adresser än bostadens egen läggs de i
   `facts.ASSOCIATION_ADDRESSES`.
2. `python areas.py` för att hämta annonssidan och se Boolis områdeshierarki.
3. Välj fin och grov pool i `pools.py` – finpoolen på kvartersnivå, aldrig gatunivå – och lägg in
   objektet i `pools.OBJECT_POOL`. Ny finpool placeras dessutom i `pool_regression.INNER_CITY`
   eller `OWN`, som ett medvetet beslut och inte som bifang.
4. `python fetch_sold_prices.py` (bara nya pooler hämtas), sedan `python enrich.py`, och
   `python fetch_neighbourhood.py` för Områdets framtid (bostadens RegSO ur dess läge på
   annonssidan). Läs planerat byggande inom omkring 500 m i kommunens detaljplaner och för in
   det i `facts.NEIGHBOURHOOD_PLANS`; utan rad räknas signalen som 0 och flaggas.
5. Graderna i bandet — `light_rating` satt enligt ljusets bedömningsgrund, en rad i
   `_GREEN_RATING`, `facts.OUTDOOR_SPACE` och `facts.FIREPLACE` (föreningens betyg räknas ur
   `forening`-fältet) — föreningsdokument till `docs/`, en rad i `facts.DOCUMENT_COVERAGE`, tre
   bilder i `images/<slug>/` med bildtexter i `CAPTIONS`. Spara också mäklarsidan som
   `raw/<slug>_<byrå>.html` – utan den kan objektets dokumentvalv aldrig kontrolleras, och
   `broker_documents.py` säger då "ingen sparad mäklarsida i raw/".
6. `python method_figures.py` och `python valuation.py <slug>` innan `python build_report.py`.
