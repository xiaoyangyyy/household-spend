# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rJ")
for path in sorted((item for item in root.rglob("*.xls") if item.is_file()), key=lambda item: item.name):
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    title = ""
    for index in range(min(4, sheet.nrows)):
        for col in range(min(4, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value.startswith("ตาราง"):
                title = " ".join(value.split())
                break
        if title:
            break
    source = ""
    for index in range(sheet.nrows):
        value = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if value.startswith("ที่มา"):
            source = " ".join(value.split())[:80]
            break
    print(path.name, sheet.ncols, sheet.nrows)
    print(" ", title[:140])
    if source:
        print(" ", source)
