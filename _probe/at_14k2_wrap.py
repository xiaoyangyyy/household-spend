# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0"}
root = ET.parse(r"D:\555\household-spend\_probe\at_14k2.xml").getroot()
for table in root.findall(".//table:table", NS):
    if table.get(T + "name") != "Tabelle_4":
        continue
    for row in table.findall("table:table-row", NS):
        if "erwach" not in "".join(row.itertext()):
            continue
        xml = ET.tostring(row, encoding="unicode")
        at = xml.find("erwach")
        print(xml[at - 40:at + 180])
        break
