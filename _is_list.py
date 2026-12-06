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
        data = resp.read()
        print("OK", resp.status, len(data), url[:100], flush=True)
    return json.loads(data.decode("utf-8"))


obj = get("https://px.hagstofa.is/pxen/api/v1/en/Efnahagur/visitolur")
for item in obj:
    print(item.get("id"), (item.get("text") or "")[:110])
