# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Vad projektet är

Ett engångsverktyg som producerar `Analys Lägenheter från <datum>.pdf` – en svensk köpanalys av
bostadsrätter i Stockholm som har en visning från ett givet startdatum eller aldrig har visats. Analysen körs med
skillen `.claude/skills/update-analysis/SKILL.md`, som säger i vilken ordning; den här filen är
**uppdraget och reglerna** – vad uppdragsgivarna vill ha (*Uppdraget*), hur priset räknas
(*Värderingsmodellen*), hur bostäderna ordnas (*Rangordningen*), vilka som tas med (*Urvalet*) och
vad rapporten innehåller (*Rapporten*) – och därefter hur koden är byggd. Läs modellavsnitten
innan något ändras i modellen. Fram till 2026-10-16 stod uppdraget i en egen `Task.md`.

**Reglerna här har inte automatiskt företräde framför koden.** Ibland ligger sanningen här –
koden har glidit från vad som beställdes – och ibland i koden, som lärt sig något under arbetets
gång och bär motiveringen i en kommentar. Går de två isär är det alltså inte givet vilken som ska
ändras: **säg till om motsägelsen och låt uppdragsgivaren avgöra** i stället för att tyst följa den
ena. Det som aldrig är rätt är att lämna dem åtskilda – ändras en regel ska både koden och den
här filen ändras i samma veva.

**Vilka bostäder det gäller står däremot inte här** utan i en delad lista på Booli,
`booli.se/sparade/bostader/836796`, som uppdragsgivarna själva ändrar. Listsidan kräver
inloggning och bygger sin lista med JavaScript, så ett hämtskript utan webbläsare får en sida
helt utan bostäder — vilket ser ut som en tom lista och inte som ett fel. Den läses därför i
Claude-in-Chrome och skrivs av till `src/lista.json`; `booli_list.py` jämför sedan avskriften med
`facts.ALL` – hela faktabasen, inte bara de bostäder rapporten redovisar – och vakten avbryter
bygget om de inte säger samma sak.

Ren stdlib plus `reportlab` och `Pillow` (globalt installerade, Python 3.14, Windows). Ingen
paketfil, inget testramverk, ingen linter.

## Uppdraget

Uppdragsgivarna är ett par som planerar att köpa en bostadsrätt i Stockholmsområdet.

- **För varje bostad analyseras riskerna**, nu och i framtiden, och föreningens finansiella
  styrka och skuld – ur årsredovisningen, energideklarationen och frågedokumenten på
  annonssidan, eller ur `Resources/`.
- **Rimligt pris räknas fram ur jämförbara slutpriser**, inte ur ett stadsdelssnitt – ett snitt
  döljer att enskilda stråk ligger 15–40 % över eller under det – och ur bostadens utgångspris,
  läst genom vad de jämförbara gick för mot sina (steg 4). Offentliga slutprissidor och Svensk
  Mäklarstatistik får användas när Boolis och Hemnets slutprisdetaljer är låsta.
- **Ramen** är 12,0 Mkr för budet; kontantinsatsen är 5,7 Mkr. Ramen sänker inte maxbudet (steg 5)
  och avgör i rangordningen bara mellan bostäder med samma poäng.
- **Föreningen ska äga marken.** Tomträtt är ett grundkrav som inte är uppfyllt (se *Urvalet*).
- **Det de söker** är mycket naturligt ljus, helst genom fönster mot ett öppet landskap; i andra
  hand natur i utsikten – grönska, vatten; balkong eller terrass, helst stor; och en eldstad
  eller möjlighet till en. Det är rangordningens kriterier (se *Rangordningen*).
- **Renoveringar är inget hinder**: de är ett händigt par som är bekväma med att renovera, och
  renoveringsbehov räknas inte emot en bostad.

## Värderingsmodellen

Priset redovisas i **tre lager**, i den här ordningen. **Bedömt slutpris** (J_låg–J_hög) är vad
marknaden sannolikt betalar. **Motiverat värde** är vad bostaden är värd för oss när föreningens
ekonomi och bostadens eget skick är avräknade. **Maxbudet** är det högsta vi bjuder. De två första
säger något om bostaden; maxbudet är det motiverade värdets övre gräns och ingenting annat.

**Modellen är enda källan till J, till det motiverade värdet och till maxbudet.** Den löpande
texten resonerar – vad som talar upp, vad som talar ned, vilka jämförelser som bär – men får inte
innehålla egna prisintervall, egna värden eller egna maxbud. Annars trycker rapporten två olika
svar på samma fråga i samma dokument, och det syns inte vid genomläsning.
`build_report.check_prose()` avbryter bygget om faktabasens prosa gör det (`FORBIDDEN_PHRASES`).
Kostnader i kronor (renovering, stambyte, underhåll) är inte prisbedömningar och är tillåtna.

**Alla konstanter skattas ur underlaget vid körning** och skrivs inte som tal i koden eller i
rapporttexten. Ett tal som skattats en gång och sedan skrivits av åldras utan att något går
sönder: nästa gång underlaget hämtas om säger koden en sak och materialet en annan, och
ingenting säger ifrån. `method_figures.py` är enda källan till de tal som beskriver materialet,
både de modellen räknar med och de rapporten trycker.

### Steg 1 – Delmarknad i två nivåer

Varje objekt hör till en **fin** pool – kvarteret där bostaden faktiskt handlas – och en **grov**
pool, stadsdelen (`pools.OBJECT_POOL`). Den fina poolen ger jämförelseobjekten. Den grova
beskriver marknadsläget och grupperar poolerna när marginalvärden skattas.

### Steg 2 – Urval ur poolen

Jämförelseobjekt tas från objektets fina pool inom ett **tidsfönster** och ett **storleksband**
runt bostadens boarea, med rumsantal inom ±1 rum. Båda är regler i koden (`valuation.select()`)
och inget som tillämpas för hand när underlaget samlas in – annars glider underlaget och regeln
isär utan att någon märker det. Bandet finns för att hålla nere extrapolationen: att räkna om en
etta på 45 kvm till en fyra på 112 kvm med ett linjärt marginalvärde säger mer om formeln än om
marknaden.

**Tidsfönstret ankras mot underlagets datahorisont, inte mot klockan** (`valuation.datahorisont`).
Följer ankaret klockan svälter fönstret när hämtningen blir gammal, och inaktualitet förkläs till
marknadsrörelse. Glappet flaggas i stället via `DATA_AGE_FLAG`.

### Steg 3 – Två stegar, och bara så många steg som krävs

Utgångsläget är sex månader och ±15 %. Ger det färre än 5 jämförelseobjekt vidgas först
**tidsfönstret** till 12 och i sista hand 18 månader. Räcker inte heller det vidgas
**storleksbandet** till ±25 % och i sista hand ±35 % (`WINDOW_LADDER`, `BAND_LADDER`).

