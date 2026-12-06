# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

ROOT = Path(r"D:\555\household-spend\_probe")


def show(path, sheet_name=None):
    book = xlrd.open_workbook(ROOT / path)
    sheet = book.sheet_by_name(sheet_name) if sheet_name else book.sheet_by_index(0)
    print("FILE", path, sheet.name, sheet.nrows, sheet.ncols, flush=True)
    for r in range(6):
        for c in range(sheet.ncols):
            value = sheet.cell_value(r, c)
            if value != "":
                print(f"  {r},{c}", repr(value)[:160], flush=True)
    print("---", flush=True)


show("tt_exp.xls", "T6.1")
show("tt_5_1.xls")
