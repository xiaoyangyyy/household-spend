# -*- coding: utf-8 -*-
import shutil
from pathlib import Path

import xlrd

src = Path(r"D:\555\household-spend\_probe\next_kg_exp.html")
dest = Path(r"D:\555\household-spend\_probe\kg_exp.xls")
shutil.copyfile(src, dest)
book = xlrd.open_workbook(dest)
print("sheets", book.sheet_names(), flush=True)
for name in book.sheet_names():
    sheet = book.sheet_by_name(name)
    print("==", name, sheet.nrows, sheet.ncols, flush=True)
    for index in range(min(25, sheet.nrows)):
        cells = []
        for col in range(min(8, sheet.ncols)):
            value = str(sheet.cell_value(index, col)).strip()
            if value:
                cells.append(f"{col}:{value[:36]}")
        if cells:
            print(index, " | ".join(cells)[:240], flush=True)
