# Kontext och uppgift

Jag och min sambo planerar att köpa en lägenhet (bostadsrätt) i Stockholmsområdet. Listan på intressanta fastigheter följer.

För varje lägenhet ska du analysera:
- Risker, inklusiv möjliga problem nu eller i framtiden. Värdera föreningens finansiell styrka och skuld. Sök på årsredovisningen, energideklaration, frågedokument på annonssidan, alt `Resources` mappen.
- Rimligt pris räknas fram ur jämförbara slutpriser, inte ur ett stadsdelssnitt. Ett stadsdelssnitt döljer att enskilda stråk ligger 15–40 % över eller under det.

  1. **Delmarknad i två nivåer.** Varje objekt hör till en **fin** pool – kvarteret där bostaden faktiskt handlas – och en **grov** pool, stadsdelen. Den fina poolen ger jämförelseobjekten. Den grova beskriver marknadsläget och grupperar poolerna när marginalvärden skattas.

  2. **Urval ur poolen.** Jämförelseobjekt tas från objektets fina pool inom ett **tidsfönster** och ett **storleksband** runt bostadens boarea, med rumsantal inom ±1 rum. Båda är regler i koden och inget som tillämpas för hand när underlaget samlas in – annars glider underlaget och regeln isär utan att någon märker det.

     Bandet finns för att hålla nere extrapolationen: att räkna om en etta på 45 kvm till en fyra på 112 kvm med ett linjärt marginalvärde säger mer om formeln än om marknaden.

  3. **Två stegar, och bara så många steg som krävs.** Utgångsläget är sex månader och ±15 %. Ger det färre än 5 jämförelseobjekt vidgas först **tidsfönstret** till 12 och i sista hand 18 månader. Räcker inte heller det vidgas **storleksbandet** till ±25 % och i sista hand ±35 %.

     Ordningen är inte godtycklig: ett äldre slutpris går att räkna upp med tidsfaktorn och kostar bara precision, medan ett bredare band tar in bostäder som faktiskt är något annat än den vi värderar. Tid före storlek därför.

     När storleksbandet väl vidgas börjar tidsfönstret om på sex månader. Ordningen tid-före-storlek gäller inom varje band, inte över hela sökningen. Har bandet väl släppts efter är ett smalt fönster på det bredare bandet bättre än ett brett fönster på båda: bandet har då redan kostat det det kostar i jämförbarhet, och det finns ingen anledning att betala för åldern också.

     I en tunn delmarknad är det ofta bandet och inte fönstret som binder – där tar hela beståndet slut långt innan arton månader är nådda, och att vidga tiden hjälper då inte alls. Varje vidgning, av vilket slag det än är, ska flaggas i rapporten.

     **Tak på antalet jämförelseobjekt.** En pool kan ge tvåhundra träffar inom bandet, och de som ligger längst bort i storlek tillför mer brus än upplysning. Ta de närmaste – i första hand i storlek, i andra hand i tid – och inte fler än femton.

     **Försäljningar i samma hus.** En affär i samma trapphus har samma läge, hus, förening, epok och hiss som bostaden vi värderar; bara lägenheten skiljer. Finns minst två sådana väger de fyra gånger så tungt som en rad ur poolen i övrigt. Finns bara en redovisas den vid sidan av prisbilden utan att styra den: en enskild affär kan lika gärna spegla en ovanligt fin bostad som en ovanligt ivrig köpare, och underlaget säger inte vilket.

     Ger inte heller 18 månader och ±35 % minst 3 objekt, använd medianen ±5 % och skriv ut att underlaget är tunt.

  4. **Justering.** Varje jämförelseobjekt räknas om till bostadens egenskaper:

     **justerat pris = [ slutpris + Δboarea × k_boa + Δbyggnadsepok + Δutrustning ] × tidsfaktor × våningsfaktor × avgiftsfaktor × objektsfaktor**

     k_boa skattas med minstakvadratmetod på en poolad regression över jämförbara fina pooler – gemensamma lutningar, en konstant per pool – och inte per pool var för sig. Redovisa k-värdet, förklaringsgraden och hur stabil lutningen är när en pool i taget utelämnas.

     **Byggnadsepok** läses av ur materialets egna medianer per epok och tillämpas i steg, inte som en rät linje genom åren. Fallet är monotont men ojämnt: nästan platt mellan 1900 och 1960, brant mellan 1930 och 1990. En rät linje lägger därför på värde för varje år bakåt även inom en epok där marknaden inte gör någon skillnad alls, och ger ett hus från 1840 över en miljon mer än ett från 1889 fast båda handlas likadant.

     **Utrustning** – hiss, balkong, öppen spis – skattas ur de jämförelseobjekt där annonssidan redovisar den. Justeringen görs bara när både bostaden och jämförelseobjektet har en redovisad lista: källan anger vad som finns, inte vad som saknas, så en tom lista betyder *vet ej* och inte *inget*. Redovisa hur väl varje term är underbyggd – en egenskap som nästan alla objekt har identifieras ur ett fåtal motexempel och är därmed instabil.

     Våningsfaktorn bär det marknaden faktiskt betalar för våningsplan, vilket i det här materialet är ett avdrag för gatuplan och ingenting mer – se steg 6. Avgiftsfaktorn kapitaliserar skillnaden i månadsavgift – en låg avgift betalas för i priset. Objektsfaktorn är en dokumenterad procentsats för bestående egenskaper, skick och karaktär som inte ligger i någon annan term.

     **Alla konstanter i formeln skattas ur underlaget vid körning och skrivs inte som tal i koden eller i rapporttexten.** Ett tal som skattats en gång och sedan skrivits av åldras utan att något går sönder: nästa gång underlaget hämtas om säger koden en sak och materialet en annan, och ingenting säger ifrån.

  5. **Intervall.** J_låg = 25:e percentilen och J_hög = 75:e percentilen av de justerade beloppen; medianen redovisas som förväntat slutpris.

     Modellen är enda källan till J och till budtaket. Den löpande texten resonerar – vad som talar upp, vad som talar ned, vilka jämförelser som bär – men får inte innehålla egna prisintervall eller egna takbud. Annars trycker rapporten två olika svar på samma fråga i samma dokument, och det syns inte vid genomläsning. Kostnader i kronor (renovering, stambyte, underhåll) är inte prisbedömningar och berörs inte av regeln.

  6. **Preferenspåslag – en utsaga om oss, inte om bostaden.** J säger vad marknaden betalar. Högt läge är värt mer än så för oss, och vi är beredda att bjuda över marknaden för det: **+4 % på budtaket för översta våningen, +2 % för näst översta.**

     Påslaget läggs på **budtaket** och aldrig på J. De två ska hållas isär och redovisas var för sig, precis som husanalysen håller isär vad huset är värt från vad vi får bjuda.

     Notera att marknaden i underlaget **inte** betalar för höjd: medianpriset per kvadratmeter är platt från plan två och uppåt, och det enda som syns är ett avdrag för gatuplan. Det är goda nyheter och ska skrivas ut som sådana – vi konkurrerar inte med en budgivarskara som jagar samma egenskap, så påslaget är en beredskap vi sällan behöver använda snarare än en kostnad vi ska räkna med att ta.

  Slutpris sources: OK to use public slutpris pages + Svensk Mäklarstatistik if Booli/Hemnet sold-price detail is gated.
