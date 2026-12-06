# -*- coding: utf-8 -*-
from pypdf import PdfReader

reader = PdfReader(r"D:\555\household-spend\_probe\bf_agregat.pdf")
out = open(r"D:\555\household-spend\_probe\bf_xy.txt", "w", encoding="utf-8", newline="\n")
for index in (24, 25, 26, 27, 28, 29, 34):
    chunks = []

    def visitor(text, cm, tm, font_dict, font_size):
        if text and text.strip():
            chunks.append((round(tm[5], 1), round(tm[4], 1), text))

    reader.pages[index].extract_text(visitor_text=visitor)
    out.write(f"\n\n===== PAGE {index + 1} =====\n")
    rows = {}
    for y, x, text in chunks:
        rows.setdefault(y, []).append((x, text))
    for y in sorted(rows, reverse=True):
        parts = rows[y]
        parts.sort()
        line = " | ".join(f"{x}:{text.strip()}" for x, text in parts)
        out.write(f"{y:7.1f} {line}\n")
out.close()
print("wrote", flush=True)
