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
    "pe_home.html": "https://www.inei.gob.pe/",
    "cr_home.html": "https://inec.cr/",
    "th_home.html": "https://www.nso.go.th/nsoweb/index?set_lang=en",
    "ua_home.html": "https://www.ukrstat.gov.ua/",
    "az_home.html": "https://www.stat.gov.az/?lang=en",
    "at_home.html": "https://www.statistik.at/en",
    "ar_home.html": "https://www.indec.gob.ar/",
    "uy_ech.html": "https://www.gub.uy/instituto-nacional-estadistica/encuesta-continua-hogares",
    "it_home.html": "https://www.istat.it/en/",
}


def one(item):
    name, url = item
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with opener.open(req, timeout=20) as response:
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
