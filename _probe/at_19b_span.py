# -*- coding: utf-8 -*-
import importlib.util
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location("write_at", r"D:\555\household-spend\_write_at.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
root = ET.parse(r"D:\555\household-spend\_probe\at_19b.xml").getroot()
for table in root.findall(".//table:table", mod.NS):
    if table.get(mod.T + "name") != "B6_1a":
        continue
    wanted = 0
    for row in table.findall("table:table-row", mod.NS):
        texts = []
        for cell in row.findall("table:table-cell", mod.NS):
            text = " ".join(paragraph.text or "" for paragraph in cell.findall("text:p", mod.NS))[:40]
            span = cell.get(mod.T + "number-columns-spanned") or "1"
            texts.append(f"{span}:{text}")
        blob = " | ".join(texts)
        if "Sonstige konservierte oder verarbeitete Fleisch" in blob or "VERBRAUCHSAUSGABEN INSGESAMT" in blob or "Ausgewählte Ausgabengruppen" in blob:
            print(blob)
            print("---")
            wanted += 1
        if wanted >= 3:
            break
