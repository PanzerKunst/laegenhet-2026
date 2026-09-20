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
    def first(names):
        for n in names:
            m = has(n)
            if m:
                return n, m
        return None, None

    def attr(m, *names):
        """The first of `names` this module actually has, or None.

        The two repositories are renamed one at a time, so both spellings are
        offered. A probe that silently finds nothing is worse than no probe:
        it reports success over an empty list, which is how this file once
        reported "1 entry point run" and looked fine.
        """
        for n in names:
            f = getattr(m, n, None)
            if f is not None:
                return f
        return None

    src_name, sources = first(("source_manifest", "kallor"),)
    if sources:
        build = attr(sources, "build", "bygg")
        harvest = attr(sources, "harvest", "skorda")
        slugs = attr(sources, "_slugs", "_slugar")
        if build:
            add("%s.build()" % src_name, lambda f=build: f())
        if harvest and slugs:
            add("%s.harvest()" % src_name, lambda f=harvest, g=slugs: f(g()))

    doc_name, docs = first(("document_set", "dokument"),)
    if docs and sources:
        present = attr(docs, "present", "per_objekt")
        slugs = attr(sources, "_slugs", "_slugar")
        if present and slugs:
            add("%s.present()" % doc_name, lambda f=present, g=slugs: f(list(g())))

    watch_name, watch = first(("document_watch", "dokumentvakt"),)
    if watch and sources:
        slugs = attr(sources, "_slugs", "_slugar")
        missing = attr(watch, "missing", "saknade")
        dates = attr(watch, "source_dates", "kalldatum")
        ledger = attr(watch, "read", "las")
        # missing() reaches the coverage table, the directory and the denial
        # strings in one call, so it is the probe that would catch a column
        # index drifting out of the table -- the failure that would otherwise
        # surface as a silent KeyError-shaped gap or, worse, as an object that
        # quietly stops being watched.
        if missing and slugs:
            add("%s.missing()" % watch_name, lambda f=missing, g=slugs: f(list(g())))
        if dates and slugs:
            add("%s.source_dates()" % watch_name, lambda f=dates, g=slugs: f(list(g())))
        if ledger:
            add("%s.read()" % watch_name, lambda f=ledger: f())

    list_name, saved = first(("booli_list", "lista"),)
    if saved:
        read = attr(saved, "read", "las")
        read_date = attr(saved, "read_date", "datum")
        if read:
            add("%s.read()" % list_name, lambda f=read: f())
        if read and read_date:
            add("%s.read_date()" % list_name, lambda f=read_date, g=read: f(g()))

    fp_name, fp = first(("fingerprints", "cache", "cachefil"),)
    if fp:
        read = attr(fp, "read", "las")
        if read:
            add("%s.read()" % fp_name, lambda f=read: f())

    pages_name, pages = first(("listing_pages", "kalla"),)
    if pages:
        all_of = attr(pages, "all_of", "alla")
        urls = getattr(pages, "URL", None)
        if all_of and urls:
            add("%s.all_of()" % pages_name, lambda f=all_of, u=urls: f(list(u)))

    val_name, val = first(("valuation", "varde", "varde_lgh"),)
    if val:
        horizon = attr(val, "data_horizon", "datahorisont")
        if horizon:
            add("%s.data_horizon()" % val_name, lambda f=horizon: f())

    mt_name, mt = first(("method_figures", "metod_tal"),)
    if mt:
        evidence = attr(mt, "evidence", "underlag")
        regr = attr(mt, "regression", "regr")
        if evidence:
            add("%s.evidence()" % mt_name, lambda f=evidence: f())
        if regr:
            add("%s.regression()" % mt_name, lambda f=regr: f())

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
