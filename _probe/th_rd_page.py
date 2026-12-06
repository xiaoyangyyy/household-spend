# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://www.nso.go.th/nsoweb/nso/getSurveyFile?code=qC&subcode=rD&type_menu=1"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(req, timeout=40) as response:
    payload = json.loads(response.read().decode("utf-8"))
html = payload.get("html") or ""
text = re.sub(r"<[^>]+>", " ", html)
text = re.sub(r"\s+", " ", text)
print(text[:1500])