Ordningen är inte godtycklig: ett äldre slutpris går att räkna upp med tidsfaktorn och kostar
bara precision, medan ett bredare band tar in bostäder som faktiskt är något annat än den vi
värderar. Tid före storlek därför. När storleksbandet väl vidgas börjar tidsfönstret om på sex
månader – ordningen gäller inom varje band, inte över hela sökningen. Har bandet släppts efter är
ett smalt fönster på det bredare bandet bättre än ett brett fönster på båda: bandet har då redan
kostat det det kostar i jämförbarhet, och det finns ingen anledning att betala för åldern också.
I en tunn delmarknad är det ofta bandet och inte fönstret som binder – där tar hela beståndet
slut långt innan arton månader är nådda. **Varje vidgning, av vilket slag det än är, flaggas i
bostadens avsnitt.**

**Tak på antalet jämförelseobjekt** (`CAP`). En pool kan ge tvåhundra träffar inom bandet, och de
som ligger längst bort i storlek tillför mer brus än upplysning. Ta de närmaste – i första hand
i storlek, i andra hand i tid – och inte fler än femton.

**Försäljningar i samma hus.** En affär i samma trapphus har samma läge, hus, förening, epok och
hiss som bostaden vi värderar; bara lägenheten skiljer. Finns minst två sådana väger de fyra
gånger så tungt som en rad ur poolen i övrigt. Finns bara en redovisas den vid sidan av
prisbilden utan att styra den: en enskild affär kan lika gärna spegla en ovanligt fin bostad som
en ovanligt ivrig köpare, och underlaget säger inte vilket.

Ger inte heller 18 månader och ±35 % minst 3 objekt används medianen ±5 %, och det skrivs ut att
underlaget är tunt.

### Steg 4 – Justering

Varje jämförelseobjekt räknas om till bostadens egenskaper:

**justerat pris = [ slutpris + Δboarea × k_boa + Δbyggnadsepok + Δutrustning ] × tidsfaktor × våningsfaktor × avgiftsfaktor × objektsfaktor**

k_boa skattas med minstakvadratmetod på en poolad regression över jämförbara fina pooler –
gemensamma lutningar, en konstant per pool – och inte per pool var för sig. k-värdet,
förklaringsgraden och hur stabil lutningen är när en pool i taget utelämnas redovisas av
`python pool_regression.py`.

**Byggnadsepok** läses av ur materialets egna medianer per epok och tillämpas i steg, inte som en
rät linje genom åren. Fallet är monotont men ojämnt: nästan platt mellan 1900 och 1960, brant
mellan 1930 och 1990. En rät linje lägger därför på värde för varje år bakåt även inom en epok
där marknaden inte gör någon skillnad alls, och ger ett hus från 1840 över en miljon mer än ett
från 1889 fast båda handlas likadant.

**Utrustning** – hiss, balkong, öppen spis – skattas ur de jämförelseobjekt där annonssidan
redovisar den. Justeringen görs bara när både bostaden och jämförelseobjektet har en redovisad
lista: källan anger vad som finns, inte vad som saknas, så en tom lista betyder *vet ej* och
inte *inget*. Hur väl varje term är underbyggd ska gå att se – en egenskap som nästan alla
objekt har identifieras ur ett fåtal motexempel och är därmed instabil.

Våningsfaktorn bär det marknaden faktiskt betalar för våningsplan, vilket i det här materialet
är ett avdrag för gatuplan och första våningen och ingenting mer – se steg 6. Avgiftsfaktorn kapitaliserar
skillnaden i månadsavgift – en låg avgift betalas för i priset. Objektsfaktorn är en
dokumenterad procentsats för bestående egenskaper och karaktär som inte ligger i någon annan
term. Skicket ligger inte här utan i renoveringsavdraget i steg 5.

#### Utgångsprisläsning

Varje jämförelseobjekt som har både utgångspris och slutpris (`berikning.json` bär `utgangspris`)
läses en gång till, genom bostadens eget utgångspris:

**utgångsprisläsning = bostadens utgångspris × jämförelseobjektets slutpris / dess utgångspris**

– med den konkurrens det objektet fick går den här för så mycket. Formeln ovan ser det materialet
registrerar om en affär och ingenting annat; den ser varken ljus, utblick eller skick, och det
gör mäklaren som satt utgångspriset. Provet mot de sålda visar det: de största missarna var alla
underskattningar, nästan alla av ljusa översta våningar som gått 20–35 % över utgångspriset.
Läsningen justeras inte för någonting – utgångspriset bär redan storlek, epok, våning, skick och
upplåtelseform, så `OBJECT_FACTOR` läggs bara på de justerade beloppen – och den behöver ingen
tidsfaktor, eftersom båda priserna hör till samma affär. Regeln är gemensam med husanalysen och
ligger i `common/asking.py`; ändras den ska det ske där och synkas med `mirror.py`.

- **Läsningarna väger hälften var, och vikten är vald och inte skattad.** Varje läsning bär halva
  vikten i J oavsett hur många värden den har. Provet över materialet (`backtest.py`, varje
  berikad försäljning värderad mot resten av sitt kvarter; `try_terms.py` ställer samma fråga mot
  de sålda) talar för halva vikten framför att räkna varje värde en gång; mer vikt åt
  utgångspriset ger bara några tiondelar till och tas inte, eftersom ett J som följer
  utgångspriset tätare än jämförelserna inte längre kan säga att ett utgångspris är lågt.
  `method_figures.backtest()` redovisar felet med båda läsningarna, med jämförelserna ensamma och
  med utgångspriset ensamt.
- **Har färre än `asking.MIN_RATIOS` (tre) av jämförelseobjekten båda priserna läses marginalen
  över utgångspriset av hela materialet** (`valuation.pooled_ratios()`): alla försäljningar i
  alla kvarter som har båda priserna och gjordes inom det första tidsfönstret. Det flaggas i
  bostadens avsnitt. **Saknar bostaden utgångspris vilar J på jämförelserna ensamma**, och bandet
  under bilderna säger "bara jämförelser" – samma regel som för en förening vars underlag inte
  är läst.
- **Utgångspriset bär bostadens skick**, så för den läsningen dras renoveringen i steg 5 delvis två
  gånger. Det felar åt det försiktiga hållet och ska skrivas ut, inte rättas till.
- **Ett fast pris är inget utgångspris** (`fast_pris=True` i faktabasen, `asking.FIXED_PRICE`).
  Nyproduktion som säljs till fast pris av byggherren drar ingen budgivning, och priset bär ofta
  ett påslag för nyskicket som andrahandsmarknaden inte betalar tillbaka. Läst genom
  jämförelsernas marginal över utgångspriset räknas det som ett lågt satt utgångspris, och läst
  till kvoten ett skulle halva J vila på just det tal J ska pröva. **J vilar därför på
  jämförelserna ensamma** och redovisas som **bedömt andrahandsvärde** – vad bostaden sannolikt
  går för när den säljs vidare – och det fasta priset trycks bredvid som det tal det prövas mot.
  `asking_price` är då hela priset till föreningen: insatsen, och upplåtelseavgiften där
  prislistan delar upp priset. Nyskicket, ljuset och utsikten når J bara genom jämförelserna, och
  för ett nytt hus som värderas mot äldre kan J ligga lågt; det ska skrivas ut, inte rättas till.
  `fee` är prislistans månadsavgift utan det som debiteras vid sidan av (tv, bredband, el,
  varmvatten), eftersom det är så jämförelseobjektens avgifter redovisas.

#### Föreningsavdraget

