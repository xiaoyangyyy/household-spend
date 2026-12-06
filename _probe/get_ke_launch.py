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
url = "https://www.knbs.or.ke/launch-201516-kenya-integrated-household-budget-survey-kihbs-reports/"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
with OPENER.open(req, timeout=40) as response:
    html = response.read().decode("utf-8", "replace")
    print("page", response.status, len(html), flush=True)
Path(r"D:\555\household-spend\_probe\ke_launch.html").write_text(html, encoding="utf-8", newline="\n")
for href in re.findall(r'href="([^"]+\.pdf[^"]*)"', html, re.I):
    print("pdf", href[:240])
query = urllib.parse.urlencode({"search": "KIHBS", "per_page": "40"})
media = "https://www.knbs.or.ke/wp-json/wp/v2/media?" + query
req = urllib.request.Request(media, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=40) as response:
    body = response.read()
    print("media", response.status, len(body), flush=True)
rows = json.loads(body.decode("utf-8"))
print("files", len(rows), flush=True)
for row in rows:
    title = row.get("title", {}).get("rendered", "")
    src = row.get("source_url", "")
    print(title[:120], "=>", src)
