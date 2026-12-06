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
for match in re.finditer(r".{80}/json.{120}", html):
    print(match.group().replace("\n", " ")[:250], flush=True)
    print("---", flush=True)
print("COUNT household", html.lower().count("household"), flush=True)
