# AGENTS.md

This file provides guidance to coding agents working in this repository.

## Vad projektet är

Ett engångsverktyg som producerar `Analys <bostad>.pdf` – en svensk köpanalys av **en enda
bostadsrätt** i Stockholm, åt en vän till uppdragsgivarna. Det här är grenen `friends`; på `main`
analyseras uppdragsgivarnas egen lista. Analysen körs med skillen
`.claude/skills/update-analysis/SKILL.md <booli-url>`, som säger i vilken ordning. Den här filen är **uppdraget och reglerna**. Två filer bär resten och
läses när uppgiften rör dem:

- `MODELL.md` – värderingsmodellen och föreningsbetyget i detalj, med skälen. **Läs den innan
  något ändras** i `valuation.py`, `association.py`, `rank_check.py`, `method_figures.py`,
  `pool_regression.py` eller `common/asking.py`.
- `src/common/REGLER.md` – reglerna som gäller båda analyserna på `main` (startdatumet, på begäran,
  sålda och utgångna, rapportens innehåll). Speglad byte för byte med husanalysen och därför
  orörd här: där den och den här filen säger olika gäller den här filen.

**Reglerna har inte automatiskt företräde framför koden.** Ibland har koden glidit från vad som
beställdes, ibland har den lärt sig något och bär motiveringen i en kommentar. Går de isär:
**säg till om motsägelsen och låt uppdragsgivaren avgöra** i stället för att tyst följa den ena.
Ändras en regel ändras koden och dokumentationen i samma veva.

**Vilken bostad det gäller** anges som skillens argument, bostadens adress på Booli, och sparas av
`python showings.py <url>` i `src/objekt.json`. `showings.selection()` och `showings.members()`
ger den bostaden och ingen annan, och det är dem varje skript frågar om vilka bostäder körningen
gäller. Uppdragsgivarnas egna bostäder står kvar i `facts.ALL`: de driver modellen och backtestet
men väljs aldrig. Den sparade listan på Booli, startdatumet och visningsloggen finns inte här.

Ren stdlib plus `reportlab` och `Pillow` (globalt installerade, Python 3.14, Windows). Ingen
paketfil, inget testramverk, ingen linter.

## Uppdraget

Uppdragsgivarna är ett par som planerar att köpa en bostadsrätt i Stockholmsområdet; rapporten på
den här grenen gäller en bostad som en vän till dem överväger. Vännens egna kriterier och
kontantinsats är okända, så parets kriterier står kvar som beskrivning av bostaden.

- **Riskerna analyseras för varje bostad**, nu och i framtiden, och föreningens finansiella
  styrka och skuld – ur årsredovisningen, energideklarationen och frågedokumenten på annonssidan,
  eller ur `Resources/`.
- **Rimligt pris räknas ur jämförbara slutpriser**, inte ur ett stadsdelssnitt (enskilda stråk
  ligger 15–40 % från snittet), och ur bostadens utgångspris läst genom vad de jämförbara gick
  för mot sina. Offentliga slutprissidor och Svensk Mäklarstatistik får användas när Boolis och
  Hemnets detaljer är låsta.
- **Ingen budget och ingen månadskostnad.** Maxbudet har ingen ram, och ingen månadskostnad räknas:
  vännens kontantinsats är okänd.
- **Att köpa för dyrt väger tyngre än att bli överbjuden** (beslut 2026-12-05): en bostad som
  köps över vad den är värd riskerar att säljas med förlust om några år. Modellen ska reagera när
  priserna vänder och inte bära momentum – ingen fast upptakt, inga gamla budpremier – och J höjs
  inte bara för att träffa de sålda bättre. Varje ändring av J eller maxbudet prövas därför också
  i en simulerad nedgång (`python backtest.py --downturn`, se `MODELL.md`).
- **Bostaden trycks oavsett mark och förening**: också på tomträtt, och också med föreningsbetyget
  Okänd (då med en varning före bud).
