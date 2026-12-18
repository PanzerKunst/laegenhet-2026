# MODELL.md

Värderingsmodellen och föreningsbetyget i detalj, med skälen. `AGENTS.md` sammanfattar reglerna;
den här filen läses innan något ändras i modellen. Ändras en regel ändras koden och den här
filen i samma veva, och säg till om de säger olika.

**En ändring av J eller maxbudet prövas också i en simulerad nedgång** och med värdering bakåt i
tiden, inte bara mot de sålda (uppdragsgivarnas beslut 2026-12-05: att köpa för dyrt väger tyngre
än att bli överbjuden). `python backtest.py --downturn` sänker varje försäljning efter en
vändmånad med 1,5 % i månaden (`--turn`, `--fall`), låter utgångspriserna stå så att budpremien
faller med, bygger om prisindexet och värderar försäljningarna efter vändningen bara ur dem före.
Kör den före och efter ändringen: ett negativt fel betyder att J står över vad köparna betalar, och
en ändring som gör det felet större ska ha ett skäl som väger tyngre.

## Värderingsmodellen

Priset redovisas i **tre lager**, i den här ordningen. **Bedömt slutpris** (J_låg–J_hög) är vad
marknaden sannolikt betalar. **Motiverat värde** är vad bostaden är värd för oss när föreningens
ekonomi och bostadens eget skick är avräknade. **Maxbudet** är det högsta vi bjuder. De två första
säger något om bostaden; maxbudet är det högre av deras två övre gränser och ingenting annat.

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

**Tidsfönstret ankras mot underlagets datahorisont, inte mot klockan** (`valuation.data_horizon()`).
Följer ankaret klockan svälter fönstret när hämtningen blir gammal, och inaktualitet förkläs till
marknadsrörelse. Glappet flaggas i stället via `DATA_AGE_FLAG`.

### Steg 3 – Två stegar, och bara så många steg som krävs

Utgångsläget är sex månader och ±15 %. Ger det färre än 5 jämförelseobjekt vidgas först
**tidsfönstret** till 12 och i sista hand 18 månader. Räcker inte heller det vidgas
**storleksbandet** till ±25 % och i sista hand ±35 % (`WINDOW_LADDER`, `BAND_LADDER`).

Ordningen är inte godtycklig: ett äldre slutpris går att föra fram med tidsfaktorn och kostar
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
i storlek, i andra hand i tid – och inte fler än femton. Delar flera försäljningar sista platsen
(samma avstånd i storlek, sålda samma dag) kommer alla med (beslut 2026-12-18), så urvalet kan bli
någon fler. Tidigare avgjorde ordningen i `slutpriser.json`, och för Malmgårdsvägen 28 flyttade det
förväntade slutpriset med upp till 6,5 %.

**En försäljning räknas en gång** (beslut 2026-12-18). Booli kan skriva samma affär med en annan
stavning, ett annat datum eller på en annan sida från en hämtning till nästa; `normalise.unique()`
tar bort dubbletterna i varje pool när den läses (`normalise.same_sale()` bär reglerna). Boolis
områden överlappar dessutom: SoFo ligger i Katarina/Sofia, och en affär där ska synas i bådas
urval. Men i det som mäts över flera pooler tillsammans – prisindexet, k_boa och de poolade
budpremierna – räknas den en gång, i den minsta poolen (`normalise.each_sale_once()`). Det gäller
också våningsavdraget och utrustningen, men inte byggnadsepoken: den blev då för tunn och träffade
de sålda sämre (6,90 mot 6,82 % i medelfel), se `method_figures.eras()`.

**Försäljningar i samma förening.** En affär i samma förening har samma ekonomi och nästan alltid
samma läge och epok som bostaden vi värderar. Föreningens adresser står i
`facts.ASSOCIATION_ADDRESSES`, handlästa ur dess egna handlingar, eftersom Boolis slutprisrader bara
bär en gatuadress och en förening ofta har flera. En bostad som saknas där prövas bara mot sin egen
adress, och det gör också raderna i `backtest.py`, som saknar handlingar. Affärerna hämtas ur bostadens
fina pool. Finns minst två sådana väger de fyra
gånger så tungt som en rad ur poolen i övrigt. Finns bara en väger den dubbelt om den ligger inom
±15 % i storlek. Längre bort redovisas den vid sidan av prisbilden utan att styra den: en enskild
affär kan lika gärna spegla en ovanligt fin bostad som en ovanligt ivrig köpare, och underlaget
säger inte vilket. Fram till 2026-11-05 styrde en enskild affär aldrig; prövad över materialet
minskade den dubbla vikten felet, medan de sålda bostäderna inte kunde skilja reglerna åt. Fyra
gånger så tungt gav mer och flyttade bostäderna längre på samma underlag, så den försiktigare
vikten valdes.

