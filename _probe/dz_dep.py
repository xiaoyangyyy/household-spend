# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
url = "https://www.ons.dz/spip.php?rubrique200"
req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
with OPENER.open(req, timeout=30) as resp:
    raw = resp.read(500000)
    print("OK", resp.status, resp.geturl(), len(raw), flush=True)
Path(r"D:\555\household-spend\_probe\dz_dep.html").write_bytes(raw)
text = raw.decode("utf-8", "replace")
for match in re.finditer(r"<a\b[^>]*href=[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", text, re.I | re.S):
    href, inner = match.group(1), re.sub(r"<[^>]+>", " ", match.group(2))
    inner = re.sub(r"\s+", " ", inner).strip()
    if re.search(r"pdf|xls|xlsx|depense|dépense|consommation|menage|enquête|enquete", href + " " + inner, re.I):
        print(inner[:100], "|", href[:200], flush=True)
