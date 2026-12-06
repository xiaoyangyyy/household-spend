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

def fetch(url, n=900000):
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html,application/xml"})
    try:
        with OPENER.open(request, timeout=25) as response:
            raw = response.read(n)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            text = raw.decode("utf-8", "replace")
            print(" ", response.status, len(text), response.geturl()[:160], flush=True)
            return text
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        return ""

xml = fetch("https://bsp.guam.gov/wp-sitemap.xml")
locs = re.findall(r"<loc>(.*?)</loc>", xml)
print("SITEMAPS", len(locs), flush=True)
for loc in locs:
    print(" ", loc, flush=True)

html = fetch("https://bsp.guam.gov/reports/")
if html:
    for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
        low = href.lower()
        if any(key in low for key in (".pdf", ".xls", "hies", "household", "expenditure", "cpi", "income", "report")):
            print(" R", href[:240], flush=True)
