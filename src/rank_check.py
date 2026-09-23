# -*- coding: utf-8 -*-
"""Rangordningen mot sina egna kriterier.

Rangordningen ar handskriven, och det ska den forbli: gronska och ljus ar
bedomningar gjorda mot annonsbilderna, och vikter mellan dem vore pahittade tal
som ser vetenskapliga ut -- samma invandning som Task.md riktar mot fyra
skattade prislappar pa underhallet. Men en handskriven ordning kan sjalv inte
marka nar den sager emot sina egna kriterier, och fram till 2026-09-23 vagdes
foreningen in i prosan pa vissa rader och inte alls pa andra. Den har modulen
ar det som marker det.

Den jamfor varje par dar A star fore B och varnar nar B har en starkare forening
an A och dessutom ar minst lika bra pa de tre ovriga uttalade kriterierna --
gron utblick, ljus och ramen. Ett sadant par ar en ordning dar foreningen inte
fatt vaga alls. Det kan finnas skal utanfor kriterierna -- hiss, planlosning,
upplatelseform -- och da far varningen sta kvar och tryckas: en rangordning
som medvetet gar emot ett av sina egna kriterier ska saga det till lasaren,
inte bara till den som bygger. Nagon undantagslista finns inte, av samma skal:
ett tyst undantag ar precis det kontrollen ar till for att hindra.

Kontrollen fragar bara om foreningen, inte om de ovriga kriterierna sinsemellan.
Den provades forst som en allman dominanskontroll over alla fyra och gav sjuttio
par, nastan alla dar en bostad star lagre an en annan med samma gronska och ljus
av skal som motiveringarna redan skriver ut -- hiss, lage, energiklass,
underlagets tunnhet. Att gora de fyra kriterierna till hela sanningen vore att
gora om rangordningen till en poangsumma med storre anspråk an den har.

En varning och inte ett stopp: rangordningen ar en bedomning, och ett stopp
skulle gora koden till domare over den. Varningen trycks pa omslaget som vaktens
ovriga, sa att en ordning som motsager sig sjalv inte gar ut tyst.

Svansen -- de som inte uppfyller grundkravet att foreningen ager marken -- star
dar den star av en regel och inte av sina meriter, och jamfors inte. Ett
kriterium som saknar bedomning ("Ej bedömd") gor paret ojamforbart i stallet
for att raknas som samst: att vi inte sett gardsbilden ar inget besked om
utsikten.
"""
GRON = {"Utmärkt": 6, "Mycket god": 5, "God": 4, "Måttlig": 3, "Svag–måttlig": 2,
        "Svag": 1, "Ej bedömd": None}
LJUS = {"Utmärkt": 6, "Mycket god": 5, "God": 4, "God – med förbehåll": 3.5,
        "Måttlig": 3, "Mindre god": 2, "Ej bedömd": None}
KRITERIER = ("gron", "ljus", "ram", "forening")


def motsagelser(ordning, kriterier):
    """Par (a, b, [kriterier dar b ar battre]) dar a star fore b utan stod.

    `kriterier` mappar slug -> dict med ordningstal for varje kriterium i
    KRITERIER (hogre ar battre, None ar obedomt). Slugs utan post jamfors inte.
    """
    ut = []
    rang = [s for s in ordning if s in kriterier]
    for i, a in enumerate(rang):
        ka = kriterier[a]
        for b in rang[i + 1:]:
            kb = kriterier[b]
            if any(ka[k] is None or kb[k] is None for k in KRITERIER):
                continue
            if kb["forening"] > ka["forening"] and all(kb[k] >= ka[k] for k in KRITERIER):
                ut.append((a, b, [k for k in KRITERIER if kb[k] > ka[k]]))
    return ut
