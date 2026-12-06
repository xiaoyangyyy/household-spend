# -*- coding: utf-8 -*-
from pathlib import Path
import re
import xlrd

path = next(item for item in Path(r"D:\555\household-spend\_probe\th\rJ").rglob("ตาราง 6.xls") if item.is_file() and item.name == "ตาราง 6.xls")
sheet = xlrd.open_workbook(path).sheet_by_index(0)
for index in range(sheet.nrows):
    raw = ""
    for col in range(3):
        value = sheet.cell_value(index, col)
        if isinstance(value, str) and value.strip():
            raw = value.strip()
            break
    if not raw:
        continue
    number = sheet.cell_value(index, 4)
    if re.match(r"^\d+/", raw) or raw.startswith(("ที่มา", "หมายเหตุ", "ค่าใช้จ่ายเกี่ยวกับการอุปโภค")):
        print("MARK", index, raw[:100])
    elif index < 40 or not isinstance(number, float):
        if index < 36:
            print(index, repr(raw[:60]), number if isinstance(number, float) else "")
