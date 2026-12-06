# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader
from pathlib import Path

OUT = Path(r"D:\555\household-spend\_probe")
NEEDLE = re.compile(r"expend|consump", re.I)
for name in ("pg_hies2009.pdf", "bw_hies2002.pdf"):
    reader = PdfReader(str(OUT / name))
    print("FILE", name, len(reader.pages), flush=True)
    for index, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        for raw in text.splitlines():
            line = " ".join(raw.split())
            if NEEDLE.search(line) and len(line) < 180:
                print(index, line, flush=True)
