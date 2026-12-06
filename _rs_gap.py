import fitz
doc = fitz.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
page = doc[35]
words = page.get_text("words")
rows = {}
for x0, y0, x1, y1, w, *_ in words:
    if 170 < y0 < 250:
        rows.setdefault(round(y0), []).append((round(x0), w))
for y in sorted(rows):
    print(y, rows[y])
print("--- page 35 tail")
page = doc[34]
rows = {}
for x0, y0, x1, y1, w, *_ in words:
    pass
words = page.get_text("words")
rows = {}
for x0, y0, x1, y1, w, *_ in words:
    if y0 > 640:
        rows.setdefault(round(y0), []).append((round(x0), w))
for y in sorted(rows):
    print(y, rows[y])
