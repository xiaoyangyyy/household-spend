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
url = "https://statsghana.gov.gh/gssmain/fileUpload/pressrelease/GLSS7%20MAIN%20REPORT_FINAL.pdf"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf"})
out = Path(r"D:\555\household-spend\_probe\gh_glss7.pdf")
try:
    with OPENER.open(req, timeout=60) as response:
        body = response.read()
        print(response.status, len(body), response.headers.get("Content-Type"), response.geturl(), flush=True)
        if body[:4] == b"%PDF":
            out.write_bytes(body)
            print("pdf", flush=True)
        else:
            print(body[:200], flush=True)
except urllib.error.HTTPError as exc:
    print("HTTP", exc.code, flush=True)
except Exception as exc:
    print(type(exc).__name__, exc, flush=True)
