import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\hr_hbs.xlsx", data_only=True)
sh = wb["1.1."]
print("1.1 cols", sh.max_column)
print([sh.cell(8, c).value for c in range(1, sh.max_column + 1)])
print("euro food 1998", sh.cell(10, 4).value, "kuna food", sh.cell(24, 4).value)
print("last euro total", [(sh.cell(8, c).value, sh.cell(9, c).value) for c in range(4, sh.max_column + 1) if sh.cell(9, c).value not in (None, "")])
sh = wb["Kratice-Abbreviations"]
for r in range(1, sh.max_row + 1):
    a, b = sh.cell(r, 1).value, sh.cell(r, 2).value
    if a and str(a).strip() in {"..", "...", "-", "z", "n", "0", "–"}:
        print("sym", a, b)
print("--- 1.2 ---")
sh = wb["1.2."]
for r in range(6, 40):
    vals = [sh.cell(r, c).value for c in range(1, 5)]
    if any(vals):
        print(r, vals)
print("1.2 years", [sh.cell(8, c).value for c in range(1, min(12, sh.max_column + 1))])