- Budtak: ta den övre gränsen för rimligt pris. Fortsätt så även om det överstiger vår budget. I en bostadsrätt äger man ytskiktet och inåt — tak, stammar, fasad och grund är föreningens. Kritisk renovering redovisas därför inte som ett avdrag på bostaden, utan fångas i bedömningen av föreningen: vår andel av kommande underhåll som inte täcks av yttre fond och sparande.

Mer kontext:
- Omgivning: Vi föredrar lägenheter som ger en grön/naturlig känsla när man tittar genom fönstrar. Gillar mycket ljus, t.ex. via sista/näst sista våning, eller vindvåning.
- Renoveringslust: Renoveringar är inte ett hinder: vi är ett händigt par som är bekväma med att renovera.
- Endast föreningar som äger marken, annars redovisa kort ändå, med motivering.
- Vår max budget för budet = 12m SEK. Vår kontantinsats är 5.7m SEK.

Skriv analysen på svenska i PDF dokument `Analys Lägenheter.pdf`. ReportLab libbet finns. Fastigheterna bör listas enligt deras slutliga rangordning.. Inkludera 3 bilder för varje fastighet, hämtat från byråns annonssida.

Om uppgiften kördes redan (PDF dokumenten existerar), ska analysen inte köras om för fastigheter som har ingen ändring i datat - använd befintlig data istället. De fastigheter som togs bort från listan bör inte längre inkluderas i rapporten, men deras underliggande data bör behållas. Rapportavsnitt som involverar flera fastigheter (t.ex. jämförelser) bör genereras på nytt.


