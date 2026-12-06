# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rj")
for path in sorted(root.rglob("*.xls")):
    if not path.is_file():
        print("DIR", path.name, flush=True)
        continue
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_index(0)
    title = ""
    for index in range(min(3, sheet.nrows)):
        for col in range(min(3, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value.startswith("ตาราง") or value.startswith("TABLE"):
                title = value[:110]
                break
        if title:
            break
    source = ""
    for index in range(sheet.nrows - 1, max(-1, sheet.nrows - 8), -1):
        for col in range(min(2, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if "ที่มา" in value or "พ.ศ" in value:
                source = value[:80]
                break
        if source:
            break
    print(path.name, sheet.ncols, sheet.nrows, "|", title, "|", source, flush=True)