I en bostadsrätt sitter de tunga posterna i föreningen, och en modell som bara ser månadsavgiften
ser vad skulden kostar i dag men inte hur stor den är: två bostäder med samma yta, samma epok och
samma avgift får samma prisbild fast den ena föreningen är skuldfri och den andra lånetyngd.
Föreningsavdraget bär föreningens ekonomi, och det dras i det motiverade värdet i steg 5, inte i
det justerade priset. Fram till 2026-09-24 låg det på varje jämförelserad; det flyttades därför
att provet mot de sålda inte märkte det – medelfelet var detsamma med och utan termen – och en
term som inte förutsäger slutpriset hör inte hemma i ett tal som heter bedömt slutpris. Vad
skulden är värd för den som tar över den är däremot precis vad motiverat värde är till för.

Avdraget (`forening.py`) är **vår andel av föreningens skuld, mätt som avvikelsen från
materialets egen median och kapitaliserad till en dokumenterad andel**. Skulden räknas **netto
där årsredovisningen anger nettoskulden** och brutto i övrigt, och per kvadratmeter upplåten
bostadsrättsyta där föreningen redovisar den basen. Termen är i kronor och inte i procent: vår
andel av en skuld är ett belopp i dagens pengar, den ska inte räknas upp med tidsfaktorn, och
den växer redan med bostadens yta genom sin egen räkning. Tre egenskaper hör till termen, och
de är begränsningar och inte detaljer:

- **Den är ensidig.** Övriga termer jämför bostaden med det enskilda jämförelseobjektet. Det går
  inte här: Boolis slutprissidor bär en länk till föreningen men inga siffror. Justeringen går
  därför från *typisk förening i kvarteret* – materialets egen medianförening – till *den här
  föreningen*.
- **Referensen räknas vid körning** ur de föreningar vars underlag faktiskt är läst –
  årsredovisning, ekonomisk plan, kostnadskalkyl eller styrelsens eget svar. Kostnadskalkylen är
  nyproduktionens första handling, upprättad före förhandsavtalen, och för en förening som ännu
  inte har vare sig plan eller bokslut är det den som läses. Den och den ekonomiska planen är
  prognoser och inte utfall, och ett betyg som vilar på någon av dem säger det. En uppgift ur en
  säljtext är inte ett läst underlag och får varken påverka medianen eller sin egen bostad.
  **Den bostad vars förening inte är läst får noll och en flagga**, aldrig medianen tyst – det
  enda ärliga svaret när vi inte vet – och flaggan står i bostadens avsnitt så att nollan inte
  läses som ett besked om att föreningen är genomsnittlig.
- **Kapitaliseringsgraden är antagen, inte skattad**, av samma skäl som avgiftsfaktorns: att
  skatta den skulle kräva just de föreningsdata som saknas på jämförelseobjekten. Medan termen
  låg i det justerade priset prövades den mot backtestet, som hade vetorätt men inte bevisbörda –
  och det underkände ett mått: termen räknade först på bruttoskuld, medelfelet steg från 8,5 till
  9,0 %, och hela försämringen låg hos en förening med lika mycket i kassan som i lån. Därav
  nettoregeln. I det motiverade värdet mäter provet inte längre termen, men
  `method_figures.backtest()` redovisar felet både med och utan den, så att det syns om marknaden
  börjar betala för föreningens skuld.

Både föreningsavdraget och avgiftsfaktorn är kapade – föreningsavdraget mot J_låg och J_hög var
för sig – och de är kapade just för att de överlappar med flit: avgiften bär vad skulden kostar
nu, föreningsavdraget vad den kostar sedan – omsättning till högre ränta och amortering som
dagens avgift inte täcker.

Soliditeten ligger **inte** i termen. För en bostadsrättsförening är den i hög grad en
bokföringsfråga – ett hus från 1891 till anskaffningsvärde och ett uppskrivet i dag ger två
soliditeter som inte säger samma sak om styrkan, och en förening bildad med marknadsmässiga
insatser får hög soliditet utan att vara stark. Den står bland föreningens nyckeltal i bostadens
avsnitt och vägs i risktexten, men varken i priset eller i föreningens betyg. Räntekänsligheten
ligger inte heller i termen: den är i huvudsak skulden uttryckt mot avgiftsintäkterna, och att
prissätta båda vore att räkna samma sak två gånger. Den vägs däremot i föreningens betyg (se
*Rangordningen*).

**Skulden står på två ställen i faktabasen**, i `forening`-fältet modellen räknar med och i
`key_figures` rapporten trycker. Det är med flit – tabellen är prosa med enheter och förbehåll,
fältet är ett tal – men `forening.kontroll()` jämför dem och vakten varnar när de glider isär.
Ett härlett tal märks `harledd=True`; hellre en rad till i nyckeltalstabellen än ett tal som
bara finns i koden.

#### Kommande underhåll – termens andra halva

Ett stambyte som ligger framför föreningen och ett som ligger bakom den är inte samma sak för
priset, och skillnaden hör hemma i formeln och inte bara i prosan. Fyra tunga poster vägs –
stam, fasad, fönster, tak – var och en mot sin cykel, eller mot det år föreningens egen
underhållsplan namnger när den gör det. Det som ligger nära i tiden väger fullt, det som ligger
långt bort inte alls. Från beloppet dras vad föreningen hinner spara till dess, och det är där
föreningens **styrka** och inte bara dess ålder räknas in. Resultatet mäts mot materialets median
precis som skuldsidan, så att en förening som nyss gjort sitt stambyte får ett **påslag** och inte
bara slipper ett avdrag. Halvan vilar på `facts.UNDERHALL`, en tabell över när varje förening
senast gjorde de fyra posterna, plus det dess egen plan namnger. Fyra regler håller den ärlig:

- **Kostnaden är en enda schablon** för en hel underhållsrunda, fördelad på de fyra posterna, och
  inte fyra skattade prislappar. Årsredovisningarna anger nästan aldrig vad ett kommande projekt
  ska kosta, och fyra påhittade tal ser mer vetenskapliga ut än ett. Där föreningen själv anger
  en kostnad går den siffran före schablonen.
- **En post vars år vi inte känner utesluts** (`None` i tabellen), varpå resten skalas upp till en
  hel runda – ett okänt fönsterår får inte se ut som ett nyrenoverat fönster. Räcker inte det
  kända till en väsentlig del av rundan görs ingen underhållsjustering alls, av samma skäl som en
  oläst förening inte får någon skuldjustering. Står byggåret i tabellen är det för att källan
  säger att arbetet aldrig gjorts.
- **En planerad post är ett bevis, en förfallen cykel är ett antagande**, och de väger inte lika:
  en planerad post väger fullt, en förfallen cykel utan plan bara halvt. En förening som inte
  bytt stammar på nittio år har inte låtit bli därför att den struntat i det, utan därför att
  behovet inte uppstått i den takt en schablon förutsätter.
- **Löpande underhåll återställer ingen cykel.** Stamspolning är inte stambyte, takmålning är inte
  takomläggning, och omputsning är inte fasadrenovering. Orden ser likadana ut för en sökning och
  betyder motsatta saker, och därför är tabellen avläst för hand ur årsredovisningarnas egna
  historiker och inte nyckelordssökt ur dem.

