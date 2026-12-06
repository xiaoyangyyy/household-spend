import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
urls = [
    "https://www.statistics.gr/en/statistics/-/publication/SFA05/-",
    "https://www.nsi.bg/en/statistical-data/211/835",
    "https://www.czso.cz/csu/czso/household-consumption-expenditures",
    "https://pxweb.statistics.sk/api/v1/en",
    "https://data.statistics.sk/api/v1/en",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            raw = resp.read(160)
        print("OK", resp.status, url[:75], raw[:90].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:100], url[:70], flush=True)
