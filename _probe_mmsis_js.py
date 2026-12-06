# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    html = response.read(400000).decode("utf-8", "replace")
for match in re.findall(r"(?:src|href)=[\"']([^\"']+)[\"']", html):
    if any(key in match.lower() for key in ("js", "ajax", "file", "list", "json")):
        print("ref", match[:200], flush=True)
for match in re.finditer(r".{40}(?:ajax|fileList|getFile|code_code).{80}", html, flags=re.I):
    print(match.group().replace("\n", " ")[:180], flush=True)
    print("---", flush=True)
