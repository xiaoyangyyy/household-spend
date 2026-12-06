# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://makstat.stat.gov.mk/PXWeb/api/v1/mk/MakStat/MakStat__ZivotenStandard/"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    with OPENER.open(req, timeout=40) as response:
        raw = response.read()
    print("status", response.status, "bytes", len(raw))
    Path_out = r"D:\555\household-spend\_probe\mk_px.json"
    open(Path_out, "wb").write(raw)
    data = json.loads(raw.decode("utf-8"))
    print(type(data).__name__, len(data) if hasattr(data, "__len__") else "")
except Exception as exc:
    print(type(exc).__name__, exc)
