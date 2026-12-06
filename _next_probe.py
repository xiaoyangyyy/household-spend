import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

urls = [
    "https://pxweb.stat.si/SiStatData/api/v1/en",
    "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.PxAPIv1/en/Data",
    "https://data.cso.ie/api/v1/en",
    "https://vdb.czso.cz/api/v1/en",
    "https://www.czso.cz/api",
    "https://opendata.cbs.nl/ODataCatalog/Tables?$top=1&$format=json",
    "https://data.statistics.sk/api/v1/en",
    "https://pxweb.stat.si/SiStatData/api/v1/sl",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            data = resp.read(400)
            print("OK", resp.status, len(data), url[:90], flush=True)
            print(" ", data[:180].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:120], url[:80], flush=True)
