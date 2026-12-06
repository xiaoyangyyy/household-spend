import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
OUT.mkdir(parents=True, exist_ok=True)

urls = {
    "hbs_str.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hbs_str_t211?format=JSON&lang=en",
    "hbs_exp_head.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hbs_exp_t121?format=JSON&lang=en&geo=FR",
    "bls.html": "https://www.bls.gov/cex/tables.htm",
    "jp.html": "https://www.stat.go.jp/english/data/sousetai/es25.html",
}
for name, url in urls.items():
    print("==", name, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=90) as resp:
            data = resp.read()
            print(resp.status, len(data), (resp.headers.get("Content-Type") or "")[:50], flush=True)
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:180], flush=True)
        continue
    (OUT / name).write_bytes(data)
    print(data[:80], flush=True)
