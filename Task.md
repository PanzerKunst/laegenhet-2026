# Kontext och uppgift

Jag och min sambo planerar att köpa en lägenhet (bostadsrätt) i Stockholmsområdet. Listan på intressanta fastigheter följer.

För varje lägenhet ska du analysera:
- Risker, inklusiv möjliga problem nu eller i framtiden. Värdera föreningens finansiell styrka och skuld. Sök på årsredovisningen, energideklaration, frågedokument på annonssidan, alt `Resources` mappen.
- Rimligt pris räknas fram ur jämförbara slutpriser, inte ur ett stadsdelssnitt. Ett stadsdelssnitt döljer att enskilda stråk ligger 15–40 % över eller under det.
- Priset redovisas i tre lager, i den här ordningen. **Bedömt slutpris** är vad marknaden sannolikt betalar. **Motiverat värde** är vad bostaden är värd för oss när föreningens ekonomi och bostadens eget skick är avräknade. **Maxbudet** är det högsta vi bjuder. De två första säger något om bostaden; maxbudet är det motiverade värdets övre gräns och ingenting annat.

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

     Våningsfaktorn bär det marknaden faktiskt betalar för våningsplan, vilket i det här materialet är ett avdrag för gatuplan och ingenting mer – se steg 6. Avgiftsfaktorn kapitaliserar skillnaden i månadsavgift – en låg avgift betalas för i priset. Objektsfaktorn är en dokumenterad procentsats för bestående egenskaper och karaktär som inte ligger i någon annan term. Skicket ligger inte här utan i renoveringsavdraget i steg 5.

     **Föreningsavdraget** bär föreningens ekonomi, och det dras i det motiverade värdet i steg 5 och inte i det justerade priset. Fram till den 24 september 2026 låg det här, på varje jämförelserad; det flyttades därför att provet mot de sålda inte märkte det – medelfelet var detsamma med och utan termen – och en term som inte förutsäger slutpriset hör inte hemma i ett tal som heter bedömt slutpris. Vad skulden är värd för den som tar över den är däremot precis vad motiverat värde är till för. I en bostadsrätt sitter de tunga posterna i föreningen, och en modell som bara ser månadsavgiften ser vad skulden kostar i dag men inte hur stor den är: två bostäder med samma yta, samma epok och samma avgift får samma prisbild fast den ena föreningen är skuldfri och den andra lånetyngd. Avdraget är **vår andel av föreningens skuld, mätt som avvikelsen från materialets egen median och kapitaliserad till en dokumenterad andel**. Skulden räknas netto där årsredovisningen anger nettoskulden och brutto i övrigt, och per kvadratmeter upplåten bostadsrättsyta där föreningen redovisar den basen. Termen är i kronor och inte i procent: vår andel av en skuld är ett belopp i dagens pengar, den ska inte räknas upp med tidsfaktorn, och den växer redan med bostadens yta genom sin egen räkning.

     Tre egenskaper hör till termen och ska stå utskrivna i rapporten, eftersom de är begränsningar och inte detaljer:

     **Den är ensidig.** Övriga termer jämför bostaden med det enskilda jämförelseobjektet. Det går inte här: slutprissidorna säger ingenting om jämförelseobjektens föreningar. Justeringen går därför från *typisk förening i kvarteret* till *den här föreningen*, och "typisk" är materialets egen medianförening.

     **Referensen räknas vid körning** ur de föreningar vars underlag faktiskt är läst – årsredovisning, ekonomisk plan eller styrelsens eget svar. En uppgift ur en säljtext är inte ett läst underlag och får varken påverka medianen eller sin egen bostad. **Den bostad vars förening inte är läst får ingen justering alls och räknas som genomsnittlig** – det enda ärliga svaret när vi inte vet, och det ska skrivas ut i objektets avsnitt så att det inte läses som ett besked om att föreningen är genomsnittlig.

     **Kapitaliseringsgraden är antagen, inte skattad**, av samma skäl som avgiftsfaktorns: att skatta den skulle kräva just de föreningsdata som saknas på jämförelseobjekten. Medan termen låg i det justerade priset prövades den mot backtestet, som hade vetorätt men inte bevisbörda – och det underkände ett mått: termen räknade först på bruttoskuld, medelfelet steg, och hela försämringen låg hos en förening med lika mycket i kassan som i lån. Därav nettoregeln ovan. I det motiverade värdet mäter provet inte längre termen, men rapporten redovisar felet både med och utan den, så att det syns om marknaden börjar betala för föreningens skuld.

     Både föreningsavdraget och avgiftsfaktorn är kapade – föreningsavdraget mot J_låg och J_hög var för sig – och de är kapade just för att de överlappar med flit: avgiften bär vad skulden kostar nu, föreningsavdraget vad den kostar sedan – omsättning till högre ränta och amortering som dagens avgift inte täcker.

     Soliditeten ligger **inte** i termen. För en bostadsrättsförening är den i hög grad en bokföringsfråga – ett hus från 1891 till anskaffningsvärde och ett uppskrivet i dag ger två soliditeter som inte säger samma sak om styrkan, och en förening bildad med marknadsmässiga insatser får hög soliditet utan att vara stark. Den redovisas i föreningstabellen med sina förbehåll och vägs i risktexten, men varken i priset eller i föreningens betyg i rangordningen. Räntekänsligheten ligger inte heller i termen: den är i huvudsak skulden uttryckt mot avgiftsintäkterna, och att prissätta båda vore att räkna samma sak två gånger. Den vägs däremot i rangordningen – se nedan.

     **Kommande underhåll är termens andra halva.** Ett stambyte som ligger framför föreningen och ett som ligger bakom den är inte samma sak för priset, och skillnaden hör hemma i formeln och inte bara i prosan. Fyra tunga poster vägs – stam, fasad, fönster, tak – var och en mot sin cykel, eller mot det år föreningens egen underhållsplan namnger när den gör det. Det som ligger nära i tiden väger fullt, det som ligger långt bort inte alls. Från beloppet dras vad föreningen hinner spara till dess, och det är där föreningens **styrka** och inte bara dess ålder räknas in. Resultatet mäts mot materialets median precis som skuldsidan, så att en förening som nyss gjort sitt stambyte får ett **påslag** och inte bara slipper ett avdrag.

     Fyra regler håller den halvan ärlig, och alla fyra ska stå i rapporten:

     **Kostnaden är en enda schablon** för en hel underhållsrunda, fördelad på de fyra posterna, och inte fyra skattade prislappar. Årsredovisningarna anger nästan aldrig vad ett kommande projekt ska kosta, och fyra påhittade tal ser mer vetenskapliga ut än ett. Där föreningen själv anger en kostnad går den siffran före schablonen.

     **En post vars år vi inte känner utesluts**, varpå resten skalas upp till en hel runda – ett okänt fönsterår får inte se ut som ett nyrenoverat fönster. Räcker inte det kända till en väsentlig del av rundan görs ingen underhållsjustering alls, av samma skäl som en oläst förening inte får någon skuldjustering.

     **En planerad post är ett bevis, en förfallen cykel är ett antagande**, och de väger inte lika. En förening som inte bytt stammar på nittio år har inte låtit bli därför att den struntat i det, utan därför att behovet inte uppstått i den takt en schablon förutsätter.

     **Löpande underhåll återställer ingen cykel.** Stamspolning är inte stambyte, takmålning är inte takomläggning, och omputsning är inte fasadrenovering. Den skillnaden är skälet till att underhållstabellen är avläst för hand ur årsredovisningarnas egna historiker och inte nyckelordssökt ur dem.

     Underhållshalvan **försämrade provet mot de sålda** något medan termen låg i det justerade priset, och det ska redovisas rakt ut i rapporten i stället för att jämnas ut. Försämringen ligger på ett par bostäder som modellen redan underskattar kraftigt, och underlaget är för litet för att avgöra saken – men det pekar åt ett håll, och växer antalet sålda objekt utan att bilden ändras är det den här halvan som ska omprövas först.

     **Alla konstanter i formeln skattas ur underlaget vid körning och skrivs inte som tal i koden eller i rapporttexten.** Ett tal som skattats en gång och sedan skrivits av åldras utan att något går sönder: nästa gång underlaget hämtas om säger koden en sak och materialet en annan, och ingenting säger ifrån.

  5. **Tre lager.** J_låg = 25:e percentilen och J_hög = 75:e percentilen av de justerade beloppen; intervallet redovisas som **bedömt slutpris** och medianen som **förväntat slutpris**.

     **Motiverat värde = J_x − föreningsavdrag − R**, där **R = 0,7 × akut + 0,2 × värdehöjande**. R är bostadens egen renovering – ytskiktet och inåt, det enda en bostadsrättshavare äger; tak, stammar, fasad och fönster ligger i föreningsavdragets underhållshalva och får inte räknas här igen.
     - **Akut (vikt 0,7)**: måste åtgärdas inom 24 månader och ger ingen synlig värdehöjning – tätskikt, fukt, el i bostaden. Det är en övertagen skuld och inte en investering.
     - **Värdehöjande (vikt 0,2)**: kök, badrum, ytskikt – oavsett när. Det mesta kommer tillbaka i värde, och vi gör arbetet själva.
     - Bara ett **prissatt utbyte av något befintligt** räknas. Tillägg och omdisponeringar – ett tredje rum, en eldstad som tas i bruk, en terrass, en extra wc – är möjligheter och inte brister, och räknas inte.
     - **Där skicket inte går att bedöma räknas ingenting**, och det skrivs ut i objektets avsnitt – samma regel som för en förening vars underlag inte är läst.

     **Maxbud = det motiverade värdets övre gräns.** Det tar ingen hänsyn till budgeten: ligger det över ramen står det så, men taket sänks inte. Ligger det motiverade värdets övre gräns **under det förväntade slutpriset** blir vi sannolikt överbjudna, och det flaggas.

     Modellen är enda källan till J, till det motiverade värdet och till maxbudet. Den löpande texten resonerar – vad som talar upp, vad som talar ned, vilka jämförelser som bär – men får inte innehålla egna prisintervall, egna värden eller egna maxbud. Annars trycker rapporten två olika svar på samma fråga i samma dokument, och det syns inte vid genomläsning. Kostnader i kronor (renovering, stambyte, underhåll) är inte prisbedömningar och berörs inte av regeln.

  6. **Högt läge – inget påslag, varken i J eller vid sidan av det.** Marknaden i underlaget betalar **inte** för höjd: medianpriset per kvadratmeter är platt från plan två och uppåt, och det enda som syns är ett avdrag för gatuplan. Det är goda nyheter och ska skrivas ut som sådana – vi konkurrerar inte med en budgivarskara som jagar samma egenskap, så en översta våning kostar oss ingenting extra.

     Högt läge är värt något för oss bara genom **ljuset**: en hög våning ger oftare fönster mot ett öppet landskap, och det är ljuset och inte våningen som vägs i **rangordningen** – se Omgivning nedan. En låg våning med fri utsikt över vatten eller park står sig därför lika bra som en hög, och en hög våning mot en gårdsfasad inte bättre än en låg. Det vägs inte i priset. Ett preferenspåslag om +2 % på budtaket för översta och näst översta våningen gällde fram till den 20 september 2026 och är borttaget: **maxbudet är det motiverade värdets övre gräns och ingenting mer.**

     Maxbudet trycks i en egen ruta bredvid det motiverade värdet, fast det är samma tal som intervallets övre gräns: den som budar behöver ett tal och inte ett intervall. Rutan säger var talet kommer ifrån, så att de två inte läses som två svar. Fram till den 24 september 2026 trycktes budtaket inte alls som en egen siffra.

  Slutpris sources: OK to use public slutpris pages + Svensk Mäklarstatistik if Booli/Hemnet sold-price detail is gated.
