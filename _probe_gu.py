# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPRedirectHandler(),
    urllib.request.HTTPSHandler(context=CTX),
)
url = "https://bsp.guam.gov/hies/"
print("URL", url, flush=True)
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
with OPENER.open(request, timeout=25) as response:
    raw = response.read(800000)
    if raw[:2] == b"\x1f\x8b":
        import gzip
        raw = gzip.decompress(raw)
    html = raw.decode("utf-8", "replace")
    print(response.status, len(html), response.geturl(), flush=True)
title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
if title:
    print("TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:160], flush=True)
text = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
text = re.sub(r"<style[\s\S]*?</style>", " ", text, flags=re.I)
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
print("TEXT", text[:1500], flush=True)
print("---LINKS---", flush=True)
for href in dict.fromkeys(re.findall(r'href=["\']([^"\']+)["\']', html, re.I)):
    print(href[:240], flush=True)
