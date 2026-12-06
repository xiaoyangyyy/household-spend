import fitz
doc = fitz.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
page = doc[34]
words = page.get_text("words")
print("page", page.rect, "words", len(words))
# group by rounded y
rows = {}
for x0, y0, x1, y1, w, *_ in words:
    key = round(y0)
    rows.setdefault(key, []).append((round(x0), w))
for y in sorted(rows)[:18]:
    items = rows[y]
    print(y, items[:12])
