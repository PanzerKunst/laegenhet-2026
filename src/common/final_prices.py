# -*- coding: utf-8 -*-
"""Final prices of analysed properties that have left the saved list.

A property is fetched by refresh_listings.py only while it stands in the list,
so a sale after it left -- or one that took it off the list between two runs --
was never recorded. Most of the model's possible test against real sales was
lost that way: on 2026-11-04 at least twelve of twenty-one removed houses whose
saved page still said "for sale" stood sold in our own sold lists. The rule that
removed properties are never read again (2026-10-01) is therefore narrowed
(uppdragsgivarens beslut 2026-11-04): a removed property's own page may be read
for one purpose, its sale, and nothing else about it is touched.

The saved page is the property's preserved evidence, so it is replaced only by
a page that proves a sale of this advert:

    the page is a SoldProperty with a price
    the address is the property's
    the sale is dated on or after the publication of the advert we analysed

The third test is the one that matters. When Booli takes an advert down, the
property's address can fall back to a page carrying its *previous* sale, which
reads exactly like a sale at a years-old price. Everything else leaves the saved
page alone. Once a real sale replaces it, listing_pages.outcome() and
sold.from_html() read it as they read any other, and the report and the test of
the model need no change of their own.

Checking stops 183 days after the property left the list: a withdrawn property
never sells, and a title registration shows about three months after a contract.
A sold list that names the sale overrides the limit, because the sale is then
known to exist.

Booli blocks heavy fetching, so a run reads at most MAX_PER_RUN pages, oldest
check first, re-reads a page after RECHECK_DAYS at the soonest, and stops at the
first refusal. The rest waits for the next run; the log of when each property
was last checked is what lets it pick up where it stopped. Pages can also be
saved by hand and read with --import.

The repositories differ in where a page lives and how it parses. Each has a
final_prices.py that says so and calls main() here. That file, not this one,
imports common.fetching, so that common/smoke.py keeps its hands off it.

Shared with laegenhet-2026 / hus-2026 and changed only via common/mirror.py.
"""
import datetime
import glob
import json
import os
import re
import shutil
import time
import urllib.error

from common.text import booli_id, normalise

GIVE_UP_DAYS = 183
RECHECK_DAYS = 7
MAX_PER_RUN = 20
PAUSE = 9.0            # seconds between fetches, the politeness of refresh_listings.py
MIN_BYTES = 15000      # a shorter answer than this is an error page, not a listing

SOLD_TYPE = "SoldProperty"

# The closing section of both reports. Swedish: the report prints it.
TITLE = "Bedömt mot verkligt slutpris"
HEADERS = ["Bedömt slutpris", "Motiverat värde", "Slutpris",
           "Över bedömt förväntat", "Över motiverat förväntat", "Över maxbud"]
INTRO = ("Analyserade %s som har sålts. Bedömningen är räknad med dagens modell och underlag, "
         "utan den egna affären, och är alltså inte den siffra som stod i rapporten när "
         "objektet var till salu. Slutpriset är källans eget. De tre sista kolumnerna visar hur "
         "långt slutpriset låg över (+) eller under (−) talet, i procent av talet. Den lilla "
         "tabellen ger deras genomsnitt.")

_ANY_ID = re.compile(r'\\*"id\\*":\\*"?(\d+)')
_CANONICAL = re.compile(r'rel="canonical"[^>]*href="([^"]+)"|href="([^"]+)"[^>]*rel="canonical"')


# ------------------------------------------------------------------ the report
def estimate_cell(lo, median, hi):
    """A range with its median beneath, from amounts already formatted in Mkr."""
    return "%s–%s Mkr<br/><font size=7>förväntat %s Mkr</font>" % (lo, hi, median)


def over(final, reference):
    """How far a final price lies above a reference, as a share of the reference.

    Positive when the sale went above it, the sign the report's "Över utgångspris"
    already uses. None without a reference, as for the maximum bid of a flat sold
    at a fixed price.
    """
    if not final or not reference or reference <= 0:
        return None
    return final / reference - 1


def percent_cell(share):
    """A share as the tables print it, a missing one as a dash.

    Whole percent: the amounts it compares are model figures, and a decimal would
    claim a precision they do not have.
    """
    if share is None:
        return "–"
    percent = round(100.0 * share)
    return ("%+d %%" % percent).replace("-", "−") if percent else "0 %"


def over_cell(final, reference):
    """over() as the table prints it."""
    return percent_cell(over(final, reference))


