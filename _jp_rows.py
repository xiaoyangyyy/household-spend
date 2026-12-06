import openpyxl

wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\jp_vs10.xlsx", read_only=True, data_only=True)
ws = wb[wb.sheetnames[0]]
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i < 18 or i > 28:
        continue
    cells = [(j, v) for j, v in enumerate(row) if v not in (None, "")]
    print(i, cells)
wb.close()
