# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
FILES = [
    r"D:\555\household-spend\_probe\gd_cpa_tech.pdf",
    r"D:\555\household-spend\_probe\gd_lc_2021.pdf",
]
for path in FILES:
    reader = PdfReader(path)
    print("FILE", path, "pages", len(reader.pages), flush=True)
    text0 = reader.pages[0].extract_text() or ""
    print("COVER", " ".join(text0.split())[:300], flush=True)
    for index, page in enumerate(reader.pages[:40]):
        text = page.extract_text() or ""
        for line in text.splitlines():
            line = " ".join(line.split())
            low = line.lower()
            if low.startswith("table") and any(key in low for key in ("expend", "consum", "food", "budget", "spend")):
                print(" ", index + 1, line[:180], flush=True)

request = urllib.request.Request(
    "https://statistics.gov.rw/data-sources/surveys/EICV/integrated-household-living-conditions-survey-7-eicv-7",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=25) as response:
    html = response.read(500000).decode("utf-8", "replace")
    print("EICV", response.status, len(html), flush=True)
for match in re.findall(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.I | re.S):
    href, label = match
    label = re.sub(r"<[^>]+>", " ", label)
    label = re.sub(r"\s+", " ", label).strip()
    blob = (href + " " + label).lower()
    if any(key in blob for key in ("pdf", "report", "consumption", "expenditure", "eicv", "poverty", "thematic")):
        print(" ", href[:180], "|", label[:140], flush=True)
