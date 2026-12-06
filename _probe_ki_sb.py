# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
request = urllib.request.Request("https://nso.gov.ki/census-surveys/", headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read().decode("utf-8", "replace")
for token in ("wpfdajaxurl", "wpfddl", "admin-ajax", "file_url", "download"):
    print(token, html.lower().count(token.lower()), flush=True)
for match in re.finditer(r".{40}wpfdajaxurl.{180}", html, re.I):
    print(re.sub(r"\s+", " ", match.group(0))[:240], flush=True)

for url in ("https://statistics.gov.sb/", "https://www.statistics.gov.sb/"):
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=20) as response:
            body = response.read(200000)
            print(" ", response.status, response.geturl(), len(body), body[:60], flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:170], flush=True)