- **Det de söker**: mycket naturligt ljus, helst genom fönster mot ett öppet landskap; natur i
  utsikten; balkong eller terrass, helst stor; en eldstad eller möjlighet till en.
- **Renoveringar är inget hinder**: de är händiga, och renoveringsbehov räknas inte emot en bostad.

## Värderingsmodellen (detaljer och skäl i `MODELL.md`)

Priset redovisas i **två lager**: **bedömt slutpris** J_låg–J_hög (P25–P75, medianen är
*förväntat slutpris*) – vad marknaden sannolikt betalar; **maxbud** = J_hög – ingen budget, inget
påslag. **Motiverat värde** (`valuation.justified_value()`) trycks inte på den här grenen; det
räknas bara för föreningsavdraget i `method_figures.backtest()`. Vid **fast pris**
(`fast_pris=True`) finns inget maxbud: J vilar på jämförelserna ensamma, heter *bedömt
andrahandsvärde*, och det fasta priset prövas mot dess övre gräns.

Regler som inte får brytas:

- **Modellen är enda källan till J och maxbud.** Prosan resonerar men skriver
  inga egna prisintervall, värden eller maxbud – `build_report.check_prose()`
  (`FORBIDDEN_PHRASES`) avbryter bygget. Kostnader i kronor är tillåtna.
- **Alla konstanter skattas ur underlaget vid körning** och skrivs inte som tal i kod eller
  text; `method_figures.py` är enda källan till tal som beskriver materialet.
- **Urvalet av jämförelseobjekt är regler i koden** (`valuation.select()`), aldrig något som
  görs för hand vid insamlingen. Fin pool per objekt i `pools.OBJECT_POOL`; tidsfönstret ankras
  mot underlagets datahorisont (`valuation.data_horizon()`), inte mot klockan. Stegarna vidgar
  **tid före storlek** (`WINDOW_LADDER`, `BAND_LADDER`), högst `CAP` objekt, och **varje
  vidgning flaggas** i bostadens avsnitt.
- **Försäljningar i samma förening** väger fyra gånger så tungt när de är minst två
  (`valuation.same_association()`). En ensam försäljning väger dubbelt om den ligger inom ±15 % i
  storlek och redovisas annars vid sidan av. Föreningens adresser är handlästa ur dess handlingar
  (`facts.ASSOCIATION_ADDRESSES`), aldrig sökta ur texten.
- **Utgångsprisläsningen** väger hälften i J (`common/asking.py`, delad med husanalysen – ändra
  där och synka med `mirror.py`). Budgivningen läses bara av de senaste tre månaderna
  (`valuation.OVERBID_MAX_AGE`, beslut 2026-12-05).
- **Tidsfaktorn är materialets eget prisindex** (`method_figures.price_index()`,
  `common/time_index.py`, beslut 2026-12-05): kr/kvm mot poolens median, två månader bakåt, aldrig
  framskrivet förbi materialets sista månad. Ingen fast takt per månad – en sådan kan bara driva
  uppåt och håller J över marknaden när priserna vänder.
- **J lyfts inte för att de sålda gick över det** (beslut 2026-12-05): att köpa för dyrt väger
  tyngre än att bli överbjuden, och maxbudet följer J_hög. Provet mot de sålda värderar varje
  bostad per dagen den såldes (`valuation.value_of(..., as_of=)`).
- **Det vi inte vet räknas som noll med en flagga, aldrig tyst som medianen**: oläst förening
  (`kalla="annons"`), okänt underhållsår (`None`).
- **Bostadens egen renovering dras inte** (beslut 2026-12-02; R är borttagen här men finns kvar
  i husanalysen). Skicket når J bara genom utgångsprisläsningen; kostnaden står som prosa
  (`renovation`) i bostadens avsnitt. Tak, stammar, fasad och fönster är föreningens och ligger
  i föreningsavdraget.
- **Premien** är hälften av det J ligger över jämförelserna ensamma (`valuation.PREMIUM_SHARE`,
  beslut 2026-11-05); den dras i motiverat värde, inte i J, och når alltså inte rapporten här.
