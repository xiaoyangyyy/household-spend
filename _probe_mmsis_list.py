# -*- coding: utf-8 -*-
import ssl
import urllib.parse
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
base = "http://www.mmsis.gov.mm/contents/contents_fileDb.jsp"
query = urllib.parse.urlencode({
    "code_code": "004",
    "pagelistscale": "50",
    "jkey": "",
    "jword": "",
    "pg": "1",
})
url = base + "?" + query
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "http://www.mmsis.gov.mm/sub_menu/statistics/fileDb.jsp?code_code=004"})
try:
    with OPENER.open(request, timeout=25) as response:
        body = response.read(400000)
        print("GET", response.status, response.headers.get("Content-Type"), len(body), flush=True)
        print(body[:2500].decode("utf-8", "replace"), flush=True)
except Exception as exc:
    print(type(exc).__name__, "GET", flush=True)