Saknar en affär i föreningen byggår tar den byggåret från en annan affär på samma gatunummer
(`valuation._with_known_year()`). Annars får ett och samma hus epokjustering på en affär och ingen
på nästa, vilket i en förening med hus från två epoker ger ett stort hopp inom huset.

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
rät linje genom åren: en rät linje lägger på värde för varje år bakåt även inom en epok där
marknaden inte gör någon skillnad alls, och ger ett hus från 1840 över en miljon mer än ett från
1889 fast båda handlas likadant.

**Epokens nivåer mäts inom varje kvarter** (uppdragsgivarens beslut 2026-11-05;
`method_figures.eras()`), på samma sätt som våningsavdragen i steg 6: epokens median mot 1900–29 i
samma kvarter, och medianen över kvarteren är nivån. Mätt över alla kvarter på en gång bar nivån
också var epokens hus står, eftersom affärerna från 1930–59 ligger tätare i de billiga
förortskvarteren: steget från 1900–29 blev 23 %, mot omkring 10 % inom ett kvarter. Ett hus från 1944
i Vasastan fick på så vis 1,3–2,5 Mkr dragna på 11 av sina 15 jämförelser. Provet mot de sålda talar
åt två håll, och det ska sägas rakt ut: jämförelserna ensamma blev bättre (medelfel 9,7 → 9,2 %),
men J som helhet något sämre (6,6 → 6,9 %). Nivåerna valdes för att mätningen är riktig och inte för
att provet krävde dem; samma riktning gäller för alla prövade gränser för hur många affärer ett
kvarter behöver, så gränserna är våningsavdragens och inte anpassade till provet.

**Utrustning** – hiss, balkong, öppen spis – skattas ur de jämförelseobjekt där annonssidan
redovisar den. Justeringen görs bara när både bostaden och jämförelseobjektet har en redovisad
lista: källan anger vad som finns, inte vad som saknas, så en tom lista betyder *vet ej* och
inte *inget*. Hur väl varje term är underbyggd ska gå att se – en egenskap som nästan alla
objekt har identifieras ur ett fåtal motexempel och är därmed instabil.

Våningsfaktorn bär det marknaden faktiskt betalar för våningsplan, vilket i det här materialet
är ett avdrag för gatuplan och första våningen och ingenting mer – se steg 6. Avgiftsfaktorn kapitaliserar
skillnaden i månadsavgift – en låg avgift betalas för i priset. Objektsfaktorn är en
dokumenterad procentsats för bestående egenskaper och karaktär som inte ligger i någon annan
term. Skicket ligger inte här; det når J bara genom utgångsprisläsningen och dras inte i steg 5
(uppdragsgivarens beslut 2026-12-02).

#### Tidsfaktorn – materialets eget prisindex

**Tidsfaktorn är ett prisindex som mäts ur slutpriserna vid körning**, inte en fast takt per
månad (uppdragsgivarnas beslut 2026-12-05; `method_figures.price_index()`, reglerna i
`common/time_index.py`, delad med husanalysen). Fram till dess räknades varje jämförelseobjekt
upp med 0,6 % i månaden, avläst en gång ur Svensk Mäklarstatistik. En fast takt kan bara driva
uppåt: den dag priserna vänder fortsätter den att lyfta gamla affärer, och J – och maxbudet med
det – hamnar över vad marknaden betalar. I en simulerad vändning från +0,5 till −1 % i månaden
låg J med den fasta takten 1,1 % över marknaden i snitt och 2,3 % över efter tre månader.

