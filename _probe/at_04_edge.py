# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET
from pathlib import Path

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_04.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"tab_3_1", "tab_3_4", "tab_3_12", "tab_2_5"}:
        continue
    print("====", name)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        if shown in {1, 2, 6}:
            print(shown, [cell for cell in cells if cell.strip() or True][:14])
        shown += 1
        if shown > 7:
            break
text = Path(r"D:\555\household-spend\_probe\at_04.xml").read_text(encoding="utf-8")
for needle in ("Allgemein", "einkommen"):
    index = text.find(needle)
    print("----", needle)
    print(text[index:index + 180].replace("><", ">\n<"))
