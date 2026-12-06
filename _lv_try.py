import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
base = "https://data.stat.gov.lv/api/v1/en/OSP_PUB/POP/MB/MBI/"
urls = [base + "MBI151", base + "MBI151.px"]
for url in urls:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=40) as resp:
            raw = resp.read(200)
        print("GET", resp.status, url[-20:], raw[:80], flush=True)
    except Exception as exc:
        print("GET FAIL", type(exc).__name__, str(exc)[:80], url[-20:], flush=True)

body = json.dumps({"query": [], "response": {"format": "json"}}).encode()
req = urllib.request.Request(base + "MBI151", data=body, headers={"User-Agent": UA, "Content-Type": "application/json"})
try:
    with OPENER.open(req, timeout=40) as resp:
        raw = resp.read(180)
    print("POST", resp.status, raw[:100], flush=True)
except Exception as exc:
    print("POST FAIL", type(exc).__name__, str(exc)[:120], flush=True)