- **Föreningsavdraget** (`association.py`) är vår andel av skulden och det ofinansierade
  underhållet (`facts.MAINTENANCE`), mätt mot materialets median; det dras i motiverat värde,
  inte i J, och når alltså inte rapporten här. Föreningens ekonomi står i nyckeltalen och i
  betyget. Soliditeten är medvetet ute ur både pris och betyg.
- **Högt läge ger inget påslag.** Gatuplan och första våningen får ett avdrag var, samma för alla
  kvarter och aldrig ett påslag (beslut 2026-10-21, `method_figures.floors()`). Ljus och utblick
  når J genom utgångsprisläsningen.
- **En såld bostads egen affär rensas ur poolen** innan dess pris skattas (`valuation.without_own()`).

## Graderna

**Ingen rangordning görs här** – det finns en bostad. Graderna står i bandet under bilderna och i
faktarutan som beskrivning av bostaden, efter parets kriterier. Skalorna och vikterna nedan är
`main`s rangordning (`rank_check.py`), kvar som referens:

| Kriterium | Skala, bäst till sämst | Vikt | Poäng per steg |
|---|---|---|---|
| Ljus | Utmärkt, Mycket god, God, Måttlig, Mindre god | 6 | 1,5 |
| Natur i utsikten | Utmärkt, Mycket god, God, Måttlig, Svag | 4 | 1 |
| Föreningens betyg | Mycket stark, Stark, Medel, Svag (och Okänd), Mycket svag | 4 | 1 |
| Uterum | Stor terrass, Stor balkong, Balkong, Ingen | 3 | 1 |
| Områdets framtid | Mycket god, God, Neutral, Svag, Mycket svag | 2 | 0,5 |
| Eldstad | Fungerande, Möjlig, Ingen | 1,5 | ojämnt: Fungerande 1,5, Möjlig 1 |

- Lika poäng skiljs kriterium för kriterium i tabellens ordning – vid föreningen på betyget och
  sedan föreningens poäng (`association.score()`), Okänd efter Svag – och sist sluggen.
  Vikterna är ett val, inte en skattning.
- Natur som inte gått att bedöma räknas som Svag; ljus som inte gått att bedöma ställer
  bostaden sist.
- **Ljus** (`light_rating`) ur planritning och bilder: hur öppet det är framför fönstren, sedan
  väderstreck och fönsteryta. Våningen räknas bara så långt den friar utsikten.
- **Uterum och eldstad** (`facts.OUTDOOR_SPACE`, `facts.FIREPLACE`) läses för hand ur annonsens
  text, bilder och planritning, inte ur Boolis utrustningslista; skillnader förklaras i
  faktabasen (`rank_check.amenity_contradictions()`). Fransk balkong och gemensam takterrass är
  inget uterum. Nämner annonsen ingen eldstad är svaret Ingen.
- **Hiss är inget kriterium.**
- **Områdets framtid** (`common/neighbourhood.py`, beslut 2026-10-24) är summan av tre
  signaler: beslutad tunnelbana som för bostaden inom gångavstånd (0/+1), RegSO-områdets
  utveckling i inkomst och utbildning mot länets alla områden (−1/0/+1, men 0 där befolkningen
  vuxit med minst 30 % – nybyggen, inte en trend) och planerat byggande
  i närheten, läst för hand i `facts.NEIGHBOURHOOD_PLANS` (−1/0/+1). Underlaget hämtas av
  `fetch_neighbourhood.py` till `raw/omradesdata.json`. Betyget väger bara i rangordningen,
  aldrig i priset – det marknaden redan vet om området står i jämförelsepriserna. En okänd
  signal räknas som 0 och flaggas i avsnittet. Gränserna (800 m, 300 m, kvartilerna, 30 %) är val,
  som vikterna.
- **Föreningsbetyget** (`association.grade()`) väger risken runt väntevärdet – inte skulden en
  gång till. Skuld, ofinansierat underhåll och räntechock mäts mot materialets kvartiler, plus
  aviserad avgiftshöjning (`facts.ASSOCIATION_RISK`). Oläst skuld ger **Okänd**, som rangordnas
  som Svag. Betyg ur kostnadskalkyl eller ekonomisk plan märks *prognos*.

