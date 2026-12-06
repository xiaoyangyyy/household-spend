# -*- coding: utf-8 -*-
import shutil
import ssl
import urllib.request
from pathlib import Path

import openpyxl
from pip._vendor.truststore._api import extract_from_ssl

extract_from_ssl()
CTX = ssl.create_default_context()
OPENER = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX))
URL = "https://stat.gov.kz/api/iblock/element/304145/file/kk/"
OUT = Path(r"D:\555\household-spend\_probe\kz_hbs_q1.xlsx")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with OPENER.open(req, timeout=40) as response:
        raw = response.read()
        print(response.status, len(raw), response.headers.get("Content-Type", "")[:50], flush=True)
    OUT.write_bytes(raw)
    book = openpyxl.load_workbook(OUT, read_only=True, data_only=True)
    print(book.sheetnames, flush=True)
    sheet = book["1.2 "] if "1.2 " in book.sheetnames else book[book.sheetnames[3]]
    shown = 0
    for row in sheet.iter_rows(max_row=12, max_col=4, values_only=True):
        cells = [str(v).replace("\n", " ")[:40] for v in row if v not in (None, "")]
        if cells:
            print(" | ".join(cells))
            shown += 1
    book.close()


if __name__ == "__main__":
    main()
