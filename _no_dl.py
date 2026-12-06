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


def query(table, dimensions):
    body = {
        "query": [
            {"code": code, "selection": {"filter": "all", "values": ["*"]}}
            for code in dimensions
        ],
        "response": {"format": "json-stat2"},
    }
    url = f"https://data.ssb.no/api/v0/en/table/{table}"
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json"},
    )
    with OPENER.open(req, timeout=120) as resp:
        data = resp.read()
        print(table, resp.status, len(data), flush=True)
    dest = OUT / f"no_{table}.json"
    dest.write_bytes(data)
    obj = json.loads(data.decode("utf-8"))
    print(" keys", list(obj)[:8], "id", obj.get("id"), "size", obj.get("size"), flush=True)
    value = obj.get("value")
    if isinstance(value, dict):
        print(" values", len(value), flush=True)
    elif isinstance(value, list):
        print(" values", len(value), "nulls", sum(v is None for v in value), flush=True)


query("14225", ["VareTjenesteGruppe", "HusholdsStor", "ContentsCode", "Tid"])
query("10236", ["Forbruksundersok", "HusholdType", "ContentsCode", "Tid"])
