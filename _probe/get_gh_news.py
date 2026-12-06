# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://statsghana.gov.gh/news-and-events/news/ghana-living-standard-survey"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
out = Path(r"D:\555\household-spend\_probe\gh_glss_news.html")
with OPENER.open(req, timeout=40) as response:
    body = response.read()
    print(response.status, len(body), response.geturl(), flush=True)
    out.write_bytes(body)
html = body.decode("utf-8", "replace")
for match in re.finditer(r"https?://[^\"'\\ ]+|/[A-Za-z0-9_./%-]+\.pdf", html):
    item = match.group(0)
    if re.search(r"pdf|glss|file|download|gssmain", item, re.I):
        print(item[:240])
print("--- snippets ---")
for match in re.finditer(r".{0,50}(?:GLSS|pdf|expenditure|GHS|cedi).{0,80}", html, re.I):
    print(re.sub(r"\s+", " ", match.group(0))[:180])