def averages(rows):
    """[(label, printed average)] for the three "Över" columns of the table.

    rows holds (final, expected estimate, expected value, maximum bid), one per
    property. Each average is the plain mean of its column, taken on the exact
    shares and not the printed whole percents. A row without a reference is left
    out of that column's mean, as its dash says: counted as zero it would pull
    the average towards the model.
    """
    result = []
    for column, label in enumerate(HEADERS[3:], 1):
        shares = [over(row[0], row[column]) for row in rows]
        shares = [share for share in shares if share is not None]
        result.append((label, percent_cell(sum(shares) / len(shares) if shares else None)))
    return result


def most_over_first(rows, final_of, reference_of):
    """The rows from the sale furthest above its reference to the furthest below.

    Sorted on the exact share and not the printed whole percent, so that rows
    printing the same figure keep their true order. A row without a reference
    goes last.
    """
    def share(row):
        value = over(final_of(row), reference_of(row))
        return (value is not None, value or 0)
    return sorted(rows, key=share, reverse=True)


# ---------------------------------------------------------------- the decision
def same_address(name, adress):
    """Does the address on a page belong to this name in the fact base?"""
    ours = normalise((name or "").split(",")[0])
    theirs = normalise(adress or "")
    return bool(ours and theirs and (ours.startswith(theirs) or theirs.startswith(ours)))


def rejection(page, name, published):
    """Why this page is not a sale of this advert, or None when it is.

    page is what a repository's read() returns: dict(typ, price, date, adress).
    name is the property's name in the fact base, published the publication date
    of the advert in its saved page.
    """
    if not page:
        return "not a readable listing page"
    if page.get("typ") != SOLD_TYPE or not page.get("price"):
        return "no sale on the page"
    if not same_address(name, page.get("adress")):
        return "the page is about %s" % page.get("adress")
    date = (page.get("date") or "")[:10]
    if not date:
        return "the sale has no date"
    if not published:
        return "the saved page has no publication date to compare with"
    if date < published[:10]:
        return "the sale of %s is older than the advert of %s" % (date, published[:10])
    return None


