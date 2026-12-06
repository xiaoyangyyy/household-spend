# -*- coding: utf-8 -*-
import shutil
import openpyxl

shutil.copyfile(r"D:\555\household-spend\_probe\kz_hbs.bin", r"D:\555\household-spend\_probe\kz_hbs.xlsx")
book = openpyxl.load_workbook(r"D:\555\household-spend\_probe\kz_hbs.xlsx", read_only=True, data_only=True)
print("sheets", book.sheetnames)
for name in book.sheetnames[:8]:
    sheet = book[name]
    print("---", name, sheet.max_row, sheet.max_column)
    shown = 0
    for row in sheet.iter_rows(max_row=18, values_only=True):
        cells = [f"{i}:{v}" for i, v in enumerate(row) if v not in (None, "")]
        if cells:
            print(shown, " | ".join(str(c)[:50] for c in cells[:8]))
            shown += 1
            if shown >= 12:
                break
book.close()
