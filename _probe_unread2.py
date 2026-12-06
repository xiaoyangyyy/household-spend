# -*- coding: utf-8 -*-
from pypdf import PdfReader

files = {
    "dz": r"D:\555\household-spend\_probe\dz_consfinal.pdf",
    "to": r"D:\555\household-spend\_probe\to_hies2016.pdf",
    "mm": r"D:\555\household-spend\_probe\mm_mlcs2017_se1.pdf",
}
for key, path in files.items():
    reader = PdfReader(path)
    print("FILE", key, "pages", len(reader.pages), flush=True)
    limit = 8 if key != "to" else 12
    for index, page in enumerate(reader.pages[:limit]):
        text = page.extract_text() or ""
        print(f"--- {key} {index + 1} {len(text)}", flush=True)
        print(text[:900], flush=True)