Varje försäljning ger en punkt: dess kr/kvm mot sin fina pools median, i logaritmisk skala, så
att en månad med många affärer i dyra kvarter inte läses som en uppgång. Nivån en månad är
medianen av punkterna i den och månaden före (**två månader**, `INDEX_WINDOW`), och ett
jämförelseobjekt förs till värderingsmånaden med skillnaden i nivå mellan de två månaderna – som
blir negativ när marknaden faller. Två månader är en avvägning mellan brus och fördröjning: en
månad flyttade nivån 1,5 procentenheter från månad till månad utan att marknaden gjorde det, tre
månader hade bara fångat drygt hälften av ett simulerat fall efter ett kvartal, och två fångade
tre fjärdedelar till en tredjedel av bruset. **Nivån skrivs aldrig fram**: efter materialets
sista månad gäller den senast uppmätta, och en månad med för få affärer (färre än
`INDEX_MIN_N` i fönstret) tar nivån från månaden före. Indexet bygger på kr/kvm och inte på
modellens egna avvikelser; prövat mot det senare (2026-12-05) blev det inte bättre för
lägenheterna, och det hade krävt att varje försäljning i materialet värderades vid varje bygge.
Husen behöver det andra (se husanalysens MODELL.md).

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
- **Budgivningen läses bara av de senaste tre månaderna** (`valuation.OVERBID_MAX_AGE`,
  uppdragsgivarnas beslut 2026-12-05): värderingsmånaden och de två före. När en marknad vänder
  faller budpremien före priserna, och en läsning som tog sina kvoter från upp till arton månader
  bakåt skulle fortsätta lyfta J med marknadens gamla aptit. Ett äldre jämförelseobjekt räknas
  fortfarande som justerat belopp; det ger bara ingen kvot. Mätt på de sålda, värderade per
  försäljningsdagen, flyttade indexet och det kortare fönstret tillsammans felet från +4,5 till
  +3,9 % och medelfelet från 7,6 till 7,3 %.
- **Har färre än `asking.MIN_RATIOS` (tre) av jämförelseobjekten från de senaste tre månaderna
  båda priserna läses marginalen över utgångspriset av hela materialet**
  (`valuation.pooled_ratios()`): alla försäljningar i alla kvarter som har båda priserna och
  gjordes under samma tre månader. Det flaggas i bostadens avsnitt. **Saknar bostaden utgångspris vilar J på jämförelserna ensamma**, och bandet
  under bilderna säger "bara jämförelser" – samma regel som för en förening vars underlag inte
  är läst.
- **Utgångspriset bär bostadens skick**, och det är det enda stället där skicket når priset:
  bostadens egen renovering dras inte i steg 5 (uppdragsgivarens beslut 2026-12-02).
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

Avdraget (`association.py`) är **vår andel av föreningens skuld, mätt som avvikelsen från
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
fältet är ett tal – men `association.check()` jämför dem och vakten varnar när de glider isär.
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
bara slipper ett avdrag. Halvan vilar på `facts.MAINTENANCE`, en tabell över när varje förening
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

**J lyfts inte för att de sålda gick över det** (uppdragsgivarnas beslut 2026-12-05). Bostäderna
i listan har gått i snitt några procent över J:s median och var tredje över J_hög, medan
marknaden som helhet inte gör det: det är urvalet – ljus, utsikt och balkong, som marknaden
betalar för och modellen bara delvis ser – och inte en eftersläpning. En korrigering som lärts av
de andra sålda skulle sänka felet, men lägenhetens maxbud är aldrig lägre än J_hög, så den skulle
höja buden. Att köpa för dyrt väger tyngre för uppdragsgivarna än att bli överbjudna, och J står
kvar som marknadens bedömning; försiktigheten hör hemma i motiverat värde och maxbud, inte i ett
J som sänkts eller höjts med flit.

**Provet mot de sålda värderar varje bostad per dagen den såldes** (`method_figures.backtest()`,
`valuation.value_of(..., as_of=)`, uppdragsgivarnas beslut 2026-12-05): bara försäljningar fram
till dess, åldrar och prisindex räknade till den månaden. Dagen är den då annonsen togs ned –
försäljningen, eller några dagar efter. Värderad per i dag såg bostaden också jämförelseobjekt
som såldes efter den, till en senare prisnivå, och provet såg bättre ut än det var.

**Varningen för en vändning** (`method_figures.market_drift()`, `common/backtest.drift()`):
varje berikad försäljning de senaste tre månaderna värderas som rapporten värderar en bostad i
dag, men bara ur försäljningarna före den, och snittet av slutpris mot J:s median redovisas per
månad. På en stadig marknad ligger det nära noll eller över. Går den senaste månaden mer än 1 %
under (`DRIFT_THRESHOLD`) säger *Kort svar* att marknaden kan ha vänt: indexet mäter ett fall
först när affärerna kommer in, så prisbilderna och maxbuden kan då ligga för högt. Gränsen är
ungefär två gånger slumpen i en månad med några hundra affärer. `backtest.py` ser inte en
vändning, eftersom den värderar åt båda hållen i tiden.

