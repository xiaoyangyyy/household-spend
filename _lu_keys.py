import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
keys = [
    "EUR.EBM.A._T._T._T.._T._T._T._T",
    "EUR.EBM.A._T._T._T.._Z._Z._Z._Z",
]
for key in keys:
    url = f"https://lustat.statec.lu/rest/data/LU1,DSD_EBM@DF_C1305,1.0/{key}?format=csvfilewithlabels"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.sdmx.data+csv"})
    try:
        with OPENER.open(req, timeout=60) as resp:
            raw = resp.read(500)
        print("OK", key, raw[:160].decode("utf-8", "replace").replace("\n", " | "), flush=True)
    except Exception as exc:
        body = exc.read().decode("utf-8", "replace")[:200] if hasattr(exc, "read") else ""
        print("FAIL", key, getattr(exc, "code", ""), body.replace("\n", " ")[:180], flush=True)
