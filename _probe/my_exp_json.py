# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\next_gov.html").read_text(encoding="utf-8", errors="replace")
start = text.find('"Expenditure":[')
print("start", start, flush=True)
chunk = text[start:start + 20000]
# cut at the next top-level key after the array
end = chunk.find('],"')
print(chunk[:8000], flush=True)
