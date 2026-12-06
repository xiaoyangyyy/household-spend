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
for url in (
    "https://statsghana.gov.gh/sitemap.xml",
    "https://statsghana.gov.gh/robots.txt",
):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with OPENER.open(req, timeout=30) as response:
            body = response.read(4000)
            print(response.status, url, len(body), flush=True)
            print(body[:500].decode("utf-8", "replace"), flush=True)
    except urllib.error.HTTPError as exc:
        print("HTTP", exc.code, url, flush=True)
    except Exception as exc:
        print(type(exc).__name__, url, flush=True)
    print("---")
