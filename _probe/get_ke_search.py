# -*- coding: utf-8 -*-
import json
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
query = urllib.parse.urlencode({"search": "household budget survey", "per_page": "20"})
url = "https://www.knbs.or.ke/wp-json/wp/v2/posts?" + query
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
with OPENER.open(req, timeout=40) as response:
    body = response.read()
    print(response.status, len(body), flush=True)
Path(r"D:\555\household-spend\_probe\ke_search.json").write_bytes(body)
rows = json.loads(body.decode("utf-8"))
print("posts", len(rows), flush=True)
for row in rows:
    title = row.get("title", {}).get("rendered", "")
    link = row.get("link", "")
    print(title[:140], "=>", link)
