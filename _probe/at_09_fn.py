# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET

T = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
NS = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0"}
root = ET.parse(r"D:\555\household-spend\_probe\at_09.xml").getroot()
for table in root.findall(".//table:table", NS):
    if table.get(T + "name") != "Tabelle_11":
        continue
    xml = ET.tostring(table, encoding="unicode")
    at = xml.find("quivalenzeinkommen")
    print(xml[at:at + 500])
    break
