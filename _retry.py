import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
urls = [
    "https://lustat.statec.lu/rest/dataflow/LU1/DSD_EBM@DF_C1305",
    "https://data.stat.gov.lv/api/v1/en/OSP_PUB/POP/MB/MBI",
    "https://www.statistics.gr/en/statistics/-/publication/SFA05/-",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/html"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            raw = resp.read(80)
        print("OK", resp.status, url[:70], raw[:50], flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:100], url[:60], flush=True)
