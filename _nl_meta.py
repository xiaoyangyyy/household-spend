import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        return json.loads(resp.read().decode("utf-8"))


for table in ("83676NED", "85420NED", "85419NED"):
    obj = get(f"https://opendata.cbs.nl/ODataApi/odata/{table}")
    print("==", table, flush=True)
    if isinstance(obj, dict) and "value" in obj:
        for item in obj["value"]:
            name = item.get("name") or item.get("url") or ""
            print(" ", name)
    else:
        print(str(obj)[:400])
