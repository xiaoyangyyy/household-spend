# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl
from pypdf import PdfReader

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
reader = PdfReader(r"D:\555\household-spend\_probe\gw_ilap2010.pdf")
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if any(key in low for key in ("dépense", "depense", "consommation", "alimentaire", "fcfa", "tableau")):
        print("PAGE", index + 1, flush=True)
        for line in text.splitlines():
            if any(key in line.lower() for key in ("dépense", "depense", "consommation", "tableau", "alimentaire")):
                print(" ", line.strip()[:180], flush=True)

request = urllib.request.Request(
    "https://www.csostat.gov.mm/PublicationAndRelease/StatisticalYearbook",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=40) as response:
    html = response.read(800000).decode("utf-8", "replace")
print("YB PDFS", flush=True)
for match in sorted(set(re.findall(r"[^\"'\s>]+\.pdf", html, flags=re.I))):
    print(match[:220], flush=True)
