# -*- coding: utf-8 -*-
from pathlib import Path
text = Path(r"D:\555\household-spend\_probe\wf_vol4_text.txt").read_text(encoding="utf-8")
for needle in ("35 499 700", "64 600", "511 9 0 0", "111 50 0", "8 463 000", "1 1 841"):
    index = text.find(needle)
    line = text[text.rfind("\n", 0, index) + 1: text.find("\n", index)]
    print(repr(line[:220]))
    print("---")
