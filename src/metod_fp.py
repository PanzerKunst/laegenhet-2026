# -*- coding: utf-8 -*-
"""Metodsumman: har uppgiften eller koden som raknar rort sig sedan texten skrevs?

Den tredje fingerprinten, vid sidan av de tva i build_report.py. De svarar pa om
underlaget rort sig - var egen avskrift (fp_underlag) och annonssidan sjalv
(fp_kalla). Den har svarar pa det andra sattet en analys kan bli inaktuell pa:
att metoden rort sig under en text som star still.

Luckan var inte teoretisk. Task.md skrevs om den 15 september - tak pa antalet
jamforelseobjekt, vikt at forsaljningar i samma hus, epoksteg, utrustningsterm,
och forbudet mot egna prisintervall i prosan - och varde_lgh.py foljde med samma
dag. Cachen sade anda analyserad 2026-09-01 for samtliga sjutton objekt, och
metodrutan tryckte "oforandrad" rakt igenom. Det var formellt sant om
avskriften. Det var inte sant om texten: tva objekt bar da fortfarande egna
prisintervall som sagt emot modellens egna tal pa raden under.

Build_report.py:407 sager att analysen medvetet inte ingar i nagon av de tva
summorna - den ar var bedomning av underlaget och ska inte trigga en omanalys av
sig sjalv. Det undantaget ar riktigt, och det ar samtidigt skalet till att den
har summan behovs: det skyddar texten fran att flagga sig sjalv, men det
skyddade den ocksa fran att flagga nar marken under den rorde sig. Tva olika
saker, och bara det forsta var avsett.

Kors direkt:

    python metod_fp.py                          visar summan och lagesbilden
    python metod_fp.py --kvittera <slug> ...    kvitterar lasta texter
    python metod_fp.py --kvittera alla
"""
import os, sys, ast, json, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROT = os.path.dirname(HERE)
TASK = os.path.join(ROT, "Task.md")
CACHE_FILE = os.path.join(HERE, "cache", "objekt_fingerprints.json")

# Vad som raknas som metod, och lika viktigt vad som inte gor det.
#
# Hela modeller och skattningar: varde_lgh.py raknar J, metod_tal.py skattar
# konstanterna ur underlaget, regression_lgh.py bar k_boa, pooler.py avgor vilken
# fin pool ett objekt hor till - alltsa vilka jamforelseobjekt det far - och
# normalisera.py gor Boolis visningstext till de tal allt det ovriga raknar pa.
#
# Ur build_report.py bara modell() och de fyra ramkonstanterna. Filen ar 170 kB
# och till storsta delen rubriker, tabeller och lopande text; en summa over hela
# den hade tant for varje kosmetisk andring, och en flagga som tands varje gang
# slutar lasas. Samma skal som haller visningsdatum utanfor fp_kalla.
#
# salda.py ingar inte. Den laser annonssidornas egna falt, och andras tolkningen
# dar slar det igenom i fp_kalla av sig sjalvt - det ar den summans uppgift.
#
# data_objekt.py ingar inte. Hardadatan dar ligger i fp_underlag per objekt, och
# resten ar var egen bedomning, som enligt ovan aldrig ska utlosa sin egen
# omanalys.
#
# Ur Task.md allt utom objektlistan. Att lagga till eller ta bort en adress ar
# inte en metodandring och ska inte flagga de ovriga sexton bostaderna; att andra
# budgeten, urvalsstegarna eller vad vi foredrar ar det, och maste flagga.
METOD_FILER = ("varde_lgh.py", "metod_tal.py", "regression_lgh.py",
               "pooler.py", "normalisera.py")
METOD_UTDRAG = {
    "build_report.py": ("modell", "BUDGET", "KONTANT", "RANTA", "SKATTEREDUKTION"),
}
TASK_LISTRUBRIK = "# Annonser"

_minne = {}