- Maxbud: ta det motiverade värdets övre gräns. Fortsätt så även om det överstiger vår budget. I en bostadsrätt äger man ytskiktet och inåt — tak, stammar, fasad och grund är föreningens. Kritisk renovering av huset redovisas därför inte som ett avdrag på bostaden, utan fångas i bedömningen av föreningen: vår andel av kommande underhåll som inte täcks av yttre fond och sparande. **Den bedömningen går in i det motiverade värdet**, som föreningsavdraget i steg 4 och 5. Det bostaden själv behöver – kök, badrum, ytskikt, och akut det som är bostadsrättshavarens eget ansvar – är renoveringsavdraget R i steg 5.

Mer kontext:
- Endast föreningar som äger marken. Tomträtt är ett grundkrav som inte är uppfyllt och placerar bostaden sist i rangordningen, med motiveringen utskriven där den redovisas.
- Omgivning: Det viktigaste är att det kommer in mycket naturligt ljus, helst tack vare fönster mot ett öppet landskap. Och i andra hand att utsikten visar lite natur: grönska, vatten, ...
- Egenskaper: Balkong eller terrass, och helst stor. Och vi föredrar lägenheter med eldstad eller möjlighet till eldstad.
- **Så läses kriterierna i rangordningen.** Rangordningen räknas fram och är inte handskriven. Varje kriterium har en skala med jämnt fördelade steg och en vikt som är poängen för hela skalan, sämst till bäst:

  | Kriterium | Skala, bäst till sämst | Vikt | Poäng per steg |
  |---|---|---|---|
  | Ljus | Utmärkt, Mycket god, God, Måttlig, Mindre god | 6 | 1,5 |
  | Natur i utsikten | Utmärkt, Mycket god, God, Måttlig, Svag | 4 | 1 |
  | Föreningens betyg | Mycket stark, Stark, Medel, Svag (och Okänd), Mycket svag | 4 | 1 |
  | Uterum | Stor terrass, Stor balkong, Balkong, Ingen | 3 | 1 |
  | Eldstad | Fungerande, Möjlig, Ingen | 1,5 | ojämnt: Fungerande 1,5, Möjlig 1 |

  Vikten sätts för hela skalan och inte per steg, så att en kort skala inte väger mindre bara för att den har färre steg; poängen per steg är vikten delad med antalet steg. Bostäderna ordnas efter summan. Lika poäng skiljs åt kriterium för kriterium i viktordning – ljus, natur, förening, uterum, eldstad; två med samma vikt tas i den ordning de står här – och *ramen* avgör först när allt annat är lika. Ramen är alltså ingen vikt. Vikterna är ett val och inte en skattning: de säger vad vi värderar, inte vad marknaden betalar. Att stegen på en skala räknas som lika stora är ett antagande, och håller det inte ska skalan göras om, inte vikten. Eldstaden är det enda undantaget, och med avsikt: en möjlig eldstad ger 1 poäng och en fungerande 1,5, eftersom det mesta av värdet ligger i att det finns en eldstad alls och resten i att den går att elda i. Natur som inte gått att bedöma räknas som Svag, på samma sätt som en förening vars skuld inte är läst. Ljus som inte gått att bedöma gör bostaden omöjlig att räkna på; den står sist bland de föreningar som äger marken. *Ljuset* bedöms ur planritning och bilder: först hur öppet det är framför fönstren – vatten, park, fält och takåsar räknas alla som öppet, en gårdsfasad eller en husfasad tvärs över gatan inte – sedan hur många väderstreck fönstren vetter mot, vilket väderstreck, och fönsterytan med takfönster. Våningen räknas bara så långt den friar utsikten. En utsikt över vatten eller grönska räknas därmed två gånger, som öppet landskap och som natur; det är avsikten. *Uterummet* graderas Stor terrass, Stor balkong, Balkong eller Ingen. En egen uteplats på marken räknas som terrass. En fransk balkong är inget uterum, och inte heller en gemensam, bokningsbar takterrass. *Eldstaden* graderas Fungerande, Möjlig eller Ingen. Möjlig är en eldstad som inte är i bruk, en som enligt föreningen kan återinstalleras, och en befintlig skorsten att ansluta till. Säger annonsen ingenting om eldstad är svaret Ingen – en mäklare låter aldrig bli att nämna en – och av samma skäl räknas en eldstad som annonsen redovisar utan förbehåll som fungerande; att den får eldas avgörs av sotarens intyg, som hör till checklistan före bud. Graderna sätts för hand och inte ur Boolis utrustningslista, som kallar en fransk balkong för balkong; där de två säger olika ska skälet stå i faktabasen. Hiss är inget kriterium i rangordningen: den redovisas som fakta och finns i priset som utrustning, men vägs inte i valet.
