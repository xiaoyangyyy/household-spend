# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPRedirectHandler(),
    urllib.request.HTTPSHandler(context=CTX),
)

def fetch(url, n=700000):
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=25) as response:
            raw = response.read(n)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            html = raw.decode("utf-8", "replace")
            print(" ", response.status, len(html), response.geturl()[:180], flush=True)
            return html
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        return ""

html = fetch("https://bsp.guam.gov/hies/")
if html:
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        print(" TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:160], flush=True)
    for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
        print(" ", href[:240], flush=True)

html = fetch("https://www.asub.ax/sv")
if html:
    print("---AX---", flush=True)
    for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
        low = href.lower()
        if any(key in low for key in ("statistik", "hush", "konsum", "inkomst", "utgift", "hbs")):
            print(" ", href[:220], flush=True)
