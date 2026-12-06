# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
ROOT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "lb_avg.xls": "https://www.cas.gov.lb/wp-content/uploads/2026/06/Detailed-Average-Expenditures-for-Households_Revised.xls",
    "lb_indiv.xls": "https://www.cas.gov.lb/wp-content/uploads/2026/06/Expenditures-by-Individual-expenditures-categories_Revised.xls",
    "lb_size.xls": "https://www.cas.gov.lb/wp-content/uploads/2026/06/Expenditures-by-Household-size_Revised.xls",
    "lb_region.xls": "https://www.cas.gov.lb/wp-content/uploads/2026/06/Expenditures-by-Region_Revised.xls",
    "lb_hhcat.xls": "https://www.cas.gov.lb/wp-content/uploads/2026/06/Expenditures-by-Household-expenditures-categories_Revised.xls",
    "lb_inc.xls": "https://www.cas.gov.lb/wp-content/uploads/2026/06/Expenditures-by-Income-categories_Revised.xls",
}

for name, url in FILES.items():
    dest = ROOT / name
    if dest.exists() and dest.stat().st_size > 1000:
        print("have", name, dest.stat().st_size, flush=True)
        continue
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=40) as response:
            data = response.read()
            dest.write_bytes(data)
            print("saved", name, len(data), flush=True)
    except Exception as exc:
        print(type(exc).__name__, name, exc, flush=True)
