# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")
for name in ("wf2006_synth.pdf", "wf2006_p56.pdf"):
    reader = PdfReader(str(folder / name))
    print("====", name, len(reader.pages), flush=True)
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        low = text.lower()
        if any(key in low for key in ("alimentation", "dépense", "depense", "coicop", "f.cfp", "franc")):
            print(f"p{index} {len(text)}", text[:280].replace("\n", " | "), flush=True)
