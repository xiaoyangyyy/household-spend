# -*- coding: utf-8 -*-
import sys
from pathlib import Path

import openpyxl
import xlrd

sys.path.insert(0, r"D:\555\household-spend")
import _write_th

root = Path(r"D:\555\household-spend\_probe\th")
jobs = (
    ("x2", "Table 7_Bkk.xls"),
    ("x3", "Table 7_C.xls"),
    ("x4", "Table 7_N.xls"),
    ("x5", "Table 7_NE.xls"),
    ("x6", "Table 7_S.xls"),
    ("i1", "Table 7_S_64.xls"),
    ("i2", "Table 7_NE_64.xls"),
    ("i3", "Table 7_N_64.xls"),
    ("i4", "Table 7_C_64.xls"),
)
for folder, name in jobs:
    sheet = xlrd.open_workbook(next(path for path in (root / folder).rglob(name) if path.is_file())).sheet_by_index(0)
    geos = _write_th.occupation_geos(sheet, folder)
    print("==", folder, sheet.cell_value(0, 0)[:40] if isinstance(sheet.cell_value(0, 0), str) else "", flush=True)
    for col, geo in geos:
        print(col, geo.split(", ", 1)[1][:70], sheet.cell_value(next(index for index in range(sheet.nrows) if str(sheet.cell_value(index, 0) or sheet.cell_value(index, 1)).strip().startswith("ค่าใช้จ่ายทั้งสิ้น")), col), flush=True)
book = openpyxl.load_workbook(next(path for path in (root / "i5").rglob("Table 7_GB_64.xlsx") if path.is_file()), data_only=True)
view = _write_th.SheetView(book.active)
geos = _write_th.occupation_geos(view, "i5")
print("== i5", str(book.active.cell(1, 1).value or "")[:40], flush=True)
total = next(index for index in range(view.nrows) if str(view.cell_value(index, 0) or view.cell_value(index, 1)).strip().startswith("ค่าใช้จ่ายทั้งสิ้น"))
for col, geo in geos:
    print(col, geo.split(", ", 1)[1][:70], view.cell_value(total, col), flush=True)
book.close()
