import fitz
doc = fitz.open(r"D:\555\household-spend\_probe\rs_2025.pdf")
for idx in (35, 38, 17):
    print("====", idx + 1)
    words = doc[idx].get_text("words")
    rows = {}
    for x0, y0, x1, y1, w, *_ in words:
        if y0 > 740:
            continue
        rows.setdefault(round(y0), []).append((round(x0), w))
    n = 0
    for y in sorted(rows):
        items = rows[y]
        if any(any(ch.isdigit() for ch in w) for _, w in items):
            print(y, items)
            n += 1
            if n >= 6:
                break
