import fitz
doc = fitz.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
page = doc[34]
words = page.get_text("words")
rows = {}
for x0, y0, x1, y1, w, *_ in words:
    rows.setdefault(round(y0), []).append((round(x0), w))
for y in sorted(rows):
    items = rows[y]
    if any(any(ch.isdigit() for ch in w) for _, w in items):
        print(y, items)
