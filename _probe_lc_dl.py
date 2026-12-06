# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "lc_slc2016.pdf": "https://stats.gov.lc/wp-content/uploads/2019/01/Saint-Lucia-National-Report-of-Living-Conditions-2016-Final_December-2018.pdf",
    "lc_slc2016_sum.pdf": "https://stats.gov.lc/wp-content/uploads/2019/01/Summary-Report-Saint-Lucia-2016-National-Report-of-Living-Conditions_December-2018.pdf",
}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=60) as response:
        return response.status, response.geturl(), response.read()


status, final, body = fetch("https://stats.gov.lc/robots.txt")
text = body.decode("utf-8", "replace")
print("ROBOTS", status, flush=True)
print(text[:800], flush=True)
for name, url in FILES.items():
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 20000:
        print("HAVE", name, dest.stat().st_size, flush=True)
        continue
    status, final, body = fetch(url)
    dest.write_bytes(body)
    print("SAVED", name, status, len(body), flush=True)
