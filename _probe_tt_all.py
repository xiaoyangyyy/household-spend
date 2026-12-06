# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend\_probe")
page = "https://cso.gov.tt/household-budgetary-survey-hbs/"
request = urllib.request.Request(page, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=30) as response:
    html = response.read(900000).decode("utf-8", "replace")
(ROOT / "tt_hbs.html").write_text(html, encoding="utf-8")
hrefs = re.findall(r'href="(https://cso.gov.tt/wp-content/uploads/[^"]+5_\d+[^"]+\.xls)"', html)
print("hrefs", len(hrefs), flush=True)
for href in hrefs:
    name = "tt_" + href.rsplit("/", 1)[-1]
    dest = ROOT / name
    if dest.exists() and dest.stat().st_size > 1000:
        print("have", name, flush=True)
        continue
    req = urllib.request.Request(href, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(req, timeout=40) as response:
            data = response.read()
        dest.write_bytes(data)
        print("saved", name, len(data), flush=True)
    except Exception as exc:
        print(type(exc).__name__, name, flush=True)
