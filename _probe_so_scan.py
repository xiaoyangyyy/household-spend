# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
reader = PdfReader(r"D:\555\household-spend\_probe\so_sihbs2022.pdf")
print("scan", flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "expend" in low or "consumption" in low or "spent" in low:
        lines = []
        for line in text.splitlines():
            line = " ".join(line.split())
            if any(key in line.lower() for key in ("expend", "consumption", "table", "spent", "us$")):
                lines.append(line)
        if lines:
            print("PAGE", index + 1, flush=True)
            for line in lines[:8]:
                print(" ", line[:180], flush=True)

request = urllib.request.Request(
    "https://nbs.gov.so/statistical-publications/",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=25) as response:
    html = response.read().decode("utf-8", "replace")
print("OTHER SIHBS", flush=True)
for href in re.findall(r'href=["\']([^"\']+)["\']', html, re.I):
    if "sihbs" in href.lower() or "budget" in href.lower() or "household" in href.lower():
        print(" ", href[:220], flush=True)
