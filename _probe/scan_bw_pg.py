# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

OUT = Path(r"D:\555\household-spend\_probe")
for name, indexes in (("pg_hies2009.pdf", range(0, 8)), ("bw_hies2002.pdf", range(0, 12))):
    reader = PdfReader(str(OUT / name))
    print("FILE", name, flush=True)
    for index in indexes:
        text = reader.pages[index].extract_text() or ""
        print("---", index, "---", flush=True)
        print(text[:1800], flush=True)
