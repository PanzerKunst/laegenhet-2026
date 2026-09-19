# -*- coding: utf-8 -*-
"""Hamtar om objektens egna annonssidor och sager vad som rort sig.

Den har korningen ar det enda som far fp_kalla att betyda nagot. Summan jamfor
var avskrift i data_objekt.py mot ett snapshot i raw/obj/, och ett snapshot som
aldrig hamtas om kan aldrig rora sig - da rapporterar rutan troget "oforandrad"
om en bostad som salts for tre veckor sedan. Det var precis sa sju av sjutton
objekt kunde ligga med slutpris i ett avsnitt och som oforandrade i ett annat.

Bara objektens egna sidor hamtas, inte jamforelsematerialet i raw/jmf/ och
raw/slut/. Slutpris ar slutgiltigt nar det val ar satt, sa de sidorna aldras
inte; det ar bara de sjutton egna annonserna som kan byta skede, pris eller
forsvinna. Skillnaden ar sjutton hamtningar mot drygt trehundrafemtio - fyra
minuter mot nara en timme vid den paus booli.py halller.

Snapshotet skrivs over forst nar svaret ar en lasbar Booli-sida. Booli svarar 403
nar man hamtar for tatt, och ett felsvar som skriver over ett gott snapshot vore
samre an att inte hamta alls: da forlorar vi bade det gamla svaret och formagan
att se att nagot andrats.

Kors direkt:

    python uppdatera.py                        hamtar om samtliga objekt
    python uppdatera.py frejgatan37            bara detta
    python uppdatera.py --torrkor              visar vad som skulle hamtas
    python uppdatera.py --osalda               hoppar over redan salda objekt
"""
import os, sys, time, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import booli, salda
from common.fetching import get
from data_objekt import ALLA as OBJEKT

MINSTA = 15000          # kortare svar an sa ar ett felmeddelande, inte en annons

# Slug och adress jamfors inte: de ar var egen nyckel respektive kallans namn pa
# bostaden, och andras de ar det ett identitetsfel som hor hemma i vakten, inte
# en nyhet om objektet.
HOPPA = {"slug", "adress"}

URL = {o["slug"]: o["url_booli"] for o in OBJEKT}


def _hamta(url, minsta=MINSTA, ref=None):
    """Sidans rabytes, eller None om kallan inte gav nagot lasbart.

    Returnerar bytes och inte text darfor att handlingar.py hamtar maklarsidor med
    samma artighet och samma backoff, och de ar inte alltid utf-8. Avkodningen hor
    darfor hemma hos den som vet vad sidan ar - se kallor.avkoda().

    minsta ar lagre for maklarsidor an for Booli: de varierar fran nagra tiotal kB
    till nara en megabyte, och en tunn sida fran en liten byra ar inte samma sak som
    ett felsvar. ref satts nar kallan kraver att man foljt en lank dit - se
    handlingar._spara().
    """
    for forsok, vanta in enumerate((0,) + booli.BACKOFF):
        if vanta:
            time.sleep(vanta)
        try:
            d, _ct, _fu = get(url, ref, timeout=45)
        except Exception as e:
            if forsok == len(booli.BACKOFF):
                print("      uppgav efter %d forsok: %s" % (forsok + 1, type(e).__name__))
                return None
            print("      retry (%s)" % type(e).__name__)
            continue
        if len(d) < minsta:
            if forsok == len(booli.BACKOFF):
                print("      svaret ar bara %d byte - inte en annonssida" % len(d))
                return None
            continue
        return d
    return None


def _diff(gammal, ny):
    """Faltvisa skillnader mellan tva tolkningar av samma annons."""
    if gammal is None:
        return [("(ingen tolkbar sida forut)", None, None)]
    ut = []
    for k in sorted(set(gammal) | set(ny)):
        if k in HOPPA:
            continue
        a, b = gammal.get(k), ny.get(k)
        if isinstance(a, list) or isinstance(b, list):
            a, b = sorted(a or []), sorted(b or [])
        if a != b:
            ut.append((k, a, b))
    return ut


def uppdatera(slugar, torrkor=False):
    """Hamtar om angivna objekt. Returnerar {slug: lista av skillnader}."""
    rorda = {}
    for i, s in enumerate(slugar):
        url = URL.get(s)
        if not url:
            print("  %-24s ingen url_booli i data_objekt.py - hoppas over" % s)
            continue
        if torrkor:
            print("  %-24s %s" % (s, url))
            continue
        if i:
            time.sleep(booli.PAUS)
        fore = salda.fakta(s)
        rb = _hamta(url)
        if rb is None:
            print("  %-24s FEL - snapshotet i raw/obj/ lamnas orort" % s)
            continue
        html = rb.decode("utf-8", "replace")
        try:
            efter = salda.ur_html(html, s)
        except Exception as e:
            efter = None
            print("  %-24s gick inte att tolka (%s)" % (s, type(e).__name__))
        if efter is None:
            print("  %-24s FEL - svaret gick inte att tolka, snapshotet lamnas orort" % s)
            continue
        # Forst nu, nar svaret bevisligen ar en lasbar annons, skrivs det gamla over.
        p = os.path.join(booli.RAW, "obj", "%s.html" % s)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        skillnad = _diff(fore, efter)
        if skillnad:
            rorda[s] = skillnad
            print("  %-24s ÄNDRAD" % s)
            for falt, a, b in skillnad:
                print("       %-14s %s  ->  %s" % (falt, a, b))
        else:
            print("  %-24s oförändrad" % s)
    return rorda


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    torrkor = "--torrkor" in sys.argv
    slugar = arg or [o["slug"] for o in OBJEKT]
    for s in [s for s in slugar if s not in URL]:
        print("Okänt objekt: %s" % s)
    slugar = [s for s in slugar if s in URL]
    if "--osalda" in sys.argv:
        kvar = []
        for s in slugar:
            f = salda.fakta(s)
            if f and f.get("sald"):
                print("  %-24s redan såld - hoppas över" % s)
            else:
                kvar.append(s)
        slugar = kvar
    print("%s %d objekt (%s)\n"
          % ("Torrkör" if torrkor else "Hämtar om", len(slugar),
             datetime.date.today().isoformat()))
    rorda = uppdatera(slugar, torrkor)
    if torrkor:
        sys.exit(0)
    print()
    if rorda:
        print("%d objekt har rört sig hos källan och behöver läsas om:" % len(rorda))
        for s in sorted(rorda):
            print("  %s" % s)
        print("\nFör in ändringarna i data_objekt.py. Nästa körning av build_report.py")
        print("visar dem annars som \"källan ändrad\" tills avskriften följt med.")
    else:
        print("Ingenting har rört sig hos källan.")
