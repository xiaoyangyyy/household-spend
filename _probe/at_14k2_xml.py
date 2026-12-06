# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0"}
root = ET.parse(r"D:\555\household-spend\_probe\at_14k2.xml").getroot()
for table in root.findall(".//table:table", NS):
    if table.get(T + "name") != "Tabelle_2":
        continue
    for row in table.findall("table:table-row", NS):
        blob = "".join(row.itertext())
        if blob.startswith("Alkoholfreie Getränke") and "Ernährung" not in blob[:20]:
            xml = ET.tostring(row, encoding="unicode")
            start = xml.find("1,2")
            print(xml[start:start + 900])
            break
