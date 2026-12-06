# -*- coding: utf-8 -*-
import re
from pathlib import Path

text = Path(r"D:\555\household-spend\_probe\next_gov.html").read_text(encoding="utf-8", errors="replace")
print("len", len(text), flush=True)
for token in ("hies", "expenditure", "Household", "COICOP", "consumption"):
    print(token, text.lower().count(token.lower()), flush=True)
found = set(re.findall(r"hies[_a-z0-9-]*", text, flags=re.I))
print("ids", sorted(found), flush=True)
for match in re.finditer(r".{80}[Ee]xpenditure.{80}", text):
    snippet = " ".join(match.group(0).split())
    print(snippet[:200], flush=True)
    if match.start() > 200000:
        break