## Bostaden

`build_report.OBJECTS` är den bostad `showings.selection(ACTIVE)` ger. **Bygget stannar**, utan
`--override-guard`, om bostaden inte är analyserad (inte i `facts.ALL` som aktiv), om den är såld
eller om annonsen är borttagen (`sald` eller `borttagen` på den sparade annonssidan). Inget urval
görs: bostaden trycks oavsett mark och föreningsbetyg.

Bostaden behöver bilder (tre, eller så många som annonsen har), `CAPTIONS` och `_GREEN_RATING`;
`build_report.missing_per_property()` listar det som saknas.

## Rapporten

ReportLab, svenska, `Analys <bostadens namn>.pdf` i repo-roten.

1. **Kort svar** (`summary()`): datering och vaktens varningar (och förbigången vakt), varningen för
   en vändning när den senaste månadens försäljningar gått mer än 1 % under modellen
   (`method_figures.market_drift()`), att föreningen bär den tunga risken, och att marknaden betalar
   för ljuset men inte för höjden.
2. **Bostadens avsnitt** (`property_sections()`): förening, mäklare, nästa visning; tre bilder;
   bandet med graderna och prisraden – utgångspris, bedömt slutpris och maxbud (`verdict_band()`);
   fakta, nyckeltal, risker, prisbilden med jämförelserna och renoveringsbehovet. Är föreningen
   Okänd står en varning före bud.
3. **Bedömt mot verkligt slutpris** (`final_price_section()`): varje såld analyserad bostad mot
   modellen, utan kolumnerna för motiverat värde.

Provet mot de sålda och de skattade konstanterna redovisas av `python method_figures.py`.
Faktabasens prosa använder platshållare (`{dagar}`, `{j_golv}`, …) som
`build_report.fill_placeholders()` fyller.

## Kommandon

Allt körs ur `src/`. Alla hämtningar är separata skript; `build_report.py` rör aldrig nätet.

```
python showings.py <booli-url>         # väljer bostaden (src/objekt.json) och visar dess visningar
python build_report.py                 # bygger rapporten (huvudkommandot); --override-guard förbi vakten
python refresh_listings.py [slug]      # hämtar om bostadens annonssida; --dry-run, --unsold
python final_prices.py                 # slutpriser för utgångna bostäder; --missing, --import <katalog>
python broker_documents.py             # mäklarsidorna och nya dokument; --list-only, --dry-run
python document_set.py                 # dokumenten i docs/ och vad som är nytt; --acknowledge <slug>
python document_watch.py               # okontrollerade valv; --chrome <slug> [--found <typ>]
python fetch_sold_prices.py            # nya pooler, och körningens pooler äldre än 30 dagar; --status, --refresh <pool>, --import <katalog>
python areas.py | fetch_sold_prices.py [--widen 12 <pool>] | enrich.py [--missing] | source_manifest.py [--gaps | --set <fil> <url>]
python fetch_neighbourhood.py          # SCB:s RegSO, inkomst och utbildning, tunnelbanan (Områdets framtid)
```

Kontroll efter modelländringar (det närmaste tester som finns): `method_figures.py` (konstanter
och backtest), `valuation.py [slug]`, `pool_regression.py`, `association.py`, `backtest.py`,
`backtest.py --downturn [--turn 2026-08] [--fall 1.5]` (modellen i en simulerad nedgång),
`try_terms.py`.

## Underlaget och vakten

Dessa skydd finns för fel som redan har inträffat; motiveringen står i modulens docstring. Bryt
dem inte "tillfälligt".

