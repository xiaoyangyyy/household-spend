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
        raw = resp.read()
        print(url.split("/")[-1][:40], resp.status, len(raw), flush=True)
        return json.loads(raw.decode("utf-8"))


marges = get("https://opendata.cbs.nl/ODataApi/odata/83676NED/Marges")
for item in marges.get("value", []):
    print(item.get("Key"), item.get("Title"), item.get("Description", "")[:80])

info = get("https://opendata.cbs.nl/ODataApi/odata/85420NED/TableInfos")
item = info["value"][0]
print("85420", item.get("Title"), item.get("Summary", "")[:300].replace("\n", " "))
print("period", item.get("Period"))
chars = get("https://opendata.cbs.nl/ODataApi/odata/85420NED/KenmerkenHuishoudens")
print("chars", len(chars.get("value", [])))
for row in chars.get("value", [])[:15]:
    print(" ", row.get("Key"), (row.get("Title") or "")[:90])
cats = get("https://opendata.cbs.nl/ODataApi/odata/85420NED/Bestedingscategorieen")
print("cats20", len(cats.get("value", [])))
periods = get("https://opendata.cbs.nl/ODataApi/odata/85420NED/Perioden")
print("periods20", [(p.get("Key"), p.get("Title")) for p in periods.get("value", [])])
props = get("https://opendata.cbs.nl/ODataApi/odata/85420NED/DataProperties")
for row in props.get("value", []):
    print("prop", row.get("Key"), row.get("Title"), row.get("Unit"))
