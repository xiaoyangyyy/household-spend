# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.csb.gov.kw/Pages/Statistics.aspx?ID=18&ParentCatID=2",
    "https://www.csb.gov.kw/Pages/Studies.aspx?ID=53&ParentCatID=5",
]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=30) as response:
        return response.geturl(), response.read(800000).decode("utf-8", "replace")


for url in URLS:
    try:
        final, html = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
        continue
    text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    text = re.sub(r"<[^>]+>", "\n", text)
    lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
    print("PAGE", final, "lines", len(lines), flush=True)
    for line in lines:
        if any(key in line for key in ("إنفاق", "انفاق", "pdf", "xls", "201", "202", "فصل", "باب")):
            print(" ", line[:180], flush=True)
    hrefs = re.findall(r'href="([^"]+)"', html)
    print(" hrefs", len(hrefs), "pdf", sum(".pdf" in h.lower() for h in hrefs), flush=True)
    for href in hrefs:
        if any(key in href.lower() for key in (".pdf", ".xls", "document")):
            print(" ", href[:200], flush=True)
