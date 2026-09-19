# -*- coding: utf-8 -*-
"""One stable hash of a structure, for the incremental-run fingerprints.

Both repositories keep two fingerprints per object -- one over our own
transcription, one over what the source page itself says -- and the whole
point of the pair is that the difference between them carries the signal.
That only works if the hash is stable across runs and across machines, so the
dict is dumped sorted, with non-ASCII kept as itself rather than escaped, and
with a default that turns dates into their ISO form instead of raising.
"""
import json
import hashlib


def sha(d):
    """SHA-256 over a JSON-serialisable structure, key order independent."""
    return hashlib.sha256(
        json.dumps(d, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    ).hexdigest()
