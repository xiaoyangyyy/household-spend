# -*- coding: utf-8 -*-
from pathlib import Path

import xlrd

root = Path(r"D:\555\household-spend\_probe\th\rD")
files = {
    "T3.1": next(item for item in root.rglob("T3.1WK_47*.xls") if item.is_file()),
    "T3.2": next(item for item in root.rglob("T3.2WK_47*.xls") if item.is_file()),
    "T5": next(item for item in root.rglob("T5WK_47*.xls") if item.is_file()),
}
for name, path in files.items():
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    print("==", name, sheet.nrows)
    start = None
    for index in range(sheet.nrows):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        if label.startswith("ค่าใช้จ่ายเกี่ยวกับการอุปโภค"):
            start = index
            break
    print("start", start)
    if start is None:
        continue
    for index in range(start, min(start + 28, sheet.nrows)):
        label = str(sheet.cell_value(index, 0)).replace("\n", " ").strip()
        value = sheet.cell_value(index, 1)
        if label or isinstance(value, float):
            print(index, label[:52], value if isinstance(value, float) else "")