Underhållshalvan **försämrade provet mot de sålda** något medan termen låg i det justerade priset
(0,07 procentenheter när det mättes), och det ska sägas rakt ut i stället för att jämnas ut.
Försämringen ligger på ett par bostäder som modellen redan underskattar kraftigt, och underlaget
är för litet för att avgöra saken – men det pekar åt ett håll, och växer antalet sålda objekt
utan att bilden ändras är det den här halvan som ska omprövas först.

### Steg 5 – Tre lager

J_låg = 25:e percentilen och J_hög = 75:e percentilen av de justerade beloppen och
utgångsprisläsningarna tillsammans; intervallet redovisas som **bedömt slutpris** och medianen
som **förväntat slutpris**. För en bostad som säljs till fast pris är J ett **bedömt
andrahandsvärde** (steg 4). Provet mot de sålda mäter bara det här lagret.

**Motiverat värde = J_x − föreningsavdrag − R** (`valuation.motiverat_varde()`), där
**R = 0,7 × akut + 0,2 × värdehöjande** (`valuation.VIKT_AKUT`/`VIKT_VARDEHOJANDE`). I en
bostadsrätt äger man ytskiktet och inåt; tak, stammar, fasad och fönster är föreningens, ligger i
föreningsavdragets underhållshalva och får inte räknas i R igen. Kritisk renovering av huset
fångas alltså i bedömningen av föreningen – vår andel av kommande underhåll som inte täcks av
yttre fond och sparande – och den går in i det motiverade värdet som föreningsavdraget.

- **Akut (vikt 0,7)**: måste åtgärdas inom 24 månader och ger ingen synlig värdehöjning –
  tätskikt, fukt, el i bostaden. Det är en övertagen skuld och inte en investering.
- **Värdehöjande (vikt 0,2)**: kök, badrum, ytskikt – oavsett när. Det mesta kommer tillbaka i
  värde, och vi gör arbetet själva.
- Bara ett **prissatt utbyte av något befintligt** räknas. Tillägg och omdisponeringar – ett
  tredje rum, en eldstad som tas i bruk, en terrass, en extra wc – är möjligheter och inte
  brister, och räknas inte.
- Posterna står i `facts.RENOVERING`, handavlästa ur varje posts `renovation`-prosa; beloppet är
  mitten av prosans spann, och `valuation.renovering_kontroll()` varnar via vakten när de glider
  isär eller när ett objekt saknas i tabellen. En tom lista betyder *genomgången, inget att
  räkna*.
- **Där skicket inte går att bedöma räknas ingenting**: bostaden står i `facts.RENOVERING_OKAND`
  och får noll och en flagga i sitt avsnitt – samma regel som för en förening vars underlag inte
  är läst.

Intervallets motsvarighet till medianen är **motiverat mittvärde** (`v_med`) = förväntat slutpris
− föreningsavdrag − R, med föreningsavdraget kapat mot medianen som det kapas mot J_låg och J_hög.
Det är det pris rangordningstabellen visar, och det står också i varje bostads prisruta och i
stegen från bedömt slutpris till motiverat värde – men det styr varken flaggorna eller maxbudet.
`build_report.model()` bär `v_lag`/`v_med`/`v_hog`.

**Maxbud = det motiverade värdets övre gräns**, och inget annat tal – ingen budgetarm, inget
påslag för högt läge. Det tar ingen hänsyn till ramen: ligger det över ramen står det så, men
taket sänks inte. Ligger det **under det förväntade slutpriset** blir vi sannolikt överbjudna,
och det flaggas. **Vid fast pris finns inget maxbud**, eftersom det inte finns någon budgivning: i
stället prövas det fasta priset mot det motiverade värdets övre gräns, och det trycks hur mycket
det ligger över eller under den. Maxbudet bärs inte som ett eget fält men trycks i en egen ruta i
bandet under bilderna (`verdict_band()`), fast det är samma tal som intervallets övre gräns: den
som budar behöver ett tal och inte ett intervall (uppdragsgivarens beslut 2026-09-24). Rutan
säger var talet kommer ifrån, så att de två inte läses som två svar.

**En såld bostads egen affär rensas ur poolen innan dess pris skattas** (`valuation.without_own()`,
anropad från `build_report.model()`), annars får modellen se facit innan den gissar. Samma
funktion används av `method_figures.backtest()`, så modellens median och backtestets är samma tal.

### Steg 6 – Högt läge: inget påslag, varken i J eller vid sidan av det

Medianpriset per kvadratmeter är platt från plan två och uppåt, och det enda som syns är ett
avdrag för gatuplan och första våningen, så jämförelserna lägger ingenting på för höjd.

**Avdragen för gatuplan och första våningen är ett tal var för alla kvarter, och alltid
avdrag** (uppdragsgivarens beslut 2026-10-21; `method_figures.floors()`). Båda mäts inom varje
kvarter – våningens median mot plan två och uppåt i samma kvarter – och medianen över kvarteren
är avdraget. Mätt över alla kvarter på en gång blev gatuplanet ett påslag, eftersom
gatuplansaffärerna ligger tätare i de dyra kvarteren, fast nästan varje kvarter för sig visade
ett avdrag; första våningen rörde sig åt samma håll när förortskvarteren kom in. Två spärrar
gäller: ett tal över noll kapas till noll, och gatuplanet är aldrig värt mer än första våningen
– dess avdrag är minst lika stort. Mer precision än så – ett avdrag per kvarter, eller en
regression som också håller storleken fast – är inte beställt.

Det betyder inte att höjden är
gratis. En median per våning säger ingenting om vad som syns från fönstren, och provet mot de
sålda säger att ljuset betalas: de bostäder jämförelserna underskattade mest var nästan alla
ljusa översta våningar, och de gick långt mer över utgångspriset än materialet i övrigt. Vi
konkurrerar alltså med en budgivarskara som jagar samma egenskap, och det ska skrivas ut som det.
Det marknaden betalar för ljus och utblick når J genom utgångsprisläsningen i steg 4 och inte
genom en våningsterm.

Högt läge är värt något för oss bara genom **ljuset**: en hög våning ger oftare fönster mot ett
öppet landskap, och det är ljuset och inte våningen som vägs i rangordningen. En låg våning med
fri utsikt över vatten eller park står sig därför lika bra som en hög, och en hög våning mot en
gårdsfasad inte bättre än en låg. Det vägs inte i priset. Ett preferenspåslag om +2 % på budtaket
för översta och näst översta våningen gällde fram till 2026-09-20 och är borttaget.

## Rangordningen

Rangordningen räknas fram och är inte handskriven: `rank_check.ordna()` sorterar på summan, och
`build_report.RANK_ALL` är resultatet och ingen lista. Skriv aldrig in en plats för hand – ändra en
grad eller en vikt. Fram till 2026-09-24 var ordningen handskriven, och vägningen i handen visade
sig innehålla en regel ingen beställt, tillämpad på ett enda par. Varje kriterium har en skala
med jämnt fördelade steg och en vikt som är poängen för hela skalan, sämst till bäst
(`rank_check.VIKT`; tabellen här och koden ändras i samma veva, och rapporten trycker vikterna ur
koden):

