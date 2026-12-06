import openpyxl
sh = openpyxl.load_workbook(r"D:\555\household-spend\_probe\hr_hbs.xlsx", data_only=True)["Metodol obj-Notes on Methodolog"]
for r in range(1, min(sh.max_row, 80) + 1):
    val = sh.cell(r, 1).value
    if val and any(token in str(val).lower() for token in ("eur", "kun", "7,5", "tečaj", "tecaj")):
        print(r, str(val).replace("\n", " ")[:240])
