# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "gd_cpa_tech.pdf": "https://stats.gov.gd/wp-content/uploads/2018/08/Grenada_CPA_TechnicalStatisticalAppendicesfinal.pdf",
    "gd_lc_2021.pdf": "https://stats.gov.gd/wp-content/uploads/2023/01/LIVING-CONDITIONS-IN-GRENADA-July-2021-1.pdf",
}
HREF = re.compile(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', re.I | re.S)

request = urllib.request.Request("https://statistics.gov.rw/robots.txt", headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=20) as response:
    robots = response.read().decode("utf-8", "replace")
print("ROBOTS disallow lines", flush=True)
for line in robots.splitlines():
    if "disallow" in line.lower() or line.lower().startswith("user-agent"):
        print(" ", line[:160], flush=True)

page = "https://statistics.gov.rw/statistical-publications/poverty-and-social-protection"
request = urllib.request.Request(page, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read(400000).decode("utf-8", "replace")
    print("RW", response.status, response.geturl(), len(html), flush=True)
for href, label in HREF.findall(html):
    label = re.sub(r"<[^>]+>", " ", label)
    label = re.sub(r"\s+", " ", label).strip()
    blob = (href + " " + label).lower()
    if any(key in blob for key in ("eicv", "household", "consumption", "expenditure", "poverty", "living", "pdf")):
        print(" ", href[:170], "|", label[:130], flush=True)

for name, url in FILES.items():
    print("GET", name, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=90) as response:
            body = response.read()
            print(" ", response.status, len(body), body[:8], flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        continue
    if body[:4] == b"%PDF":
        path = OUT / name
        path.write_bytes(body)
        print("  saved", path.stat().st_size, flush=True)
