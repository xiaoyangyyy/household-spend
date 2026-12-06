# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from openpyxl import load_workbook
from pypdf import PdfReader
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
reader = PdfReader(r"D:\555\household-spend\_probe\gd_lc_2021.pdf")
for index in range(0, 4):
    text = reader.pages[index].extract_text() or ""
    print("PAGE", index + 1, flush=True)
    print(" ".join(text.split())[:500], flush=True)

url = "https://statistics.gov.rw/sites/default/files/documents/2025-05/EICV7_Tables_Rwanda_Poverty_Profile.xlsx"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
dest = Path(r"D:\555\household-spend\_probe\rw_eicv7_poverty.xlsx")
with OPENER.open(request, timeout=60) as response:
    body = response.read()
    print("XLSX", response.status, len(body), body[:4], flush=True)
dest.write_bytes(body)
book = load_workbook(dest, read_only=True, data_only=True)
for name in book.sheetnames:
    sheet = book[name]
    first = None
    for row in sheet.iter_rows(max_row=3, values_only=True):
        first = row
        break
    print(name, first[:4] if first else None, flush=True)
