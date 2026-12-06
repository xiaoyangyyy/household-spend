# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
base = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
out = Path(r"D:\555\household-spend\_probe")
for code in ("hbs_exp_t111", "hbs_exp_t131", "hbs_exp_t122"):
    url = base + code + "?format=JSON&lang=en&geo=DE&coicop=CP00&time=2020"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=40) as response:
            body = response.read()
            print("OK", code, response.status, len(body), flush=True)
            (out / f"eu_{code}.json").write_bytes(body)
            data = json.loads(body)
            print("label", data.get("label"), flush=True)
            dims = data.get("dimension", {})
            for key, dim in dims.items():
                label = dim.get("label")
                cats = list((dim.get("category") or {}).get("label") or {})[:8]
                print(" ", key, label, cats, flush=True)
            print("values", list((data.get("value") or {}).items())[:6], flush=True)
    except Exception as exc:
        print("FAIL", code, type(exc).__name__, flush=True)
