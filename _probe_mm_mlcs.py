# -*- coding: utf-8 -*-
import re
import ssl
import urllib.parse
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROW = re.compile(r"file_down\('([^']+)','([^']+)','([^']*)','([^']*)','([^']*)'\)")


def page(pg):
    query = urllib.parse.urlencode({
        "code_code": "004",
        "pagelistscale": "10",
        "jkey": "",
        "jword": "",
        "pg": str(pg),
    })
    url = "http://www.mmsis.gov.mm/contents/contents_fileDb.jsp?" + query
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=25) as response:
        return response.read().decode("utf-8", "replace")


target = None
for pg in (3, 4):
    html = page(pg)
    for mask, name, isimg, pub, seq in ROW.findall(html):
        if "KI__English" in name or "Key Indicators Report(English)" in name:
            target = (mask, name, isimg, pub, seq)
            break
    if target:
        break
print(target, flush=True)
if not target:
    raise SystemExit
mask, name, isimg, pub, seq = target
data = urllib.parse.urlencode({
    "dirsub": "publication",
    "filemask": mask,
    "filename": name,
    "isimg": isimg,
    "pub": pub,
    "pub_seq": seq,
}).encode()
post = urllib.request.Request(
    "http://www.mmsis.gov.mm/to_filedown",
    data=data,
    headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded"},
)
with OPENER.open(post, timeout=120) as response:
    body = response.read()
    print(response.status, response.headers.get("Content-Type"), len(body), body[:8], flush=True)
dest = Path(r"D:\555\household-spend\_probe\mm_mlcs2017_ki.pdf")
if body[:4] == b"%PDF":
    dest.write_bytes(body)
    print("saved", dest.stat().st_size, flush=True)
