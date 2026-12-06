# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URLS = [
    "https://www.ispf.pf/",
    "https://www.statistique.wf/",
    "https://www.cbs.aw/",
    "https://www.dsec.gov.mo/en-US/",
]
KEYS = ("depense", "dépense", "budget", "menage", "ménage", "hies", "hbs", "expend", "consomm", "gasto", "household", "bdf")
for url in URLS:
    print("URL", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    try:
        with OPENER.open(request, timeout=18) as response:
            raw = response.read(400000)
            if raw[:2] == b"\x1f\x8b":
                import gzip
                raw = gzip.decompress(raw)
            html = raw.decode("utf-8", "replace")
            final = response.geturl()
            print(" ", response.status, len(html), final[:120], flush=True)
    except Exception as error:
        print(" ", type(error).__name__, str(error)[:160], flush=True)
        continue
    title = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if title:
        print(" TITLE", re.sub(r"\s+", " ", title.group(1)).strip()[:140], flush=True)
    found = []
    for match in re.findall(r"""(?:href|src)=["']([^"']+)["']""", html, re.I):
        low = match.lower()
        if any(key in low for key in KEYS):
            found.append(match.split("#")[0])
    for item in list(dict.fromkeys(found))[:18]:
        print(" ", item[:180], flush=True)
    if not found:
        print("  none", flush=True)
