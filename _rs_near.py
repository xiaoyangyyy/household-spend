import pymupdf
doc = pymupdf.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
page = doc[36]
words = page.get_text("words")
rows = {}
for x0, y0, x1, y1, w, *_ in words:
    if 240 < y0 < 340 or 380 < y0 < 460 or 700 < y0 < 760:
        rows.setdefault(round(y0), []).append((round(x0), w))
for y in sorted(rows):
    print(y, rows[y])
