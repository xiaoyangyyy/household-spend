import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://data.public.lu/api/1/datasets/?q=budget%20des%20m%C3%A9nages&page_size=20"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=40) as resp:
    obj = json.loads(resp.read().decode("utf-8"))
print("total", obj.get("total"), flush=True)
for item in obj.get("data", []):
    print("==", item.get("title"), item.get("organization", {}).get("name") if isinstance(item.get("organization"), dict) else "")
    print(" ", item.get("page"))
    for res in item.get("resources", [])[:6]:
        print("  ", res.get("format"), (res.get("title") or "")[:80], (res.get("url") or "")[:140])
