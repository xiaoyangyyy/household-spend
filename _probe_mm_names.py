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
    with OPENER.open(request, timeout=30) as response:
        return response.read(800000).decode("utf-8", "replace")


html = fetch("http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004")
names = sorted(set(re.findall(r"([\w().\- ]+\.pdf)", html, flags=re.I)))
print("count", len(names), flush=True)
for name in names:
    print(name, flush=True)
index = html.find("function")
print("--- FN ---", flush=True)
for match in re.finditer(r"function\s+\w+\s*\([^)]*\)\s*\{", html):
    print(html[match.start(): match.start() + 400].replace("\n", " ")[:400], flush=True)
    print("---", flush=True)
