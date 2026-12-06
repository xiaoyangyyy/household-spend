# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

root = Path(r"D:\555\household-spend\_probe")
reader = PdfReader(str(root / "to_hies2016.pdf"))
parts = []
for index in (86, 87, 100, 101, 102):
    text = reader.pages[index].extract_text() or ""
    parts.append(f"\n===== TO PDF {index + 1} =====\n{text[:2500]}")
mm = PdfReader(str(root / "mm_hies2012.pdf"))
print("mm pages", len(mm.pages), flush=True)
for index, page in enumerate(mm.pages[:12]):
    text = page.extract_text() or ""
    if "Table" in text or "CONTENTS" in text.upper() or index < 4:
        parts.append(f"\n===== MM PDF {index + 1} =====\n{text[:1600]}")
Path(r"D:\555\household-spend\_probe\next30.txt").write_text("".join(parts), encoding="utf-8")
print("chars", sum(len(p) for p in parts), flush=True)
