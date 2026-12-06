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
    ("mw_bul_ihs.json", "https://nsomalawi.mw/wp-json/wp/v2/abp_bulletin?search=integrated%20household&per_page=20"),
    ("mw_bul_exp.json", "https://nsomalawi.mw/wp-json/wp/v2/abp_bulletin?search=expenditure&per_page=20"),
    ("mw_fig2023.json", "https://nsomalawi.mw/wp-json/wp/v2/abp_publication?slug=malawi-in-figures-2023"),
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
                for item in data[:15]:
                    title = item.get("title", {})
                    text = title.get("rendered", "") if isinstance(title, dict) else str(title)
                    print(" -", text[:160], "|", item.get("link", "")[:160])
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, exc, flush=True)