# Annonser

## Folkungagatan 118, Södermalm

- https://www.booli.se/bostad/149202
- https://widerlov.se/bostader/folkungagatan-118

## Mjölnarvägen 26, Kvarnholmen

- https://www.booli.se/bostad/583143
- https://nestorfastighetsmakleri.se/objekt/nestor-fastighetsmakleri-mjolnarvagen-26-vindsvaning-med-tornrum-och-utsikt-over-djurgarden/

## Atlasgatan 11, Vasastan

- https://www.booli.se/annons/6234000
- https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/objekt/?objektID=3494999

## Robert Almströmsgatan 10, Vasastan

- https://www.booli.se/bostad/4206738
- https://www.notar.se/kopa-bostad/objekt/OBJ5P7XWKP2X298WJX5BV

## Katarina Bangata 33, Södermalm

- https://www.booli.se/annons/6044162
- https://www.erikolsson.se/homes/Lagenhet-2rum-Katarina-Bangata-33-Sodermalm-Stockholm-kommun-5993019

## Johannes Plan 1, Norrmalm

- https://www.booli.se/bostad/4095611
- https://www.behrer.se/objekt/johannes-plan-1/

## Bastugatan 55, Södermalm

- https://www.booli.se/annons/6221977
- https://www.ettmakleri.se/objekt/bastugatan-55-5-tr-sodermalm/

## Frejgatan 37, Vasastan

- https://www.booli.se/bostad/305588
- https://www.husmanhagberg.se/objekt/frejgatan-37-6tr-vasastan/OBJ5PGQBX536FVMTQFTB8

## Kvarngatan 22, Södermalm

- https://www.booli.se/annons/6171764
- https://aliciaedelman.se/bostad/lagenhet/kvarngatan-22-stockholm-obj5phkf5m3hcm9vxjtbp

## Nybrogatan 73A, Östermalm

- https://www.booli.se/bostad/687790
- https://www.fastighetsbyran.com/sv/sverige/till-salu/stockholms-lan/stockholms-stad/objekt/?objektID=3377723

## Heleneborgsgatan 38, Södermalm

- https://www.booli.se/annons/6245717
- https://www.bjurfors.se/sv/tillsalu/stockholm/stockholm/sodermalm-hogalid/heleneborgsgatan-38

## Tulegatan 25, Vasastan

- https://www.booli.se/annons/6251648
- https://edwardpartners.se/bostader/tulegatan-25

## Bellmansgatan 15, Södermalm

- https://www.booli.se/annons/6251849
- https://aliciaedelman.se/bostad/lagenhet/bellmansgatan-15-stockholm-obj5nxtknw3hcmcjm7hb7

## Hantverkargatan 81, Kungsholmen

- https://www.booli.se/bostad/419047
- https://nestorfastighetsmakleri.se/objekt/nestor-fastighetsmakleri-hantverkargatan-81-sekelskiftestrea-med-balkong-i-soder-och-kakelugn/

## Torstenssonsgatan 8, Östermalm

- https://www.booli.se/annons/6225824
- https://historiskahem.se/objekt/tillsalu-stockholm-ostermalm-torstenssonsgatan-8-OBJ5PDMCGX2TJLVJSC4BV

## Pipers väg 165, Bergshamra

- https://www.booli.se/annons/6251786
- https://www.bjurfors.se/sv/tillsalu/stockholm/solna/bergshamra/pipers-vag-165

## Disponentgatan 6, Lilla Essingen

- https://www.booli.se/bostad/588513
- https://www.erikolsson.se/homes/Lagenhet-3rum-Disponentgatan-6-Lilla-Essingen-Stockholm-kommun-6011186
