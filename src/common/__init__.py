# -*- coding: utf-8 -*-
"""Code shared verbatim between hus-2026 and laegenhet-2026.

The two repositories run the same machine over different property types: a
handwritten fact base, a comparable-sales model, one Swedish PDF, and a guard
that refuses to build when the report would claim more than the evidence
carries. Everything in this package is the part of that machine that does not
care which property type it is looking at.

Two rules keep it honest.

**This directory is mirrored, not shared.** Every file here is byte-for-byte
identical in both repositories, and MIRROR.json records the hash of each one.
mirror.check() verifies it, vakt.py calls that check, and a build stops when
the two have drifted. The repositories stay independent -- neither imports the
other, and either can be cloned and built alone -- but a change made on one
side cannot quietly fail to reach the other. That is the same reasoning the
rest of the codebase applies to the saved Booli list: a source that lives
outside the repo moves without any file changing, so nothing raises an error
by itself unless something goes looking.

**Nothing domain-specific gets in.** No property data, no report prose, no
valuation model, no Swedish strings that reach the reader. If a function needs
to know what a besiktningsprotokoll is, or what a pool is, it belongs in the
repository that knows. What belongs here is what stays true for both: HTTP,
text normalisation, hashing, percentiles, least squares.

**No module here may share a name with the standard library.** These files sit
in a directory that scripts are run from -- `python common/mirror.py --sync
...`, `python common/smoke.py` -- and that puts this directory first on
sys.path, ahead of the stdlib. A file called numbers.py then shadows the real
numbers module, which breaks fractions, which breaks statistics; a file called
http.py shadows the package urllib.request itself depends on. Both existed
here for a few hours and the smoke check is what found them. The safe test is
`python -c "import <name>"` from an empty directory.

Comments and docstrings here are in English, like the rest of the source.
Swedish is for the report and for AGENTS.md.
"""
