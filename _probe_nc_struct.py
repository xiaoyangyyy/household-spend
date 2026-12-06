# -*- coding: utf-8 -*-
import xlrd
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")


def markers(path):
    book = xlrd.open_workbook(path)
    print("FILE", path.name, flush=True)
    for sheet in book.sheets():
        print(" SHEET", sheet.name, sheet.nrows, sheet.ncols, flush=True)
        for row in range(sheet.nrows):
            values = [sheet.cell_value(row, col) for col in range(sheet.ncols)]
            text = " ".join(str(v) for v in values if v != "")
            low = text.lower()
            if any(key in low for key in ("unité", "unite", "dépense", "depense", "nombre", "coefficient", "nature", "ensemble", "total")):
                nonempty = [(col, values[col]) for col in range(sheet.ncols) if values[col] != ""]
                if len(nonempty) <= 4 or "nature" in low or "ensemble" in low or "unité" in low or "nombre" in low:
                    shown = " | ".join(f"{col}:{str(val)[:40]}" for col, val in nonempty[:8])
                    print(f"  {row} {shown}", flush=True)


markers(folder / "bdf2019-depenses-monetaires-detaillees.xls")
print("---- LIEUX HEAD ----", flush=True)
book = xlrd.open_workbook(folder / "bdf2019-depenses-monetaires.xls")
sheet = book.sheet_by_name("lieux d'achat")
for row in range(0, 12):
    bits = [f"{col}:{sheet.cell_value(row, col)}" for col in range(sheet.ncols) if sheet.cell_value(row, col) != ""]
    print(row, " || ".join(str(b)[:60] for b in bits), flush=True)
print("---- AUTO MARKERS ----", flush=True)
auto = xlrd.open_workbook(folder / "bdf2019-autoconsommation.xls")
sheet = auto.sheet_by_name("Age personne de référence")
for row in range(sheet.nrows):
    text = " ".join(str(sheet.cell_value(row, 0)) for _ in [0])
    label = str(sheet.cell_value(row, 0))
    if label and (not str(sheet.cell_value(row, 1)).replace(".", "", 1).isdigit()):
        print(row, label[:80], "| c1", sheet.cell_value(row, 1), flush=True)
