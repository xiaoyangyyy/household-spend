import openpyxl

wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\ch_detail.xlsx", read_only=True, data_only=True)
ws = wb[wb.sheetnames[0]]
for i, row in enumerate(ws.iter_rows(values_only=True)):
    text = " ".join(str(v) for v in row if isinstance(v, str))
    if any(k in text for k in ("Vertrauens", "Zuverläss", "b =", "b:", "Fussnote", "Fußnote", "[1]")):
        print(i, text[:240])
wb.close()
