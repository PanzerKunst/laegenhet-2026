# -*- coding: utf-8 -*-
"""Downloading a document and getting readable text out of it.

Two small jobs that both repositories do identically, and both of which have a
trap in them that cost a directory full of rubbish before it was closed.

**A download has to be checked, not assumed.** An expired broker link answers
with an HTML page and status 200, not with 404. Without the magic-number test
below, docs/ fills up with login pages named .pdf, and the document tracker
counts them as evidence -- which is worse than not having the document at all,
because the coverage table then says we hold something we do not.

**An extraction has to be checked too.** A scanned PDF with no text layer
yields an empty file rather than an error, and an empty extract sitting next
to its PDF looks exactly like a document someone has read. The size test turns
that into a printed refusal.

pdftotext -layout is preferred over pypdf, and the layout is not cosmetic:
surveys set measure, assessment and cost in columns, and an extraction that
collapses them into one run of text makes the cost lines unreadable. pypdf is
the fallback for machines without poppler; it gives readable text but not the
columns, and the difference is obvious in the file.

Every printed string is passed in, because they are Swedish and they are read
by whoever is running the fetch.
"""
import os
import subprocess

# Below this many characters an extract is treated as a failed one rather than
# as a short document. Two hundred is comfortably under any real page of prose
# and comfortably over the stray ligatures a scanned page sometimes yields.
MIN_CHARS = 200


def save(fetch, url, target, ref, messages):
    """Download one document to `target`. True if the file arrived.

    `ref` is the listing page's address. Several of the vaults hand the file
    only to something that looks like it followed a link there, and a download
    with no referer gets the same HTML answer as an expired link.
    """
    # The size limit is passed positionally on purpose. This file is mirrored
    # byte for byte between the two repositories, and their fetchers spell the
    # argument differently -- min_bytes here, minsta there. A keyword would tie
    # the shared module to one repository's vocabulary and break the other the
    # day either one is renamed; the position is the same in both.
    body = fetch(url, 1000, ref=ref)
    if body is None:
        return False
    if not body.startswith(b"%PDF"):
        print(messages["not_a_pdf"] % body[:16])
        return False
    with open(target, "wb") as f:
        f.write(body)
    return True


def extract_text(pdf, out_path, messages, min_chars=MIN_CHARS):
    """Write a text extract of `pdf` to `out_path`. True if one was written.

    `out_path` is passed rather than derived: one repository keeps extracts
    beside the PDF in docs/, the other in a separate text/ directory, and that
    is each one's own filing convention rather than something to unify here.
    """
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    try:
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", pdf, out_path],
                       check=True, capture_output=True)
        if os.path.getsize(out_path) > min_chars:
            return True
        os.remove(out_path)
        print(messages["no_text_layer"])
        return False
    except (OSError, subprocess.CalledProcessError):
        pass

    try:
        from pypdf import PdfReader
        pages = [(p.extract_text() or "") for p in PdfReader(pdf).pages]
    except Exception as e:
        print(messages["unreadable"] % type(e).__name__)
        return False

    text = "\n\n".join(pages)
    if len(text.strip()) < min_chars:
        print(messages["no_text_layer"])
        return False
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(messages["no_pdftotext"])
    return True