- **Vakten** (`prebuild_check.py`) stoppar vid annonssidor äldre än 14 dagar, ett tillkommet
  oläst dokument, ett okontrollerat dokumentvalv, `DOCUMENT_COVERAGE` som säger "Saknas" om något
  i `docs/`, eller en slutprispool bakom ett tryckt pris som
  är äldre än 30 dagar (`common/sold_lists.STALE_DAYS`, beslut 2026-11-08; poolens ålder är
  `hamtad` i `raw/slutpriser.json`, aldrig dess senaste försäljning). Saknad eller fel
  annonssida, och jämförelseobjekt utan sin annonssida, är varningar.
  Ta inte bort vakten – använd `--override-guard`.
- **Ett tillkommet dokument lyfts** genom att föras in i `facts.py`, eller med
  `document_set.py --acknowledge <slug>` om det inte ändrade något. **Ett okontrollerat valv
  lyfts** genom en runda i Claude-in-Chrome och `document_watch.py --chrome`. Att hämtaren inte
  hittar länkar är aldrig ett besked om att dokument saknas.
- **Två fingerprints per objekt**: `fp_underlag` (vår avskrift) och `fp_kalla` (vad annonssidan
  säger, meningsfull först efter `refresh_listings.py`). Dokumentuppsättningen är en tredje axel
  och hashas inte in. Bara de aktiva klassas. Cachen ägs av `fingerprints.py`, eftersom
  `build_report.py` inte går att importera – hela modulen är ett bygge på modulnivå.
- **Skulden står två gånger** – `forening`-fältet och `key_figures` – och
  `association.check()` varnar när de glider isär. Ett härlett tal märks `harledd=True`.
- **`booli.fetch()` cachar utan utgångstid**; bara `refresh_listings.py` skriver över, och bara
  med en läsbar sida. `booli.PAUSE` (9 s) och `BACKOFF` sänks inte. Booli levererar sin data i
  två format (Pages Router och App Router) och cachen har båda; `booli.poster()` är enda stället
  som vet det.
- Boolis föreningssidor (`booli.se/bostadsrattsforening/<id>`, id i annonsens `housingCoop`) bär
  föreningens handlingar när mäklaren saknar valv; `accounts_year` följer handlingen.

## Konventioner

- **Koden är på engelska** (moduler, funktioner, variabler, konstanter). Kommentarer och
  docstrings på engelska eller svenska utan diakriter. Allt som når rapporten är korrekt svenska.
  Svenska namn som finns kvar är **data** – faktabasens fält (`forening`, `kalla`, `harledd`, …),
  JSON-filernas namn och fingerprintens lagrade nycklar (`_FINGERPRINT_FIELDS`) – och byts inte,
  eftersom det ändrar cachen eller hasharna.
- Docstrings förklarar *varför*, ofta med felet de infördes för att hindra. Håll den stilen.
- Skript gör `sys.stdout.reconfigure(encoding="utf-8")`, lägger `HERE` först i `sys.path` och
  importerar platt (`import pools`).
- **Sluggen** (`folkungagatan118`) är nyckeln överallt: `raw/obj/<slug>.html`,
  `images/<slug>/sel{1,2,3}.jpg` (bilderna hämtas för hand; `sel*_c.jpg` genereras – radera dem
  om originalen byts), `images/<slug>/gallery/` (annonsens alla bilder, som bygget sparar för
  varje bostad med eget avsnitt – `common/gallery.py`), `docs/<slug>_<typ>.pdf`,
  `pools.OBJECT_POOL`, cachen. `images/` är git-ignorerad och finns bara på den här datorn
  (uppdragsgivarens beslut 2026-10-22).
- Föreningsdokument i `src/docs/`, utdrag i `src/text/`, härkomst i `src/docs/kallor.json`
  (`source_manifest.py`; en lucka är `url: null`).
- `src/raw/`, `src/docs/` (utom `kallor.json`), `src/text/` och rapport-PDF:en i roten är
  git-ignorerade, borttagna ur hela historiken och finns bara på den här datorn
  (uppdragsgivarens beslut 2026-12-02). En ny klon kan inte bygga rapporten.
- `src/common/` speglas byte för byte med husanalysen (`common/mirror.py`): ändra båda.
- Att uppdatera analysen och att lägga till eller ta bort en bostad: se skillen.
