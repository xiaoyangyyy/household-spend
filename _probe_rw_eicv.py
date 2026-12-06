# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)
URLS = [
    "https://statistics.gov.rw/data-sources/surveys/EICV",
    "https://statistics.gov.rw/data-sources/surveys/EICV/integrated-household-living-conditions-survey-7-eicv-7/eicv7-poverty-profile-report-202324",
]


def label_of(raw):
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", text).strip()


for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=25) as response:
            html = response.read(500000).decode("utf-8", "replace")
            print(" ", response.status, len(html), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        continue
    for href, raw in HREF.findall(html):
        label = label_of(raw)
        blob = (href + " " + label).lower()
        if any(key in blob for key in ("pdf", "xlsx", "consumption", "expenditure", "poverty", "eicv", "thematic", "report")):
            if "whatsapp" in blob or "cloudflare" in blob:
                continue
            print(" ", href[:190], "|", label[:130], flush=True)

reader = PdfReader(r"D:\555\household-spend\_probe\gd_lc_2021.pdf")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    if "2.3.1" in text or "Consumption share" in text:
        print("GD PAGE", index + 1, flush=True)
        print(text[:2200], flush=True)
        print("====", flush=True)
