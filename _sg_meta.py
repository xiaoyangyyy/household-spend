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


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,*/*"})
    with OPENER.open(req, timeout=60) as resp:
        data = resp.read()
        print(url[:110], resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
    return data


url = "https://tablebuilder.singstat.gov.sg/api/table/metadata/D10071"
try:
    data = get(url)
    (OUT / "sg_meta.json").write_bytes(data)
    obj = json.loads(data.decode("utf-8-sig"))
    print(json.dumps(obj, ensure_ascii=False)[:2000])
except Exception as exc:
    print(type(exc).__name__, str(exc)[:300], flush=True)
