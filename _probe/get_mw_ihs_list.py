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
url = "https://nsomalawi.mw/wp-json/wp/v2/abp_bulletin?abp_report_type=121&per_page=20"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
out = Path(r"D:\555\household-spend\_probe\mw_ihs_list.json")
with OPENER.open(req, timeout=30) as response:
    body = response.read()
    print(response.status, len(body), flush=True)
    out.write_bytes(body)
data = json.loads(body)
for item in data:
    title = item.get("title", {}).get("rendered", "")
    content = item.get("content", {}).get("rendered", "")
    pdfs = re.findall(r'https://nsomalawi\.mw/[^"\s]+\.pdf', content)
    print(title[:160])
    print(" ", item.get("link", ""))
    for pdf in pdfs[:6]:
        print("  PDF", pdf[:220])
    if not pdfs:
        print("  no pdf in content, keys", [key for key in item if key not in ("content", "excerpt", "_links", "guid")])
