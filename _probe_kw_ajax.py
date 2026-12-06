# -*- coding: utf-8 -*-
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\kw_hies_2019.bin").read_text(encoding="utf-8", errors="replace")
index = text.find("contentType")
print(text[index - 800: index + 900], flush=True)
