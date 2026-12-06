import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

def meta(table):
    url = f"https://data.ssb.no/api/v0/en/table/{table}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=60) as resp:
        data = resp.read()
    obj = json.loads(data.decode("utf-8"))
    print("==", table, obj.get("title", "")[:140], flush=True)
    for var in obj.get("variables", []):
        print(" ", var.get("code"), var.get("text"), "n", len(var.get("values", [])), flush=True)
        if len(var.get("values", [])) <= 8:
            for code, label in zip(var["values"], var["valueTexts"]):
                print("   ", code, label[:80])
        else:
            for code, label in list(zip(var["values"], var["valueTexts"]))[:4]:
                print("   ", code, label[:80])
            print("   ...")
    return obj

for table in ("10236", "14156", "14225"):
    meta(table)
