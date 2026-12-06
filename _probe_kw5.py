# -*- coding: utf-8 -*-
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
index = html.find("2021/2019")
print(html[max(0, index - 2500): index + 4500], flush=True)
