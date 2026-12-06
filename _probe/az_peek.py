# -*- coding: utf-8 -*-
import ssl
import urllib.request
from pathlib import Path

import xlrd
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
base = "https://www.stat.gov.az/source/budget_households/"
out = Path(r"D:\555\household-spend\_probe\az")
out.mkdir(exist_ok=True)
names = ("en/e003en.xls", "en/030en.xls", "en/032en.xls", "en/033_34en.xls")
for name in names:
    dest = out / name.split("/")[-1]
    req = urllib.request.Request(base + name, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        body = response.read()
        dest.write_bytes(body)
        print("OK", name, len(body), flush=True)
    book = xlrd.open_workbook(dest)
    print("sheets", book.sheet_names(), flush=True)
    sheet = book.sheet_by_index(0)
    print("size", sheet.nrows, sheet.ncols, flush=True)
    for index in range(min(18, sheet.nrows)):
        cells = []
        for col in range(min(8, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).strip()
            if value:
                cells.append(value[:28])
        if cells:
            print(index, " | ".join(cells), flush=True)
    print("---", flush=True)