**Motiverat värde = J_x − premie − föreningsavdrag** (`valuation.justified_value()`), där
**premie = hälften av det J_x ligger över jämförelserna ensamma**, mätt på samma nivå (P25, median
eller P75) och noll där J_x inte ligger över dem (`valuation.PREMIUM_SHARE`, uppdragsgivarens beslut
2026-11-05). Utgångsprisläsningen är oftast rätt om marknaden, men vad en budgivning betalar är inte
detsamma som vad bostaden är värd för den som kan behöva sälja vidare, och ett högt utgångspris
lyfte annars det motiverade värdet krona för krona. Andelen är vald och inte skattad: J är orört,
så provet mot de sålda kan inte pröva den, och någon uppskattning av andrahandspriset görs medvetet
inte. Regeln sänker det motiverade värdet där utgångspriset drar J över jämförelserna; maxbudet
sänker den inte sedan 2026-11-16, eftersom maxbudet aldrig går under J_hög. Saknar bostaden utgångspris, eller säljs den till fast pris, är J jämförelserna
och premien noll. Regeln gäller lägenhetsanalysen; husanalysen har den inte.

**Bostadens egen renovering dras inte** (uppdragsgivarens beslut 2026-12-02). Fram till dess
stod här R = 0,7 × akut + 0,2 × värdehöjande, ur tabellen `facts.RENOVATION`. Uppdragsgivarna är
händiga, och renoveringsbehov ska inte räknas emot en bostad; skicket når priset bara genom
utgångsprisläsningen, och kostnaden står som prosa i bostadens avsnitt. I en bostadsrätt äger
man ytskiktet och inåt; tak, stammar, fasad och fönster är föreningens, och kritisk renovering av
huset fångas i föreningsavdragets underhållshalva. Husanalysen har kvar sin R.

Intervallets motsvarighet till medianen är **motiverat mittvärde** (`v_med`) = förväntat slutpris
− premie − föreningsavdrag, med föreningsavdraget kapat mot medianen som det kapas mot J_låg och J_hög.
Det är det pris rangordningstabellen visar, och det står också i varje bostads prisruta och i
stegen från bedömt slutpris till motiverat värde – men det styr inte maxbudet.
`build_report.model()` bär `v_lag`/`v_med`/`v_hog`.

**Maxbud = max(J_hög, det motiverade värdets övre gräns)** (`valuation.max_bid()`,
uppdragsgivarens beslut 2026-11-16), och inget annat tal – inget påslag för högt läge, och ingen
budget: analysen har ingen ram sedan 2026-10-23. Fram till 2026-11-16 var maxbudet det motiverade
värdets övre gräns ensam, och låg det under det förväntade slutpriset flaggades bostaden som
sannolikt överbjuden. Nu går maxbudet aldrig under J_hög och därmed aldrig under det förväntade
slutpriset, så flaggan är borttagen: premien och föreningsavdraget sänker det motiverade värdet
men inte budet, och lyfter det bara där det motiverade värdet går över J_hög – en förening som är
bättre än materialets median med mer än premien. Regeln gäller lägenhetsanalysen;
husanalysen har kvar den gamla. **Vid fast pris finns inget maxbud**, eftersom det inte finns
någon budgivning: i stället prövas det fasta priset mot det motiverade värdets övre gräns, och det
trycks hur mycket det ligger över eller under den. Maxbudet bärs som fältet `maxbud` ur
`justified_value()` och trycks i en egen ruta i bandet under bilderna (`verdict_band()`): den som
budar behöver ett tal och inte ett intervall (uppdragsgivarens beslut 2026-09-24). Rutan säger
vilken av de två övre gränserna talet är, så att de inte läses som tre svar. Lånet i
månadskostnaden räknas på maxbudet.

