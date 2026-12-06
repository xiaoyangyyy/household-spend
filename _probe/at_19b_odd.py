# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19b.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"B6_1a", "B7_1a", "B7_8a"}:
        continue
    print("====", name)
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_19(row)
        if len(cells) < 6:
            continue
        first = None
        for index, cell in enumerate(cells):
            if mod.printed(cell)[0] is not None:
                first = index
                break
        expected = 5 if name.startswith("B6") else 3
        if first != expected:
            print(first, cells)
            shown += 1
            if shown >= 8:
                break
