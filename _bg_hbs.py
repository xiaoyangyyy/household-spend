import re
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.nsi.bg/en/statistical-data/246"
req = urllib.request.Request(url, headers={"User-Agent": UA})
with OPENER.open(req, timeout=40) as resp:
    html = resp.read().decode("utf-8", "replace")
print("html", len(html), flush=True)
title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
print("title", re.sub(r"\s+", " ", title.group(1)).strip()[:180] if title else "", flush=True)
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.I | re.S):
    label = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()
    low = (href + " " + label).lower()
    if any(k in low for k in (".xls", ".xlsx", ".csv", "expend", "consumption", "income", "household", "coicop")):
        print(href[:160], "|", label[:130])
