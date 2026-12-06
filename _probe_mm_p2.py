# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\mm_hies2012.pdf")
Path(r"D:\555\household-spend\_probe\mm_p2.txt").write_text(
    reader.pages[1].extract_text() or "",
    encoding="utf-8",
)
print("ok", flush=True)
