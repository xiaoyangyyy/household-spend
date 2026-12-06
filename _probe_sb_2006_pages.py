# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\sb_hies2006.pdf")
needles = ("Table 0.2:", "Table 0.4:", "Table 0.5:", "Table 3.1:", "Table 3.2:", "Table 3.3:")
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    hits = [name for name in needles if name in text and "Table 0.2:" in text or name in text and name != "Table 0.2:"]
    if not any(name in text for name in needles):
        continue
    if "LIST OF TABLES" in text or "List of Tables" in text:
        continue
    print("PAGE", index + 1, flush=True)
    print(text[:2400], flush=True)
    print("====", flush=True)
