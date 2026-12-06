# -*- coding: utf-8 -*-
import re
from pathlib import Path

from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bw_bmths.pdf")
print("pages", len(reader.pages), flush=True)
for index, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    low = text.lower()
    if "consum" in low or "expend" in low or "pula" in low:
        print("\n===== PAGE", index + 1, "=====")
        print(text[:1500])
html = Path(r"D:\555\household-spend\_probe\next_sn_enq.html").read_text(encoding="utf-8", errors="replace")
print("\n==== SENEGAL", flush=True)
n = 0
for href, text in re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
    t = re.sub(r"<[^>]+>", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    if re.search(r"ménage|menage|consommation|dépense|depense|budget|EHCVM|ESPS|pauvret", t + href, re.I):
        print(t[:150], "=>", href[:200])
        n += 1
        if n >= 20:
            break
print("shown", n)
