# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        raw = response.read()
    return json.loads(raw.decode("utf-8"))

root = "https://makstat.stat.gov.mk/PXWeb/api/v1/mk/MakStat/"
data = get(root)
out = open(r"D:\555\household-spend\_probe\mk_root.json", "w", encoding="utf-8")
json.dump(data, out, ensure_ascii=False, indent=1)
out.close()
print(type(data).__name__, len(data) if isinstance(data, list) else list(data)[:8])
if isinstance(data, list):
    for item in data:
        text = item.get("text", "")
        if any(word in text.lower() for word in ("жив", "потрош", "домаќ", "стандард", "буџет")):
            print(item.get("id"), text)
