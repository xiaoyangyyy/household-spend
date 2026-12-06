import json
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")

url = "https://apisidra.ibge.gov.br/values/t/6715/n1/1/v/1201,1204/p/2018/c339/7999/c12190/all"
print("== sidra", flush=True)
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=60) as resp:
    data = resp.read()
    print(resp.status, len(data), flush=True)
(OUT / "br_sidra.json").write_bytes(data)
rows = json.loads(data.decode("utf-8"))
print("rows", len(rows), "keys", list(rows[1].keys())[:12] if len(rows) > 1 else rows[0])
print(json.dumps(rows[1], ensure_ascii=False)[:500])

print("== ch asset", flush=True)
req = urllib.request.Request("https://statistik.admin.ch/de/asset/36826656", headers={"User-Agent": UA})
with OPENER.open(req, timeout=40) as resp:
    html = resp.read()
    print(resp.status, len(html), resp.geturl()[:120], flush=True)
(OUT / "ch_asset.html").write_bytes(html)
text = html.decode("utf-8", errors="replace")
for item in re.findall(r'href="([^"]+)"', text):
    if any(x in item.lower() for x in ("xlsx", "download", "asset", "file")):
        print(item[:200])
