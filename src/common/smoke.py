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
import io
import os
import sys
import glob
import traceback
import importlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Modules whose import is itself the whole build. Excluded for the same reason
# cachefil.py once existed: importing them renders a PDF and writes the cache.
BUILDS = {"make_pdf", "build_report"}

# The fetching helper. Any module that reaches it, directly or through another
# module, runs the network when imported -- these are scripts with top-level
# code, not libraries.
FETCH_HELPER = "common.fetching"


def _imports(path):
    """Top-level module names this file imports."""
    import ast
    out = set()
    try:
        tree = ast.parse(io.open(path, encoding="utf-8").read(), path)
    except SyntaxError:
        return out
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out.update(a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module:
            out.add(n.module)
    return out


def fetchers():
    """Modules that must never be imported, worked out rather than listed.

    This was a hard-coded set of names, and renaming the modules silently
    emptied it: smoke.py then imported the fetch scripts, which ran, and
    fourteen raw/ snapshots were overwritten mid-refactor. A list of names is
    exactly the wrong shape for this -- it fails open, and it fails quietly.

    The structural question is the right one: does this module reach
    common/fetching.py? Transitively, because salda.py imports booli.py which
    imports the helper, and only the last of those looks dangerous.
    """
    local = {os.path.basename(p)[:-3]: _imports(p)
             for p in glob.glob(os.path.join(HERE, "*.py"))}
    unsafe = {m for m, imps in local.items() if FETCH_HELPER in imps}
    changed = True
    while changed:
        changed = False
        for m, imps in local.items():
            if m not in unsafe and (imps & unsafe):
                unsafe.add(m)
                changed = True
    return unsafe


def modules():
    """Every importable module in src/, minus the ones that would do work."""
    out = []
    skip = fetchers() | BUILDS
    for p in sorted(glob.glob(os.path.join(HERE, "*.py"))):
        name = os.path.basename(p)[:-3]
        if name in skip:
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

    unsafe = fetchers() | BUILDS

    def has(mod, *attrs):
        """The module, or None if it is absent or not what we meant.

        Refuses anything fetchers() flags. modules() already skips those, but
        this function imports by name from its own list, so without the same
        guard a name added here could reopen the hole that overwrote fourteen
        raw/ snapshots.

        The __file__ test is not pedantry. laegenhet-2026 has a cache/
        DIRECTORY next to no cache.py, and `import cache` happily returns a
        namespace package for it -- an object that imports cleanly and has
        none of the functions. cachefil.py exists partly because of that
        collision; this is the same trap one level up.
        """
        if mod in unsafe:
            return None
        try:
            m = importlib.import_module(mod)
        except ImportError:
            return None
        if getattr(m, "__file__", None) is None:
            return None
        return m if all(hasattr(m, a) for a in attrs) else None

    # Both spellings, because the two repositories are mid-rename. has()
    # returns None for anything absent, so listing a name that does not exist
    # here costs nothing.
    def first(names, *attrs):
        for n in names:
            m = has(n, *attrs)
            if m:
                return n, m
        return None, None

    src_name, sources = first(("source_manifest", "kallor"), "bygg", "skorda", "_slugar")
    if sources:
        add("%s.bygg()" % src_name, lambda: sources.bygg())
        add("%s.skorda()" % src_name, lambda: sources.skorda(sources._slugar()))

    doc_name, docs = first(("document_set", "dokument"), "per_objekt")
    if docs and sources:
        add("%s.per_objekt()" % doc_name,
            lambda: docs.per_objekt(list(sources._slugar())))

    list_name, saved = first(("booli_list", "lista"), "las", "datum")
    if saved:
        add("%s.las()" % list_name, lambda: saved.las())
        add("%s.datum()" % list_name, lambda: saved.datum(saved.las()))

    fp_name, fp = first(("fingerprints", "cache", "cachefil"), "las")
    if fp:
        add("%s.las()" % fp_name, lambda: fp.las())

    pages_name, pages = first(("listing_pages", "kalla"), "alla", "URL")
    if pages:
        add("%s.alla()" % pages_name, lambda: pages.alla(list(pages.URL)))

    val_name, val = first(("valuation", "varde", "varde_lgh"), "datahorisont")
    if val:
        add("%s.datahorisont()" % val_name, lambda: val.datahorisont())

    mt_name, mt = first(("method_figures", "metod_tal"), "underlag", "regr")
    if mt:
        add("%s.underlag()" % mt_name, lambda: mt.underlag())
        add("%s.regr()" % mt_name, lambda: mt.regr())

    from common import mirror
    add("common.mirror.check()", lambda: mirror.check() or True)
    return out


def unresolved(path):
    """Global names a module loads but nothing ever binds. A list of strings.

    This is the half of the job importing cannot do. Modules that touch the
    network are excluded from import -- importing one runs it -- so a helper
    deleted out from under its only caller in handlingar.py or uppdatera.py
    would go unnoticed until someone next ran the fetch by hand, which may be
    weeks. Exactly that happened twice, to kallor._bas and to
    handlingar._jamforbar, both lost to the same careless edit.

    Names bound ANYWHERE in the module count as bound, in any scope. That
    deliberately under-reports -- it will not notice a name that is only bound
    inside some other function -- in exchange for no false positives at all,
    which is the property that decides whether a check like this gets kept or
    switched off. It catches the case it was written for: the definition is
    gone and the call site is still there.
    """
    import ast
    import builtins

    tree = ast.parse(io.open(path, encoding="utf-8").read(), path)
    bound, loaded = set(dir(builtins)), set()
    bound.update(("__name__", "__file__", "__doc__", "__spec__", "__package__"))

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            bound.add(node.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            if not isinstance(node, ast.Lambda):
                bound.add(node.name)
            for a in node.args.args + node.args.kwonlyargs + node.args.posonlyargs:
                bound.add(a.arg)
            if node.args.vararg:
                bound.add(node.args.vararg.arg)
            if node.args.kwarg:
                bound.add(node.args.kwarg.arg)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                bound.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, ast.Name):
            (bound if isinstance(node.ctx, (ast.Store, ast.Del)) else loaded).add(node.id)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            bound.update(node.names)

    return sorted(loaded - bound)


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

    # The modules that were too dangerous to import still get read -- and so
    # does common/ itself, including this file. A checker exempt from its own
    # rule is a checker nobody trusts.
    static = [(n, os.path.join(HERE, n + ".py")) for n in sorted(fetchers() | BUILDS)]
    static += [(os.path.join("common", os.path.basename(p)), p)
               for p in sorted(glob.glob(os.path.join(HERE, "common", "*.py")))]
    for name, path in static:
        if not os.path.exists(path):
            continue
        try:
            missing = unresolved(path)
        except SyntaxError:
            failures.append(("parse %s" % name, traceback.format_exc()))
            continue
        if missing:
            failures.append(("undefined in %s" % name,
                             '    loads names nothing binds: %s\n'
                             % ", ".join(missing)))
        elif verbose:
            print("  names   %s" % name)

    if failures:
        for label, tb in failures:
            print("\nFAIL  %s\n%s" % (label, tb))
        print("%d of %d checks failed." % (len(failures), len(modules()) + len(checks())))
        return 1

    print("  %d modules imported, %d entry points run, %d read statically, all clean."
          % (len(modules()), len(checks()), len(static)))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(run("-v" in sys.argv))
