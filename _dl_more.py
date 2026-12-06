import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
jobs = {
    "hbs_exp.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hbs_exp_t121?format=JSON&lang=en",
    "hbs_eur_fr.json": "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hbs_exp_t111?format=JSON&lang=en&geo=FR",
    "jp_vs10.xlsx": "https://www.stat.go.jp/english/data/sousetai/2025n/zuhyou/vs10.xlsx",
    "ca.zip": "https://www150.statcan.gc.ca/n1/tbl/csv/11100222-eng.zip",
    "bls_top.html": "https://www.bls.gov/cex/tables/top-line-means.htm",
}
for name, url in jobs.items():
    print("==", name, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=90) as resp:
            data = resp.read()
            print(resp.status, len(data), (resp.headers.get("Content-Type") or "")[:40], flush=True)
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:180], flush=True)
        continue
    (OUT / name).write_bytes(data)
    print(data[:60], flush=True)
