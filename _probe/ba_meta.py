# -*- coding: utf-8 -*-
import xlrd

book = xlrd.open_workbook(r"D:\555\household-spend\_probe\ba_cis02.xls", formatting_info=True)
sheet = book.sheet_by_name("HBS_BIH_TB2")
print("ncols", sheet.ncols)
for col in range(sheet.ncols):
    print(col, repr(sheet.cell_value(0, col)), sheet.cell_xf_index(1, col))
print("--- rest ---")
for row in range(25, sheet.nrows):
    print(row, [sheet.cell_value(row, col) for col in (4, 8, 9, 10, 11, 12)])
xf = book.xf_list[sheet.cell_xf_index(1, 8)]
fmt = book.format_map[xf.format_key]
print("format", fmt.format_str, "raw", sheet.cell_value(1, 8))
meta = book.sheet_by_name("MetaBS")
for row in range(meta.nrows):
    print(row, str(meta.cell_value(row, 0))[:240])
