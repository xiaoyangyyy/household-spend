import pymupdf
doc = pymupdf.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
page = doc[16]
words = page.get_text("words")
rows = {}
for w in words:
    if 500 < w[1] < 620:
        rows.setdefault(round(w[1]), []).append((round(w[0]), w[4]))
for y in sorted(rows):
    print(y, rows[y])
