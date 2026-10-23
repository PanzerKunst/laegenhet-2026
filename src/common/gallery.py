# -*- coding: utf-8 -*-
"""Every listing photograph of a property that gets a section, kept on disk.

The report prints three pictures per property, and those three are chosen by
hand. The rest of the listing's photographs used to live only at the source,
and a listing that is taken down takes them with it. A property can leave the
list and matter again weeks later -- to compare against, or because it comes
back -- so every property that gets a section has its whole gallery saved the
first time it does, and topped up when the listing adds photographs
(uppdragsgivarens beslut 2026-10-22). Nothing is ever deleted from a gallery:
a photograph the listing drops is still a record of what the listing showed.

Where the list of photographs comes from. The Booli snapshot that the run
already keeps for each property names every photograph on the listing, floor
plans included and the broker's portrait not, as typed records:

    {"__typename":"Image","id":"56094750","primaryLabel":"interior",
     "width":1718,"height":2258,"alt":"Interiörbild"}

They are read off the raw text and not through a parsed page, because Booli
has carried its data in two shapes (see booli.py in the flat analysis) and a
sold page puts them under SoldProperty instead of Listing; the records
themselves look the same in all of them. Only the listing's own photographs
are on the page -- checked 2026-10-22 against every snapshot that has a
Listing record, where the two lists were identical.

The image server, bcdn.se, scales to whatever size the address asks for and
will happily upscale, so each photograph is asked for at the width and height
its record gives: that is the original, at full resolution.

The galleries are git-ignored with the rest of the photographs and live on
this machine only (uppdragsgivarens beslut 2026-10-22). A missing or partial
gallery never stops a build: it is said, and the next build tries again.
"""
import os
import re
import json
import time
from common.fetching import get

MANIFEST = "gallery.json"
URL = "https://bcdn.se/images/cache/%s_%dx%d.jpg"

# bcdn.se is Booli's image CDN, not its pages, and does not answer 403 the way
# booli.se does -- booli.PAUSE (9 s) would make a single gallery take minutes.
# Still one request at a time, with a pause, and a backoff if it refuses.
PAUSE = 0.5
BACKOFF = (10, 30)

_IMAGE = re.compile(r'\{[^{}]*"__typename":"Image"[^{}]*\}')


def images(html):
    """The listing's photographs in the page's order, one per id: [{id, label, alt, width, height}]."""
    out, seen = [], set()
    for m in _IMAGE.finditer(html.replace('\\"', '"')):
        try:
            r = json.loads(m.group(0))
        except ValueError:
            continue
        ident = str(r.get("id") or "")
        if not ident.isdigit() or ident in seen or not r.get("width") or not r.get("height"):
            continue
        seen.add(ident)
        out.append(dict(id=ident, label=r.get("primaryLabel") or "image", alt=r.get("alt") or "",
                        width=int(r["width"]), height=int(r["height"])))
    return out


def _read(folder):
    try:
        with open(os.path.join(folder, MANIFEST), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"images": []}


def _write(folder, manifest):
    p = os.path.join(folder, MANIFEST)
    with open(p + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(p + ".tmp", p)


def _fetch(url):
    for attempt, wait in enumerate((0,) + BACKOFF):
        if wait:
            time.sleep(wait)
        try:
            data, ct, _ = get(url)
        except Exception:
            if attempt == len(BACKOFF):
                raise
            continue
        if not ct.startswith("image/") or not data.startswith(b"\xff\xd8"):
            raise ValueError("inte en JPEG (%s, %d byte)" % (ct, len(data)))
        return data


def save(folder, html, source, today):
    """Downloads what the gallery in `folder` lacks of the photographs in `html`.

    Files are named by the position the photograph had when it was first
    saved, its label and its id -- 07_floorplan_56094802.jpg -- so they sort
    in the listing's order and a name never changes once written; one the
    listing adds later takes the next number. Returns (new, total, failed).
    """
    wanted = images(html)
    if not wanted:
        return 0, len(_read(folder)["images"]), 0
    os.makedirs(folder, exist_ok=True)
    manifest = _read(folder)
    manifest["source"] = source
    have = {r["id"] for r in manifest["images"]
            if os.path.exists(os.path.join(folder, r["file"]))}
    manifest["images"] = [r for r in manifest["images"] if r["id"] in have]
    used = [int(r["file"][:2]) for r in manifest["images"] if r["file"][:2].isdigit()]
    position = max(used, default=0)
    new = failed = 0
    try:
        for r in wanted:
            if r["id"] in have:
                continue
            try:
                data = _fetch(URL % (r["id"], r["width"], r["height"]))
            except Exception as e:
                failed += 1
                print("    %s: %s" % (r["id"], e))
                continue
            position += 1
            name = "%02d_%s_%s.jpg" % (position, re.sub(r"[^a-z0-9]+", "-", r["label"].lower()), r["id"])
            with open(os.path.join(folder, name), "wb") as f:
                f.write(data)
            manifest["images"].append(dict(r, file=name, saved=today))
            have.add(r["id"])
            new += 1
            time.sleep(PAUSE)
    finally:
        if new:
            _write(folder, manifest)
    return new, len(manifest["images"]), failed


def save_all(entries, today):
    """Saves the galleries of [(name, folder, snapshot or None, source)], saying what moved.

    Quiet when every gallery is already complete. Never raises: a property
    whose gallery could not be saved is named, and the build goes on.
    """
    lines = []
    for name, folder, snapshot, source in entries:
        if not snapshot or not os.path.exists(snapshot):
            if not _read(folder)["images"]:
                lines.append("  %-28s ingen Booli-annons sparad -- inget galleri" % name)
            continue
        try:
            with open(snapshot, encoding="utf-8", errors="replace") as f:
                html = f.read()
            new, total, failed = save(folder, html, source, today)
        except Exception as e:
            lines.append("  %-28s FEL %s: %s" % (name, type(e).__name__, e))
            continue
        if not total and not failed:
            lines.append("  %-28s annonsen har inga bilder -- inget galleri" % name)
        elif new or failed:
            lines.append("  %-28s %d nya, %d sparade%s"
                         % (name, new, total, (", %d gick inte att hämta" % failed) if failed else ""))
    if lines:
        print("Bildgallerier (alla annonsbilder för bostäder med eget avsnitt):")
        for line in lines:
            print(line)
