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
    "bls_dir.txt": "https://download.bls.gov/pub/time.series/cx/",
    "au.json": "https://api.data.abs.gov.au/data/ABS_HES_2015_16?format=jsondata&detail=serieskeysonly",
    "nz.json": "https://catalogue.data.govt.nz/api/3/action/package_search?rows=5&q=household+expenditure+survey",
    "kr.html": "https://kosis.kr/eng/statisticsList/statisticsListIndex.do?menuId=M_01_01&vwcd=MT_ETITLE&parmTabId=M_01_01",
}
for name, url in jobs.items():
    print("==", name, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=40) as resp:
            data = resp.read(200000)
            print(resp.status, len(data), (resp.headers.get("Content-Type") or "")[:40], flush=True)
    except Exception as exc:
        print(type(exc).__name__, str(exc)[:180], flush=True)
        continue
    (OUT / name).write_bytes(data)
    print(data[:180].decode("utf-8", errors="replace"), flush=True)