- Renoveringslust: Renoveringar är inte ett hinder: vi är ett händigt par som är bekväma med att renovera.
- **Föreningens ekonomi vägs också i rangordningen, men bara det priset inte bär.** Föreningsavdraget i steg 4 och 5 är ett väntevärde: till sitt motiverade värde är en bostad i en lånetyngd förening ingen sämre affär i genomsnitt, och att straffa samma kronor en gång till i rangordningen vore att räkna skulden två gånger. Det rangordningen väger är risken runt väntevärdet, som köparen bär och inte marknaden, samlad i ett **föreningsbetyg** i fem steg – Mycket stark, Stark, Medel, Svag, Mycket svag – eller Okänd, som trycks bredvid ljus och grönska. Varje mått ger en styrka eller en svaghet; fler åt ena hållet ger Stark eller Svag, minst två åt samma håll och fler än åt det andra ger Mycket stark eller Mycket svag. Tre steg räckte inte: alla redovisade bostäder hamnade då på Medel. Betyget bygger på fyra mått: skulden per kvm, det ofinansierade underhållet per kvm, **räntechocken** (räntekänsligheten gånger andelen av lånen som får ny ränta inom tolv månader, alltså vad en procentenhet kostar i avgift redan nästa år) och en **aviserad avgiftshöjning** som ännu inte ligger i annonsens avgift. De tre första mäts mot materialets egna kvartiler, inte mot branschens tumregler. En förening vars skuld inte är läst får betyget Okänd, som i rangordningen väger som Svag: i det motiverade värdet räknas den som genomsnittlig, eftersom det är det enda ärliga svaret i en värdering, men för valet av bostad är ovisshet en nackdel i sig. Betyget är ett av rangordningens fem kriterier och vägs med sin vikt i tabellen ovan.
- Vår max budget för budet = 12m SEK. Vår kontantinsats är 5.7m SEK.

