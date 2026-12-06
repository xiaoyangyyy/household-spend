# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from html.parser import HTMLParser
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.read(800000).decode("utf-8", "replace")


print(fetch("https://www.csb.gov.kw/robots.txt"), flush=True)
html = fetch("https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1")
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", "\n", text)
lines = [" ".join(line.split()) for line in text.splitlines()]
lines = [line for line in lines if line]
print("TEXT LINES", len(lines), flush=True)
for line in lines:
    if any(key in line for key in ("إنفاق", "انفاق", "pdf", "xls", "تحميل", "جدول", "201", "202")):
        print(line[:220], flush=True)
print("--- HREFS ---", flush=True)
for href in re.findall(r'href="([^"]+)"', html):
    low = href.lower()
    if any(key in low for key in (".pdf", ".xls", "download", "document", "file", "upload")):
        print(href[:220], flush=True)
