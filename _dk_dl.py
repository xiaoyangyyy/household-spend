import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
body = {
    "table": "FU13",
    "lang": "en",
    "format": "CSV",
    "variables": [
        {"code": "KONSUMGRP", "values": ["*"]},
        {"code": "HUSSTAND", "values": ["*"]},
        {"code": "PRISENHED", "values": ["*"]},
        {"code": "Tid", "values": ["*"]},
    ],
}
req = urllib.request.Request(
    "https://api.statbank.dk/v1/data",
    data=json.dumps(body).encode("utf-8"),
    headers={"User-Agent": UA, "Content-Type": "application/json"},
)
dest = Path(r"D:\555\household-spend\_probe\dk_fu13.csv")
with OPENER.open(req, timeout=90) as resp:
    data = resp.read()
    print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
dest.write_bytes(data)
text = data.decode("utf-8-sig")
lines = text.splitlines()
print("lines", len(lines))
print(lines[0])
print(lines[1] if len(lines) > 1 else "")
print(lines[2] if len(lines) > 2 else "")
