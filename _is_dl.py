import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")
tables = ["VIS05302", "VIS05303", "VIS05304", "VIS05305"]
for table in tables:
    url = f"https://px.hagstofa.is/pxen/api/v1/en/Efnahagur/visitolur/4a_neyslarannsokn/{table}.px"
    meta_req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(meta_req, timeout=40) as resp:
        meta = json.loads(resp.read().decode("utf-8"))
    query = []
    for var in meta["variables"]:
        query.append({"code": var["code"], "selection": {"filter": "all", "values": ["*"]}})
    body = {"query": query, "response": {"format": "json-stat2"}}
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"User-Agent": UA, "Content-Type": "application/json"},
    )
    with OPENER.open(req, timeout=90) as resp:
        data = resp.read()
        print(table, resp.status, len(data), meta.get("title", "")[:80], flush=True)
    (OUT / f"is_{table}.json").write_bytes(data)
    obj = json.loads(data.decode("utf-8"))
    value = obj["value"]
    nulls = sum(v is None for v in value) if isinstance(value, list) else "dict"
    print(" ", obj.get("id"), obj.get("size"), "nulls", nulls, flush=True)
