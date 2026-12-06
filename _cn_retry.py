import json
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")

print("== xls retry", flush=True)
url = "https://www.stats.gov.cn/sj/zxfb/202501/P020250117332792492637.xls"
req = urllib.request.Request(url, headers={"User-Agent": UA})
try:
    with OPENER.open(req, timeout=40) as resp:
        data = resp.read()
        print(resp.status, len(data), resp.headers.get("Content-Type"), flush=True)
        (OUT / "cn_2024.xls").write_bytes(data)
except Exception as exc:
    print(type(exc).__name__, str(exc)[:180], flush=True)

print("== easyquery", flush=True)
dfwds = json.dumps([{"wdcode": "zb", "valuecode": "A0A0H"}], ensure_ascii=False)
query = "https://data.stats.gov.cn/easyquery.htm?m=QueryData&dbcode=hgnd&rowcode=zb&colcode=sj&wds=[]&dfwds=" + urllib.parse.quote(dfwds)
req = urllib.request.Request(query, headers={"User-Agent": UA, "Accept": "application/json", "Referer": "https://data.stats.gov.cn/easyquery.htm"})
try:
    with OPENER.open(req, timeout=30) as resp:
        raw = resp.read(200000)
        print(resp.status, len(raw), (resp.headers.get("Content-Type") or "")[:40], flush=True)
        print(raw[:300], flush=True)
except Exception as exc:
    print(type(exc).__name__, str(exc)[:180], flush=True)
