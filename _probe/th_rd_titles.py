# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rD")
for path in sorted(root.rglob("*.xls")):
    if not path.is_file():
        continue
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    title = ""
    for index in range(min(3, sheet.nrows)):
        for col in range(min(2, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ").strip()
            if value.startswith("ตาราง"):
                title = value[:100]
                break
        if title:
            break
    source = ""
    for index in range(sheet.nrows - 1, max(-1, sheet.nrows - 6), -1):
        value = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if "ที่มา" in value or "พ.ศ" in value:
            source = value[:70]
            break
    print(path.name, "|", title, "|", source, flush=True)
