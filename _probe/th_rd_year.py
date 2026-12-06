# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rD")
for path in sorted(root.rglob("*.xls")):
    if not path.is_file():
        continue
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    for index in range(sheet.nrows):
        for col in range(min(3, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).replace("\n", " ")
            if "2547" in value or "พ.ศ" in value or "ที่มา" in value:
                print(path.name, index, value[:90])
                break
        else:
            continue
        break
    else:
        print("NO YEAR", path.name)
