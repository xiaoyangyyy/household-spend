# -*- coding: utf-8 -*-
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\wf_vol4_text.txt").read_text(encoding="utf-8")
for needle in ("2_5 Par", "4_5 Par", "7_3 Par", "7_5 Par"):
    index = text.find(needle)
    print("FOUND", needle, index)
    if index < 0:
        continue
    chunk = text[index:index + 500]
    print(chunk.splitlines()[0])
    print(chunk.splitlines()[1][:120] if len(chunk.splitlines()) > 1 else "")
    print([hex(ord(ch)) for ch in chunk.splitlines()[2][:12]] if len(chunk.splitlines()) > 2 else "")