| Kriterium | Skala, bäst till sämst | Vikt | Poäng per steg |
|---|---|---|---|
| Ljus | Utmärkt, Mycket god, God, Måttlig, Mindre god | 6 | 1,5 |
| Natur i utsikten | Utmärkt, Mycket god, God, Måttlig, Svag | 4 | 1 |
| Föreningens betyg | Mycket stark, Stark, Medel, Svag (och Okänd), Mycket svag | 4 | 1 |
| Uterum | Stor terrass, Stor balkong, Balkong, Ingen | 3 | 1 |
| Eldstad | Fungerande, Möjlig, Ingen | 1,5 | ojämnt: Fungerande 1,5, Möjlig 1 |

Vikten sätts för hela skalan och inte per steg, så att en kort skala inte väger mindre bara för att
den har färre steg; poängen per steg är vikten delad med antalet steg. Bostäderna ordnas efter
summan. Lika poäng skiljs åt kriterium för kriterium i viktordning – ljus, natur, förening,
uterum, eldstad; två med samma vikt tas i den ordning de står här; vid föreningen först på
betyget och sedan på föreningens poäng (se nedan), och Okänd, som saknar poäng, efter Svag – och
*ramen* avgör först när allt annat är lika. Ramen är alltså ingen vikt. Vikterna är ett val och
inte en skattning: de säger vad vi värderar, inte vad marknaden betalar. Att stegen på en skala
räknas som lika stora är ett antagande, och håller det inte ska skalan göras om, inte vikten.
Eldstaden är det enda undantaget, och med avsikt: en möjlig eldstad ger 1 poäng och en fungerande
1,5, eftersom det mesta av värdet ligger i att det finns en eldstad alls och resten i att den går
att elda i.

Natur som inte gått att bedöma räknas som Svag, på samma sätt som en förening vars skuld inte är
läst. Ljus som inte gått att bedöma gör bostaden omöjlig att räkna på; den står sist, av regel
och inte av poäng.

- **Ljuset** (`light_rating` i varje post) bedöms ur planritning och bilder: först hur öppet det är
  framför fönstren – vatten, park, fält och takåsar räknas alla som öppet, en gårdsfasad eller en
  husfasad tvärs över gatan inte – sedan hur många väderstreck fönstren vetter mot, vilket
  väderstreck, och fönsterytan med takfönster. Våningen räknas bara så långt den friar utsikten.
  En utsikt över vatten eller grönska räknas därmed två gånger, som öppet landskap och som natur;
  det är avsikten.
- **Uterummet** graderas Stor terrass, Stor balkong, Balkong eller Ingen. En egen uteplats på
  marken räknas som terrass. En fransk balkong är inget uterum, och inte heller en gemensam,
  bokningsbar takterrass.
- **Eldstaden** graderas Fungerande, Möjlig eller Ingen. Möjlig är en eldstad som inte är i bruk,
  en som enligt föreningen kan återinstalleras, och en befintlig skorsten att ansluta till. Säger
  annonsen ingenting om eldstad är svaret Ingen – en mäklare låter aldrig bli att nämna en – och
  av samma skäl räknas en eldstad som annonsen redovisar utan förbehåll som fungerande; att den
  får eldas avgörs av sotarens intyg.
- Uterum och eldstad står i `facts.UTERUM` och `facts.ELDSTAD`, handavlästa ur annonsens text,
  bilder och planritning och inte ur Boolis utrustningslista: Booli säger `balcony` om en fransk
  balkong och `fireplace` om en kakelugn som inte är i bruk. Där de två säger olika ska skälet stå
  i faktabasen; `rank_check.utrustning_motsagelser()` varnar annars.
- **Hiss är inget kriterium.** Den står i faktarutan och finns i priset som utrustning, men en
  motivering får inte luta sig mot den.

**Föreningens ekonomi vägs också i rangordningen, men bara det priset inte bär.**
Föreningsavdraget är ett väntevärde: till sitt motiverade värde är en bostad i en lånetyngd
förening ingen sämre affär i genomsnitt, och att straffa samma kronor en gång till i
rangordningen vore att räkna skulden två gånger – avdraget i kronor räknas därför inte in igen.
Det rangordningen väger är risken runt väntevärdet, som köparen bär och inte marknaden, samlad i
ett **föreningsbetyg** (`forening.betyg()`) i fem steg – Mycket stark, Stark, Medel, Svag, Mycket
svag – eller Okänd. Varje mått ger en styrka eller en svaghet; fler åt ena hållet ger Stark eller
Svag, minst två åt samma håll och fler än åt det andra ger Mycket stark eller Mycket svag. Tre
steg räckte inte: alla redovisade bostäder hamnade då på Medel.

- Betyget bygger på fyra mått: skulden per kvm, det ofinansierade underhållet per kvm,
  **räntechocken** (`rk × andel_12m`: räntekänsligheten gånger andelen av lånen som får ny ränta
  inom tolv månader, alltså vad en procentenhet kostar i avgift redan nästa år) och en
  **aviserad avgiftshöjning** som ännu inte ligger i annonsens avgift. De tre första mäts mot
  materialets egna kvartiler, inte mot branschens tumregler. Riskmåtten står i
  `facts.FORENINGSRISK`, handavläst ur bokslutens lånenoter och händelser efter räkenskapsåret.
- **Lån som ännu inte är placerade får ny ränta i sin helhet** (`lan_ej_placerade`, underförstått
  för `kalla="kostnadskalkyl"`, ger `andel_12m = 1`): i en nybildad förening före inflyttningen
  vilar avgiften på en antagen ränta, och hela skulden får sin första vid placeringen. Det gäller
  alltid för en kostnadskalkyl, och för en ekonomisk plan där det framgår att lånen inte är
  placerade; att placeringen inte är redovisad är något annat, och då är andelen okänd (`None`).
  Utan den regeln avgör läsbarheten betyget i nyproduktion, där skulden nästan alltid är hög och
  underhållet långt fram.
- Samma formel gäller för ny och gammal förening: nyproduktionens skuld är lika verklig, och en
  egen skala för nya hus skulle sätta en högt belånad ny förening över en lågt belånad gammal. Ett
  betyg som vilar på en kostnadskalkyl eller ekonomisk plan märks *prognos* (`forening.PROGNOS`,
  `build_report.prognos_text()`).
- En förening vars skuld inte är läst får betyget **Okänd**, som i rangordningen väger som Svag: i
  det motiverade värdet räknas den som genomsnittlig, eftersom det är det enda ärliga svaret i en
  värdering, men för valet av bostad är ovisshet en nackdel i sig.
- Soliditeten är medvetet ute, ur både pris och betyg: den mäter när föreningen köpte sitt hus.

Bredvid betyget står en **poäng** från 0 till 10 (`forening.poang()`), som ordnar föreningarna
inom samma betyg: varje mått räknas som sitt avstånd från materialets mitt i percentiler, och
bidragen summeras – inte medelvärdesbildas, så att två svagheter väger tyngre än en styrka som i
betyget – medan räntechocken och en aviserad höjning bara kan dra ned. Poängen ligger i betygets
eget band (Mycket svag 0–2, Svag 2–4, Medel 4–6, Stark 6–8, Mycket stark 8–10) och placeras där
efter sin rang bland föreningarna med samma betyg, så att poäng och betyg aldrig säger emot
varandra. Den skiljer bara lika i `rank_check.ordna()` och är ingen sjätte vikt; Okänd får ingen
poäng. Där sammanvägningen hamnar två steg från betyget listar `python forening.py` det som en
fråga om betygets regel, inte som något poängen ska jämna ut.

