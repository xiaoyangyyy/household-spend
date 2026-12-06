# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19b.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if not name or not name.startswith("B"):
        continue
    lengths = {}
    label_at = {}
    samples = []
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_19(row)
        if len(cells) < 6:
            continue
        first_number = None
        for index, cell in enumerate(cells):
            value, _marked = mod.printed(cell)
            if value is not None:
                first_number = index
                break
        if first_number is None:
            continue
        lengths[len(cells)] = lengths.get(len(cells), 0) + 1
        label_at[first_number] = label_at.get(first_number, 0) + 1
        if len(samples) < 1 and cells[0].startswith("ERN"):
            samples.append(cells)
    print(name, "lengths", lengths, "first_number", label_at, "food", samples[0] if samples else None)
