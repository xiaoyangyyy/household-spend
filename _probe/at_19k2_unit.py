# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19k2.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "Tabelle_4":
        continue
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        print(shown, cells[:4])
        shown += 1
        if shown >= 16:
            break
text = Path(r"D:\555\household-spend\_probe\at_19k2.xml").read_text(encoding="utf-8")
index = text.find("Einpersonen-")
print("---")
print(text[index:index + 160].replace("><", ">\n<"))
