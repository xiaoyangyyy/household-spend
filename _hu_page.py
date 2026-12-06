import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.ksh.hu/stadat_files/jov/en/jov0001.html"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=40) as resp:
    html = resp.read().decode("utf-8", "replace")
print("html", len(html), flush=True)
Path(r"D:\555\household-spend\_probe\hu_jov0001.html").write_text(html, encoding="utf-8")
title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
print("title", (title.group(1).strip() if title else "")[:200], flush=True)
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"<[^>]+>", " ", text)
    label = re.sub(r"\s+", " ", label).strip()
    if not label:
        continue
    print(href[:120], "|", label[:140])
