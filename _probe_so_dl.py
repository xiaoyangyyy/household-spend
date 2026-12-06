# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))

request = urllib.request.Request("https://nso.gov.ki/robots.txt", headers={"User-Agent": "Mozilla/5.0"})
try:
    with OPENER.open(request, timeout=20) as response:
        robots = response.read().decode("utf-8", "replace")
    print("KI ROBOTS", flush=True)
    for line in robots.splitlines():
        if "disallow" in line.lower() or line.lower().startswith("user-agent"):
            print(" ", line[:140], flush=True)
except Exception as error:
    print("KI ROBOTS", type(error).__name__, str(error)[:160], flush=True)

url = "https://nbs.gov.so/wp-content/uploads/2024/01/SOMALIA-INTEGRATED-HOUSEHOLD-BUDGET-SURVEY-SIHBS-2022.pdf"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
dest = Path(r"D:\555\household-spend\_probe\so_sihbs2022.pdf")
with OPENER.open(request, timeout=120) as response:
    body = response.read()
    print("SO", response.status, len(body), body[:8], flush=True)
if body[:4] != b"%PDF":
    raise SystemExit("not pdf")
dest.write_bytes(body)
reader = PdfReader(str(dest))
print("pages", len(reader.pages), flush=True)
print("COVER", " ".join((reader.pages[0].extract_text() or "").split())[:400], flush=True)
for index, page in enumerate(reader.pages[:18]):
    text = page.extract_text() or ""
    for line in text.splitlines():
        line = " ".join(line.split())
        low = line.lower()
        if low.startswith("table") or ("expenditure" in low and "table" in low):
            print(index + 1, line[:190], flush=True)
