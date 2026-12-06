# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
root = ET.parse(r"D:\555\household-spend\_probe\at_14k2.xml").getroot()
for table in root.findall(".//table:table", NS):
    if table.get(T + "name") != "Tabelle_2":
        continue
    for row in table.findall("table:table-row", NS):
        if "Alkoholfreie Getränke" not in "".join(row.itertext()):
            continue
        if "Ernährung, Alkoholfreie" in "".join(row.itertext()):
            continue
        print("ROW")
        for cell in row.findall("table:table-cell", NS):
            office = cell.get("{urn:oasis:names:tc:opendocument:xmlns:office:1.0}value")
            text = "".join(cell.itertext())
            print(repr(text), "office", office)
        break
