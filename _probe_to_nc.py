# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "to_hies2021.pdf": "https://tongastats.gov.to/download/47/household-income-expenditure-survey/8078/household-income-and-expenditure-survey-report-2021-2.pdf",
    "to_hies2016.pdf": "https://tongastats.gov.to/download/47/household-income-expenditure-survey/1160/household-income-and-expenditure-survey-report-2015-2016.pdf",
    "nc_bdf.pdf": "https://isee.nc/sites/default/files/2026-06/synthese%20BDF-2019-2020.pdf",
}
ROBOTS = (
    "https://tongastats.gov.to/robots.txt",
    "https://isee.nc/robots.txt",
)


def fetch(url, limit=None):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(request, timeout=40) as response:
        body = response.read() if limit is None else response.read(limit)
        return response.status, response.geturl(), body


for url in ROBOTS:
    try:
        status, final, body = fetch(url, 20000)
    except Exception as exc:
        print("ROBOTS", type(exc).__name__, url, flush=True)
        continue
    text = body.decode("utf-8", "replace")
    print("ROBOTS", status, final, flush=True)
    print(text[:1500], flush=True)

for name, url in FILES.items():
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 10000:
        print("HAVE", name, dest.stat().st_size, flush=True)
        continue
    try:
        status, final, body = fetch(url)
    except Exception as exc:
        print(type(exc).__name__, name, flush=True)
        continue
    dest.write_bytes(body)
    print("SAVED", name, status, len(body), final[:120], flush=True)
