# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path
from openpyxl import load_workbook
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://statistics.gov.rw/sites/default/files/documents/2025-04/EICV7_Tables_MainIndicatorReport.xlsx"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
dest = Path(r"D:\555\household-spend\_probe\rw_eicv7_tables.xlsx")
with OPENER.open(request, timeout=90) as response:
    body = response.read()
    print(response.status, response.headers.get("Content-Type"), len(body), body[:8], flush=True)
if body[:2] != b"PK":
    raise SystemExit("not xlsx")
dest.write_bytes(body)
book = load_workbook(dest, read_only=True, data_only=True)
print("sheets", book.sheetnames, flush=True)
for name in book.sheetnames:
    sheet = book[name]
    rows = []
    for index, row in enumerate(sheet.iter_rows(values_only=True)):
        if index > 6:
            break
        rows.append(row[:8])
    print("SHEET", name, flush=True)
    for row in rows:
        print(" ", row, flush=True)
