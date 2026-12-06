# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe\az")
names = [
    "039_40en.xls",
    "041_42en.xls",
    "043_44en.xls",
    "045_46en.xls",
    "047_50en.xls",
    "051_52en.xls",
    "053_54en.xls",
]
for name in names:
    book = xlrd.open_workbook(folder / name)
    for sheet in book.sheets():
        odd = []
        for row in range(sheet.nrows):
            for col in range(sheet.ncols):
                value = sheet.cell_value(row, col)
                if value == "" or isinstance(value, float):
                    continue
                text = str(value).strip()
                if text.startswith("Table") or text in {"including", "including:"}:
                    continue
                if "manat" in text or "percent" in text or text.endswith(":"):
                    continue
                odd.append((row, col, text[:70]))
        print(name, sheet.name, "labels", len(odd), flush=True)
        for item in odd[:4]:
            print(" ", item)
        for item in odd[-2:]:
            print(" ", item)
