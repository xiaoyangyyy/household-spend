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
    "vu_hies2010.pdf": "https://vnso.gov.vu/images/Public_Documents/Census_Surveys/2010_HIES/2010_HIES_REPORT.pdf",
    "vu_income_exp.pdf": "https://vnso.gov.vu/images/Pictures/NSDP_Baseline/Analysis/Report/Income_Expenditure.pdf",
    "vu_nsdp_summary.pdf": "https://vnso.gov.vu/images/Public_Documents/Census_Surveys/HIES_Summary_table/NSDP005_Summary_Report.pdf",
    "vu_nsdp_tech.pdf": "https://vnso.gov.vu/images/Public_Documents/Census_Surveys/HIES_Technical_Report/NSDP004_Technical_Report.pdf",
}

for name, url in FILES.items():
    dest = ROOT / name
    if dest.exists() and dest.stat().st_size > 10000:
        print("have", name, dest.stat().st_size, flush=True)
        continue
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with OPENER.open(request, timeout=60) as response:
            data = response.read()
            dest.write_bytes(data)
            print("saved", name, len(data), response.status, flush=True)
    except Exception as exc:
        print(type(exc).__name__, name, exc, flush=True)
