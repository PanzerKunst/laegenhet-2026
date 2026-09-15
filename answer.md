# Är `IDAG` hårdkodad ett problem — och vad ska den sättas till?

Ja — och den ursprungliga rekommendationen (`date.today()`) var fel. Bevisningen pekar åt andra hållet.

## Vad `IDAG` faktiskt styr

Tre saker, och de vill inte ha samma ankare:

1. **Urvalsfönstret** (`_traffar`) — är den här försäljningen färsk nog att vara jämförelseobjekt?
2. **Tidsfaktorn** (`justera`) — räkna upp ett äldre slutpris till dagens prisnivå.
3. **`kapa`-tiebreaket** — kosmetiskt.

## `today()` är det farliga valet

Simulering: samma dataset kört vid senare startdatum. Om `IDAG` följer klockan driver ett
inaktuellt dataset inte mjukt med trenden — fönstret svälter och jämförelseurvalet blandas om
till den smala skiva som överlever fönstret:

| | nu | +3 mån | +6 mån | n | fönster |
|---|---|---|---|---|---|
| Folkungagatan 118 | 10,42 | 9,75 | **7,50** | 15/15/15/15 | 6/6/6/6 |
| Atlasgatan 11 | 11,32 | 10,85 | 10,41 | 15/15/15/**5** | 6/6/6/6 |
| Hantverkargatan 81 | 12,78 | 12,35 | 12,81 | 15/15/15/**5** | 6/6/6/6 |
| Pipers väg 165 | 8,41 | 9,32 | 9,60 | 5/5/8/7 | 18/18/12/12 |
| Disponentgatan 6 | 9,19 | 9,36 | 9,53 | 13/12/6/13 | 6/6/**12** |

Sju objekt eskalerar tyst från 6- till 12-månadersfönster vid +6. Folkungagatan rör sig −28 %.
Notera riktningen: tidsfaktorn kan bara trycka **upp** (+3,7 % på sex månader), så de −28 % är ren
urvalsomblandning — ett 6-månadersfönster mätt från en framtida klocka behåller bara den sista
månadens data, och medianen av den godtyckliga skivan är ett annat tal.

Det är det värsta felläget som finns att välja: inaktualitet förklädd till marknadsrörelse, och
stegflaggorna (”fönster 12 mån”) tänds och pekar på en tunn delmarknad när den verkliga orsaken är
en gammal hämtning.

## Datahorisonten är rätt ankare för urvalet

Att ankra mot `max(datum)` över poolerna gör körningen reproducerbar — samma dataset ger samma J
oavsett när rapporten byggs — och inaktualitet kan då inte längre flytta talet alls. Den blir ett
dokumentationsproblem i stället, alltså den sort man kan se.

Just nu är detta en **nolländring**: `max(datum)` är 2026-09-13, exakt den nuvarande hårdkodningen.
Poolernas egna maxdatum spänner 2026-09-09 till 2026-09-13, och `manader()` räknar i hela månader,
så global kontra per pool spelar ingen roll här. Global max är att föredra — en pool vars hämtning
misslyckats syns då som tunn, vilket är upplysande, i stället för att tyst få ett bredare
effektivt fönster.

## Tidsfaktorn är den enda genuina bedömningsfrågan

Att räkna upp till *idag* är vad man vill ha inför ett bud, men varje månads glapp är
trendextrapolation över månader ingen observerat. Att räkna upp till *datahorisonten* uppfinner
aldrig prisrörelse, men då är J ”nivån per datadatumet” och driften bärs i huvudet.

Under ungefär en månad är de två omöjliga att skilja åt (0,6 %). Bortom det är båda fel och svaret
är att hämta om, inte att välja bättre formel. Därför: ankra båda mot datahorisonten och lägg
kraften på att göra glappet omöjligt att missa — skriv värderingsdagen och datadatumet på omslaget
och flagga glappet i samma kanal som stegvidgningarna när det överstiger en månad. Då blir ”din
rapport är inaktuell” ett synligt påstående i stället för ett tyst — vilket är precis det fel hela
den här genomgången startade i.

Om J i stället alltid ska tala per byggdatum är alternativet delat ankare — urval mot
datahorisonten, `f_tid` mot idag — med samma flagga. Båda är försvarbara; det som inte är
försvarbart är att låta klockan röra fönstret.

## Ett ställe där `today()` är korrekt

Samma hårdkodning är duplicerad i `djup.py:16` och `hamta_slut.py:24`, där den avgör hur djupt
Booli-skrapningen ska bläddra (hämta tills äldsta raden faller utanför fönstret). Det är ett beslut
som fattas vid hämtningen med nätverket öppet, så där är klockan rätt ankare — de två ska använda
`date.today()`, och konstanten ska sluta vara copy-pastead över tre filer.

## Reviderat steg 0

Härled `IDAG` i `varde_lgh.py` ur poolens senaste slutprisdatum; `today()` i de två skraporna; en
enda definition som importeras; båda datumen plus glappet på omslaget, med flagga efter en månad.
Ingen ändring av något nuvarande tal.
