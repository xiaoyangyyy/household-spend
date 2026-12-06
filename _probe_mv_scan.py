# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(Path(r"D:\555\household-spend\_probe\mv_hies2016_exp.pdf"))
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages[:8]):
    text = page.extract_text() or ""
    print("---", index, flush=True)
    for raw in text.splitlines():
        line = " ".join(raw.split())
        if line:
            print(line[:180], flush=True)