# ----------------------------------------------------------------- the schedule
def read_log(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_log(path, log):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(log, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def _days(since, today):
    return (today - datetime.date.fromisoformat(since[:10])).days


def schedule(entries, log, today, known_sold):
    """(due, waiting, past_limit) over the properties that lack a price.

    A property a sold list names comes first and is exempt from both waits.
    After that the page checked longest ago comes first, and one never checked
    before any other.
    """
    due, waiting, past = [], [], []
    for e in entries:
        if booli_id(e["url"]) in known_sold:
            due.append(e)
        elif _days(e["left_on"], today) > GIVE_UP_DAYS:
            past.append(e)
        elif e["key"] in log and _days(log[e["key"]], today) < RECHECK_DAYS:
            waiting.append(e)
        else:
            due.append(e)
    due.sort(key=lambda e: (booli_id(e["url"]) not in known_sold, log.get(e["key"], ""), e["left_on"]))
    return due, waiting, past


def _print_pages(entries):
    for e in entries:
        print("  %-28s %s" % ((e["name"] or e["key"]).split(",")[0], e["url"]))


# -------------------------------------------------------------------- the check
def _parsed(read, html):
    """The page as read(), or None: a page that breaks the parser proves no sale."""
    try:
        return read(html)
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def check(entries, log, today, known_sold, fetch, read, path_of, log_path, limit=MAX_PER_RUN):
    """Read the due pages. Returns (keys that gained a price, entries left unread)."""
    due, _waiting, _past = schedule(entries, log, today, known_sold)
    found, left = [], []
    for i, e in enumerate(due):
        if i >= limit:
            print("  stopped at %d pages; the rest wait for the next run" % limit)
            return found, due[i:]
        if i:
            time.sleep(PAUSE)
        label = (e["name"] or e["key"]).split(",")[0]
        try:
            body = fetch(e["url"])
        except urllib.error.HTTPError as err:
            if err.code == 404:
                print("  %-28s no page (404)" % label)
                log[e["key"]] = today.isoformat()
                write_log(log_path, log)
                continue
            print("  %-28s BLOCKED (HTTP %d) - stopping, nothing is retried" % (label, err.code))
            return found, due[i:]
        except OSError as err:
            print("  %-28s FAILED (%s) - stopping" % (label, type(err).__name__))
            return found, due[i:]
        if len(body) < MIN_BYTES:
            print("  %-28s the answer is only %d bytes - stopping" % (label, len(body)))
            return found, due[i:]
        page = _parsed(read, body.decode("utf-8", "replace"))
        why = rejection(page, e["name"], e["published"])
        if why is None:
            with open(path_of(e["key"]), "wb") as f:
                f.write(body)
            found.append(e["key"])
            print("  %-28s SOLD %s kr (%s)" % (label, page["price"], page["date"][:10]))
        else:
            print("  %-28s %s" % (label, why))
        log[e["key"]] = today.isoformat()
        write_log(log_path, log)
    return found, left


def canonical_id(html):
    """The Booli id in the page's own canonical link, or None for any other page."""
    m = _CANONICAL.search(html)
    url = (m.group(1) or m.group(2)) if m else None
    return booli_id(url) if url and "booli.se" in url else None


def _awaited(html, page, by_id):
    """The property a saved page belongs to, or None.

    The canonical link decides when it names an awaited property. It need not:
    since 2026-11 a sold /annons/<id> page can answer with the canonical link of
    the residence, /bostad/<another id>, and carry the id we hold as the advert's
    own (Hornsgatan 178). So an id elsewhere in the page also counts, but a page
    names many properties in its "similar" lists, so only when the address agrees
    and only one property fits.
    """
    e = by_id.get(canonical_id(html))
    if e is not None or not page:
        return e
    fits = [by_id[i] for i in {int(x) for x in _ANY_ID.findall(html)} if i in by_id
            and same_address(by_id[i]["name"], page.get("adress"))]
    return fits[0] if len(fits) == 1 else None


def import_saved(directory, entries, log, today, read, path_of, log_path):
    """Read pages saved by hand. A proven sale is moved into place; the rest stay.

    The property is found by the Booli id in the page (_awaited), because the
    same street address can be two flats in the fact base and a file name says
    nothing.
    """
    by_id = {booli_id(e["url"]): e for e in entries}
    found, other, unmatched = [], [], []
    paths = sorted(glob.glob(os.path.join(directory, "*.htm")) + glob.glob(os.path.join(directory, "*.html")))
    for path in paths:
        with open(path, "rb") as f:
            html = f.read().decode("utf-8", "replace")
        if canonical_id(html) is None:
            continue
        page = _parsed(read, html)
        e = _awaited(html, page, by_id)
        if e is None:
            unmatched.append(os.path.basename(path))
            continue
        why = rejection(page, e["name"], e["published"])
        label = (e["name"] or e["key"]).split(",")[0]
        if why is None:
            shutil.move(path, path_of(e["key"]))
            del by_id[booli_id(e["url"])]
            found.append(e["key"])
            print("  %-28s SOLD %s kr (%s)" % (label, page["price"], page["date"][:10]))
        else:
            other.append(path)
            print("  %-28s %s" % (label, why))
        log[e["key"]] = today.isoformat()
    write_log(log_path, log)
    for name in unmatched:
        print("  %-28s a Booli page for no property awaiting a price" % name[:28])
    print("\n%d sales moved into place; %d pages without a sale and %d unmatched stay in %s"
          % (len(found), len(other), len(unmatched), directory))
    return found


# --------------------------------------------------------------------- the entry
def main(argv, entries, read, path_of, log_path, known_sold, fetch):
    """The command line both repositories' final_prices.py hand over to."""
    today = datetime.date.today()
    log = read_log(log_path)
    if "--import" in argv:
        i = argv.index("--import")
        if i + 1 >= len(argv):
            raise SystemExit("usage: python final_prices.py --import <directory>")
        found = import_saved(argv[i + 1], entries, log, today, read, path_of, log_path)
        if found:
            print("Rebuild the report to print them.")
        return 0

    due, waiting, past = schedule(entries, log, today, known_sold)
    print("%d removed properties without a final price: %d due, %d checked in the last %d days, "
          "%d past the %d-day limit\n"
          % (len(entries), len(due), len(waiting), RECHECK_DAYS, len(past), GIVE_UP_DAYS))
    if "--missing" in argv:
        _print_pages(due)
        return 0

    found, left = check(entries, log, today, known_sold, fetch, read, path_of, log_path)
    print()
    print("%d new final prices%s" % (len(found), ": " + ", ".join(found) if found else ""))
    if left:
        print("\n%d pages not read this run. To save them by hand instead (Ctrl+S, "
              "\"Webpage, HTML only\"), then python final_prices.py --import <directory>:" % len(left))
        _print_pages(left)
    return 0
