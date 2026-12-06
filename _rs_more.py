import fitz
doc = fitz.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
for idx in (16, 74, 75):
    print("==== page", idx + 1)
    words = doc[idx].get_text("words")
    rows = {}
    for x0, y0, x1, y1, w, *_ in words:
        rows.setdefault(round(y0 / 2) * 2, []).append((round(x0), w))
    shown = 0
    for y in sorted(rows):
        items = rows[y]
        if any(any(ch.isdigit() for ch in w) for _, w in items) or y < 220:
            print(y, items)
            shown += 1
            if shown > 28:
                break
