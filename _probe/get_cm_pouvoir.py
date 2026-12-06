# -*- coding: utf-8 -*-
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
ROOT = Path(r"D:\555\household-spend\_probe")
url = "https://ins-cameroun.cm/wp-json/wp/v2/media?search=depense&per_page=20"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
try:
    with OPENER.open(req, timeout=40) as response:
        rows = json.loads(response.read())
    print("depense", len(rows), flush=True)
    for row in rows:
        print(row.get("title", {}).get("rendered", "")[:120], "=>", row.get("source_url"), flush=True)
except Exception as exc:
    print(type(exc).__name__, exc, flush=True)

pdf = "https://ins-cameroun.cm/wp-content/uploads/2025/06/Pauvrete_et_evolution_du_pouvoir_d_achat_des_menages_ECAM4.pdf"
req = urllib.request.Request(pdf, headers={"User-Agent": UA, "Accept": "application/pdf"})
out = ROOT / "cm_ecam4_pouvoir.pdf"
try:
    with OPENER.open(req, timeout=90) as response:
        body = response.read()
        print("pdf", response.status, len(body), response.headers.get("Content-Type"), flush=True)
        out.write_bytes(body)
except urllib.error.HTTPError as exc:
    print("HTTPError", exc.code, flush=True)
except Exception as exc:
    print(type(exc).__name__, exc, flush=True)
