# -*- coding: utf-8 -*-
import xlrd

sheet = xlrd.open_workbook(r"D:\555\household-spend\_probe\kg_exp.xls").sheet_by_index(0)
book = xlrd.open_workbook(r"D:\555\household-spend\_probe\kg_exp.xls", formatting_info=True)
sheet = book.sheet_by_index(0)
print("years", flush=True)
for col in range(3, sheet.ncols):
    cell = sheet.cell(4, col)
    fmt = book.format_map[book.xf_list[cell.xf_index].format_key].format_str if cell.xf_index is not None else ""
    print(col, cell.value, fmt, flush=True)
print("sample formats", flush=True)
for row, col in ((6, 3), (6, 6), (8, 3), (15, 5), (15, 7)):
    cell = sheet.cell(row, col)
    fmt = book.format_map[book.xf_list[cell.xf_index].format_key].format_str
    print(row, col, cell.value, fmt, flush=True)
print("below", flush=True)
for index in range(sheet.nrows):
    text = " ".join(str(sheet.cell_value(index, col)).strip() for col in range(3) if str(sheet.cell_value(index, col)).strip())
    if index >= 20 or text:
        print(index, text[:160], flush=True)
