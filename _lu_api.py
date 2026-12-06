import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
urls = [
    "https://lustat.statec.lu/rest/data/LU1,DSD_EBM@DF_C1305?format=csvfilewithlabels",
    "https://lustat.statec.lu/rest/dataflow/LU1/DSD_EBM@DF_C1305",
    "https://lustat.statec.lu/sdmx-rest/data/LU1,DSD_EBM@DF_C1305/all?format=csvfile",
]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/vnd.sdmx.data+csv,text/csv,application/json,*/*"})
    try:
        with OPENER.open(req, timeout=30) as resp:
            raw = resp.read(250)
            print("OK", resp.status, resp.headers.get("Content-Type", "")[:40], url[:80], flush=True)
            print(raw[:180].decode("utf-8", "replace").replace("\n", " | "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:110], url[:70], flush=True)
