# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
import urllib.parse
path = urllib.parse.quote("النتائــج-الأوليـــة-لمســح-الدخل-و-ا")
url = "https://bsc.ly/" + path + "/"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=30) as response:
    html = response.read(400000).decode("utf-8", "replace")
    print(response.status, response.geturl(), len(html), flush=True)
for href in re.findall(r'href=["\']([^"\']+)["\']', html, re.I):
    low = href.lower()
    if any(key in low for key in (".pdf", ".xls", "wp-content/uploads", "download")):
        print(href[:240], flush=True)
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
print(text[:1500], flush=True)
