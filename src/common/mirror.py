# -*- coding: utf-8 -*-
"""Is this copy of src/common still the same as the other repository's?

The two repositories stay independent on purpose: neither imports the other,
either can be cloned and built on its own, and there is no package to publish
or version. What they share, they share by holding identical copies. That is
cheap and it is understandable, and it has exactly one failure mode -- a fix
made on one side never reaching the other, quietly, because nothing anywhere
raises an error when two directories drift apart.

This is the same shape of problem as the saved Booli list, and it gets the
same answer. The list lives outside the repo and moves without a single file
changing, so booli_list.py transcribes it and checks the transcription.
src/common lives in two places and drifts without a single build failing, so
MIRROR.json records what every file should hash to and prebuild_check.py
checks it.

Two questions are asked, not one:

    integrity   every file named in MIRROR.json is present and hashes to what
                the manifest says. Catches an edit made in place.
    coverage    every .py and .md file in this directory is named in
                MIRROR.json (the .md files are the rules both analyses share).
                Catches a new file added on one side only -- which is the
                failure that would otherwise be silent, because an unmirrored
                file breaks nothing here and simply does not exist there.

Changing shared code is therefore a deliberate two-sided act:

    python common/mirror.py --sync ../../laegenhet-2026/src/common

which copies this directory over the other, rewrites both manifests, and
reports what moved. Editing one side and rerunning the build is not enough --
the guard stops it, names the file, and says which direction is newer.
"""
import os
import sys
import json
import hashlib
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "MIRROR.json")

# Files that live here but are deliberately not mirrored. The manifest is
# generated, so it cannot record its own hash; __pycache__ is not source.
NOT_MIRRORED = {"MIRROR.json"}


def _sha_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _own_files(directory=HERE):
    """Every mirrored file in a common/ directory, by bare filename."""
    return sorted(f for f in os.listdir(directory)
                  if f.endswith((".py", ".md")) and f not in NOT_MIRRORED)


def read_manifest(path=MANIFEST):
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (ValueError, OSError):
        return None


def write_manifest(directory, files=None):
    """Record the hash of every mirrored file in `directory`."""
    files = files if files is not None else _own_files(directory)
    m = {f: _sha_file(os.path.join(directory, f)) for f in files}
    with open(os.path.join(directory, "MIRROR.json"), "w", encoding="utf-8",
              newline="\n") as f:
        json.dump(m, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    return m


def check(directory=HERE):
    """Finished sentences naming every way this copy has drifted. Empty is good.

    Returns problems only -- the caller decides severity. The guard treats them
    as a stop: shared code that differs between the repositories means one of
    the two reports was built from something nobody reviewed on that side.
    """
    problems = []
    manifest = read_manifest(os.path.join(directory, "MIRROR.json"))
    if manifest is None:
        return ["src/common/MIRROR.json is missing or unreadable — run "
                "`python common/mirror.py --sync <other repo>/src/common`"]

    present = set(_own_files(directory))
    listed = set(manifest)

    for name in sorted(listed - present):
        problems.append("src/common/%s is in MIRROR.json but not on disk — the "
                        "mirror is incomplete" % name)
    for name in sorted(present - listed):
        problems.append("src/common/%s is not in MIRROR.json — it exists only in "
                        "this repository, so nothing keeps it in step with the "
                        "other one" % name)
    for name in sorted(listed & present):
        actual = _sha_file(os.path.join(directory, name))
        if actual != manifest[name]:
            problems.append("src/common/%s has been edited in place — shared code "
                            "must be changed with `python common/mirror.py --sync "
                            "<other repo>/src/common` so both sides move together"
                            % name)
    return problems


def sync(target, source=HERE):
    """Make `target` an exact copy of `source` and rewrite both manifests.

    Returns (copied, removed). Copies only what actually differs so the report
    says something true about what moved, rather than listing every file every
    time and training the reader to skip it.
    """
    if not os.path.isdir(target):
        raise SystemExit("not a directory: %s" % target)

    src_files = _own_files(source)
    dst_files = _own_files(target)

    copied, removed = [], []
    for name in src_files:
        s = os.path.join(source, name)
        d = os.path.join(target, name)
        if not os.path.exists(d) or _sha_file(d) != _sha_file(s):
            shutil.copyfile(s, d)
            copied.append(name)
    # A file deleted on this side has to go on the other, or coverage would
    # pass on both while the directories still differ.
    for name in dst_files:
        if name not in src_files:
            os.remove(os.path.join(target, name))
            removed.append(name)

    write_manifest(source)
    write_manifest(target)
    return copied, removed


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]

    if "--sync" in sys.argv:
        if not args:
            raise SystemExit("usage: python common/mirror.py --sync <other repo>/src/common")
        copied, removed = sync(os.path.abspath(args[0]))
        for name in copied:
            print("  copied   %s" % name)
        for name in removed:
            print("  removed  %s" % name)
        if not copied and not removed:
            print("  already identical")
        print("\n  Both manifests rewritten. Commit src/common/ in both repositories.")
        sys.exit(0)

    if "--rebuild" in sys.argv:
        m = write_manifest(HERE)
        print("  MIRROR.json rebuilt over %d files" % len(m))
        sys.exit(0)

    fel = check()
    for f in fel:
        print("  DRIFT  %s" % f)
    if not fel:
        m = read_manifest() or {}
        print("  src/common is in step with MIRROR.json (%d files)" % len(m))
    sys.exit(1 if fel else 0)
