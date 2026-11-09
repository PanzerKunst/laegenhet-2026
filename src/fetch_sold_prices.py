# -*- coding: utf-8 -*-
"""Fetches final prices for the fine pools into raw/slutpriser.json, and keeps them current.

Pages are fetched in date order, newest first, and the fetch stops when the
page's oldest row has fallen outside the window -- not after a predetermined
number of pages. That is the same principle AGENTS.md sets for the time window:
the rule belongs in the code, not applied by hand when the material is
collected.

The window is six months by default. Pools that do not reach far enough may be
widened individually with --widen, and that is cheap precisely because they
are thin: Sodra Bergshamra covers 272 days on a single page, while
Katarina/Sofia needs twenty-three pages for six months.

**Refreshing** (uppdragsgivarens beslut 2026-11-08). Until then a pool was
fetched once, when it was created, and never again: booli.fetch() caches with
no expiry, and the loop below skipped every pool already in the file. On
2026-11-08 the pools behind the Killer report ended in mid September. Now a
pool records when it was last fetched (`hamtad`), and a run refreshes every
pool behind a printed price that is older than common/sold_lists.STALE_DAYS.
The guard stops the build on one that could not be (prebuild_check.py).

A refresh is incremental. It reads the newest pages until a page reaches a
sale the pool already holds, and merges -- a month's sales are a page or two,
where a full re-fetch of Katarina/Sofia is twenty-three. The pages of a
refresh are kept beside the first fetch's, as raw/slut/<pool>_r<date>_p<n>.html,
under the date the refresh began (`runda`), so a refresh broken off by a block
resumes on the pages it has and a later one never reads an earlier one's cache.

Which pools are "behind a printed price": the fine pool of every property in
the run (showings.selection -- the ranked, the rejected and those on request
alike, since the rejected are printed with the model's price too). Pools that
only departed properties use carry the backtest and are left alone.

**When Booli blocks** the run ends by printing the pages it still needs, per
pool, as exact addresses. Saved by hand (Ctrl+S, "Webpage, HTML only") they
are read with --import: each page's own canonical link names its pool and page
number, so the file name does not matter. Two checks guard the import. The
canonical link drops the size and room filter, so a page opened from the
search box instead of from the printed address looks the same; a page with a
sale outside the filter is refused. And a refresh completes only once its
pages reach a known sale -- until then the import says which page to save next.

Run directly:
    python fetch_sold_prices.py                  new pools, and the run's pools older than 30 days
    python fetch_sold_prices.py --status         the age of every pool, nothing fetched
    python fetch_sold_prices.py --refresh tule   refresh named pools whatever their age
    python fetch_sold_prices.py --import <dir>   read pool pages saved by hand
    python fetch_sold_prices.py --widen 12 tule  widen named pools to 12 months
"""
import os, sys, json, glob, shutil, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import booli, pools, normalise as N
from common import sold_lists

# The fetch's own clock. Here today() is the right anchor and not the
# material's data horizon as in valuation.py: the question being asked is how
# deep the paging needs to go right now, and that is settled with the network
# open.
TODAY = datetime.date.today()
OUT_FILE = os.path.join(booli.RAW, "slutpriser.json")
SLUT = os.path.join(booli.RAW, "slut")
MAX_PAGES = 40          # a stop so that a malformed query cannot run away
# A saved page from a filtered search has thirty-five rows; a refresh page with
# none is the end of the list, and one that will not parse is not a list at all.


def months_ago(iso):
    y, m, _ = [int(x) for x in iso.split("-")]
    return (TODAY.year - y) * 12 + (TODAY.month - m)


