# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

import xlrd

book = xlrd.open_workbook(r"D:\555\household-spend\_probe\ba_cis02.xls")
print("sheets", book.sheet_names(), flush=True)
sheet = book.sheet_by_index(0)
print("size", sheet.nrows, sheet.ncols, flush=True)
for index in range(min(12, sheet.nrows)):
    cells = [str(sheet.cell_value(index, col)).strip()[:40] for col in range(min(6, sheet.ncols))]
    print(index, " | ".join(cell for cell in cells if cell), flush=True)

from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://www.stat.go.jp/english/data/sousetai/2024n/zuhyou/vs10.xlsx"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
try:
    with OPENER.open(req, timeout=40) as response:
        body = response.read()
        print("JP", response.status, len(body), response.geturl(), flush=True)
        Path(r"D:\555\household-spend\_probe\jp_vs10_2024.xlsx").write_bytes(body)
except Exception as exc:
    print("JP", type(exc).__name__, flush=True)
