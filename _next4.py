import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
urls = [
    "https://osp.stat.gov.lt/rest_api/api/v1/en",
    "https://pxweb.stat.gov.lt/PxWeb/api/v1/en",
    "https://pxweb.dzs.hr/PXWeb/api/v1/en",
    "https://datacube.statistics.sk/api/v1/en",
    "https://lustat.statec.lu/api/v1/en",
    "https://data.public.lu/api/1/datasets/?q=budget%20des%20m%C3%A9nages&page_size=5",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            raw = resp.read(220)
        print("OK", resp.status, url[:70], raw[:120].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:100], url[:65], flush=True)