def _sha(d):
    return hashlib.sha256(
        json.dumps(d, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()


def _utdrag(fil, namn):
    """Kalltexten for namngivna funktioner och konstanter i en modul.

    Filen last som text och aldrig importerad: build_report.py bygger en PDF nar
    den korsp, sa den kan inte importeras for att inspekteras.

    Saknas ett namn hojs ett fel i stallet for att hoppa over det. En summa som
    tyst slutar tacka det den utger sig for att tacka ar samre an ingen summa
    alls - den rapporterar troget att metoden star stilla. Samma skal som
    identitet() i build_report.py finns av.
    """
    with open(os.path.join(HERE, fil), encoding="utf-8") as f:
        kod = f.read()
    funna = {}
    for nod in ast.parse(kod).body:
        if isinstance(nod, ast.FunctionDef) and nod.name in namn:
            funna[nod.name] = ast.get_source_segment(kod, nod)
        elif isinstance(nod, ast.Assign):
            for mal in nod.targets:
                if isinstance(mal, ast.Name) and mal.id in namn:
                    funna[mal.id] = ast.get_source_segment(kod, nod)
    saknade = [n for n in namn if n not in funna]
    if saknade:
        raise KeyError("metod_fp.METOD_UTDRAG: %s finns inte längre i %s — metodsumman "
                       "täcker inte det den utger sig för att täcka"
                       % (", ".join(saknade), fil))
    return funna


def _task_metod():
    """Task.md fram till objektlistan."""
    with open(TASK, encoding="utf-8") as f:
        text = f.read()
    i = text.find(TASK_LISTRUBRIK)
    if i < 0:
        raise KeyError("metod_fp.TASK_LISTRUBRIK: rubriken %r finns inte i Task.md — "
                       "metodsumman kan inte skilja uppgiften från objektlistan"
                       % TASK_LISTRUBRIK)
    return text[:i]


def summa():
    """SHA-256 over uppgiftens metod och den kod som raknar fram talen."""
    if "fp" not in _minne:
        delar = {"Task.md": _task_metod()}
        for fil in METOD_FILER:
            with open(os.path.join(HERE, fil), encoding="utf-8") as f:
                delar[fil] = f.read()
        for fil, namn in METOD_UTDRAG.items():
            for n, kalltext in _utdrag(fil, namn).items():
                delar["%s:%s" % (fil, n)] = kalltext
        _minne["fp"] = _sha(delar)
    return _minne["fp"]


def _las():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, encoding="utf-8") as f:
                return json.load(f)
        except (ValueError, OSError):
            return {}
    return {}


def kvittera(slugar):
    """Skriver nuvarande metodsumma pa angivna objekt. Returnerar (kvitterade, okanda).

    Anvands nar var egen text ar last mot den nuvarande metoden och befunnits
    halla. Det ar det enda som slacker "metoden andrad", och det ar meningen: en
    flagga som slacks av sig sjalv har inte sagt nagot. Samma tanke som
    --forbiga-vakt i vakt.py - ett medvetet beslut i stallet for ett glomt.
    """
    d = _las()
    if list(slugar) == ["alla"]:
        slugar = sorted(d)
    fp = summa()
    kvitterade, okanda = [], []
    for s in slugar:
        if s in d:
            d[s] = dict(d[s], fp_metod=fp)
            kvitterade.append(s)
        else:
            okanda.append(s)
    if kvitterade:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
    return kvitterade, okanda


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 2 and sys.argv[1] == "--kvittera":
        gjorda, okanda = kvittera(sys.argv[2:])
        if gjorda:
            print("Kvitterade mot metodsumma %s:\n  %s" % (summa()[:12], "\n  ".join(gjorda)))
        for s in okanda:
            print("Okänt objekt: %s" % s)
    else:
        print("Metodsumma: %s" % summa())
        for s, v in _las().items():
            m = v.get("fp_metod")
            print("  %-24s analyserad %s  metod %s"
                  % (s, v.get("analyserad", "?"),
                     "okänd" if not m else ("aktuell" if m == summa() else "äldre")))
