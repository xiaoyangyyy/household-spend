# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")
for name in ("wf_vol4.pdf", "wf_vol1.pdf"):
    reader = PdfReader(str(folder / name))
    print("FILE", name, "pages", len(reader.pages), flush=True)
    for index in range(min(4, len(reader.pages))):
        text = reader.pages[index].extract_text() or ""
        print("---", index + 1, "chars", len(text), flush=True)
        print(text[:900], flush=True)
