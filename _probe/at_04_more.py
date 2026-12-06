# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_04.xml").getroot()
wanted = {"tab_2_2", "tab_2_5", "tab_2_11", "tab_3_1", "tab_3_4", "tab_3_12"}
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in wanted:
        continue
    print("====", name)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        print(shown, cells[:8])
        shown += 1
        if shown >= 10:
            break
print("==== state width")
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "tab_1_17":
        continue
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if not any(cell.strip() for cell in cells):
            continue
        if shown == 1:
            print(cells)
        if shown == 6:
            print(cells)
        shown += 1
        if shown > 6:
            break
print("==== national rows")
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "tab_1_1":
        continue
    n = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        if cells and cells[0].strip() and not cells[0].startswith(("Monatliche", "Ausgewählte", "Q:")):
            n += 1
            if n <= 3 or "Anzahl" in cells[0] or "Haushalts" in cells[0]:
                print(cells[:5])
    print("data-ish", n)
