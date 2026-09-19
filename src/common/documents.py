# -*- coding: utf-8 -*-
"""Which documents are on disk per object, and what arrived since last time?

Surveys, energy certificates, annual accounts and articles of association
rarely arrive with the listing. They are published afterwards, sometimes days
into the bidding, and until then the risk assessment is inferred. When one
finally arrives it is the single largest change that can happen to one
object's evidence -- and it is the one change neither fingerprint could see:

    fp_underlag  hashes our own transcription, and a document nobody has read
                 yet has left no trace there.
    fp_kalla     hashes the listing page's own fields, and Booli does not
                 report the broker's document vault.

So a document could be downloaded, dropped in docs/ and sit there while the
report went on printing "Saknas" about the same object and the status line
went on saying "unchanged". This module closes that case.

It asks only what is in docs/. The case "published at the broker but not
downloaded" sits one step closer to the source and is answered by
handlingar.py: this one is offline and true of the directory, that one touches
the network and is true of the source only as far as a fetcher without a
browser can see.

The "new documents" status stays on run after run until the transcription
changes. A document that was read and turned out to warrant no change -- a
listing description that merely repeats the advert, articles of association
that say what articles usually say -- is acknowledged by hand instead. Without
that way out the flag could stay on forever, and that is the same mistake that
once killed fp_metod: a flag that is always on says no more than no flag.

No reader-facing string lives here. Every Swedish sentence, and the display
name of every document type, is supplied by the calling repository, because
the two reports are free to word the same fact differently and a shared string
would let one report's wording silently change the other's.
"""
import os
import glob


def present_types(docs_dir, keys, object_of, type_of):
    """{key: sorted list of document types present in docs_dir}.

    Filename parsing is injected because the two repositories abbreviate
    differently -- one writes docs/olo_energi.pdf against the key
    "olovslund", the other writes docs/tulegatan25_stadgar.pdf against the
    key "tulegatan25" -- and that is genuinely each repository's own business.

    Several files of one type count as one. A directory may hold both
    ling_energi.pdf and ling_energirapport.pdf, or three years of accounts,
    and the question is whether an energy certificate exists, not in how many
    files it lives.
    """
    known = set(keys)
    out = {k: set() for k in keys}
    for path in sorted(glob.glob(os.path.join(docs_dir, "*.pdf"))):
        name = os.path.basename(path)
        key = object_of(name, known)
        t = type_of(name.split("_", 1)[1] if "_" in name else name)
        if key in out and t:
            out[key].add(t)
    return {k: sorted(v) for k, v in out.items()}


def newly_added(before, after):
    """Types present now that were not in the baseline.

    `before` is None when the object has no baseline -- the first run after
    this check was introduced, or an object never seen before. Then nothing is
    returned. The reason is the one that killed fp_metod: it flagged every
    object from the day it was introduced, and a flag that is always on says no
    more than no flag. A missing baseline is not the same as an empty one.

    Only additions count, never removals. A file that happens to be moved or
    deleted is a handling error and should not look like an event in the
    evidence.
    """
    if before is None:
        return []
    return [t for t in after if t not in before]


def describe(types, display_names, conjunction):
    """['arsredovisning', 'stadgar'] -> 'årsredovisning och stadgar'.

    `conjunction` is the calling repository's word for "and", with its
    surrounding spaces, because this string is printed.
    """
    n = [display_names.get(t, t) for t in types]
    if len(n) < 2:
        return "".join(n)
    return ", ".join(n[:-1]) + conjunction + n[-1]


def contradictions(docs, table, display_names, columns, denials, normalise, sentence,
                   object_names):
    """Does the coverage table deny a document that is actually in docs/?

    The table is handwritten and it is what the report prints. If it drifts
    from the directory the report says "Saknas" about a document we hold -- a
    claim that is quietly false, and which leans the wrong way: it leaves the
    inferred assessment standing when there is a measured one to use instead.

    The check runs one way only. That the table names a document not in docs/
    is common and correct -- a radon figure can sit in the listing or inside
    the energy certificate without existing as its own file.

    `sentence` is the calling repository's format string, taking
    (object name, document name, the table's wording).
    """
    out = []
    for key in sorted(docs):
        row = table.get(key)
        if not row:
            continue
        for t in docs[key]:
            i = columns.get(t)
            if i is None:
                continue
            if normalise(row[i]).startswith(denials):
                out.append(sentence % (object_names.get(key, key),
                                       display_names.get(t, t), row[i]))
    return out


def acknowledge(cache, docs, keys):
    """Move the document baseline forward without touching the transcription.

    Returns {key: [types that were pending]}; mutates `cache` in place, which
    the caller then writes. The analysed-date deliberately stays put: that a
    document has been read does not change when the object's analysis was
    written, and moving it would make acknowledgement a way of looking fresher
    than you are.
    """
    out = {}
    for key in keys:
        if key not in cache:
            continue
        out[key] = newly_added(cache[key].get("dokument"), docs[key])
        cache[key]["dokument"] = docs[key]
    return out
