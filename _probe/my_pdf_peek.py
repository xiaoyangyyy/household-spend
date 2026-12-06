# -*- coding: utf-8 -*-
from pathlib import Path

from pypdf import PdfReader

path = Path(r"D:\555\household-spend\_probe\my_hes_file.bin")
reader = PdfReader(str(path))
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages[:6]):
    text = page.extract_text() or ""
    print("---", index + 1, flush=True)
    print(text[:800], flush=True)
