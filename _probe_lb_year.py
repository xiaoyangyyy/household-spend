# -*- coding: utf-8 -*-
import re
import ssl
import urllib.request
import xlrd
from pathlib import Path
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
url = "https://www.cas.gov.lb/population-social-conditions/expenditure-on-goods-and-services/"
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with OPENER.open(request, timeout=25) as response:
    text = response.read(200000).decode("utf-8", "replace")
text = re.sub(r"<[^>]+>", " ", text)
text = re.sub(r"\s+", " ", text)
for token in ("2004", "2005", "2011", "2012", "2018", "2019", "2022", "2023", "HBS", "budget", "survey", "Revised", "pound", "ليرة"):
    at = text.lower().find(token.lower())
    print(token, at, flush=True)
    if at >= 0:
        print(text[max(0, at - 180):at + 220], flush=True)
book = xlrd.open_workbook(Path(r"D:\555\household-spend\_probe\lb_avg.xls"))
sheet = book.sheet_by_index(0)
print("COLS", sheet.ncols, "ROWS", sheet.nrows, flush=True)
for r in range(5):
    for c in range(sheet.ncols):
        value = sheet.cell_value(r, c)
        if value != "":
            print(r, c, repr(value)[:180], flush=True)
print("LAST", flush=True)
for r in range(sheet.nrows - 6, sheet.nrows):
    vals = [str(sheet.cell_value(r, c))[:30] for c in range(min(6, sheet.ncols)) if sheet.cell_value(r, c) != ""]
    print(r, vals, flush=True)
