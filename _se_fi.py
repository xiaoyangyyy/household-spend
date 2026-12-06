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
        data = resp.read()
        print("OK", resp.status, len(data), url[:100], flush=True)
    return data


urls = [
    "https://api.scb.se/OV0104/v1/doris/en/ssd/HE",
    "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin",
]
for url in urls:
    try:
        data = get(url)
        obj = json.loads(data.decode("utf-8"))
        if isinstance(obj, list):
            for item in obj:
                text = item.get("text") or item.get("id") or ""
                ident = item.get("id") or item.get("dbid") or ""
                if any(token in text.lower() for token in ("expend", "consum", "budget", "hush", "kulut")):
                    print(" ", ident, text[:110])
        else:
            print(str(obj)[:200])
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:160], url, flush=True)
