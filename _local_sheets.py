import openpyxl
wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\uk_fs.xlsx", read_only=True, data_only=True)
print("uk", wb.sheetnames)
wb.close()
import openpyxl as ox
wb = ox.load_workbook(r"D:\555\household-spend\_probe\ch_detail.xlsx", read_only=True, data_only=True)
print("ch", wb.sheetnames)
wb.close()
