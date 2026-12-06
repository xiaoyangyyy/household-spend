# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

reader = PdfReader(r"D:\555\household-spend\_probe\wf2006_p56.pdf")
print("p56 pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages, start=1):
    text = page.extract_text() or ""
    print(f"p{index} {len(text)}", flush=True)

print("==== SYNTH TABLES ====", flush=True)
synth = PdfReader(r"D:\555\household-spend\_probe\wf2006_synth.pdf")
out = []
for index, page in enumerate(synth.pages, start=1):
    text = page.extract_text() or ""
    if "Tableau" in text:
        out.append(f"\n===== PAGE {index} =====\n{text}")
Path(r"D:\555\household-spend\_probe\wf2006_synth_tables.txt").write_text("".join(out), encoding="utf-8")
print("wrote", sum(len(x) for x in out), flush=True)
