# -*- coding: utf-8 -*-
import xml.etree.ElementTree as ET
from collections import Counter

NS = {
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "style": "urn:oasis:names:tc:opendocument:xmlns:style:1.0",
    "fo": "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0",
}
root = ET.parse(r"D:\555\household-spend\_probe\at_19a.xml").getroot()
for style in root.findall(".//style:style", NS):
    name = style.get("{urn:oasis:names:tc:opendocument:xmlns:style:1.0}name")
    if name and name.startswith("T"):
        props = style.find("style:text-properties", NS)
        attrs = {} if props is None else {key.split("}")[-1]: value for key, value in props.attrib.items()}
        print(name, attrs)
print("--- spans ---")
counts = Counter()
for span in root.findall(".//text:span", NS):
    counts[(span.get("{urn:oasis:names:tc:opendocument:xmlns:text:1.0}style-name"), "".join(span.itertext())[:40])] += 1
for key, count in counts.most_common(30):
    print(count, key)
