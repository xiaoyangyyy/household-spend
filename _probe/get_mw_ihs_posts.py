# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
root = Path(r"D:\555\household-spend\_probe")
pages = (
    ("mw_ihs_news.json", "https://nsomalawi.mw/wp-json/wp/v2/abp_news?abp_report_type=121&per_page=20"),
    ("mw_ihs_pub.json", "https://nsomalawi.mw/wp-json/wp/v2/abp_publication?abp_report_type=121&per_page=20"),
    ("mw_ihs_data.json", "https://nsomalawi.mw/wp-json/wp/v2/abp_data?abp_report_type=121&per_page=20"),
    ("next_mw_ihs_type.html", "https://nsomalawi.mw/report-type/integrated-household-survey-ihs/"),
)
for name, url in pages:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with OPENER.open(req, timeout=25) as response:
            body = response.read()
            (root / name).write_bytes(body)
            print("OK", name, response.status, len(body), flush=True)
            if name.endswith(".json"):
                data = json.loads(body)
                print("  items", len(data) if isinstance(data, list) else type(data).__name__)
                if isinstance(data, list):
                    for item in data[:8]:
                        title = item.get("title", {}).get("rendered", "")
                        print("  -", title[:140], item.get("link", "")[:140])
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, exc, flush=True)
html = (root / "next_mw_ihs_type.html").read_text(encoding="utf-8", errors="replace") if (root / "next_mw_ihs_type.html").exists() else ""
if html:
    print("--- archive titles")
    n = 0
    for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
        t = re.sub(r"<[^>]+>", " ", text)
        t = re.sub(r"\s+", " ", t).strip()
        if re.search(r"IHS|household|poverty|panel|survey", t, re.I) and "subtype=" not in href:
            print(t[:140], "=>", href[:200])
            n += 1
            if n >= 20:
                break
    print("shown", n)
