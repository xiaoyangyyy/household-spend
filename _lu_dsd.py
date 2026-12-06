import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://lustat.statec.lu/rest/datastructure/LU1/DSD_EBM?references=children"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
try:
    with OPENER.open(req, timeout=60) as resp:
        raw = resp.read()
    print("OK", len(raw), flush=True)
except Exception as exc:
    body = ""
    if hasattr(exc, "read"):
        body = exc.read().decode("utf-8", "replace")[:400]
    print("FAIL", type(exc).__name__, str(exc)[:80], body, flush=True)
    raise
obj = json.loads(raw.decode("utf-8"))
refs = obj.get("references", {})
print("refs", len(refs), flush=True)
for urn, item in refs.items():
    kind = urn.split("=")[0].split(".")[-1]
    if kind in ("DataStructure", "DimensionList", "Codelist", "ConceptScheme"):
        print(kind, item.get("id"))
# print dimension list from the DSD
for urn, item in refs.items():
    if "DataStructure=LU1:DSD_EBM" in urn:
        dims = item.get("dataStructureComponents", {}).get("dimensionList", {}).get("dimensions", [])
        for dim in dims:
            print("DIM", dim.get("id"), dim.get("position"), str(dim.get("localRepresentation"))[:160])
