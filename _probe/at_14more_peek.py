# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14more.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"B_01_1", "Tab_1", "Tab_3"}:
        continue
    print("====", name)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_expanded(row)
        if not any(cell.strip() for cell in cells):
            continue
        text = " | ".join(cells[:12])
        if shown < 8 or "ERN" in text or "Ernährung" in text or "Anzahl" in text:
            print(shown, cells[:12])
            shown += 1
        else:
            shown += 1
        if shown >= 12:
            break