**Rapporten inleds med en begreppssida.** Före sammanfattningen ska det stå vad rapportens begrepp betyder och var de kommer ifrån — bedömt slutpris, motiverat värde, maxbud, fin och grov pool, tidsfönster och storleksband, datahorisont, de enskilda termerna i formeln, tunt underlag, nedtonade objekt, grundkrav och ram. Formeln i steg 4 ska stå där i sin helhet men utan stegar, tak och konstanter: det läsaren ska kunna se är vilka storheter som ingår och i vilken ordning de verkar. Sidan definierar, avsnittet om metod redovisar underlaget och svagheterna — samma mening på två ställen blir förr eller senare två olika meningar. Talen på sidan räknas fram ur underlaget som alla andra; en begreppsförklaring som beskriver en äldre version av modellen är värre än ingen alls, eftersom den läses som ett besked om vad koden gör.

**Rapporten har ingen historik.** Den beskriver läget som det är och nämner aldrig vad som skiljer den från en tidigare körning – varken i metoden eller i bostäderna: inga tillkomna eller utfallna objekt, inga statusar, inga metodändringar. En bostad utanför listan beskrivs som det den är, såld eller till salu men inte i listan.

Skriv analysen på svenska i PDF dokument `Analys Lägenheter.pdf`. ReportLab libbet finns. Fastigheterna bör listas enligt deras slutliga rangordning.. Inkludera 3 bilder för varje redovisad fastighet, hämtat från byråns annonssida. Claude-in-chrome tillägget finns.

