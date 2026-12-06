# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\555\household-spend\_probe\kw_hies_2019.bin").read_text(encoding="utf-8", errors="replace")
print("pdf strings", flush=True)
for match in sorted(set(re.findall(r"[^\"'\s>]{0,60}\.pdf", html, flags=re.I))):
    print(match, flush=True)
print("xls strings", flush=True)
for match in sorted(set(re.findall(r"[^\"'\s>]{0,60}\.xls[x]?", html, flags=re.I))):
    print(match, flush=True)
index = html.lower().find("error")
print("error context", html[max(0, index - 120): index + 180].replace("\n", " "), flush=True)
