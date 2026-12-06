# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
PAGE = "https://www.isee.nc/consommation-inflation"
request = urllib.request.Request(PAGE, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=25) as response:
    html = response.read(500000).decode("utf-8", "replace")
index = html.find("bdf2019-depenses-monetaires.xls")
chunk = html[index - 8000: index + 200]
text = re.sub(r"<[^>]+>", "\n", chunk)
lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
lines = [line for line in lines if line]
print("\n".join(lines[-40:]), flush=True)
FILES = [
    "bdf2019-depenses-monetaires.xls",
    "bdf2019-depenses-monetaires-agregrees.xls",
    "bdf2019-depenses-monetaires-detaillees.xls",
    "bdf2019-autoconsommation.xls",
]
out = Path(r"D:\555\household-spend\_probe")
for name in FILES:
    url = "https://www.isee.nc/sites/default/files/2026-01/" + name
    dest = out / name
    print("GET", name, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(req, timeout=40) as response:
            data = response.read()
            print(" ", response.status, len(data), data[:8], flush=True)
            dest.write_bytes(data)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
