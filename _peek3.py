import csv
import io
import json
import zipfile
from collections import Counter
from pathlib import Path

import openpyxl

wb = openpyxl.load_workbook(r"D:\555\household-spend\_probe\jp_vs10.xlsx", read_only=True, data_only=True)
ws = wb[wb.sheetnames[0]]
print("dims", ws.max_row, ws.max_column)
shown = 0
for i, row in enumerate(ws.iter_rows(values_only=True)):
    cells = [(j, v) for j, v in enumerate(row) if v not in (None, "")]
    if not cells:
        continue
    print(i, cells[:12])
    shown += 1
    if shown >= 15:
        break
wb.close()

z = zipfile.ZipFile(r"D:\555\household-spend\_probe\ca.zip")
cats = Counter()
geos = Counter()
years = Counter()
stats = Counter()
n = 0
with z.open("11100222.csv") as fh:
    text = io.TextIOWrapper(fh, encoding="utf-8-sig")
    for row in csv.DictReader(text):
        n += 1
        cats[row["Household expenditures, summary-level categories"]] += 1
        geos[row["GEO"]] += 1
        years[row["REF_DATE"]] += 1
        stats[row["Statistic"]] += 1
print("CA rows", n, "cats", len(cats), "geos", len(geos), "years", sorted(years), "stats", list(stats))
print("sample cats", list(cats)[:25])

data = json.loads(Path(r"D:\555\household-spend\_probe\hbs_str.json").read_text(encoding="utf-8"))
ids = data["id"]
sizes = data["size"]
indexes = []
for key in ids:
    cat = data["dimension"][key]["category"]
    index = cat["index"]
    labels = cat["label"]
    if isinstance(index, dict):
        pos = [None] * len(index)
        for code, i in index.items():
            pos[i] = (code, labels.get(code, code))
    else:
        pos = [(code, labels.get(code, code)) for code in index]
    indexes.append(pos)
want = ("A", "CP01", "PM", "FR", "2020")
coords = []
for dim_i, code in enumerate(want):
    pos = next(i for i, pair in enumerate(indexes[dim_i]) if pair[0] == code)
    coords.append(pos)
idx = 0
for c, s in zip(coords, sizes):
    idx = idx * s + c
print("FR CP01 2020 index", idx, "value", data["value"].get(str(idx)))
