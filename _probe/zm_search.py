# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
URLS = [
    "https://www.zamstats.gov.zm/wp-json/wp/v2/media?search=expenditure&per_page=20",
    "https://www.zamstats.gov.zm/wp-json/wp/v2/media?search=living+conditions&per_page=20",
    "https://www.zamstats.gov.zm/wp-json/wp/v2/posts?search=living+conditions&per_page=10",
]
for url in URLS:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=30) as resp:
            raw = resp.read()
            print("OK", resp.status, url, len(raw), flush=True)
        data = json.loads(raw.decode("utf-8"))
        print(" items", len(data) if isinstance(data, list) else type(data).__name__, flush=True)
        if isinstance(data, list):
            for item in data:
                title = item.get("title", {})
                if isinstance(title, dict):
                    title = title.get("rendered", "")
                source = item.get("source_url") or item.get("link")
                print(" ", title[:120], "|", str(source)[:180], flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:140], url, flush=True)
