# -*- coding: utf-8 -*-
import re
import ssl
import urllib.parse
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)

request = urllib.request.Request("https://bsc.ly/", headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read().decode("utf-8", "replace")
print("LIBYA LINKS", flush=True)
for href, raw in HREF.findall(html):
    label = re.sub(r"<[^>]+>", " ", raw)
    label = re.sub(r"\s+", " ", label).strip()
    decoded = urllib.parse.unquote(href)
    blob = decoded + " " + label
    if "إنفاق" in blob or "الانفاق" in blob or "الإنفاق" in blob:
        print(decoded, "|", label[:140], flush=True)

request = urllib.request.Request(
    "https://www.ssnbss.org/home/document/survey/household-budget-survey/",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=25) as response:
    page = response.read().decode("utf-8", "replace")
text = re.sub(r"<script[\s\S]*?</script>", " ", page, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
print("SOUTH SUDAN TEXT", text[text.lower().find("household budget"):text.lower().find("household budget") + 1800] if "household budget" in text.lower() else text[:1500], flush=True)

url = "https://www.gov.bm/files/media-library/20260413/c7d0bfb0-2013-hes-report.pdf"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
dest = Path(r"D:\555\household-spend\_probe\bm_hes2013.pdf")
with OPENER.open(request, timeout=120) as response:
    body = response.read()
    print("BM", response.status, len(body), body[:8], flush=True)
if body[:4] == b"%PDF":
    dest.write_bytes(body)
    print("saved", dest.stat().st_size, flush=True)
