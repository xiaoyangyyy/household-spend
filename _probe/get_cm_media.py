# -*- coding: utf-8 -*-
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
queries = [
    "https://ins-cameroun.cm/wp-json/wp/v2/media?search=ECAM&per_page=20",
    "https://ins-cameroun.cm/wp-json/wp/v2/media?search=pauvrete&per_page=20",
    "https://ins-cameroun.cm/wp-json/wp/v2/media?search=menages&per_page=20",
    "https://ins-cameroun.cm/wp-json/wp/v2/pages?search=ECAM&per_page=20",
]
for url in queries:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    print("\n==", url, flush=True)
    try:
        with OPENER.open(req, timeout=40) as response:
            body = response.read()
            print(response.status, len(body), flush=True)
            rows = json.loads(body)
    except urllib.error.HTTPError as exc:
        print("HTTPError", exc.code, flush=True)
        continue
    except Exception as exc:
        print(type(exc).__name__, flush=True)
        continue
    print("n", len(rows), flush=True)
    for row in rows:
        title = row.get("title", {}).get("rendered", "")
        link = row.get("source_url") or row.get("link")
        print(title[:120], "=>", str(link)[:220], flush=True)
