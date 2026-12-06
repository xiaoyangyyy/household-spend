# -*- coding: utf-8 -*-
from pathlib import Path
import re
import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rD")
for name in ("T3.1WK_47*.xls", "T3.2WK_47*.xls", "T5WK_47*.xls"):
    path = next(item for item in root.rglob(name) if item.is_file())
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("==", path.name)
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if re.match(r"^\d+/", label):
            print(index, label[:120])
    # occupation col 2 bought food if present, row of อาหาร under ซื้อ
    print("col2", sheet.cell_value(110 if "T3.1" in path.name else 113, 2))
