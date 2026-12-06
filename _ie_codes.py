import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
codes = [f"HBS{i:02d}" for i in range(1, 21)] + ["HEA01", "HPM01", "HSA01", "HSQ01", "HIE01", "HIC01", "HBA02"]
for code in codes:
    url = f"https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/{code}/JSON-stat/2.0/en"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            raw = resp.read(900).decode("utf-8", "replace")
        label = raw.split('"label":"', 1)[-1].split('"', 1)[0] if '"label":"' in raw else raw[:80]
        print(code, label[:160], flush=True)
    except Exception as exc:
        print("FAIL", code, type(exc).__name__, str(exc)[:80], flush=True)
