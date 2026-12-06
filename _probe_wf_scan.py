# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

folder = Path(r"D:\555\household-spend\_probe")
for name in ("wf_vol4.pdf", "wf_vol1.pdf"):
    reader = PdfReader(str(folder / name))
    print("====", name, len(reader.pages), flush=True)
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        print(f"p{index} {len(text)}", flush=True)
        if len(text) > 400:
            print(text[:500].replace("\n", " | "), flush=True)
