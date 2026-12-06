import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", data_only=True, read_only=True)
print(wb.sheetnames)
