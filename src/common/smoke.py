# -*- coding: utf-8 -*-
"""Import and run every offline module, so a broken one cannot stay quiet.

There are no tests here and there is not much point pretending otherwise: the
report is one artefact whose correctness is a matter of judgement, and the
real check is reading it. But that leaves a gap this directory made worse. A
module that nothing on the happy path imports can break and say nothing --
kallor.py did exactly that, losing a helper to an edit while the build, the
report and dokument.py all carried on passing, because none of them call
skorda().

So this is not a test suite. It is the smallest thing that would have caught
that: import every module, then call the handful of entry points that read
from disk and compute something. If a name has gone missing, an import has
gone circular or a helper has been deleted out from under its only caller,
this says so in one run and names the module.

Nothing here touches the network, writes a file, or asserts anything about the
values. Whether 138 234 kr/kvm is the right slope is a question for the
report; whether the function that produces it still runs is a question for
here, and only the second one can be answered mechanically.

Modules that fetch are deliberately excluded: importing one of them runs it.
That is how raw/ snapshots were once overwritten by a stray import, and the
exclusion list below is the fix.

    python common/smoke.py          run everything
    python common/smoke.py -v       show each check as it passes
"""
import os
import sys
import glob
import traceback
import importlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Modules that touch the network at import or on call. Importing these runs
# them: they are scripts with top-level code, not libraries.
FETCHES = {
    "fetch", "dl", "slut", "cmpfetch", "imgs_fetch", "uppdatera", "handlingar",
    "booli", "omraden", "hamta_slut", "berika", "djup", "prova_termer", "salda",
}

# Modules whose import is itself the whole build. Excluded for the same reason
# cachefil.py exists: importing them renders a PDF and writes the cache.
BUILDS = {"make_pdf", "build_report"}


def modules():
    """Every importable module in src/, minus the ones that would do work."""
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, "*.py"))):
        name = os.path.basename(p)[:-3]
        if name in FETCHES or name in BUILDS:
            continue
        out.append(name)
    return out


def checks():
    """(label, callable) for the entry points worth actually running.

    Only the ones present in this repository are returned, so the same file
    works in both without knowing which is which.
    """
    out = []

    def add(label, fn):
        out.append((label, fn))

    def has(mod, *attrs):
        """The module, or None if it is absent or not what we meant.

        The __file__ test is not pedantry. laegenhet-2026 has a cache/
        DIRECTORY next to no cache.py, and `import cache` happily returns a
        namespace package for it -- an object that imports cleanly and has
        none of the functions. cachefil.py exists partly because of that
        collision; this is the same trap one level up.
        """
        try:
            m = importlib.import_module(mod)
        except ImportError:
            return None
        if getattr(m, "__file__", None) is None:
            return None
        return m if all(hasattr(m, a) for a in attrs) else None

    kallor = has("kallor", "bygg", "skorda", "_slugar")
    if kallor:
        add("kallor.bygg()", lambda: kallor.bygg())
        add("kallor.skorda()", lambda: kallor.skorda(kallor._slugar()))

    dokument = has("dokument", "per_objekt")
    if dokument and kallor:
        add("dokument.per_objekt()", lambda: dokument.per_objekt(list(kallor._slugar())))

    lista = has("lista", "las", "datum")
    if lista:
        add("lista.las()", lambda: lista.las())
        add("lista.datum()", lambda: lista.datum(lista.las()))

    for name in ("cache", "cachefil"):
        m = has(name, "las")
        if m:
            add("%s.las()" % name, lambda m=m: m.las())

    kalla = has("kalla", "alla", "URL")
    if kalla:
        add("kalla.alla()", lambda: kalla.alla(list(kalla.URL)))

    for name in ("varde", "varde_lgh"):
        m = has(name, "datahorisont")
        if m:
            add("%s.datahorisont()" % name, lambda m=m: m.datahorisont())

    for name in ("metod_tal",):
        m = has(name, "underlag", "regr")
        if m:
            add("metod_tal.underlag()", lambda m=m: m.underlag())
            add("metod_tal.regr()", lambda m=m: m.regr())

    from common import mirror
    add("common.mirror.check()", lambda: mirror.check() or True)
    return out


def run(verbose=False):
    sys.path.insert(0, HERE)
    failures = []

    for name in modules():
        try:
            importlib.import_module(name)
            if verbose:
                print("  import  %s" % name)
        except Exception:
            failures.append(("import %s" % name, traceback.format_exc()))

    for label, fn in checks():
        try:
            fn()
            if verbose:
                print("  run     %s" % label)
        except Exception:
            failures.append((label, traceback.format_exc()))

    if failures:
        for label, tb in failures:
            print("\nFAIL  %s\n%s" % (label, tb))
        print("%d of %d checks failed." % (len(failures), len(modules()) + len(checks())))
        return 1

    print("  %d modules imported, %d entry points run, all clean."
          % (len(modules()), len(checks())))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(run("-v" in sys.argv))
