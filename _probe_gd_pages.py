# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))

reader = PdfReader(r"D:\555\household-spend\_probe\gd_cpa_tech.pdf")
print("TECH tables", flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for line in text.splitlines():
        line = " ".join(line.split())
        low = line.lower()
        if low.startswith("table") and any(key in low for key in ("expend", "consum", "food basket", "budget")):
            print(index + 1, line[:190], flush=True)
print("PAGE 36", flush=True)
print(reader.pages[35].extract_text()[:2500], flush=True)

reader2 = PdfReader(r"D:\555\household-spend\_probe\gd_lc_2021.pdf")
print("LC tables", flush=True)
for index, page in enumerate(reader2.pages):
    text = page.extract_text() or ""
    if "Table 2.3.1" in text and "Consumption shares" in text and "Poor" in text:
        print("PAGE", index + 1, flush=True)
        print(text[:2500], flush=True)

url = "https://statistics.gov.rw/statistical-publications/poverty-and-social-protection/eicv7-main-indicators-report-202324"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read(400000).decode("utf-8", "replace")
    print("MAIN", response.status, response.geturl(), len(html), flush=True)
for href, label in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"<[^>]+>", " ", label)
    label = re.sub(r"\s+", " ", label).strip()
    if ".pdf" in href.lower() or "download" in href.lower() or "report" in label.lower():
        print(" ", href[:200], "|", label[:120], flush=True)
