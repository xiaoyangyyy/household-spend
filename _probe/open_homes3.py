# -*- coding: utf-8 -*-
import ssl
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OUT = Path(r"D:\555\household-spend\_probe")
PAGES = {
    "am_stat.html": "https://www.armstat.am/en/?nid=12",
    "am_stat_hy.html": "https://www.armstat.am/am/?nid=12",
    "ro_home.html": "https://insse.ro/cms/en",
    "at_home.html": "https://www.statistik.at/en",
    "pe_home.html": "https://www.inei.gob.pe/",
    "th_home.html": "https://www.nso.go.th/nsoweb/index?set_lang=en",
    "ua_home.html": "https://www.ukrstat.gov.ua/",
    "cy_home.html": "https://www.cystat.gov.cy/en/default",
    "lt_home.html": "https://osp.stat.gov.lt/en",
    "ba_home.html": "https://bhas.gov.ba/?lang=en",
    "me_home.html": "https://www.monstat.org/eng/index.php",
    "it_home.html": "https://www.istat.it/en/",
}


def one(item):
    name, url = item
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with opener.open(req, timeout=22) as response:
            raw = response.read()
            code = response.status
        (OUT / name).write_bytes(raw)
        return f"{name} {code} {len(raw)}"
    except Exception as exc:
        return f"{name} {type(exc).__name__}"


with ThreadPoolExecutor(max_workers=6) as pool:
    futures = [pool.submit(one, item) for item in PAGES.items()]
    for future in as_completed(futures):
        print(future.result(), flush=True)
