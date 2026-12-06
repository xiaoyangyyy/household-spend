# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/json"})
    with OPENER.open(req, timeout=40) as response:
        body = response.read()
        print(response.status, len(body), url, flush=True)
        return body

html = get("https://www.knbs.or.ke/kenya-poverty-reports/").decode("utf-8", "replace")
Path(r"D:\555\household-spend\_probe\ke_poverty.html").write_text(html, encoding="utf-8", newline="\n")
print("--- poverty pdfs ---")
for href in sorted(set(re.findall(r'href="([^"]+)"', html, re.I))):
    if ".pdf" in href.lower() or "kihbs" in href.lower() or "expenditure" in href.lower() or "poverty" in href.lower():
        if href.startswith("http") or href.startswith("/"):
            print(href[:240])

print("--- media well ---")
query = urllib.parse.urlencode({"search": "basic report", "per_page": "20"})
body = get("https://www.knbs.or.ke/wp-json/wp/v2/media?" + query)
rows = json.loads(body.decode("utf-8"))
print("files", len(rows))
for row in rows:
    print(row.get("title", {}).get("rendered", "")[:120], "=>", row.get("source_url", ""))
