import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def show(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        data = resp.read()
    obj = json.loads(data.decode("utf-8"))
    print("==", url.split("/")[-1], len(obj), flush=True)
    for item in obj:
        text = (item.get("text") or "")[:120]
        ident = item.get("id") or ""
        print(" ", ident, text)


for url in (
    "https://api.scb.se/OV0104/v1/doris/en/ssd/HE/HE0201",
    "https://api.scb.se/OV0104/v1/doris/en/ssd/HE/HE0203",
    "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin/ktutk",
):
    show(url)
