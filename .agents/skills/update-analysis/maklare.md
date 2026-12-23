# Mäklarnas dokumentvalv, bokslutens PDF:er och Nordrs webbpris

Uppslagsfakta för valvrundan (steg 4 i `SKILL.md`). Slå upp mäklaren; läs inte hela filen i varje
körning. Nya knep skrivs in här med datum. "Webbläsaren" är användarens egen, inloggade.

`broker_documents.links()` hittar bara länkar vars text eller typ den känner igen i levererad HTML.
Valven nedan missar den helt eller delvis, men de flesta går att hämta direkt när adressen är känd.

## Mäklare för mäklare

- **Behrer, Nestor**: `crm.fasad.eu/api/document/render/...`. Länkarna saknar `.pdf` men svarar med
  PDF utan inloggning. Nestors dokumentlista står i levererad HTML. (2026-09-28)
- **Bjurfors**: relativa `.pdf`-länkar i HTML; årsredovisningen kan heta `arsredovisning-2025.pdf`
  utan att typen känns igen. (2026-09-28)
- **BOSTHLM**: dokumenten står på flikadressen `/<id>/<slug>/fakta` som
  `crm.fasad.eu/api/document/render/...`, inte på huvudsidan. (2026-10-08)
- **Domus** (domusfast.se): sidan byggs helt med JavaScript. Dokument-fliken öppnar PDF:erna i en
  visare via `tzspgsfnlxksarkwkxfh.supabase.co/functions/v1/vitec-proxy-file?url=<Vitec-adress>`, som
  går att hämta direkt (Vitec-adressen själv svarar 401). Flera klick i rad fryser fliken: läs
  adressen ur iframe eller a efter ett klick i taget. (2026-10-11)
- **Edward & Partners**: Boolis `listingUrl` (connect-resolve.maklare.vitec.net) leder till
  edwardpartners.se. Flikarna Fakta, Förening och Dokument öppnas först när cookie-rutan avvisats.
  PDF:erna på `edwardpartners.winter.ax/vitec/<OBJ>/documents/` går att hämta direkt; bokslutet kan
  vara inskannat. Bilderna står i levererad HTML.
- **Erik Olsson**: Dokument-rutans "Öppna" länkar till `api.brkr.se/1/file/_F_ORG_T496_<nr>`
  (2026-10-23) eller `api.brkr.se/file/DOK…`, som går att hämta direkt. Länkarna finns bara i den
  JS-byggda sidan (läs dem i webbläsaren), och ordningen följer rutans rader. Bär sidans HTML bara
  `connect.maklare.vitec.net/File/GetFile?...fileId=<DOK-id>` (401): byt adress till
  `api.brkr.se/file/<DOK-id>` och behåll id:t (2026-10-11). Annars Boolis föreningssida. Bilderna
  ligger på `imagedelivery.net/<konto>/<id>/w=1600,quality=90,format=jpeg`, med id:n ur sidans HTML.
- **Ett Mäkleri**: `crm.fasad.eu/api/document/render/apartmentcooperativedocumentid/<nr>` i levererad
  HTML (knappklassen `em-detalj-dokument-knapp`), direkt hämtbart. (2026-11-03)
- **Fastighetsbyrån**: valvet ligger i en dragspelsruta "Dokument & länkar" som byggs med
  JavaScript; `media.fastighetsbyran.se/Fil/<nr>` går att hämta direkt. Sidan bär också nyckeltal,
  andelstal och renoveringshistorik i rutorna Förening och Byggnad: läs dem via `textContent`, inte
  `innerText` (stängda rutor). (2026-10-02)
- **HusmanHagberg**: valvet står i `__NEXT_DATA__` under `estate.details.advertiseOn.documents`, men
  länkarna (`connect.maklare.vitec.net/File/GetFile?customerId=...&fileId=...`) svarar 401. Sidan är
  så tung att webbläsarverktyget kan tappa fliken, och 2026-09-25 nekades det åtkomst till domänen.
  - Ta handlingarna från Boolis föreningssida, se nedan.
  - `association.finances` i samma blob har ofta nyckeltal ur det nyare bokslutet, "kontrollerat med
    styrelsen". Användbart som komplement, men märk det som mäklarens utdrag.
  - Bilder: `media.husmanhagberg.se/images/<kund>/<MED-id>-1410x940.jpg` fungerar; andra storlekar
    ger ibland 403 (336x224 alltid). Efter ett trettiotal hämtningar i följd svarar servern 403 på
    allt, så hämta planritningen tidigt.
- **Innerstad Mäkleri**: valvet bakom knappen DOKUMENT;
  `crm.fasad.eu/api/document/render/apartmentcooperativedocumentid/<nr>`, direkt hämtbart (bar bokslut
  2025 när Booli bar 2024). (2026-11-08)
- **Lilian & Co**: `lilianco.se/api/vitec/file/_F_ORG_T1226_<nr>/?ext=pdf` i levererad HTML. (2026-10-08)
- **Länsfast**: valvets knappar har ingen href. Patcha `window.fetch` i webbläsaren och klicka
  knapparna; anropen går till
  `app-lansfast-api.azurewebsites.net/api/Estates/GetPublicDocumentsForEstate?estateId=<guid>&documentId=_F_ORG_T572_<nr>`,
  direkt hämtbart, i den ordning knapparna klickas. Klicka alla i rutan: "Nya stadgar" kan ligga som
  egen knapp. Sidans adress fås ur `.../api/Estates/GetEstateUrl?guid=<guid>` (Booli-länken är en
  JS-omdirigering). Objektsbeskrivningen finns bara som bläddringsbroschyr
  (`epaper.webtopsolutions.com`): läs den med zoomad skärmbild. (2026-10-08, 2026-11-08)
