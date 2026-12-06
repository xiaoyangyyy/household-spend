import openpyxl
sh = openpyxl.load_workbook(r"D:\555\household-spend\_probe\hr_hbs.xlsx", data_only=True)["Metodol obj-Notes on Methodolog"]
for r in range(9, 14):
    val = sh.cell(r, 1).value
    if val:
        print(str(val).replace("\n", " "))
        print("---")
