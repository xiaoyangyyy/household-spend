import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://bestat.statbel.fgov.be/bestat/api/views/?lang=en"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=60) as resp:
    obj = json.loads(resp.read().decode("utf-8"))
keys = ("budget", "uitgaven", "dépense", "depense", "consumpt", "consommation", "coicop", "enquête", "enquete", "survey")
n = 0
for item in obj:
    name = item.get("name") or ""
    low = name.lower()
    if any(k in low for k in keys):
        print(item.get("id"), name[:170])
        n += 1
print("matches", n, flush=True)