- **Notar**: Dokument-fliken (bakom cookie-rutan) länkar till `notar-media.b-cdn.net/.../files/`,
  direkt hämtbart; bokslutet kan vara inskannat. Filnamnen (`_F_ORG_T493_<nr>.pdf`) står i sidans
  flight-data bredvid dokumentnamnet, utan fullständig adress:
  `notar-media.b-cdn.net/objects/<sista 16 tecknen av objekt-id>/files/S<kund>/<fil>`. Mappen är
  bildernas, och kundkoden syns i bildadresserna och i Boolis `listingUrl`. (2026-11-03)
- **SkandiaMäklarna**: dokumenten på `mspecsfiles2.blob.core.windows.net/0303/files/` går att hämta
  direkt men är namnlösa: identifiera dem efter innehåll.
- **Svensk Fast**: relativa `.pdf`-länkar i HTML, som Bjurfors. Dokumentadresserna svarar 404 på HEAD
  men 200 på GET, så mät inte storlek med HEAD.
- **Svenska Mäklarhuset**: länkarna står i levererad HTML som
  `?kowboy_document_view=<base64>&signature=...`, utan `.pdf`, så sidan rapporteras som
  okontrollerbar. (2026-09-24)
  - base64-värdet avkodas till en direkt, osignerad adress på
    `cdn-realestate.kowboy.se/v310/vitec/files/...pdf`. Skriv in den med
    `python source_manifest.py --set <fil> <url>`.
  - Proxysvaret börjar med en UTF-8-BOM (`EF BB BF`) före `%PDF`, så `common/pdf.save` avvisar det.
    Ta bort de tre byten, spara själv och kör `broker_documents._txt()` för utdraget.
  - Stadgarna är ofta inskannade utan textlager.
- **Södermäklarna**: länktexten "E deklaration" känns inte igen som energideklaration.
- **Tradition** (`tradition.maklarobjekt.se/vitec/document/...pdf`): svaret börjar med ett mellanslag
  före `%PDF`, så `common/pdf.save` avvisar det. Ta bort det och spara själv.
- **Vision**: `crm.fasad.eu/api/document/render/documentid/<nr>` i levererad HTML, utan länktext:
  identifiera efter innehåll. (2026-11-08)

## Boolis föreningssida

`booli.se/bostadsrattsforening/<housingCoop-id>` är vägen in när mäklarens valv kräver inloggning.
"Ladda ner" kräver själv inloggning på Booli (sedan 2026-11-08): en skriptad hämtning ser bara
`/konto?next=`. Läs länkarna i webbläsaren; `documents.bcdn.se/...pdf` går sedan att hämta direkt.
Bokslutet är ofta ett år äldre än mäklarens (Sköldgatan 5: 2024 mot 2025).

## Att läsa bokslut

- `pdftotext`-utdragen i `src/text/` blandar ihop kolumnerna i flerårsöversikter och lånenoter. Använd
  PyMuPDF (`import pymupdf`): gruppera `page.get_text("words")` per y-koordinat för radvis text, det
  läser tabellerna rätt.
- Inskannade bokslut saknar textlager: rendera sidan med `get_pixmap` till PNG och läs bilden.
- Teckensnitt kodade per sida (JM@Home-mallen, till exempel Brf Silouette) ger ett textlager som är
  skräp, och Nabo-mallen (Brf Ingemar 8) kan tappa en bokstav. Läs renderade sidor, och radera ett
  skräpigt utdrag i `text/`.
- `broker_documents._year_of()` tar årtalet ur adressen och kan ge fel filnamn (uppladdningsdatum,
  eller kundkoden S20182 som "2018"). Byt namn efter räkenskapsåret i dokumentet.

## Bilder

- Boolis CDN `bcdn.se/images/cache/<bild-id>_1440x960.jpg` ger byråns annonsbilder (id:n ur
  `Image`-posterna i `booli.poster()` på sidan i `raw/obj/`), lättare än byråsidorna.
- Ett bildvisningstillägg i webbläsaren kan fånga direkta bildadresser, så att skärmbilden nekas.
  Hämta då bilderna till en tillfällig katalog och läs dem där.
- Titta i `src/images/<slug>/` först; bilderna ligger under `src/`, inte i roten.

## Nordrs webbpris

I Nordrs projekt (till exempel Alkemisten, `alkemisten1904`) är priset som gäller **webbpriset**, i
panelen till höger i bostadsväljaren (3D-visaren, bara läsbar i webbläsaren). Det ligger 9–10 % under
kostnadskalkylens insats plus upplåtelseavgift, lika över projektets lägenheter (uppdragsgivaren
2026-10-16).

Sätt `asking_price` till webbpriset och skriv i en prisnot att kalkylen anger ett högre belopp. Skuld
("Lån per lgh"), `rk` och avgift tas ändå ur kalkylen: enligt dess avsnitt C justeras en ändrad
upplåtelseavgift mot aktiepriset, inte mot lånen.
