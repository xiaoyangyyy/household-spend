import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def post(method, params):
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode()
    req = urllib.request.Request(
        "https://ws.cso.ie/public/api.jsonrpc",
        data=body,
        headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"},
    )
    try:
        with OPENER.open(req, timeout=40) as resp:
            raw = resp.read(500)
        print("OK", method, raw[:280].decode("utf-8", "replace").replace("\n", " "), flush=True)
    except Exception as exc:
        print("FAIL", method, type(exc).__name__, str(exc)[:120], flush=True)


post("PxStat.Data.Product_API.Read", {"LngIsoCode": "en", "PrcCode": "HBS"})
post("PxStat.Data.Product_API.Read", {"language": "en", "product": "HBS"})
post("PxStat.Data.Cube_API.Search", {"search": "household budget", "language": "en"})
post("PxStat.Data.Search_API.Search", {"search": "household expenditure", "LngIsoCode": "en"})
