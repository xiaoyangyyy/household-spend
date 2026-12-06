import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", data_only=True, read_only=False)
sh = wb["4.1"]
print("R18", [sh.cell(18, c).value for c in range(1, 10)])
print("food last", [sh.cell(21, c).value for c in range(25, 32)])
print("total last", [sh.cell(52, c).value for c in range(25, 32)])
print("person", [sh.cell(56, c).value for c in range(5, 32)])
sh = wb["A2"]
print("A2 heads", [(c, sh.cell(6, c).value) for c in range(1, 20) if sh.cell(6, c).value])
print("A2 food", [sh.cell(15, c).value for c in range(1, 16)])
for r in range(60, 81):
    v = sh.cell(r, 1).value
    if v:
        print("A2", r, v)
sh = wb["A3"]
print("A3 heads", [(c, sh.cell(6, c).value) for c in range(1, 20) if sh.cell(6, c).value])
for r in range(30, 50):
    v = sh.cell(r, 1).value
    if v:
        print("A3", r, str(v)[:160])
