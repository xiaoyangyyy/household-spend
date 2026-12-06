# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request(
    "https://www.csb.gov.kw/Pages/Statistics.aspx?ID=16&ParentCatID=1",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=30) as response:
    html = response.read().decode("utf-8", "replace")
for needle in ("LinkButton", "doPostBack", "WebMethod", ".ashx", "Download", "FilePath", "StatisticFile"):
    print("COUNT", needle, html.count(needle), flush=True)
scripts = re.findall(r"<script[^>]*>([\s\S]*?)</script>", html, flags=re.I)
print("scripts", len(scripts), flush=True)
for script in scripts:
    if any(key in script for key in ("PostBack", "Download", "Statistic", "pdf")):
        print(script[:1500], flush=True)
        print("---", flush=True)
