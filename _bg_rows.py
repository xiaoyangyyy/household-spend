import openpyxl
sh = openpyxl.load_workbook(r"D:\555\household-spend\_probe\bg_hh.xlsx", data_only=True)["Sheet1"]
print("cols", sh.max_column)
print("header", [sh.cell(3, c).value for c in range(1, sh.max_column + 1)])
for r in range(1, sh.max_row + 1):
    a = sh.cell(r, 1).value
    b = sh.cell(r, 2).value
    if a or (isinstance(b, str)):
        print(r, repr(a)[:70] if a else "", "|", repr(b)[:50] if isinstance(b, str) else b)
