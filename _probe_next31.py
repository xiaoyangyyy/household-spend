# -*- coding: utf-8 -*-
from pypdf import PdfReader
from pathlib import Path

root = Path(r"D:\555\household-spend\_probe")
for name in ("mm_mlcs2017_se1.pdf", "mm_mlcs2017_ki.pdf", "gd_lc_2021.pdf", "fm_poverty2013.pdf"):
    reader = PdfReader(str(root / name))
    print(f"\n==== {name} pages {len(reader.pages)} ====", flush=True)
    for index, page in enumerate(reader.pages[:8]):
        text = page.extract_text() or ""
        if "Table" in text or "CONTENTS" in text.upper() or index < 2:
            print(f"--- p {index + 1} ---")
            print(text[:900])