**Taket för månadskostnaden är inte en del av modellen** (uppdragsgivarens beslut 2026-12-06).
Där maxbudet kostar mer än `build_report.MONTHLY_CAP` i månaden trycks i en femte ruta det högsta
pris som ryms inom det (`build_report.capped_bid()`, avgiften efter aviserad höjning), och under det
*under bedömt slutpris* där det ligger under J_låg – annars ingenting. Maxbudet
sänks inte till taket. Ett maxbud som sänktes skulle blanda två frågor – vad bostaden är värd och
vad ni vill betala i månaden – och rapporten kunde då inte längre skilja en bostad som är dyr för
sitt värde från en som är dyr för plånboken. Taket beror bara på avgiften och antagandena, inte
på bostaden: en högre avgift ger ett lägre tak.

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


## Föreningsbetyget

**Föreningens ekonomi vägs också i rangordningen, men bara det priset inte bär.**
Föreningsavdraget är ett väntevärde: till sitt motiverade värde är en bostad i en lånetyngd
förening ingen sämre affär i genomsnitt, och att straffa samma kronor en gång till i
rangordningen vore att räkna skulden två gånger – avdraget i kronor räknas därför inte in igen.
Det rangordningen väger är risken runt väntevärdet, som köparen bär och inte marknaden, samlad i
ett **föreningsbetyg** (`association.grade()`) i fem steg – Mycket stark, Stark, Medel, Svag, Mycket
svag – eller Okänd. Varje mått ger en styrka eller en svaghet; fler åt ena hållet ger Stark eller
Svag, minst två åt samma håll och fler än åt det andra ger Mycket stark eller Mycket svag. Tre
steg räckte inte: alla redovisade bostäder hamnade då på Medel.

- Betyget bygger på fyra mått: skulden per kvm, det ofinansierade underhållet per kvm,
  **räntechocken** (`rk × andel_12m`: räntekänsligheten gånger andelen av lånen som får ny ränta
  inom tolv månader, alltså vad en procentenhet kostar i avgift redan nästa år) och en
  **aviserad avgiftshöjning** som ännu inte ligger i annonsens avgift. De tre första mäts mot
  materialets egna kvartiler, inte mot branschens tumregler. Riskmåtten står i
  `facts.ASSOCIATION_RISK`, handavläst ur bokslutens lånenoter och händelser efter räkenskapsåret.
- **Lån som ännu inte är placerade får ny ränta i sin helhet** (`lan_ej_placerade`, underförstått
  för `kalla="kostnadskalkyl"`, ger `andel_12m = 1`): i en nybildad förening före inflyttningen
  vilar avgiften på en antagen ränta, och hela skulden får sin första vid placeringen. Det gäller
  alltid för en kostnadskalkyl, och för en ekonomisk plan där det framgår att lånen inte är
  placerade; att placeringen inte är redovisad är något annat, och då är andelen okänd (`None`).
  Utan den regeln avgör läsbarheten betyget i nyproduktion, där skulden nästan alltid är hög och
  underhållet långt fram.
- Samma formel gäller för ny och gammal förening: nyproduktionens skuld är lika verklig, och en
  egen skala för nya hus skulle sätta en högt belånad ny förening över en lågt belånad gammal. Ett
  betyg som vilar på en kostnadskalkyl eller ekonomisk plan märks *prognos* (`association.FORECAST`,
  `build_report.forecast_text()`).
- En förening vars skuld inte är läst får betyget **Okänd**, som i rangordningen väger som Svag: i
  det motiverade värdet räknas den som genomsnittlig, eftersom det är det enda ärliga svaret i en
  värdering, men för valet av bostad är ovisshet en nackdel i sig.
- Soliditeten är medvetet ute, ur både pris och betyg: den mäter när föreningen köpte sitt hus.

Bredvid betyget står en **poäng** från 0 till 10 (`association.score()`), som ordnar föreningarna
inom samma betyg: varje mått räknas som sitt avstånd från materialets mitt i percentiler, och
bidragen summeras – inte medelvärdesbildas, så att två svagheter väger tyngre än en styrka som i
betyget – medan räntechocken och en aviserad höjning bara kan dra ned. Poängen ligger i betygets
eget band (Mycket svag 0–2, Svag 2–4, Medel 4–6, Stark 6–8, Mycket stark 8–10) och placeras där
efter sin rang bland föreningarna med samma betyg, så att poäng och betyg aldrig säger emot
varandra. Den skiljer bara lika i `rank_check.rank()` och är ingen sjätte vikt; Okänd får ingen
poäng. Där sammanvägningen hamnar två steg från betyget listar `python association.py` det som en
fråga om betygets regel, inte som något poängen ska jämna ut.
