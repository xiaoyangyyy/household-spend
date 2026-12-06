# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
ROOT = Path(r"D:\555\household-spend\_probe")
for term in ("indicateurs", "ECAM5", "ECAM4"):
    url = f"https://ins-cameroun.cm/wp-json/wp/v2/media?search={term}&per_page=40"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as response:
        rows = json.loads(response.read())
    print("\n==", term, len(rows), flush=True)
    for row in rows:
        title = row.get("title", {}).get("rendered", "")
        src = row.get("source_url") or ""
        if src.lower().endswith((".pdf", ".xlsx", ".xls")):
            print(title[:100], "=>", src, flush=True)

pdf = "https://ins-cameroun.cm/wp-content/uploads/2025/07/Depliant-Ecam-5-Fr.pdf"
req = urllib.request.Request(pdf, headers={"User-Agent": UA, "Accept": "application/pdf"})
out = ROOT / "cm_ecam5_fr.pdf"
with OPENER.open(req, timeout=60) as response:
    body = response.read()
    print("leaflet", response.status, len(body), flush=True)
    out.write_bytes(body)
