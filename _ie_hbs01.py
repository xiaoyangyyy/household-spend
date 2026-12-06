import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/HBS01/JSON-stat/2.0/en"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=40) as resp:
    raw = resp.read(12000)
print(raw[:2500].decode("utf-8", "replace"), flush=True)
print("---TAIL---", flush=True)
print(raw[-800:].decode("utf-8", "replace"), flush=True)
