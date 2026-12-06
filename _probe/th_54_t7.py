# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.request
import zipfile
from io import BytesIO

import xlrd
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://www.nso.go.th/nsoweb/nso/getSurveyFile?code=qC&subcode=t8&type_menu=2"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(req, timeout=30) as response:
    payload = json.loads(response.read().decode("utf-8"))
html = payload.get("html") or ""
for href in re.findall(r'href="([^"]+)"', html):
    if "37701" in href or href.endswith(".zip"):
        print(href)

src = r"D:\555\household-spend\_probe\th\t8_20230503183342_37701.zip"
with zipfile.ZipFile(src) as archive:
    raw = archive.read([name for name in archive.namelist() if name.endswith("ตาราง 7_N.xls")][0])
book = xlrd.open_workbook(file_contents=raw)
sheet = book.sheet_by_index(0)
for index in range(min(12, sheet.nrows)):
    cells = [str(sheet.cell_value(index, col)).replace("\n", " ")[:24] for col in range(min(12, sheet.ncols))]
    if any(cell.strip() for cell in cells):
        print(index, cells)
