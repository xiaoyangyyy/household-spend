# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
pages = {
    "az": "https://www.stat.gov.az/source/budget_households/?lang=en",
    "jo": "https://dosweb.dos.gov.jo/economic/household-expenditure-and-income/",
    "ma": "https://www.hcp.ma/Enquete-nationale-sur-la-consommation-et-les-depenses-des-menages_a115.html",
    "mn": "https://www.1212.mn/en/statistic/statcate/481698",
    "kg": "https://www.stat.gov.kg/en/statistics/uroven-zhizni-naseleniya/",
    "sa": "https://www.stats.gov.sa/en/w/household-income-and-expenditure-survey",
}
out = Path(r"D:\555\household-spend\_probe")
for key, url in pages.items():
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
    try:
        with OPENER.open(req, timeout=25) as response:
            body = response.read()
            print("OK", key, response.status, len(body), response.geturl(), flush=True)
            (out / f"next_{key}.html").write_bytes(body)
    except Exception as exc:
        print("FAIL", key, type(exc).__name__, flush=True)