## Urvalet

Listan, startdatumet, urvalet och rangordningen är fyra frågor. `build_report.OBJECTS` är de
aktiva som startdatumet väljer; mängderna i `build_report.py` är `RANK_ALL` (rangordningen över dem
som klarar urvalet och går att köpa – allt som trycks med eget avsnitt; numret löper över hela
rangordningen, så "plats 6" betyder samma sak i varje tabell), `REJECTED` (analyserade men utanför
urvalet), `OUT_OF_PLAY` (kvar i listan men med annonsen borttagen) och `SOLD_IN_RUN` (de
startdatumet hade valt men som är sålda). Rapporten har ingen övre gräns för hur många som
redovisas – `common/shortlist.py` togs bort 2026-10-11, i båda repona.

**Analysen gäller bostäderna från ett startdatum** (uppdragsgivarens beslut 2026-10-16; från
2026-10-11 en visningsperiod med två datum). Varje körning anges med ett startdatum. Analysen –
dokumentrundan, faktabasen, kontrollerna före bygget och rapporten – omfattar de bostäder i den
sparade listan som har en visning från startdatumet, eller som aldrig har visats: utan planerad
visning, snart till salu eller till salu. En bostad vars alla visningar ligger före startdatumet
analyseras inte; en visning från dagen räcker, vad som än hölls före (uppdragsgivarens beslut
2026-10-20 — till dess avgjorde den första visningen). Startdatumet är i dag eller senare när det
anges; det sparade får passera under en körning, eller när en bostad tas bort utan nytt datum.
Samma regel gäller i husanalysen.

- `visning.py` sparar startdatumet i `src/visningsstart.json` och läser visningarna ur
  annonssidornas `showingsV2`, i Stockholmstid. En visning "enligt överenskommelse" utan datum
  räknas inte; en visning med datum men utan klockslag räknas. Startdatumet ligger i en fil och
  inte på kommandoraden, för att fem skript och bygget ska analysera samma mängd.
- **Booli tar bort en visning ur annonsen när den är hållen**, så en bostad som visats förra
  veckan ser i en nyhämtad sida ut som en som aldrig visats: `refresh_listings.py` och `visning.py` för in varje daterad
  visning i `src/visningslogg.json`, som aldrig rensas, och `python visning.py --fran-git` läser in
  dem som git-historikens sparade sidor bär. Loggen ser inte en visning som annonserats och
  hållits mellan två hämtningar, och en inställd visning står kvar som hållen; därför avslutas
  varje uppdatering med listan över bostäder som legat 30 dagar eller mer på Booli
  (`common/saved_list.long_on_booli()`), som förslag att ta bort ur listan.
- Det som är gemensamt med husanalysen — var startdatumet och loggen sparas, att en visning räknas
  först med en starttid, Stockholmstiden — ligger i `common/viewing.py`; `visning.py` står för det
  som är det här repots eget: var annonssidorna ligger och hur de läses.
- `broker_documents.py`, `document_set.py`, `document_watch.py`, vaktens dokumentspärrar,
  fingerprints och rapporten går bara över bostäderna startdatumet väljer
  (`visning.selection(ACTIVE)`); `refresh_listings.py` går över hela listan, och annonssidornas
  ålder mäts över hela listan, eftersom det är de sidorna som matar visningsloggen.
- En bostad i listan som aldrig analyserats står med en minimal rad i `facts.EJ_ANALYSERADE` tills
  en körning väljer den; väljer startdatumet en sådan stoppar vakten.

**Bostäder på begäran** (uppdragsgivarens beslut 2026-10-16). Därtill omfattar analysen de
bostäder uppdragsgivarna uttryckligen bett om, visade före startdatumet eller inte och med eller
utan plats i den sparade listan – också en bostad som bara finns på byråns egen sida och ännu
inte på Booli. En sådan bostad står kvar i varje körning tills begäran dras tillbaka eller den är
såld. Samma regel gäller i husanalysen och står i `common/requested.py`.

- `facts.PA_BEGARAN` (slug → dagen begäran gjordes) räknar upp dem. Posten är en full post i
  `facts.ALL`; `facts.py` stoppar på en rad utan aktiv post. `visning.selection()` tar med dem
  oavsett startdatumet, och `booli_list.deviations()` kräver inte att de står i listan.
- Rapporten märker dem "Tillagd på begäran", med "– inte på Booli" när det gäller, och räknar dem
  för sig (`build_report.BY_REQUEST`).
- En som **inte finns på Booli** bär `url_booli=None` och sina bekvämligheter för hand i
  `amenities` (Boolis nycklar, som `valuation._subjekt()` annars läser ur annonssidan); dess
  sparade mäklarsida är dess annonssida (`visning.source_file()`), som vakten och valvliggaren
  daterar den efter, och `broker_documents.py` säger STOPP när sidan inte går att läsa eller säger
  "såld" oftare än förut (`requested.sold_news()`) — en fråga till uppdragsgivaren, aldrig en
  borttagning. Ordningen för att lägga till och ta bort står i skillen.

**Urval: föreningen äger marken och har betyget Medel eller bättre.** Av de analyserade
bostäderna rangordnas och redovisas med eget avsnitt bara de vars förening **äger marken** och har
betyget **Medel eller bättre** (`PASSING_GRADES`) – Okänd räcker inte: en förening ingen har läst
är ingen att buda in sig i, hur fin bostaden än är. En bostad på begäran prövas inte mot betyget:
den redovisas och rangordnas oavsett föreningens betyg, och är föreningen Okänd står det en
varning före bud i dess avsnitt. Kravet på att föreningen äger marken gäller också den.
Tomträtten var rangordningens svans fram till 2026-10-16 och är sedan dess en del av urvalet
(uppdragsgivarens beslut), som i husanalysen. Priset avgör inte urvalet; det står i
rangordningstabellen och i ramens mening.

- `build_report.REJECTED` är de analyserade som inte klarar urvalet, med skälet; de står i en
  tabell under *Övriga bostäder* sist i rapporten – bostaden, dess visningar och skälet – och får
  inget avsnitt. En bortvald behöver bara det urvalet läser: föreningen och modellen.
- En utvald bostad behöver bilder, `CAPTIONS`, `RANK_REASONS` och `_GREEN_RATING`;
  `build_report.missing_per_property()` listar det som saknas innan bygget börjar. Bilderna är
  tre, eller så många som annonsen har när den har färre – en bostad som är snart till salu
  kan ha bara planritningen, och den trycks då med den (uppdragsgivarens beslut 2026-10-21).

**Sålda och borttagna.** En bostad som startdatumet väljer men som är såld, eller som står kvar i
listan med annonsen borttagen, rangordnas inte och får inget avsnitt, inte heller när den är
tillagd på begäran: det finns inget kvar att besluta om (uppdragsgivarens beslut 2026-10-16). Den
står i en egen tabell under *Övriga bostäder*, med utgångspris och slutpris där det finns, och får
ingen prisbedömning; en borttagen bostad står där också när den hade fallit på urvalet.

