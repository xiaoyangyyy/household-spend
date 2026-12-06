# -*- coding: utf-8 -*-
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(r"D:\555\household-spend\_probe")
FILES = ["vu_hies2010.pdf", "vu_income_exp.pdf", "vu_nsdp_summary.pdf"]


def lines(page):
    text = page.extract_text() or ""
    text = text.replace("\u202f", " ").replace("\u00a0", " ")
    out = []
    for raw in text.splitlines():
        line = " ".join(raw.split())
        if line:
            out.append(line)
    return out


for name in FILES:
    reader = PdfReader(ROOT / name)
    print("FILE", name, "pages", len(reader.pages), flush=True)
    head = lines(reader.pages[0])[:12]
    for line in head:
        print(" ", line[:160], flush=True)
    hits = 0
    for index, page in enumerate(reader.pages):
        for line in lines(page):
            low = line.lower()
            if "table" in low and any(word in low for word in ("expend", "consumption", "food", "coicop", "income")):
                print(f"  p{index}", line[:180], flush=True)
                hits += 1
                if hits > 40:
                    break
        if hits > 40:
            break
    print("---", flush=True)
