# -*- coding: utf-8 -*-
import json
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
root = Path(r"D:\555\household-spend\_probe")
queries = (
    ("mw_terms.json", "https://nsomalawi.mw/wp-json/wp/v2/abp_report_type?per_page=100"),
    ("mw_media_ihs.json", "https://nsomalawi.mw/wp-json/wp/v2/media?search=IHS&per_page=20"),
    ("mw_media_exp.json", "https://nsomalawi.mw/wp-json/wp/v2/media?search=expenditure&per_page=20"),
    ("mw_pages_ihs.json", "https://nsomalawi.mw/wp-json/wp/v2/pages?search=integrated%20household&per_page=20"),
)
for name, url in queries:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with OPENER.open(req, timeout=25) as response:
            body = response.read()
            (root / name).write_bytes(body)
            data = json.loads(body)
            print("OK", name, len(data) if isinstance(data, list) else type(data).__name__, flush=True)
            if isinstance(data, list):
                for item in data[:20]:
                    title = item.get("title") or item.get("name") or {}
                    if isinstance(title, dict):
                        text = title.get("rendered", "")
                    else:
                        text = str(title)
                    link = item.get("source_url") or item.get("link") or ""
                    print(" -", text[:140], "|", link[:180])
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, exc, flush=True)