- `OUT_OF_PLAY` läses ur listkortets skede `Borttagen` (`booli_list.withdrawn()`) – listan är den
  enda källa som säger att en annons tagits bort.
- **En såld bostad analyseras inte**: `visning.selection()` släpper den när annonssidan säger såld
  (`visning.is_sold()`), så också dokumentrundan hoppar över den, och `visning.sold_in_run()`
  plockar fram den till tabellen. Dess slutpris räknas ändå i provet mot de sålda, som läser
  `facts.ALL`.

**En utgången bostad finns inte i rapporten och analyseras inte om** (uppdragsgivarens beslut
2026-10-01). Den rangordnas inte, får ingen rad och inget avsnitt, och inget skript hämtar eller
läser om den: `refresh_listings.py`, `areas.py`, `broker_documents.py`, `document_set.py` och
`document_watch.py` går bara över `ACTIVE` (de tre sista dessutom bara över dem startdatumet
väljer), och `incremental.classify()` får bara de analyserade i urvalet — de utgångnas cacheposter
förs vidare orörda, så att en bostad som kommer tillbaka inte räknas som ny. Underlaget bevaras i
`facts.ALL`, `raw/`, `docs/` och `images/`, och de kvarstående nycklarna i `CAPTIONS`,
`RANK_REASONS` och de andra tabellerna per bostad trycks inte. En bostad som gick till någon annan
är det enda facit vi har på prisnivån: det enda en utgången bostad fortfarande gör är att räknas i
provet mot de sålda (`method_figures.backtest()` räknar över `ALL`, och meningen om provet under
Kort svar räknar den — utan namn). Handskriven prosa om en bostad i listan ska inte jämföra den
med en utgången; ett slutpris i samma hus kan nämnas som en affär, utan bostadens namn.

## Rapporten

Rapporten skrivs på svenska med ReportLab, som `Analys Lägenheter från <datum>.pdf` i repo-roten,
där datumet är startdatumet. Den har tre slags avsnitt, i den här ordningen
(`build_report.story()`), och vart och ett börjar med `section_start()`: ny sida, rubriken i bandet
och en post på översta nivån i PDF:ens bokmärken (`common/tables.Anchor` med titel).

1. **Kort svar** (`summary_and_ranking()`) – underlagets datering och vaktens varningar; har bygget
   körts med `--forbiga-vakt` står det här, med vaktens invändningar. Därefter vad urvalet
   omfattar, ramens mening, föreningarnas betyg, rangordningstabellen och en mening per bostad
   (`RANK_REASONS`) om varför den står där den står. Rangordningstabellen har en kolumn
   **Visning** med bostadens visningar från startdatumet, eller "Ingen visning planerad" /
   "Visning enligt överenskommelse". Varje rad, och varje mening, är en länk till bostadens
   avsnitt.
2. **Ett avsnitt per rangordnad bostad** (`property_sections()`), i rangordningens ordning. Under
   rubriken står en rad med föreningen och mäklaren och, om bostaden har en visning från
   startdatumet, den närmaste ("Nästa visning: söndag 18/10 13:00"); utan daterad visning står
   där "Ingen visning planerad" eller "Visning enligt överenskommelse". Därefter tre bilder från byråns annonssida, bandet med graderna och priset i tre
   lager, fakta, föreningens nyckeltal, risker och prisbilden med stegen till motiverat värde.
3. **Övriga bostäder** (`others_section()`) – en tabell över de analyserade bostäder som inte
   klarar urvalet, med skälet, och en tabell över de bostäder som är sålda eller vars annons är
   borttagen, med utgångspris och slutpris där det finns. Avsnittet utgår när båda är tomma.

Rapporten har inget omslag, ingen begreppssida, inget metodavsnitt, inga jämförelser mellan
bostäderna, ingen föreningstabell, ingen redovisning av provet mot de sålda, ingen budstrategi,
ingen checklista, ingen källförteckning och inget förbehåll (uppdragsgivarens beslut 2026-10-16).
Det modellen säger ska flaggas om en enskild bostad står i dess avsnitt; det som gäller materialet
som helhet – provet mot de sålda, de skattade konstanterna och deras svagheter – står i den här
filen och redovisas av `python method_figures.py`.

**Rapporten har ingen historik** (uppdragsgivarens beslut 2026-09-25). Den beskriver läget som det
är, aldrig hur det kom dit: inget "sedan förra versionen", inga tillkomna eller utfallna objekt,
inga statusar per objekt (`ny`/`uppdaterad`/`oförändrad` stannar i terminalen och i cachen), inga
"fram till 2026-09-24 låg termen i J" och inga "valvet öppnades den 22:a". Metoden redovisas i
presens med sina skäl, och en bostad utanför listan beskrivs som det den är – såld, eller till salu
men inte i listan – utan datum för när den lämnade listan. Historiken hör hemma i kommentarer, i
den här filen och i git. Samma regel gäller husanalysen.

**Handskriven prosa namnger inga bostäder i de avsnitt som spänner över flera.** Kort svar räknas
fram ur tabellerna per bostad (`RANK_REASONS`, `_GREEN_RATING`, betyget), eftersom mängden byts
varje körning och en mening som namnger bostäder för hand namnger fel bostäder veckan efter. Text
per bostad står i tabeller med slug som nyckel; visningarna läses ur annonsen och inte ur texten.

**Bara det som ändrats analyseras om.** Finns rapporten redan används befintlig analys för de
bostäder vars data inte ändrats (fingerprints, se *Invarianter*), medan Kort svar och Övriga
bostäder, som spänner över flera bostäder, alltid byggs om.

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

`booli.fetch()` cachar på disk **utan utgångstid** – en fil som ligger i `raw/` hämtas aldrig om.
För att hämta om jämförelsematerial måste filerna raderas för hand. Objektens egna annonssidor är
undantaget: `refresh_listings.py` skriver över dem, men bara när svaret bevisligen är en läsbar Booli-sida.
Booli svarar 403 vid för täta anrop; `booli.PAUSE` (9 s) och `BACKOFF` finns för att vara en artig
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
motiveringen står i respektive moduls inledning. Bryt dem inte "tillfälligt". Reglerna under
*Värderingsmodellen*, *Rangordningen* och *Urvalet* hör hit lika mycket; här står det som rör
underlaget och vakten.

- **Objektslistan är Boolis, och den kontrolleras.** `lista.json` är en daterad avskrift av
  listsidan — inte ett snapshot, eftersom sidan kräver inloggning och byggs med JavaScript.
  `booli_list.deviations()` kontrollerar först avskriften mot sig själv (rubrikens antal mot antalet
  rader; läsningen görs i omgångar, och en avklippt omgång ser annars ut som en färdig lista),
  sedan listan mot faktabasen. En bostad som står i listan utan att vara analyserad, eller som
  analyseras efter att den tagits bort, **stoppar bygget**: listan ligger utanför repot och rör sig
  utan att en enda fil ändras, så ingen felsignal uppstår av sig själv. Raderna knyts till objekt
  via Booli-id ur `url_booli` — listan blandar `/bostad/` och `/annons/`, så det är taljen som
  jämförs, aldrig adressen. `booli_list.py` mäter listan mot `facts.ALL` och
  `facts.EJ_ANALYSERADE`, inte mot de redovisade.
