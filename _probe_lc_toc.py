# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

OUT = Path(r"D:\555\household-spend\_probe")


def scan(name, limit):
    reader = PdfReader(str(OUT / name))
    print("FILE", name, len(reader.pages), flush=True)
    chunks = []
    for index, page in enumerate(reader.pages[:limit]):
        text = page.extract_text() or ""
        if "Table" in text or "Contents" in text or index < 3:
            chunks.append(f"\n===== {index} =====\n{text}")
    path = OUT / f"{name}.toc.txt"
    path.write_text("".join(chunks), encoding="utf-8")
    print("WROTE", path.name, path.stat().st_size, flush=True)


scan("lc_slc2016_sum.pdf", 12)
scan("lc_slc2016.pdf", 18)
