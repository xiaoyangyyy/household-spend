import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
dest = Path(r"D:\555\household-spend\_probe")
for i in range(1, 11):
    code = f"HBS{i:02d}"
    url = f"https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{code}/JSON-stat/2.0/en"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with OPENER.open(req, timeout=40) as resp:
        data = resp.read()
    (dest / f"ie_{code}.json").write_bytes(data)
    obj = json.loads(data.decode("utf-8"))
    stats = obj["dimension"]["STATISTIC"]["category"]["label"]
    dims = []
    for key in obj["id"]:
        dim = obj["dimension"][key]
        dims.append(f"{dim.get('label')}={obj['size'][obj['id'].index(key)]}")
    print(code, len(data), " | ".join(stats.values()), " :: ", ", ".join(dims), flush=True)
