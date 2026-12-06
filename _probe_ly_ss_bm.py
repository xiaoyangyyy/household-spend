# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
HREF = re.compile(r'href=["\']([^"\']+)["\']', re.I)


def urllib_unquote(value):
    import urllib.parse
    return urllib.parse.unquote(value)


request = urllib.request.Request("https://bsc.ly/", headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read().decode("utf-8", "replace")
print("LIBYA", flush=True)
for href in HREF.findall(html):
    if "2023" in href or "إنفاق" in urllib_unquote(href):
        print(" ", href, flush=True)

print("LIBYA DECODED", flush=True)
for href in HREF.findall(html):
    decoded = urllib_unquote(href)
    if "إنفاق" in decoded or "الاسر" in decoded or "الأسر" in decoded:
        print(" ", decoded, flush=True)

PAGES = [
    "https://www.ssnbss.org/home/document/survey/household-budget-survey/",
    "https://www.gov.bm/household-expenditure",
]
KEYS = ("pdf", "xls", "xlsx", "download", "expenditure", "budget", "hbs", "survey", "report", "table")
for url in PAGES:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=25) as response:
            body = response.read(400000)
            print(" ", response.status, response.geturl(), len(body), flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:180], flush=True)
        continue
    text = body.decode("utf-8", "replace")
    for href in HREF.findall(text):
        low = href.lower()
        if any(key in low for key in KEYS):
            print("  ", href[:220], flush=True)
