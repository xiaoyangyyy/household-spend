# -*- coding: utf-8 -*-
import zipfile
from pathlib import Path

import openpyxl

src = Path(r"D:\555\household-spend\_probe\th\Q2_2566.zip")
out = Path(r"D:\555\household-spend\_probe\th\y66")
out.mkdir(exist_ok=True)
zipfile.ZipFile(src).extractall(out)
for path in sorted(out.rglob("*.xlsx")):
    if path.name.startswith("~$"):
        continue
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = book[book.sheetnames[0]]
    title = ""
    for row in sheet.iter_rows(max_row=3, max_col=1, values_only=True):
        if row[0]:
            title = str(row[0]).replace("\n", " ")[:110]
            break
    print(path.name, "|", title, flush=True)
    book.close()
