# -*- coding: utf-8 -*-
"""The only place that reads and writes cache/objekt_fingerprints.json.

The file used to be owned by build_report.py, which is the right place as long
as only the build touches it. It now also holds the document baseline, and
that is moved forward by `python document_set.py --kvittera` -- a command that
must be runnable without building the report. build_report.py could not be
imported for that: the whole module was a build at module level, so an import
would render a PDF and write the cache as a side effect.

That reason is gone -- build_report.py now has a main() and is safe to import
-- but this module stays, because being the cache file's single owner is a
better reason than the one it was created for. The format is a contract
between the build and document_set.py -- which keys an entry has, that
departed objects keep theirs -- and a contract written in two places drifts
apart.

The directory cache/ and this module are deliberately named differently.
`import cache` would return the DIRECTORY as a namespace package here, which
imports cleanly and has none of the functions -- the same trap that made
hus-2026 rename its cache.py to fingerprints.py.
"""
import os

from common import incremental

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(HERE, "cache")
CACHE_FILE = os.path.join(CACHE_DIR, "objekt_fingerprints.json")


def read():
    """The cache as a dict, or {} if it is missing or corrupt.

    A corrupt cache file must not stop a build: the outcome is that every
    object counts as new, which is too much work but never wrong evidence.
    """
    return incremental.read(CACHE_FILE)


def write(d):
    incremental.write(CACHE_FILE, d)


# The machine's internal status names -> what the report and the terminal
# print. The Swedish stops here; the state machine itself is English and
# shared.
STATUS_TEXT = {
    incremental.NEW:            "ny",
    incremental.UPDATED:        "uppdaterad",
    incremental.NEW_DOCUMENTS:  "nya dokument",
    incremental.SOURCE_CHANGED: "källan ändrad",
    incremental.UNCHANGED:      "oförändrad",
    incremental.DEPARTED:       "utgången",
}
