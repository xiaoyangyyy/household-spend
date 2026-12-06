import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
BASE = "https://data.stat.gov.lv/api/v1/en/OSP_PUB"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        return json.loads(resp.read().decode("utf-8"))


root = get(BASE)
for item in root:
    ident = item["id"]
    if ident == "VEK":
        continue
    print("==", ident, item.get("text"), flush=True)
    try:
        children = get(BASE + "/" + ident)
    except Exception as exc:
        print(" FAIL", type(exc).__name__, str(exc)[:80], flush=True)
        continue
    for child in children:
        print(" ", child.get("id"), (child.get("text") or "")[:130])
