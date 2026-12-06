# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://www.statistique.wf/2012/09/13/enquete-budget-des-familles-2005-2006/"
request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=20) as response:
    html = response.read(400000).decode("utf-8", "replace")
for key in ("EBF 2005", "wpfd", "file-download", "data-id", "2005"):
    index = html.find(key)
    print("====", key, index, flush=True)
    if index >= 0:
        print(html[max(0, index - 250): index + 400].replace("\n", " ")[:700], flush=True)
