import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def get(url, data=None):
    headers = {"User-Agent": UA, "Accept": "application/json"}
    if data:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with OPENER.open(req, timeout=30) as resp:
            raw = resp.read(300)
            print("OK", resp.status, len(raw), url[:100], flush=True)
            print(" ", raw[:180].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:120], url[:90], flush=True)


urls = [
    "https://bdl.stat.gov.pl/api/v1/variables?format=json&lang=en&page-size=5&q=expenditure",
    "https://bdl.stat.gov.pl/api/v1/search?query=household%20expenditure&format=json&lang=en",
    "https://bdl.stat.gov.pl/api/v1/variables/search?name=expenditure&format=json&lang=en",
]
for url in urls:
    get(url)
body = json.dumps({"jsonrpc": "2.0", "method": "PxStat.Data.Cube_API.ReadCollection", "params": {"language": "en"}, "id": 1}).encode()
get("https://ws.cso.ie/public/api.jsonrpc", body)
