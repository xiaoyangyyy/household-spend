# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
PAGES = {
    "ro_home.html": "https://insse.ro/cms/en",
    "gr_home.html": "https://www.statistics.gr/en/home",
    "cy_home.html": "https://www.cystat.gov.cy/en/default",
    "al_home.html": "https://www.instat.gov.al/en/",
    "lt_home.html": "https://osp.stat.gov.lt/en",
    "ba_home.html": "https://bhas.gov.ba/?lang=en",
    "me_home.html": "https://www.monstat.org/eng/index.php",
    "kz_home.html": "https://stat.gov.kz/en/",
}
for name, url in PAGES.items():
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(req, timeout=25) as response:
            raw = response.read()
            code = response.status
        (OUT / name).write_bytes(raw)
        print(name, code, len(raw), flush=True)
    except Exception as exc:
        print(name, type(exc).__name__, flush=True)
