# -*- coding: utf-8 -*-
import sys, os, gzip, io, zlib
import urllib.request, urllib.error

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36")

def get(url, ref=None, timeout=60):
    req = urllib.request.Request(url)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8")
    req.add_header("Accept-Language", "sv-SE,sv;q=0.9,en;q=0.8")
    if ref: req.add_header("Referer", ref)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        enc = r.headers.get("Content-Encoding", "")
        if enc == "gzip":
            data = gzip.decompress(data)
        elif enc == "deflate":
            data = zlib.decompress(data)
        return data, r.headers.get("Content-Type", ""), r.geturl()

if __name__ == "__main__":
    url = sys.argv[1]; out = sys.argv[2]
    ref = sys.argv[3] if len(sys.argv) > 3 else None
    try:
        d, ct, fu = get(url, ref)
        open(out, "wb").write(d)
        print("OK", len(d), ct, fu)
    except Exception as e:
        print("FAIL", type(e).__name__, e)
