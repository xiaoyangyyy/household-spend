# -*- coding: utf-8 -*-
import json
import re
import ssl
import urllib.request
from pathlib import Path

import xlrd
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://www.nso.go.th/nsoweb/nso/getSurveyFile?code=qC&subcode=r7&type_menu=1"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(req, timeout=30) as response:
    payload = json.loads(response.read().decode("utf-8"))
html = payload.get("html") or ""
text = re.sub(r"<[^>]+>", " ", html)
text = re.sub(r"\s+", " ", text)
print(text[:1500])
print("--- href")
for href in re.findall(r'href="([^"]+)"', html):
    if "78279" in href or href.lower().endswith(".rar"):
        print(href)

folder = next(Path(r"D:\555\household-spend\_probe\th\r7").glob("*"))
book = xlrd.open_workbook(folder / "T3.1WK.xls")
sheet = book.sheet_by_index(0)
for index in range(sheet.nrows - 8, sheet.nrows):
    value = " ".join(str(sheet.cell_value(index, col)) for col in range(min(3, sheet.ncols)))
    if value.strip():
        print("tail", index, value[:180])
