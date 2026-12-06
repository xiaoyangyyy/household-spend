# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.read(500000).decode("utf-8", "replace")


html = fetch("https://nso.gov.ki/census-surveys/")
print("KI PDFS", flush=True)
for href in re.findall(r'https?://[^"\'\s>]+\.pdf', html, re.I):
    print(" ", href[:220], flush=True)
print("KI HIES CONTEXT", flush=True)
for match in re.finditer(r".{80}HIES.{120}", html, re.I):
    text = re.sub(r"\s+", " ", match.group(0))
    print(" ", text[:220], flush=True)

print("SOMALIA PUBS", flush=True)
page = fetch("https://nbs.gov.so/statistical-publications/")
print(" ", len(page), flush=True)
for href, raw in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', page, re.I | re.S):
    label = re.sub(r"<[^>]+>", " ", raw)
    label = re.sub(r"\s+", " ", label).strip()
    blob = (href + " " + label).lower()
    if any(key in blob for key in ("household", "hies", "expenditure", "budget", "consumption", "poverty", "survey", "pdf")):
        print(" ", href[:180], "|", label[:110], flush=True)