**Rapporten redovisar bara toppen av rangordningen.** Samtliga bostäder i listan analyseras och allt underlag bevaras, men bara de 15 främst rangordnade får ett eget avsnitt och räknas in i rapportens tabeller, jämförelser och rekommendationer. Resten nämns inte — ingen sammanfattande tabell, ingen namnlista — utöver att rapporten en gång, i metodavsnittet, skriver ut hur många som analyserats och hur många som redovisas. Källförteckningen och provet mot de sålda objekten omfattar däremot hela materialet: det som är läst ska bokföras, och modellens facit ska mätas på hela den mängd det räknats på. Gränsen går på rangordningen och ingenting annat, och de bostäder som fallit ur listan räknas in i de 15 på sina meriter.

Om uppgiften kördes redan (PDF dokumenten existerar), ska analysen inte köras om för fastigheter som har ingen ändring i datat - använd befintlig data istället. De fastigheter som togs bort från listan behåller sin plats i rangordningen, och de av dem som ryms bland de 15 redovisade får ett kortare avsnitt — bilder, fakta, prisbedömning och vad som hände — men nedtonade och utan budstrategi. Syftet är att se vad de kvarvarande hade behövt mäta sig mot; en bostad som gick till någon annan är det enda facit vi har på prisnivån. Deras underliggande data bevaras oavsett. Avsnitt som handlar om vad vi ska göra — jämförelser, föreningsekonomi, budstrategi och rekommendation — omfattar bara de bostäder som fortfarande går att köpa. En såld bostads egen affär rensas ur jämförelseunderlaget när dess pris skattas, annars får modellen se facit innan den gissar. Rapportavsnitt som involverar flera fastigheter (t.ex. jämförelser) bör genereras på nytt.


# Annonser

Navigera till https://www.booli.se/sparade/bostader/836796 via Claude-in-chrome, listan finns där.