# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\ml_emop2025.pdf")
out = open(r"D:\555\household-spend\_probe\ml_xy.txt", "w", encoding="utf-8", newline="\n")
for index in (30, 31, 100, 101, 102):
    chunks = []

    def visitor(text, cm, tm, font_dict, font_size):
        if text and text.strip() and tm[5] > 40:
            chunks.append((round(tm[5], 1), round(tm[4], 1), text.strip()))

    reader.pages[index].extract_text(visitor_text=visitor)
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    rows = {}
    for y, x, text in chunks:
        rows.setdefault(y, []).append((x, text))
    for y in sorted(rows, reverse=True):
        parts = sorted(rows[y])
        if any(ch.isdigit() for _, text in parts for ch in text):
            line = " | ".join(f"{x}:{text}" for x, text in parts)
            out.write(f"{y:7.1f} {line}\n")
out.close()
print("wrote", flush=True)
