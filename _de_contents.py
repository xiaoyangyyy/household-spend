import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\de_lwr.xlsx", data_only=True)
sh = wb["Inhaltsübersicht"]
for r in range(1, sh.max_row + 1):
    vals = [sh.cell(r, c).value for c in range(1, 4)]
    if any(vals):
        print(r, [str(v).replace("\n", " ")[:90] if v else "" for v in vals])
print("--- 01 tail header ---")
sh = wb["63111-01"]
print("cols", sh.max_column, "rows", sh.max_row)
print([sh.cell(3, c).value for c in range(1, sh.max_column + 1)])
print("unit row2", sh.cell(2, 1).value)
print("last rows")
for r in range(sh.max_row - 6, sh.max_row + 1):
    print(r, sh.cell(r, 1).value, sh.cell(r, 2).value)
