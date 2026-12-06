# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
OUT = Path(r"D:\555\household-spend\_probe")
FILES = {
    "pg_hies2009.pdf": "https://www.nso.gov.pg/download/84/household-income-and-expenditure-survey/2264/png-household-income-and-expenditure-survey-2009-10-summary-tables.pdf",
    "bw_hies2002.pdf": "https://www.statsbots.org.bw/sites/default/files/Household%20Income%20And%20Expenditure%20Survey%202002.pdf",
}
for name, url in FILES.items():
    dest = OUT / name
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf"})
    try:
        with OPENER.open(req, timeout=90) as resp:
            data = resp.read()
            status = resp.status
        dest.write_bytes(data)
        print("OK", status, name, len(data), data[:5], flush=True)
        if data[:4] == b"%PDF":
            reader = PdfReader(str(dest))
            print(" pages", len(reader.pages), flush=True)
    except Exception as exc:
        print("FAIL", name, type(exc).__name__, str(exc)[:160], flush=True)
