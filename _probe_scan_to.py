# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

OUT = Path(r"D:\555\household-spend\_probe")
FILES = ("nc_bdf.pdf", "to_hies2021.pdf", "to_hies2016.pdf")


def pages(path):
    reader = PdfReader(str(path))
    print("FILE", path.name, "pages", len(reader.pages), flush=True)
    return reader


for name in FILES:
    reader = pages(OUT / name)
    # contents-like lines
    for index, page in enumerate(reader.pages[:8]):
        text = page.extract_text() or ""
        print("---", name, index, "chars", len(text), flush=True)
        print(text[:1800], flush=True)
        print("====", flush=True)
