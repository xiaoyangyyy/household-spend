import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        return json.loads(resp.read().decode("utf-8"))


print("== SE", flush=True)
obj = get("https://api.scb.se/OV0104/v1/doris/en/ssd/HE/HE0201/HE0201D")
for item in obj:
    print(item.get("id"), (item.get("text") or "")[:140])

print("== FI", flush=True)
meta = get("https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/ktutk/14q8.px")
print(meta.get("title"), flush=True)
for var in meta.get("variables", []):
    print(" ", var.get("code"), var.get("text"), "n", len(var.get("values", [])))
    values = var.get("values", [])
    texts = var.get("valueTexts", [])
    for code, label in list(zip(values, texts))[:6]:
        print("   ", code, label[:90])
    if len(values) > 6:
        print("   ...", values[-1], texts[-1][:70])
