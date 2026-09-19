# -*- coding: utf-8 -*-
"""One polite HTTP GET, with the decompression the stdlib will not do for you.

urllib announces no Accept-Encoding of its own but servers send gzip anyway
when the request looks like a browser, and urllib hands back the compressed
bytes without complaint. A caller that skips the Content-Encoding check gets
a page that is not a page and a parse that finds nothing -- which reads as an
empty listing rather than as an error, the failure this codebase keeps
closing everywhere else.

The headers imitate a browser because the sources answer 403 to anything that
does not. That is not evasion: the fetch rate is set by the callers and is
deliberately slower than a person clicking.
"""
import sys
import gzip
import zlib
import urllib.request
import urllib.error

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36")


def get(url, ref=None, timeout=60):
    """Fetch a URL. Returns (bytes, content_type, final_url) after redirects."""
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8")
    req.add_header("Accept-Language", "sv-SE,sv;q=0.9,en;q=0.8")
    if ref:
        req.add_header("Referer", ref)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        enc = r.headers.get("Content-Encoding", "")
        if enc == "gzip":
            data = gzip.decompress(data)
        elif enc == "deflate":
            data = zlib.decompress(data)
        return data, r.headers.get("Content-Type", ""), r.geturl()


if __name__ == "__main__":
    url = sys.argv[1]
    out = sys.argv[2]
    ref = sys.argv[3] if len(sys.argv) > 3 else None
    try:
        d, ct, fu = get(url, ref)
        open(out, "wb").write(d)
        print("OK", len(d), ct, fu)
    except Exception as e:
        print("FAIL", type(e).__name__, e)
