# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_edu.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    print("SHEET", name, flush=True)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.row_cells(row)
        if not cells:
            continue
        text = " | ".join(cells)
        if shown < 6 or cells[0] in {"00", "01"}:
            print(len(cells), text[:500], flush=True)
        shown += 1
        if shown > 12 and cells[0] not in {"00", "01"}:
            continue
        if cells[0] == "01":
            break
