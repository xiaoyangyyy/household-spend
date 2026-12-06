# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request(
    "https://www.csostat.gov.mm/PublicationAndRelease/StatisticalYearbook",
    headers={"User-Agent": "Mozilla/5.0"},
)
with OPENER.open(request, timeout=40) as response:
    html = response.read(900000).decode("utf-8", "replace")
low = html.lower()
start = 0
while True:
    index = low.find("household", start)
    if index < 0:
        break
    print(html[max(0, index - 180): index + 220].replace("\n", " "), flush=True)
    print("---", flush=True)
    start = index + 9
index = html.find("/json")
print("JSON", html[max(0, index - 200): index + 250].replace("\n", " "), flush=True)
