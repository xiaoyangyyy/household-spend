import openpyxl

wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\ch_detail.xlsx", read_only=True, data_only=True)
for name in wb.sheetnames:
    ws = wb[name]
    print("==", name, ws.max_row, ws.max_column)
    shown = 0
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        cells = [(j, v) for j, v in enumerate(row) if v not in (None, "")]
        if not cells:
            continue
        print(i, cells[:16])
        shown += 1
        if shown >= 12:
            break
wb.close()
