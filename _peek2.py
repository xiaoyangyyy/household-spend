import json
import zipfile
from pathlib import Path

import openpyxl

exp = json.loads(Path(r"D:\555\household-spend\_probe\hbs_eur_fr.json").read_text(encoding="utf-8"))
print("EUR", exp.get("label"), exp.get("error"))
if "dimension" in exp:
    print("id", exp.get("id"), "size", exp.get("size"), "n", len(exp.get("value") or {}))
    for key in exp["id"]:
        labels = exp["dimension"][key]["category"].get("label") or {}
        print(key, list(labels.items())[:4], "n", len(labels))

full = json.loads(Path(r"D:\555\household-spend\_probe\hbs_exp.json").read_text(encoding="utf-8"))
print("PPS", full.get("label"), "size", full.get("size"), "n", len(full.get("value") or {}))
geo = full["dimension"]["geo"]["category"]["label"]
print("geos", len(geo))
unit = full["dimension"]["unit"]["category"]["label"]
print("unit", unit)

z = zipfile.ZipFile(r"D:\555\household-spend\_probe\ca.zip")
print("CA", z.namelist())
with z.open("11100222.csv") as fh:
    for i, line in enumerate(fh):
        print(line.decode("utf-8-sig", errors="replace")[:240])
        if i >= 4:
            break

wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\jp_vs10.xlsx", read_only=True, data_only=True)
print("JP sheets", wb.sheetnames)
ws = wb[wb.sheetnames[0]]
for i, row in enumerate(ws.iter_rows(max_row=12, values_only=True)):
    print(i, row[:8])
wb.close()
