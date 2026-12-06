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
            print(" ", response.status, len(text), flush=True)
            return text
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        return ""

xml = fetch("https://bsp.guam.gov/wp-sitemap-posts-page-1.xml")
locs = re.findall(r"<loc>(.*?)</loc>", xml)
keys = ("hies", "household", "expend", "income", "cpi", "consum", "budget", "cost")
for loc in locs:
    if any(key in loc.lower() for key in keys):
        print(" PAGE", loc, flush=True)
print(" pages", len(locs), flush=True)

html = fetch("https://bsp.guam.gov/CPI/")
if html:
    text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    text = re.sub(r"<[^>]+>", "\n", text)
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    for line in lines:
        if len(line) > 50:
            print(" T", line[:180], flush=True)
    print("---", flush=True)
    for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
        low = href.lower()
        if any(key in low for key in (".pdf", ".xls", "hies", "weight", "expend", "group")):
            print(" ", href[:240], flush=True)
