# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hbs_exp_t111?format=JSON&lang=en"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
path = Path(r"D:\555\household-spend\_probe\hbs_exp_t111.json")
with OPENER.open(req, timeout=90) as response:
    body = response.read()
    print("OK", response.status, len(body), flush=True)
    path.write_bytes(body)
data = json.loads(body)
print("label", data.get("label"), flush=True)
print("id", data.get("id"), flush=True)
print("size", data.get("size"), "values", len(data.get("value") or {}), flush=True)
for key in data.get("id") or []:
    dim = data["dimension"][key]
    labels = (dim.get("category") or {}).get("label") or {}
    print(key, dim.get("label"), list(labels.items())[:12], flush=True)
