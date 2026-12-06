# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from urllib.parse import quote

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))

def get(path):
    url = "https://makstat.stat.gov.mk/PXWeb/api/v1/mk/MakStat/" + quote(path, safe="/")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))

data = get("ZivotenStandard/AnketaZaPotrosuvackaDomakinstva/")
open(r"D:\555\household-spend\_probe\mk_hbs.json", "w", encoding="utf-8").write(
    json.dumps(data, ensure_ascii=False, indent=1)
)
print("n", len(data) if isinstance(data, list) else type(data))
if isinstance(data, list):
    for item in data:
        print(item.get("type"), item.get("id"), "|", item.get("text", "")[:140])
