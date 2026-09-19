# -*- coding: utf-8 -*-
"""Where did each PDF in docs/ come from? Harvesting and keeping the manifest.

The reports rest on surveys, energy certificates, annual accounts and articles
of association sitting as PDFs in docs/. Nowhere did it say where any of them
had been fetched from. That makes them impossible to fetch again and -- worse
-- impossible to check: a set of accounts for the wrong year or the wrong
housing co-operative looks exactly like a correct one in the filesystem.

The addresses can be partly reconstructed. The saved broker pages in raw/
carry their own document links with link text ("Arsredovisning 2024",
"Stadgar"), and the link text says which kind of document the address leads
to. This module reads them out and pairs them with the files in docs/ by
object and document type.

It does not get all the way. Most objects have no saved broker page carrying
document links at all, and for those there is no address to reconstruct, so
url is written as null. That is meant to show. A gap that is written out can
be filled; a gap that stays quiet looks like coverage.

The addresses are perishable besides: broker document vaults sit behind opaque
keys tied to a live listing and close when the sale completes. The manifest is
therefore first of all a record of what we hold and where it came from -- not
a promise that it can be fetched again.

Two rules the callers rely on and which are enforced here:

    a handwritten address is never overwritten by a machine guess. Which
    entries count as handwritten differs between the repositories, so the test
    is injected.

    one address may not be claimed by two files. A source may offer a single
    energy certificate while docs/ holds both ling_energi.pdf and
    ling_energirapport.pdf; giving both the same address would assert they are
    the same document, which we do not know. The address is then lifted off
    both and the gap is allowed to show.

Relative links are made absolute against the page's own address. Half the
agencies write their document links relative, and a relative address in the
manifest is worse than none: it looks like coverage but can be neither
followed nor checked, which is the exact failure the manifest exists to
prevent. A page with no usable base leaves its relative links alone and the
document is reported as a gap.
"""
import os
import re
import json

LINK = re.compile(r'<a\b[^>]*href="([^"]+?\.pdf[^"]*)"[^>]*>(.*?)</a>', re.I | re.S)
TAG = re.compile(r'<[^>]+>')


def harvest(raw_dir, keys, object_of, type_of, read_page, base_url_of=None):
    """{(key, type): {"urler": [url, ...], "sida": filename}} from saved pages.

    `base_url_of(html, key)` supplies the address relative links resolve
    against, or None when the page offers none. Pass None to skip resolution
    entirely.
    """
    from urllib.parse import urljoin

    out = {}
    for path in sorted(__import__("glob").glob(os.path.join(raw_dir, "*.html"))):
        name = os.path.basename(path)
        key = object_of(name, keys)
        if not key:
            continue
        html = read_page(path)
        base = base_url_of(html, key) if base_url_of else None
        for href, text in LINK.findall(html):
            t = type_of(" ".join(TAG.sub(" ", text).split()))
            if not t:
                continue
            if not href.lower().startswith(("http://", "https://")):
                if not base:
                    continue
                href = urljoin(base, href)
            row = out.setdefault((key, t), {"urler": [], "sida": name})
            if href not in row["urler"]:
                row["urler"].append(href)
    return out


def read_manifest(path):
    """The manifest as a dict. Missing or corrupt reads as empty."""
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (ValueError, OSError):
            return {}
    return {}


def write_manifest(path, manifest):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)


def resolve_collisions(entries, is_handwritten, sentence):
    """Strip any address claimed by more than one file. Mutates `entries`.

    Handwritten entries are exempt: a human who wrote the same address against
    two files meant it. `sentence` takes the comma-joined names of the other
    files and is printed, so it stays with the caller.
    """
    claims = {}
    for name, entry in entries.items():
        if entry["url"] and not is_handwritten(entry):
            claims.setdefault(entry["url"], []).append(name)
    for url, names in claims.items():
        if len(names) > 1:
            for name in names:
                entries[name]["url"] = None
                entries[name]["kalla"] = sentence % ", ".join(
                    n for n in names if n != name)
    return entries


def set_by_hand(docs_dir, manifest_path, filename, url, rebuild):
    """Write one address by hand. False if the file is not in docs/.

    `rebuild` builds the manifest from scratch, used when none exists yet.
    """
    if not os.path.exists(os.path.join(docs_dir, filename)):
        return False
    manifest = read_manifest(manifest_path) or rebuild()
    entry = manifest.get(filename, {})
    entry["url"] = url
    entry["kalla"] = "hand"
    manifest[filename] = entry
    write_manifest(manifest_path, manifest)
    return True