- **`build_report.LIST_DATE` läses ur `lista.json`**. Den stod förut skriven för hand. Skriv inte
  tillbaka den: ett datum som står kvar när listan lästs om får rapporten att beskriva en annan
  läsning än den vakten kontrollerat.
- **`ALL` vs `ACTIVE` vs `EJ_ANALYSERADE` i `facts.py`.** `ACTIVE` är de analyserade som står i
  den sparade listan; `ALL` inklusive utgångna driver modell och backtest.
  Utgångna objekt raderas aldrig – de bär `active=False` och `left_list_on=<datum>`, tillkomna
  bär `added_on=<datum>`. `EJ_ANALYSERADE` är bostäder i listan som ingen körning valt
  än: en minimal rad (slug, namn, `url_booli`, `added_on`) som räcker för att
  `booli_list.py` ska känna igen dem och `refresh_listings.py` hämta deras annonssida. De står
  utanför `ALL`, eftersom allt som läser `ALL` väntar sig en full post. Väljer startdatumet en
  sådan stoppar vakten tills den flyttats till `ALL` och analyserats; lämnar den listan
  raderas raden.
  Motsvarande rader i `pools.OBJECT_POOL` och `pool_regression.INNER_CITY`/`OWN` måste stå kvar.
- **Provet mot de sålda är bredare än rapporten**, med flit: det mäts på hela den mängd
  `method_figures.backtest()` räknar på – modellens facit ska mätas på hela den mängd det räknats
  på.
- **Två fingerprints per objekt** i `build_report.py`: `fp_underlag` över vår egen avskrift och
  `fp_kalla` över vad annonssidan själv säger (`sald`, `slutpris`, `borttagen`). Bara den andra kan
  upptäcka att källan rört sig, och den betyder ingenting om inte `refresh_listings.py` har körts.
  Statusen de ger skrivs ut i terminalen och styr vakten, men trycks inte i rapporten.
- **Vaktens fingerprints kör bara på de aktiva.** En utgången bostads annonssida *har* rört sig
  — den bytte typ från `Listing` till `SoldProperty` när affären avslutades — men den är
  utanför analysen och klassas inte alls; dess cachepost står kvar orörd, så att en bostad som
  kommer tillbaka inte räknas som ny. Identiteten kontrolleras på de aktiva, och en träff på fel
  sida går till `SOURCE_DEVIATIONS` och varnar.
- **Dokumentuppsättningen är en tredje axel**, inte en del av någon av summorna. Vilka
  föreningsdokument som ligger i `docs/` bokförs per objekt i cachen och ger status `nya dokument`.
  Att i stället hasha in dem i `fp_underlag` vore fel: "uppdaterad" betyder *vi har fört in något
  nytt*, och en nedladdad årsredovisning som ingen läst är raka motsatsen. Baslinjen flyttas fram
  först när avskriften hunnit ikapp, annars blir flaggan en engångssignal. Se `document_set.py`.
- **Vakten** (`prebuild_check.py`) stoppar bygget när annonssidorna är äldre än 14 dagar, när ett dokument
  tillkommit utan att vara inläst eller när urvalet glidit ifrån den sparade listan. Att en
  annonssida saknas eller pekar på fel bostad är däremot en **varning**: rapporten trycker raden
  bland vaktens varningar under Kort svar, och en trasig sida låser inte bygget för de övriga
  bostäderna.
  Ta inte bort vakten – använd `--forbiga-vakt`, som skrivs ut i rapporten.
- **Ett tillkommet dokument är ett stopp**, inte en varning: i en bostadsrätt sitter de tunga
  posterna i föreningen, så ett läst bokslut flyttar hela föreningsbedömningen från mäklarens
  sammanfattning till granskade tal — och sammanfattningen är skriven av den som ska sälja. Spärren
  lyfts genom att dokumentet förs in i `facts.py`, eller — om det lästs utan att föranleda
  ändring — med `python document_set.py --kvittera <slug>`. Vakten stoppar också när
  `facts.DOCUMENT_COVERAGE` säger "Saknas" om en handling som faktiskt ligger i `docs/`.
- **Ett okontrollerat dokumentvalv är också ett stopp**, ett steg närmare källan. Säger
  täckningstabellen att en årsredovisning saknas, och har ingen varit tillbaka hos mäklaren
  sedan annonssidan hämtades om, så vilar analysen på något ingen har kontrollerat — och för de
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
  `images/<slug>/sel{1,2,3}.jpg`, `docs/<slug>_<typ>.pdf`, `pools.OBJECT_POOL`, cachen.
- Bilder: tre per objekt (färre bara när annonsen har färre) i `images/<slug>/sel1..3.jpg`, hämtade för hand från byråns annonssida via
  Claude-in-chrome. `build_report.image_row()` genererar `sel*_c.jpg` (beskuren 3:2) automatiskt –
  radera dem om originalen byts. Bildtexter står i `CAPTIONS` i `build_report.py`.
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
- `facts.DOCUMENT_COVERAGE` är tabellen över vilket dokumentunderlag varje objekt vilar på. Rapporten
  trycker den inte sedan 2026-10-16, men vakten läser den. Den bor i faktabasen och inte i
  `build_report.py` just för att `document_set.contradictions()` ska kunna kontrollera den mot `docs/`
  utan att bygga.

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
2. Är bostaden bara visad före startdatumet räcker en minimal rad i `facts.EJ_ANALYSERADE`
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
   med den — namnet ska inte stå kvar någon annanstans i prosan.
3. `python areas.py` för att hämta annonssidan och se Boolis områdeshierarki.
4. Välj fin och grov pool i `pools.py` – finpoolen på kvartersnivå, aldrig gatunivå – och lägg in
   objektet i `pools.OBJECT_POOL`. Ny finpool placeras dessutom i `pool_regression.INNER_CITY`
   eller `OWN`, som ett medvetet beslut och inte som bifang.
5. `python fetch_sold_prices.py` (bara nya pooler hämtas), sedan `python enrich.py`.
6. Graderna som ger bostaden dess plats — `light_rating` satt enligt ljusets bedömningsgrund,
   en rad i `_GREEN_RATING`, `facts.UTERUM` och `facts.ELDSTAD` (föreningens betyg räknas ur
   `forening`-fältet) — och en rad i `RANK_REASONS` som säger varför den står där den hamnade,
   en rad i `facts.RENOVERING` (tom lista om inget är slitet och prissatt; `RENOVERING_OKAND` om
   skicket inte går att bedöma),
   föreningsdokument till `docs/` och en rad i `facts.DOCUMENT_COVERAGE`. Klarar bostaden
   urvalet behövs dessutom tre bilder i `images/<slug>/` med bildtexter i `CAPTIONS`. Klarar
   den inte urvalet trycks den bara i tabellen över bortvalda, och då behövs inga bilder – men
   underlaget hämtas, kontrolleras och bevaras precis som för de övriga. Spara också mäklarsidan som `raw/<slug>_<byrå>.html` – utan
   den kan objektets dokumentvalv aldrig kontrolleras, och `broker_documents.py` säger då "ingen sparad
   mäklarsida i raw/".
7. `python method_figures.py` och `python valuation.py <slug>` innan `python build_report.py`.
