import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", data_only=True, read_only=True)
sh = wb["4.1"]
rows = list(sh.iter_rows(values_only=True))
print("TITLE", rows[1][0])
print("PERIOD", rows[2][0])
print("UNIT", rows[17][0], "|", rows[17][7] if len(rows[17]) > 7 else "")
for i, row in enumerate(rows, start=1):
    left = [v for v in row[:4] if v not in (None, "")]
    if left:
        print(i, left[0] if len(left) == 1 else left)
print("--- notes full ---")
for i, row in enumerate(rows[59:], start=60):
    text = row[0]
    if text:
        print(i, text)
print("--- A2 titles ---")
sh = wb["A2"]
rows = list(sh.iter_rows(max_row=3, values_only=True))
for row in rows:
    print(row[0])
print("--- A3 titles ---")
sh = wb["A3"]
rows = list(sh.iter_rows(max_row=3, values_only=True))
for row in rows:
    print(row[0])
