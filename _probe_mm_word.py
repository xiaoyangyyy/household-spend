# -*- coding: utf-8 -*-
import re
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
for match in re.finditer(r".{120}household.{160}", html, flags=re.I):
    print(match.group().replace("\n", " ")[:300], flush=True)
    print("---", flush=True)
print("scripts", flush=True)
for match in re.findall(r"https?://[^\"'\s]+|/[A-Za-z0-9_./-]*(?:api|json|year|book|pdf)[^\"'\s]*", html, flags=re.I):
    if "facebook" not in match.lower() and "policy" not in match.lower() and "law" not in match.lower() and "rules" not in match.lower():
        print(match[:220], flush=True)
