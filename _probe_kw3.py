# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read(900000).decode("utf-8", "replace")
print("bytes", len(html), flush=True)
for pattern in ("pdf", "xls", "Download", "Documents", "onclick", "PostBack", "FileID", "attach"):
    print(pattern, html.lower().count(pattern.lower()), flush=True)
for match in re.finditer(r'.{80}(?:pdf|xls|Download|Documents/).{80}', html, flags=re.I):
    print(match.group().replace("\n", " ")[:240], flush=True)
    print("---", flush=True)
