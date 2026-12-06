# -*- coding: utf-8 -*-
import re
import ssl
import urllib.parse
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROW = re.compile(
    r'grid_title">([^<]+)</td>.*?file_down\(\'([^\']+)\',\'([^\']+)\'',
    re.S,
)


def page(code, pg):
    query = urllib.parse.urlencode({
        "code_code": code,
        "pagelistscale": "10",
        "jkey": "",
        "jword": "",
        "pg": str(pg),
    })
    url = "http://www.mmsis.gov.mm/contents/contents_fileDb.jsp?" + query
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.read(500000).decode("utf-8", "replace")


for code in ("004", "001"):
    print("CODE", code, flush=True)
    for pg in range(1, 8):
        try:
            html = page(code, pg)
        except Exception as exc:
            print(type(exc).__name__, pg, flush=True)
            break
        rows = ROW.findall(html)
        if not rows:
            print(" empty", pg, flush=True)
            break
        for title, mask, name in rows:
            blob = (title + " " + name).lower()
            mark = " *" if any(key in blob for key in ("household", "expend", "income", "hies", "living", "welfare", "poverty")) else ""
            print(f"  p{pg}{mark}", title.strip()[:120], name, flush=True)
