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
    shown = 0
    for row in table.findall("table:table-row", mod.NS):
        if not "".join(row.itertext()).strip():
            continue
        parts = []
        for cell in row.findall("table:table-cell", mod.NS):
            text = "".join(cell.itertext()).strip().replace("\xa0", " ")[:36]
            repeat = cell.get(mod.T + "number-columns-repeated") or "1"
            span = cell.get(mod.T + "number-columns-spanned") or "1"
            if int(repeat) > 30:
                break
            parts.append(f"r{repeat}/s{span}:{text}")
        print(shown, " | ".join(parts)[:240])
        shown += 1
        if shown >= 12:
            break
