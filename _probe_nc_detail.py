# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.isee.nc/bdf2019-depenses-monetaires-detaillees"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=25) as response:
    raw = response.read(800000)
    print("status", response.status, "bytes", len(raw), "type", response.headers.get("Content-Type"), flush=True)
Path(r"D:\555\household-spend\_probe\nc_detail.html").write_bytes(raw)
html = raw.decode("utf-8", "replace")
title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
print("TITLE", re.sub(r"\s+", " ", title.group(1))[:140] if title else "", flush=True)
shown = 0
for href in re.findall(r'href=["\']([^"\']+\.(?:pdf|xlsx|xls|csv|ods))', html, re.I):
    print("FILE", href[:180], flush=True)
    shown += 1
    if shown >= 12:
        break
print("tables", html.lower().count("<table"), "rows", html.lower().count("<tr"), flush=True)
text = re.sub(r"<[^>]+>", " ", html)
text = re.sub(r"\s+", " ", text)
for key in ("Alimentation", "logement", "XPF", "F CFP", "dépense"):
    index = text.lower().find(key.lower())
    print("KEY", key, index, flush=True)
    if index >= 0:
        print(text[index:index + 180], flush=True)
