# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request("https://nso.gov.ki/census-surveys/", headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read().decode("utf-8", "replace")
for needle in ("2023-24 HIES", "2006 HIES", "data-id=\"1969\"", "wpfd"):
    position = html.find(needle)
    print("NEEDLE", needle, position, flush=True)
    if position >= 0:
        chunk = html[max(0, position - 400):position + 700]
        print(re.sub(r"\s+", " ", chunk)[:900], flush=True)
        print("----", flush=True)
