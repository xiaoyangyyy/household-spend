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

def fetch(url, n=1200000):
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    with OPENER.open(request, timeout=25) as response:
        raw = response.read(n)
        if raw[:2] == b"\x1f\x8b":
            import gzip
            raw = gzip.decompress(raw)
        print(" ", response.status, len(raw), response.geturl()[:160], flush=True)
        return raw

raw = fetch("https://bsp.guam.gov/robots.txt", 20000)
print(raw.decode("utf-8", "replace")[:1500], flush=True)
html = fetch("https://bsp.guam.gov/hies/").decode("utf-8", "replace")
Path(r"D:\555\household-spend\_probe\gu_hies.html").write_text(html, encoding="utf-8")
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", "\n", text)
lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
lines = [line for line in lines if line]
print("LINES", len(lines), flush=True)
for line in lines:
    if len(line) > 40:
        print(" T", line[:200], flush=True)
print("---FILES---", flush=True)
for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
    low = href.lower()
    if any(key in low for key in (".pdf", ".xls", ".xlsx", ".csv", "hies", "household", "expenditure", "tablepress")):
        print(href[:240], flush=True)
