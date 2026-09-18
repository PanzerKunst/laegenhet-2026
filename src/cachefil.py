# -*- coding: utf-8 -*-
"""Enda stallet som laser och skriver cache/objekt_fingerprints.json.

Filen agdes forut av build_report.py, som ar ratt plats sa lange bara bygget rorde
den. Den haller numera aven dokumentbaslinjen, och den flyttas fram av
`python dokument.py --kvittera` - ett kommando som ska kunna koras utan att bygga
rapporten. build_report.py gar inte att importera for det: hela modulen ar ett
bygge pa modulniva, sa en import skulle rendera en PDF och skriva cachen som
sidoeffekt.

Alternativet vore tva kopior av samma tio rader. Formatet ar ett kontrakt mellan
bygget och dokument.py - vilka nycklar en post har, att utgangna objekt behaller
sin - och ett kontrakt som star pa tva stallen glider isar. Darfor den har modulen,
som inte gor nagot annat.

Katalogen cache/ och modulen cachefil.py ligger bredvid varandra med flit olika
namn. `import cache` hade tagit modulen och inte katalogen, men den som laser
raden kan inte veta det.
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(HERE, "cache")
CACHE_FILE = os.path.join(CACHE_DIR, "objekt_fingerprints.json")


def las():
    """Cachen som dict, eller {} om den saknas eller ar trasig.

    En trasig cachefil far inte stoppa ett bygge: utfallet blir att samtliga
    objekt raknas som nya, vilket ar for mycket arbete men aldrig fel underlag.
    """
    if os.path.exists(CACHE_FILE):
        try:
            return json.load(open(CACHE_FILE, encoding="utf-8"))
        except Exception:
            return {}
    return {}


def skriv(d):
    os.makedirs(CACHE_DIR, exist_ok=True)
    json.dump(d, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
