# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

OUT = Path(r"D:\555\household-spend\_probe")


def dump(name, start, end):
    reader = PdfReader(str(OUT / name))
    print("FILE", name, len(reader.pages), flush=True)
    chunks = []
    for index in range(start, min(end, len(reader.pages))):
        text = reader.pages[index].extract_text() or ""
        chunks.append(f"\n===== {name} {index} =====\n{text}")
    path = OUT / f"{name}.toc.txt"
    path.write_text("".join(chunks), encoding="utf-8")
    print("WROTE", path, path.stat().st_size, flush=True)


dump("to_hies2021.pdf", 0, 16)
dump("to_hies2016.pdf", 3, 12)
