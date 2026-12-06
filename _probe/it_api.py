# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OUT = Path(r"D:\555\household-spend\_probe")
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://esploradati.istat.it/databrowser/",
    "https://esploradati.istat.it/databrowser/api/v1/it/dw/categories/IT1,HOU,1.0/HOU_CONSEXP",
]


def main():
    for i, url in enumerate(URLS):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        try:
            with OPENER.open(req, timeout=25) as response:
                raw = response.read(400000)
                code = response.status
                ctype = response.headers.get("Content-Type", "")
            path = OUT / f"it_db_{i}.bin"
            path.write_bytes(raw)
            print(i, code, len(raw), ctype[:60], raw[:120], flush=True)
        except Exception as exc:
            print(i, type(exc).__name__, exc, flush=True)
    html = (OUT / "it_db_0.bin").read_text("utf-8", "replace")
    for src in re.findall(r'src="([^"]+)"', html)[:30]:
        print("src", src[:160], flush=True)


if __name__ == "__main__":
    main()
