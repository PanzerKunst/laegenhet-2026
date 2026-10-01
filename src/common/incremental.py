# -*- coding: utf-8 -*-
"""Which objects need looking at again? The two-fingerprint status machine.

Every object carries TWO fingerprints, and the signal is the difference
between them:

    transcript  SHA-256 over our own transcription in the fact base -- asking
                price, areas, build year, the fact table, assessed value and
                so on.
    source      SHA-256 over what the saved listing page itself says -- stage,
                price, final price, areas.

The split exists because a fingerprint over the transcription alone compares
two versions of the same side of the wall. It answers truthfully "has the fact
base changed?", but that is not the question being asked. A report once
printed "Olovslundsvagen unchanged" while the bidding stood at 15.2 MSEK --
formally true of the fact base, but nobody reads it that way. "Unchanged" is
read as "checked", and that was the real design mistake.

With both, the status means what people think it means:

    NEW              not in the cache (or the PDF is missing)
    UPDATED          our transcription has changed since last time
    SOURCE_CHANGED   the source moved but the transcription stands still --
                     go and read the page again
    NEW_DOCUMENTS    a document arrived in docs/ that the transcription has
                     not taken up. Stays put run after run until the
                     transcription changes or someone acknowledges it by hand
    UNCHANGED        all three stand still; the object really is finished

The third status exists because documents are published afterwards and fell
between the two sums. A survey nobody has read yet has left no trace in the
transcription, so the first fingerprint stands still, and the listing source
does not report the broker's document vault, so the second stands still too.

Hashing the document set into the transcript fingerprint instead would be
wrong for the same reason that keeps the two sums apart: "updated" means *we
have taken something in*, and a downloaded document nobody has read is the
exact opposite. A new document belongs on the source side of the wall, next to
SOURCE_CHANGED, and means the same thing it does: someone has to read
something.

The analysis itself -- risks, renovation items, conclusions -- is deliberately
in neither. It is our judgement of the evidence, not the evidence, and should
not trigger a re-analysis of itself.

Both sums ask whether the evidence has moved; neither asks whether the method
has. There was once a third, fp_metod, covering the brief and the calculating
code. It was removed: it flagged every object on every run from the day it was
introduced and was never once cleared, and a flag that is always on says no
more than no flag at all. The question it asked -- is the text written against
the model that now calculates -- is still a fair one, but it was not answered
by this machinery.

Only objects still in the saved list are classified. One that has left it is
out of the analysis altogether -- not ranked, not reported, not asked to move
-- so it is never passed in, and there used to be a DEPARTED status for it
that has no work left to do. Its cache entry is kept all the same, untouched:
its underlying evidence is preserved, and the fingerprint is preserved with it,
so that an object coming back into the list does not count as new.

The status values here are internal names. Each repository maps them to its
own Swedish wording for the console and the report's method box.
"""
import os
import json

NEW = "new"
UPDATED = "updated"
NEW_DOCUMENTS = "new-documents"
SOURCE_CHANGED = "source-changed"
UNCHANGED = "unchanged"


def read(path):
    """The cache as a dict. A missing or corrupt file reads as empty."""
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (ValueError, OSError):
            return {}
    return {}


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)


def classify(keys, previous, transcript_fp, source_fp, documents_now,
             first_run, today, newly_added):
    """Returns (status, new_documents, next_cache).

    `keys` are the objects still in the saved list, and only those. A departed
    object is left out by the caller; its entry in `previous` is carried over
    into next_cache as it stands.

    The cache is not written here. If the build breaks, the next run should
    see the same situation this one did, not believe everything is analysed.
    """
    status, new_documents = {}, {}
    next_cache = dict(previous)          # departed objects keep their entries, untouched

    for key in keys:
        fu = transcript_fp[key]
        fk = source_fp.get(key)
        old = previous.get(key)

        # New documents are reported whichever branch below wins. If the
        # document was added and transcribed in the same run the status becomes
        # UPDATED -- but that it was seen is still worth printing, and the next
        # run stays quiet because the baseline then contains it.
        old_docs = (old or {}).get("dokument")
        added = newly_added(old_docs, documents_now[key])
        if added:
            new_documents[key] = added

        if first_run or not old:
            status[key] = NEW
            analysed = today
        elif old.get("fp_underlag") != fu:
            status[key] = UPDATED
            analysed = today
        elif added:
            # The document is in docs/ but has not been read. The analysis
            # stands until someone reads it, so the analysed-date does not
            # move -- the same rule as SOURCE_CHANGED below.
            status[key] = NEW_DOCUMENTS
            analysed = old.get("analyserad", today)
        elif (fk is not None
                and old.get("fp_kalla") is not None and old.get("fp_kalla") != fk):
            status[key] = SOURCE_CHANGED
            analysed = old.get("analyserad", today)
        else:
            status[key] = UNCHANGED
            analysed = old.get("analyserad", today)

        # The document list is stored as a list, not a sum. It is a handful of
        # short strings per object, it can be read straight out of the cache
        # file, and above all it lets the next run say *which* document
        # arrived.
        #
        # The baseline moves forward only once the transcription has caught up.
        # It describes the evidence the text is written against, not whatever
        # happened to be in the directory when we last built. Written forward
        # every time, NEW_DOCUMENTS would become a one-shot signal: the first
        # run after the document arrived would say so and the next would say
        # unchanged about an object whose document still lay unread. This is
        # where it differs from the source fingerprint, which is written
        # forward every time -- a listing page that moved is left behind by the
        # next fetch anyway, while an unread document stays until someone acts.
        baseline = (documents_now[key]
                    if old_docs is None or status[key] in (NEW, UPDATED)
                    else old_docs)
        next_cache[key] = {"fp_underlag": fu, "fp_kalla": fk,
                           "dokument": baseline, "analyserad": analysed}
    return status, new_documents, next_cache
