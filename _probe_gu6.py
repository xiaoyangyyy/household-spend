# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPRedirectHandler(),
    urllib.request.HTTPSHandler(context=CTX),
)

def fetch(url, n=4000000):
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
    with OPENER.open(request, timeout=40) as response:
        raw = response.read(n)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        print(" ", response.status, len(raw), response.geturl()[:140], flush=True)
        return raw

xml = fetch("https://bsp.guam.gov/wp-sitemap-posts-post-1.xml", 800000).decode("utf-8", "replace")
locs = re.findall(r"<loc>(.*?)</loc>", xml)
print("posts", len(locs), flush=True)
for loc in locs:
    low = loc.lower()
    if any(key in low for key in ("hies", "household", "expend", "weight", "income", "budget")):
        print(" POST", loc, flush=True)

pdf = fetch("https://bsp.guam.gov/wp-content/uploads/2026/10/Q1-CY-2026-Publication-Q4-2024-100.pdf")
path = Path(r"D:\555\household-spend\_probe\gu_cpi2026.pdf")
path.write_bytes(pdf)
from pypdf import PdfReader
reader = PdfReader(str(path))
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages[:8]):
    text = page.extract_text() or ""
    print("---", index, len(text), flush=True)
    print(text[:1200], flush=True)
