import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

urls = [
    "https://data.cso.ie/product/HBS",
    "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/HBA01/JSON-stat/2.0/en",
    "https://www.ksh.hu/stadat_files/jov/en/jov0001.html",
    "https://stadat.ksh.hu/rest/data/en",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json"})
    try:
        with OPENER.open(req, timeout=30) as resp:
            raw = resp.read(250)
        print("OK", resp.status, url[:80], raw[:140].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:120], url[:80], flush=True)
