# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_14k1.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    name = table.get(mod.T + "name")
    if name not in {"Tabelle_2", "Tabelle_3", "Tabelle_11"}:
        continue
    print("====", name)
    headers = []
    for row in table.findall("table:table-row", mod.NS):
        cells = mod.cells_office(row)
        label = cells[0].strip() if cells else ""
        if label.startswith("Anzahl"):
            break
        if label.startswith("Tabelle"):
            continue
        for col, cell in enumerate(cells):
            text = cell.strip()
            if not text or text.startswith("Ausgewählte"):
                continue
            while len(headers) <= col:
                headers.append([])
            if text not in headers[col]:
                headers[col].append(text)
    for col, parts in enumerate(headers):
        if parts:
            print(col, " | ".join(parts))
