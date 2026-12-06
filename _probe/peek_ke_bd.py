# -*- coding: utf-8 -*-
from openpyxl import load_workbook
from pypdf import PdfReader

book = load_workbook(r"D:\555\household-spend\_probe\ke_exp.xlsx", read_only=True, data_only=True)
print("KE sheets", book.sheetnames, flush=True)
for name in book.sheetnames:
    sheet = book[name]
    print("---", name, flush=True)
    rows = 0
    for row in sheet.iter_rows(max_row=8, values_only=True):
        cells = ["" if value is None else str(value).replace("\n", " ")[:80] for value in row[:8]]
        if any(cells):
            print(" | ".join(cells))
        rows += 1
    print("preview rows", rows)

reader = PdfReader(r"D:\555\household-spend\_probe\bd_hies2022_tables.pdf")
print("BD pages", len(reader.pages), flush=True)
for i in range(min(6, len(reader.pages))):
    text = reader.pages[i].extract_text() or ""
    print("--- bd", i + 1, flush=True)
    print(text[:1800])
