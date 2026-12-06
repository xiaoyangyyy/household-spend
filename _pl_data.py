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
    with OPENER.open(req, timeout=40) as resp:
        raw = resp.read()
        print(resp.status, len(raw), url.split("?")[0][-40:], flush=True)
        return json.loads(raw.decode("utf-8"))


for level in (0, 2, 3):
    try:
        obj = get(f"https://bdl.stat.gov.pl/api/v1/data/by-variable/7739?format=json&unit-level={level}&page-size=2")
        print("level", level, "total", obj.get("totalRecords"))
        print(json.dumps(obj.get("results", [])[:1], ensure_ascii=False)[:600])
    except Exception as exc:
        print("FAIL", level, type(exc).__name__, str(exc)[:150], flush=True)
