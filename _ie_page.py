import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://data.cso.ie/product/HBS"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=40) as resp:
    html = resp.read().decode("utf-8", "replace")
print("html", len(html), flush=True)
Path(r"D:\555\household-spend\_probe\ie_hbs.html").write_text(html, encoding="utf-8")
codes = sorted(set(re.findall(r"\bHBA\d+\b", html)))
print("codes", codes, flush=True)
for match in re.findall(r"<title[^>]*>(.*?)</title>", html, re.I):
    print("title", match[:200])
