# -*- coding: utf-8 -*-
from pathlib import Path

raw = Path(r"D:\555\household-spend\_probe\next_kg_exp.html").read_bytes()
print(raw[:20])
print(len(raw))
