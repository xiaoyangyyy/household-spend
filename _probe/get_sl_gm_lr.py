# -*- coding: utf-8 -*-
import ssl
import urllib.error
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
ROOT = Path(r"D:\555\household-spend\_probe")
pages = {
    "next_sl.html": "https://www.statistics.sl/",
    "next_gm.html": "https://www.gbosdata.org/",
    "next_lr.html": "https://lisgis.gov.lr/",
    "next_ga.html": "https://instatgabon.ga/",
}
for name, url in pages.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=30) as response:
            body = response.read()
            print(response.status, len(body), response.geturl(), flush=True)
            (ROOT / name).write_bytes(body)
    except urllib.error.HTTPError as exc:
        print("HTTPError", exc.code, url, flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