def read():
    if os.path.exists(OUT_FILE):
        with open(OUT_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def write(d):
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def _key(r):
    return (r["adress"], r["datum"], r["pris"])


def _rows(html):
    return [r for r in (N.row(x) for x in booli.props(html)) if r]


def fetch_pool(key, name, aid, fonster):
    """Sidor tills aldsta raden passerat fonstret. Returnerar normaliserade rader."""
    rows, pages = {}, 0
    for page in range(MAX_PAGES):
        html = booli.fetch(pools.url(aid, page=page + 1),
                           "slut/%s_p%d.html" % (key, page))
        pages += 1
        nya = _rows(html)
        if not nya:
            break
        for r in nya:
            rows[_key(r)] = r
        aldst = min(r["datum"] for r in nya)
        if months_ago(aldst) > fonster:
            break
    ut = sorted(rows.values(), key=lambda r: r["datum"], reverse=True)
    return ut, pages


# ------------------------------------------------------------------ the age
def fetched_on(key, entry):
    """When the pool was last fetched: `hamtad`, else the first fetch's page date.

    Pools fetched before 2026-11-08 carry no `hamtad`; the mtime of their first
    page is when that page came from Booli (the cache never rewrites it).
    """
    if entry.get("hamtad"):
        return entry["hamtad"]
    p = os.path.join(SLUT, "%s_p0.html" % key)
    if os.path.exists(p):
        return datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()
    return None


def run_pools():
    """{fine pool: [slug, ...]} for every property the run prints with a price."""
    import showings
    from facts import ACTIVE
    out = {}
    for o in showings.selection(ACTIVE):
        p = pools.OBJECT_POOL.get(o["slug"])
        if p:
            out.setdefault(p[0], []).append(o["slug"])
    return out


def stale_run_pools(today=None, data=None):
    """[(pool, fetched, age, [slug, ...])] for the run's pools older than the limit.

    Read by the build for the guard, so it touches nothing on the network.
    """
    today = today or TODAY
    data = read() if data is None else data
    used = run_pools()
    ages = {k: fetched_on(k, data.get(k, {})) if k in data else None for k in used}
    return [(k, f, a, used[k]) for k, f, a in sold_lists.stale(ages, today)]


# ------------------------------------------------------------------ the refresh
def _round_file(key, runda, page):
    return os.path.join(SLUT, "%s_r%s_p%d.html" % (key, runda.replace("-", ""), page))


def _merge(data, key, runda, pages):
    """Fold the round's pages into the pool and date it. Returns the new rows."""
    entry = data[key]
    known = {_key(r) for r in entry["rader"]}
    rows = {_key(r): r for r in entry["rader"]}
    new = []
    for html in pages:
        for r in _rows(html):
            if _key(r) not in known and _key(r) not in rows:
                new.append(r)
            rows[_key(r)] = r
    entry["rader"] = sorted(rows.values(), key=lambda r: r["datum"], reverse=True)
    entry["hamtad"] = runda
    entry.pop("runda", None)
    write(data)
    return new


def _round_state(data, key):
    """(pages read so far in order, complete?) for the pool's open round."""
    entry = data[key]
    runda = entry.get("runda")
    if not runda:
        return [], False
    known = {_key(r) for r in entry["rader"]}
    pages = []
    for page in range(1, MAX_PAGES + 1):
        p = _round_file(key, runda, page)
        if not os.path.exists(p):
            return pages, False
        with open(p, encoding="utf-8", errors="replace") as f:
            html = f.read()
        pages.append(html)
        rows = _rows(html)
        if not rows or any(_key(r) in known for r in rows):
            return pages, True
    return pages, True


def refresh(data, key):
    """Refresh one pool. True when done; False when Booli stopped answering."""
    name, aid = pools.FINE[key]
    entry = data[key]
    entry.setdefault("runda", TODAY.isoformat())
    write(data)
    pages, done = _round_state(data, key)
    while not done:
        page = len(pages) + 1
        target = os.path.relpath(_round_file(key, entry["runda"], page), booli.RAW)
        try:
            html = booli.fetch(pools.url(aid, page=page), target)
        except Exception as e:
            print("  %-22s BLOCKED on page %d (%s)" % (name[:22], page, type(e).__name__))
            return False
        pages, done = _round_state(data, key)
    runda = entry["runda"]
    new = _merge(data, key, runda, pages)
    print("  %-22s refreshed: %d pages, %d new sales (newest %s)"
          % (name[:22], len(pages), len(new), entry["rader"][0]["datum"] if entry["rader"] else "-"))
    return True


def print_pending(data, keys):
    """The pages still needed for the pools whose refresh is open, as exact addresses."""
    lines = []
    for key in keys:
        entry = data.get(key) or {}
        name, aid = pools.FINE[key]
        pages, done = _round_state(data, key)
        if done or not entry.get("runda"):
            continue
        lines.append("  %s (%s): sida %d  %s" % (name, key, len(pages) + 1,
                                                  pools.url(aid, page=len(pages) + 1)))
    if lines:
        print("\nSidorna som saknas -- spara dem i Chrome (Ctrl+S, \"Webpage, HTML only\") "
              "och kör python fetch_sold_prices.py --import <katalog>.\n"
              "Öppna adressen exakt som den står: utan storleksfiltret räknas sidan inte.")
        print("\n".join(lines))
    return bool(lines)


# ------------------------------------------------------------------ the import
def _identify(html):
    """(pool key, page) a saved page is, or (None, reason)."""
    q = sold_lists.query_of(sold_lists.canonical_url(html))
    if not q:
        return None, "ingen Booli-adress i sidan"
    by_id = {str(aid): k for k, (_n, aid) in pools.FINE.items()}
    key = by_id.get(q.get("areaIds"))
    if key is None:
        return None, "området %s är ingen pool" % q.get("areaIds")
    if "slutpriser" not in (sold_lists.canonical_url(html) or ""):
        return None, "inte en slutprissida"
    try:
        page = int(q.get("page", 1))
    except ValueError:
        return None, "sidnumret går inte att läsa"
    return (key, page), None


def _outside_filter(rows):
    """The sales on a page that the pool's search filter would have left out."""
    s = pools.SEARCH
    return [r for r in rows
            if not (s["minLivingArea"] - 0.5 <= r["boa"] <= s["maxLivingArea"] + 0.5)
            or (r.get("rum") and not (s["minRooms"] <= r["rum"] <= s["maxRooms"]))]


def import_saved(directory):
    """Read pool pages saved by hand into the open rounds, and merge the complete ones."""
    data = read()
    touched = set()
    for path in sorted(glob.glob(os.path.join(directory, "*.htm*"))):
        with open(path, encoding="utf-8", errors="replace") as f:
            html = f.read()
        ident, why = _identify(html)
        label = os.path.basename(path)[:40]
        if ident is None:
            if why != "ingen Booli-adress i sidan":
                print("  %-40s %s" % (label, why))
            continue
        key, page = ident
        rows = _rows(html)
        if not rows:
            print("  %-40s %s sida %d: inga försäljningar gick att läsa -- lämnad" % (label, key, page))
            continue
        bad = _outside_filter(rows)
        if bad:
            print("  %-40s %s sida %d: %d försäljningar utanför poolens filter (t.ex. %s, %s kvm) "
                  "-- sidan är öppnad utan filtret, lämnad" % (label, key, page, len(bad),
                                                              bad[0]["adress"], bad[0]["boa"]))
            continue
        entry = data[key]
        entry.setdefault("runda", TODAY.isoformat())
        shutil.move(path, _round_file(key, entry["runda"], page))
        touched.add(key)
        print("  %-40s %s sida %d" % (label, key, page))
    write(data)
    for key in sorted(touched):
        pages, done = _round_state(data, key)
        if done:
            new = _merge(data, key, data[key]["runda"], pages)
            print("  %-22s klar: %d nya försäljningar" % (pools.FINE[key][0][:22], len(new)))
    print_pending(data, sorted(k for k in data if data[k].get("runda")))


# ------------------------------------------------------------------ the run
def status():
    data = read()
    used = run_pools()
    for key in sorted(data, key=lambda k: fetched_on(k, data[k]) or ""):
        f = fetched_on(key, data[key])
        a = sold_lists.age_days(f, TODAY)
        newest = data[key]["rader"][0]["datum"] if data[key]["rader"] else "-"
        print("  %-22s hämtad %s (%s dagar)  nyast %s%s%s"
              % (key, f, a, newest, "   I KÖRNINGEN" if key in used else "",
                 "   PÅBÖRJAD %s" % data[key]["runda"] if data[key].get("runda") else ""))


def main(argv):
    if "--status" in argv:
        return status()
    if "--import" in argv:
        i = argv.index("--import")
        if i + 1 >= len(argv):
            raise SystemExit("usage: python fetch_sold_prices.py --import <directory>")
        return import_saved(argv[i + 1])

    fonster, bara = 6, None
    if "--widen" in argv:
        i = argv.index("--widen")
        fonster = int(argv[i + 1])
        bara = argv[i + 2:] or None

    data = read()
    for key, (name, aid) in pools.FINE.items():
        if bara and key not in bara:
            continue
        if not bara and key in data and data[key]["fonster"] >= fonster:
            continue
        rows, pages = fetch_pool(key, name, aid, fonster)
        inom = [r for r in rows if months_ago(r["datum"]) <= fonster]
        data[key] = dict(namn=name, id=aid, fonster=fonster, sidor=pages,
                         rader=rows, hamtad=TODAY.isoformat())
        write(data)
        print("  %-22s %2d sidor  %4d rader varav %3d inom %d man  (aldst %s)"
              % (name[:22], pages, len(rows), len(inom), fonster,
                 rows[-1]["datum"] if rows else "-"))

    if bara is None:
        if "--refresh" in argv:
            i = argv.index("--refresh")
            todo = [k for k in argv[i + 1:] if not k.startswith("--")]
            unknown = [k for k in todo if k not in data]
            if unknown:
                raise SystemExit("okända pooler: %s" % ", ".join(unknown))
        else:
            todo = [k for k, _f, _a, _s in stale_run_pools(data=data)]
            # An open round is finished whatever its age: it was begun because
            # the pool was stale, and leaving it open leaves the stop in place.
            todo += [k for k in data if data[k].get("runda") and k not in todo]
        if todo:
            print("\nFörnyar %d pooler som är äldre än %d dagar: %s"
                  % (len(todo), sold_lists.STALE_DAYS, ", ".join(todo)))
        for n, key in enumerate(todo):
            if not refresh(data, key):
                print_pending(data, todo[n:])
                break

    print()
    tot = sum(len(v["rader"]) for v in data.values())
    print("%d pooler, %d rader totalt" % (len(data), tot))
    left = stale_run_pools(data=read())
    if left:
        print("STOPP: %d av körningens pooler är äldre än %d dagar: %s"
              % (len(left), sold_lists.STALE_DAYS, ", ".join(k for k, *_ in left)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
