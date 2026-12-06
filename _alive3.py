import traceback
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://lustat.statec.lu/rest/dataflow/LU1/DSD_EBM@DF_C1305"
ctx = ssl.create_default_context()
opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
try:
    with opener.open(req, timeout=25) as resp:
        print("OK", resp.status, resp.read(40), flush=True)
except Exception:
    traceback.print_exc()
