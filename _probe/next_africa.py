# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
URLS = [
    "https://www.statsbots.org.bw/",
    "https://www.zamstats.gov.zm/",
    "https://www.bos.gov.ls/",
    "https://www.nigerianstat.gov.ng/",
    "https://www.statistics.gov.rw/",
    "https://www.statsfiji.gov.fj/",
    "https://www.sbs.gov.ws/",
    "https://www.nso.gov.pg/",
    "https://www.capmas.gov.eg/",
    "https://www.ons.dz/",
]
NEEDLE = re.compile(r"household|expenditure|hies|hbs|budget|living condition|income and expenditure", re.I)
for url in URLS:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=25) as resp:
            raw = resp.read(250000)
            status = resp.status
            final = resp.geturl()
        text = raw.decode("utf-8", "replace")
        hrefs = re.findall(r'href=["\']([^"\']+)["\']', text, re.I)
        hits = [h for h in hrefs if NEEDLE.search(h)][:12]
        print("OK", status, final, "bytes", len(raw), "hits", len(hits), flush=True)
        for hit in hits:
            print(" ", hit[:180], flush=True)
    except Exception as exc:
        print("FAIL", type(exc).__name__, str(exc)[:140], url, flush=True)
