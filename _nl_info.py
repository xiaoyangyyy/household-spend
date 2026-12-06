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
    with OPENER.open(req, timeout=50) as resp:
        return json.loads(resp.read().decode("utf-8"))


info = get("https://opendata.cbs.nl/ODataApi/odata/83676NED/TableInfos")
print("infos", flush=True)
for item in info.get("value", []):
    print("---")
    for key in ("Title", "ShortTitle", "Summary", "Description", "OutputStatus", "Modified", "Period"):
        if key in item:
            print(key, str(item[key])[:500])

cats = get("https://opendata.cbs.nl/ODataApi/odata/83676NED/Bestedingscategorieen")
print("cats", len(cats.get("value", [])), flush=True)
for item in cats.get("value", [])[:12]:
    print(item.get("Key"), (item.get("Title") or item.get("Description") or "")[:100])
print(" ...")
for item in cats.get("value", [])[-3:]:
    print(item.get("Key"), (item.get("Title") or "")[:100])

periods = get("https://opendata.cbs.nl/ODataApi/odata/83676NED/Perioden")
print("periods", len(periods.get("value", [])), flush=True)
for item in periods.get("value", [])[:4]:
    print(item.get("Key"), item.get("Title"))
print(" ...")
for item in periods.get("value", [])[-3:]:
    print(item.get("Key"), item.get("Title"))

props = get("https://opendata.cbs.nl/ODataApi/odata/83676NED/DataProperties")
print("props", flush=True)
for item in props.get("value", []):
    print(item.get("Key"), item.get("Title"), item.get("Unit"), item.get("Type"))
