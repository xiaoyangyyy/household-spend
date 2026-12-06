import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


def tableinfo(table):
    body = {"table": table, "lang": "en", "format": "JSON"}
    req = urllib.request.Request(
        "https://api.statbank.dk/v1/tableinfo",
        data=json.dumps(body).encode("utf-8"),
        headers={"User-Agent": UA, "Content-Type": "application/json"},
    )
    with OPENER.open(req, timeout=60) as resp:
        data = resp.read()
        print(table, resp.status, len(data), flush=True)
    obj = json.loads(data.decode("utf-8"))
    Path(rf"D:\555\household-spend\_probe\dk_{table}.json").write_bytes(data)
    print(obj.get("text"), obj.get("unit"), "updated", obj.get("updated"), flush=True)
    for var in obj.get("variables", []):
        values = var.get("values", [])
        print(" ", var.get("id"), var.get("text"), "n", len(values), flush=True)
        for item in values[:5]:
            print("   ", item.get("id"), item.get("text", "")[:90])
        if len(values) > 5:
            print("   ...", values[-1].get("id"), values[-1].get("text", "")[:60])


tableinfo("FU13")
