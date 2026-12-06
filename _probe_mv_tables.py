# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(Path(r"D:\555\household-spend\_probe\mv_hies2016_exp.pdf"))
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    for raw in text.splitlines():
        line = " ".join(raw.split())
        low = line.lower()
        if "table" in low or "mvr" in low or "rufiyaa" in low:
            print(f"p{index}", line[:200], flush=True)
