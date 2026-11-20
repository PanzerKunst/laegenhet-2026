# -*- coding: utf-8 -*-
"""Normalising the text the sources give us, so comparisons mean what they say.

Every function here exists because two strings that name the same thing kept
arriving in different shapes: a broker writing "Frågelista" where a filename
says "fragelista", an estate agency spelling its own slug in capitals in one
place and lower case in another, a Booli list mixing /bostad/ and /annons/ in
front of the same number.
"""
import re
import html
import unicodedata

_CANONICAL = re.compile(r'<link[^>]+rel=["\']canonical["\'][^>]*>', re.I)
_OG_URL = re.compile(r'<meta[^>]+property=["\']og:url["\'][^>]*>', re.I)
_ADDRESS = re.compile(r'(?:href|content)=["\']([^"\']+)["\']', re.I)
_TRAILING_NUMBER = re.compile(r"(\d+)\s*$")


def normalise(s):
    """Fold to bare lowercase alphanumerics: 'Frågelista 2024!' -> 'fragelista2024'.

    Diacritics go because filenames are written without them while link text is
    written with them, and punctuation goes because the same label arrives as
    "Årsredovisning 2025", "Arsredovisning, 2025" and "arsredovisning-2025".
    What is left is enough to decide whether two labels mean the same document
    and little enough that nothing else survives to make them differ.

    Character references are decoded first. Link text is cut out of raw HTML,
    and some agencies write it as "Fr&#229;gelista" or "M&#xE4;tbevis": folded
    as it stands that becomes "fr229gelista", which matches no document type,
    so the link was skipped as if it were not a document at all. Found
    2026-09-29 on Maklarhuset's and SkandiaMaklarna's pages, where a question
    list and an area survey sat in delivered HTML unharvested.
    """
    s = html.unescape(s or "")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "".join(c for c in s if c.isalnum())


def decode_html(b):
    """Decode bytes from a broker page, trying the encodings they actually use.

    Applies to pages read from disk and to pages just fetched over the network,
    and it has to be the same function for both: link text that decodes to
    "FrÃ¥gelista" because a cp1252 response was read as utf-8 is link text that
    normalise() no longer recognises, and the document silently stops being
    matched rather than loudly failing.
    """
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode("utf-8", "replace")


def canonical_url(html):
    """The page's own address, or None.

    <link rel="canonical"> is tried before og:url because the first is the
    page's statement about where it belongs while the second is meant for
    sharing and occasionally points at an overview instead of at the listing.

    This is what makes a re-fetch checkable: the saved snapshot and the fresh
    response have to agree on their canonical address before one may overwrite
    the other, otherwise an error page or a "listing withdrawn" page replaces
    good evidence and takes with it the ability to notice that it did.
    """
    for rx in (_CANONICAL, _OG_URL):
        m = rx.search(html)
        if m:
            a = _ADDRESS.search(m.group(0))
            if a:
                return a.group(1).strip()
    return None


def booli_id(url):
    """The trailing number of a Booli address. '.../annons/6259941' -> 6259941.

    Rows are tied to objects by this number and never by the street address.
    The address is transcribed by a human in two separate places, and two
    transcriptions of the same street eventually differ by a space; the number
    is the page's own. Booli also mixes /bostad/ and /annons/ in front of it,
    so only the number can be compared.
    """
    m = _TRAILING_NUMBER.search((url or "").rstrip("/"))
    return int(m.group(1)) if m else None


def document_type(text, types):
    """Which document type a link label or filename is talking about.

    `types` maps our own type key to the words the source uses for it; it is
    per-repository because a house has a radon measurement and a flat has an
    annual report. Longest match wins, so "energirapport" is not taken by a
    shorter word that happens to be a prefix of it.
    """
    n = normalise(text)
    hits = [(len(word), t) for t, words in types.items() for word in words if word in n]
    return max(hits)[1] if hits else None


def listing_links(booli_url, agency, agency_url):
    """The line under a property's pictures: its Booli page and its broker page.

    Shared so that the two reports print it the same way and in the same
    place. Until 2026-11-20 they did not: the flat report printed the full
    addresses at the foot of each section, and the house report printed
    shortened ones ("bosthlm.se/objekt/1956393") under the pictures, as text
    nobody could follow. Each address is a real <a href>, rather than text a
    PDF viewer may or may not recognise as a link, and its text is the full
    address so that it can still be typed from a printed page.

    Returns Paragraph markup. A property with no Booli page says so; one with
    no known broker page gets only the Booli half.
    """
    parts = ["Booli: " + (_link(booli_url) if booli_url else "finns inte på Booli")]
    if agency_url:
        parts.append("%s: %s" % (html.escape(agency or "Mäklaren", quote=False), _link(agency_url)))
    return " &nbsp;|&nbsp; ".join(parts)


def _link(url):
    u = html.escape(url, quote=True)
    return '<a href="%s">%s</a>' % (u, u)
