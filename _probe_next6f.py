# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def fetch(url, limit=1500000):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=30) as response:
        return response.geturl(), response.read(limit)


final, body = fetch("https://statisticsguyana.gov.gy/robots.txt", 8000)
print(body.decode("utf-8", "replace"), flush=True)
print("---BO---", flush=True)
final, body = fetch("https://www.ine.gob.bo/sitemap.xml", 400000)
text = body.decode("utf-8", "replace")
print("sitemap", final, len(body), flush=True)
print(text[:1500], flush=True)
