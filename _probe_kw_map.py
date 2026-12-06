# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request("https://www.csb.gov.kw/sitemap.xml", headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=30) as response:
    body = response.read(400000).decode("utf-8", "replace")
print("bytes", len(body), flush=True)
locs = re.findall(r"<loc>([^<]+)</loc>", body)
print("locs", len(locs), flush=True)
for loc in locs:
    if any(key in loc.lower() for key in ("statistic", "income", "expend", "household", "pdf", "16")):
        print(loc, flush=True)
print("--- sample ---", flush=True)
for loc in locs[:15]:
    print(loc, flush=True)
